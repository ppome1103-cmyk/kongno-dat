#!/usr/bin/env python3
"""Measure actual rendered changes, not merely git/source changes. Used with 1 s grids."""
import subprocess as sp,sys,hashlib,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
HERE=Path(__file__).resolve().parent
def decode(p):
 b=sp.check_output(['ffmpeg','-v','error','-threads','2','-i',str(p),'-vf',"select='not(mod(n,30))',scale=90:160:flags=area",'-fps_mode','passthrough','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1'])
 return np.frombuffer(b,np.uint8).reshape(-1,160,90,3)
def audio(p):
 b=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(p),'-vn','-ar','8000','-ac','1','-f','s16le','pipe:1'])
 return np.frombuffer(b,'<i2').astype(np.float32)/32768.
def run(old,new,stem):
 a,b=decode(old),decode(new);n=min(len(a),len(b))
 if n==0: raise ValueError("no frames")
 images=[a,b];stats=[]
 for sec in range(n):
  x,y=a[sec].astype(float),b[sec].astype(float)
  diff=np.abs(ndimage.gaussian_filter(x,(.6,.6,0))-ndimage.gaussian_filter(y,(.6,.6,0))).mean(2)
  stats.append({'s':sec,'mean_rgb_delta':round(float(diff.mean()),2),'changed_pct':round(float((diff>5).mean()*100),1)})
 indices=sorted(sorted(range(n),key=lambda i:stats[i]['changed_pct'],reverse=True)[:12])
 sheet=Image.new('RGB',(6*188,math.ceil(len(indices)/6)*190),'#13202a');d=ImageDraw.Draw(sheet)
 for k,i in enumerate(indices):
  x=k%6*188;y=k//6*190
  for j,src in enumerate(images):sheet.paste(Image.fromarray(src[i]),(x+2+91*j,y+2))
  d.text((x+2,y+163),f'{i}s    before | after',fill='white')
 sheet.save(HERE/(stem+'.png'))
 x,y=audio(old),audio(new);na=min(len(x),len(y));rm=float(np.sqrt(np.mean((x[:na]-y[:na])**2)))
 res=dict(before=Path(old).name,after=Path(new).name,n= n,sampled_seconds_with_over_2pct_changed=sum(s['changed_pct']>=2 for s in stats),audio_rms_difference_dbfs=round(float(20*np.log10(max(rm,1e-12))),2),seconds=stats)
 (HERE/(stem+'.json')).write_text(json.dumps(res,indent=2)+'\n');return res
if __name__=='__main__':
 r=run(*sys.argv[1:]);print({k:v for k,v in r.items() if k!='seconds'})
