from PIL import Image, ImageDraw, ImageOps
from pathlib import Path
import glob,sys
fs=sorted((p for p in Path(__file__).with_name('sheets').glob('*.png') if p.stat().st_mtime>=Path(__file__).with_name('continuity.png').stat().st_mtime-6), key=lambda q:q.stat().st_mtime)
out=Image.new('RGB',(640,((len(fs)+2)//3)*165))
d=ImageDraw.Draw(out)
for i,p in enumerate(fs):
 im=Image.open(p); im.thumbnail((204,133));x=i%3*213;y=i//3*165;out.paste(im,(x,y));d.text((x,y+134),p.name[5:13],fill='white')
out.save(str(Path(__file__).with_name('contact_preview.jpg')))
