"""Extract single-frame, full-bleed portraits from original triptychs.

Use: python extract.py sheets/A01-A03.png 1 3
Optional JSON cut layout (fractions x0,y0,x1,y1) at sheets/A01-A03.crops.json.
No letterboxing, texture stretching or generated padding.
"""
from PIL import Image, ImageOps
from pathlib import Path
import sys, json, math
ROOT=Path(__file__).resolve().parent
def split(source,start,count):
    im=Image.open(source).convert('RGB')
    w,h=im.size
    meta=Path(source).with_suffix('.crops.json')
    rect=json.loads(meta.read_text()) if meta.exists() else [[idx/count,0,(idx+1)/count,1] for idx in range(count)]
    for i,(a,b,c,d) in enumerate(rect):
        # trim safety bleed of contact sheet; actual image content always reaches edges
        pad=5
        box=(round(w*a)+pad,round(h*b)+pad,round(w*c)-pad,round(h*d)-pad)
        crop=im.crop(box)
        out=ImageOps.fit(crop,(1080,1920),Image.Resampling.LANCZOS,centering=(.5,.5))
        out.save(ROOT/'frames'/f'A{start+i:02d}.jpg','JPEG',quality=92,optimize=True,subsampling=0)
        print(f'A{start+i:02} {box}')
if __name__=='__main__': split(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
