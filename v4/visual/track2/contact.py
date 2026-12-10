from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
files=sorted((p/'plates').glob('T2S*.jpg'))
out=Image.new('RGB',(9*126,3*241),(250,247,238)); d=ImageDraw.Draw(out)
for path in files:
 i=int(path.stem[-2:])-1
 x,y=(i%9)*126,(i//9)*241
 thumb=Image.open(path).resize((124,220))
 out.paste(thumb,(x,y));d.text((x+8,y+222),path.stem,fill=(60,35,33))
out.save(p/'assets_contact.jpg',quality=90)
