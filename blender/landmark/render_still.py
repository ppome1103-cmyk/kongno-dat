"""Render packed Tidemark scene. Optional Intel Open Image Denoise 2 CLI; native Cycles still if absent.
blender -b tidemark_meridian.blend -t 3 -P render_still.py -- --view hero --out .
To match delivered stills pass --oidn /path/to/oidnDenoise.
"""
import bpy, numpy as np, os, sys, time, argparse, tempfile, subprocess, shutil, json
from pathlib import Path
P=argparse.ArgumentParser();P.add_argument('--view',choices=['hero','detail'],default='hero');P.add_argument('--out',default='.');P.add_argument('--samples',type=int,default=48);P.add_argument('--percent',type=int,default=100);P.add_argument('--oidn',default=os.getenv('OIDN_DENOISE') or shutil.which('oidnDenoise'));args=P.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True);name='tidemark_meridian_'+('hero' if args.view=='hero' else 'causeway');sc=bpy.context.scene;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.samples=args.samples;sc.camera=next(k for k in sc.objects if k.type=='CAMERA' and k.name.startswith('02' if args.view=='hero' else '03'));sc.render.resolution_x,sc.render.resolution_y=(1600,1024) if args.view=='hero' else (1120,1080);sc.render.resolution_percentage=args.percent;sc.render.filepath=str(out/(name+'.png'));sc.frame_set(1);started=time.monotonic()
if not args.oidn:
 bpy.ops.render.render(write_still=True);print('Rendered native Cycles still without optional external denoising:',sc.render.filepath)
else:
 with tempfile.TemporaryDirectory(prefix='passes_',dir=out) as td:
  td=Path(td);sc.cycles.use_denoising=False;sc.view_layers[0].cycles.denoising_store_passes=True;sc.use_nodes=True;nt=sc.node_tree;lay=next(n for n in nt.nodes if n.type=='R_LAYERS');f=nt.nodes.new('CompositorNodeOutputFile');f.base_path=str(td);f.format.file_format='OPEN_EXR';f.format.color_mode='RGB';f.format.color_depth='32';f.format.exr_codec='ZIP';f.file_slots[0].path='beauty';nt.links.new(lay.outputs['Image'],f.inputs[0])
  for stem,sock in [('albedo','Denoising Albedo'),('normal','Denoising Normal')]:
   f.file_slots.new(stem);nt.links.new(lay.outputs[sock],f.inputs[-1])
  bpy.ops.render.render(write_still=False)
  def savepf(path,ar):
   with open(path,'wb') as file:file.write(('PF\n%d %d\n-1\n'%(ar.shape[1],ar.shape[0])).encode());ar[:,:,:3].astype('<f4').tofile(file)
  def readpf(path):
   with open(path,'rb') as fl:
    assert fl.readline().strip()==b'PF';w,h=map(int,fl.readline().split());endi=float(fl.readline());return np.fromfile(fl,dtype='<f4' if endi<0 else '>f4').reshape(h,w,3)
  for src in ['beauty','albedo','normal']:
   fn=next(td.glob(src+'*.exr'));im=bpy.data.images.load(str(fn),check_existing=False);im.colorspace_settings.name='Non-Color';w,h=im.size;ar=np.empty(w*h*4,dtype='f');im.pixels.foreach_get(ar);savepf(td/(src+'.pfm'),ar.reshape(h,w,4));bpy.data.images.remove(im)
  command=[args.oidn,'-d','cpu','-f','RT','--hdr',str(td/'beauty.pfm'),'--alb',str(td/'albedo.pfm'),'--nrm',str(td/'normal.pfm'),'-q','high','--threads','3','--maxmem','700','-o',str(td/'finished.pfm')]
  subprocess.run(command,check=True);ar=readpf(td/'finished.pfm');orig=readpf(td/'beauty.pfm');ar=.976*ar+.024*orig;hh,ww=ar.shape[:2];rgba=np.empty((hh,ww,4),dtype=np.float32);rgba[:,:,:3]=np.maximum(ar,0);rgba[:,:,3]=1;im=bpy.data.images.new('Tidemark linear denoised master',width=ww,height=hh,float_buffer=True,alpha=False);im.pixels.foreach_set(rgba.ravel());im.update();im.save_render(sc.render.filepath,scene=sc);bpy.data.images.remove(im)
print('DELIVERED',sc.render.filepath,round(time.monotonic()-started,2),'seconds')
