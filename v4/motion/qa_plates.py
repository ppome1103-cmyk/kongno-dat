"""Contact sheets for art/matte preflight, not a substitute for review of final exports."""
from PIL import Image,ImageDraw
import argparse,json
from pathlib import Path
from ink_comp import cv,cover,inkmask
import numpy as np
p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);p.add_argument('sheet',type=Path);p.add_argument('--cols',type=int,default=6)
a=p.parse_args();d=json.loads(a.manifest.read_text());root=a.manifest.parent;rows=[]
for s in d['shots']:
    src=cv.imread(str(root/s['plate']));im,_=cover(src,(210,374),s.get('crop'),s.get('anchor',(.5,.5)))
    if s.get('subject_poly'):
        mask=inkmask(im,s['subject_poly'])
        contours,_=cv.findContours(np.uint8(mask>127),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE);cv.drawContours(im,contours,-1,(255,120,60),2)
    elif s.get('mask'):
        mk=cv.imread(str(root/s['mask']),0);mk,_=cover(mk,(210,374),s.get('crop'),s.get('anchor',(.5,.5)))
        contours,_=cv.findContours(np.uint8(mk>127),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE);cv.drawContours(im,contours,-1,(255,120,60),2)
    if s.get('evidence'):cv.polylines(im,[np.int32(np.float32(s['evidence']['quad'])*[210,374])],True,(90,190,255),2)
    cv.rectangle(im,(13,43),(178,292),(50,140,100),1)
    i0=Image.fromarray(cv.cvtColor(im,cv.COLOR_BGR2RGB));can=Image.new('RGB',(210,395),(241,237,228));can.paste(i0);ImageDraw.Draw(can).text((4,376),str(s.get('id'))+' '+s.get('move',''),fill=(15,29,35));rows.append(can)
out=Image.new('RGB',(a.cols*210,395*((len(rows)+a.cols-1)//a.cols)),(58,60,57))
for i,im in enumerate(rows):out.paste(im,((i%a.cols)*210,(i//a.cols)*395))
out.save(a.sheet)
