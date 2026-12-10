from PIL import Image,ImageFilter,ImageDraw
from pathlib import Path
import json,shutil
p=Path(__file__).parent
sources=['exec-e339553b-0d90-4c73-beed-5a8821ca59bf.png','exec-8649fa1e-7f9d-4f29-b721-3fc6b0b87a6c.png','exec-dc3e2a36-98b5-401b-aa1d-b9bd0b6f93f4.png']
for j,f in enumerate(sources):
 src=Path('/workspace/scratch/9842eb477af2/generated_images')/f
 shutil.copy2(src,p/f'source_sheet_{j+1}.png')
 im=Image.open(src).convert('RGB'); w,h=im.size
 for k in range(4):
  x,y=k%2,k//2
  panel=im.crop((x*w//2,y*h//2,(x+1)*w//2,(y+1)*h//2))
  hh=round(1080*panel.height/panel.width)
  panel=panel.resize((1080,hh),Image.Resampling.LANCZOS)
  canvas=Image.new('RGB',(1080,1920),(16,13,12))
  canvas.paste(panel,(0,0))
  # dark caption bed, smooth transition from frame bottom; no generated content replaced
  mask=Image.new('L',(1080,1920)); d=ImageDraw.Draw(mask)
  for yy in range(1280,1920):d.line((0,yy,1080,yy),fill=int(255*min(1,(yy-1280)/210)))
  canvas=Image.composite(Image.new('RGB',(1080,1920),(16,13,12)),canvas,mask)
  canvas.save(p/f'{j*4+k:02}.png')
a=json.load(open(p/'track.json'))
a['scenes'][9]['tts']=a['scenes'][9]['caption']='그때 천장이 통째로 들렸다.'
a['scenes'][10]['tts']=a['scenes'][10]['caption']='발소리의 주인이, 나를 내려다봤다.'
json.dump(a,open(p/'track.json','w'),ensure_ascii=False,indent=2)
print('12 images prepared',[(f.name,Image.open(f).size) for f in sorted(p.glob('[0-9][0-9].png'))])
