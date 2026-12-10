from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
inputs=[D/'frames'/f'A{int(x):02}.jpg' for x in sys.argv[1:]] if len(sys.argv)>1 else sorted((D/'frames').glob('*.jpg'))
tw,th=180,320;out=Image.new('RGB',(4*tw,(len(inputs)+3)//4*(th+24)), '#2c2c2c'); dr=ImageDraw.Draw(out)
for i,p in enumerate(inputs):
 if not p.exists():continue
 x,y=(i%4)*tw,(i//4)*(th+24)
 im=Image.open(p).resize((tw,th));out.paste(im,(x,y));dr.text((x+7,y+th+3),p.stem,fill='white')
out.save('/tmp/v2frameview.jpg')
