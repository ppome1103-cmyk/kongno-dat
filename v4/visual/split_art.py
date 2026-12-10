"""Extract authored full-bleed plates from image-generated contact sheets.
Crop coordinates are explicit fractions; inspect each sheet before use.
No drawing, retouching, or replacement of image-generation contents."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageOps
p=argparse.ArgumentParser()
p.add_argument('source',type=Path);p.add_argument('out',type=Path)
p.add_argument('names',nargs='+')
p.add_argument('--layout',choices=['strip','grid','single'],default='grid')
p.add_argument('--crops',type=Path);p.add_argument('--pad',type=int,default=4)
p.add_argument('--w',type=int,default=1080);p.add_argument('--h',type=int,default=1920)
a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
im=Image.open(a.source).convert('RGB'); w,h=im.size
n=len(a.names)
if a.crops: bounds=json.loads(a.crops.read_text())
elif a.layout=='grid':
    assert n==4
    bounds=[[0,0,.5,.5],[.5,0,1,.5],[0,.5,.5,1],[.5,.5,1,1]]
elif a.layout=='strip': bounds=[[i/n,0,(i+1)/n,1] for i in range(n)]
else:
    assert n==1
    bounds=[[0,0,1,1]]
assert len(bounds)==n
for stem,(x0,y0,x1,y1) in zip(a.names,bounds):
    rect=(round(w*x0)+a.pad,round(h*y0)+a.pad,round(w*x1)-a.pad,round(h*y1)-a.pad)
    plate=ImageOps.fit(im.crop(rect),(a.w,a.h),method=Image.Resampling.LANCZOS)
    plate.save(a.out/(stem+'.png'),optimize=True)
    print(stem,rect)
