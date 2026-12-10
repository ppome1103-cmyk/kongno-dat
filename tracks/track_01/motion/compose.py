"""Composite 12 rendered 3D movement phases against source beauty; encode portrait inserts."""
import sys,json,math,subprocess,time,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
folder=Path(sys.argv[1]).resolve()
for i in map(int,sys.argv[2:]):
    tile=folder/'motion'/('s%02d'%i); geom=json.loads((tile/'geometry.json').read_text())
    base=Image.open(folder/('%02d.png'%i)).convert('RGB').resize((810,1440), Image.Resampling.LANCZOS)
    vw,vh=geom['virtual']; r=810/vw; x,y=geom['xy']; x,y=round(x*r),round(y*r)
    cells=[Image.open(tile/('%02d.png'%j)).convert('RGB') for j in range(geom['phases'])]
    width,height=map(lambda v:round(v*r),cells[0].size)
    cells=[im.resize((width,height),Image.Resampling.LANCZOS) for im in cells]
    mask=Image.new('L',(width,height));dr=ImageDraw.Draw(mask);dr.rectangle((7,7,width-8,height-8),fill=255);mask=mask.filter(ImageFilter.GaussianBlur(3))
    name=f'motion_{i:02d}.mp4'; temp=folder/'motion'/('work_'+name)
    enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size','810x1440','-framerate','30','-i','-','-an','-vf','scale=1080:1920:flags=lanczos','-filter_threads','1','-threads','2','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(temp)],stdin=subprocess.PIPE)
    for n in range(72):
        t=n/71; at=t*geom['cycles']*len(cells); j=int(at)%len(cells)
        patch=Image.blend(cells[j],cells[(j+1)%len(cells)],at%1); im=base.copy();im.paste(patch,(x,y),mask)
        # Controlled dolly with ease-in/out and asymmetric anchor, no abrupt crops.
        u=(1-math.cos(math.pi*t))/2; z=(1.04+.085*u) if i%2==0 else (1.10-.055*u)
        if folder.name=='track_01':
            z=({0:1.60-.34*u,2:1.12+.17*u,4:1.15+.17*u,9:1.34-.15*u}.get(i,z))
        cx=(x+width*.5)*.75+405*.25; cy=(y+height*.5)*.7+720*.3
        cropw=810/z;croph=1440/z; xx=(810-cropw)*cx/810;yy=(1440-croph)*cy/1440
        im=im.resize((810,1440),Image.Resampling.BICUBIC,(xx,yy,xx+cropw,yy+croph));enc.stdin.write(im.tobytes())
    enc.stdin.close()
    if enc.wait():raise RuntimeError('ffmpeg')
    temp.replace(folder/'motion'/name)
    meta=folder/'track.json'; src=json.loads(meta.read_text());src['scenes'][i]['video']='motion/'+name
    tmp=meta.with_suffix('.motion.tmp'); tmp.write_text(json.dumps(src,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,meta)
    print(f'{folder.name} COMPOSITED {i:02}',flush=True)
