"""Extract portrait shots from our calibrated 3-column commissioned print-ink scene sheets, without recreating or drawing any underlying art."""
from pathlib import Path
from PIL import Image,ImageOps
import os,sys,json
root=Path(__file__).resolve().parent
plates=root/'plates'; plates.mkdir(exist_ok=True)
blue=json.loads((root.parent.parent/'track2.json').read_text())
heroes=[1,2,4,8,10,11,14,16,18,19,21,27]
arg=list(map(int,sys.argv[1:])) or list(range(9))
for i in arg:
 source=root/'sheets'/f'scene{i+1:02}.png'
 if not source.exists(): continue
 im=Image.open(source).convert('RGB')
 w,h=im.size
 for j in range(3):
  n=i*3+j+1; sid=f'T2S{n:02}'
  x0,x1=round(w*j/3)+8,round(w*(j+1)/3)-8
  img=ImageOps.fit(im.crop((x0,9,x1,h-9)),(540,960),method=Image.Resampling.LANCZOS)
  target=plates/f'{sid}.jpg';img.save(target,'JPEG',quality=95,subsampling=0,optimize=True)
  if n in heroes:
   hero=plates/f'B{heroes.index(n)+1:02}.jpg'
   if not hero.exists():os.link(target,hero)
print('Ready',len(list(plates.glob('T2S*.jpg'))),'shots and',len(list(plates.glob('B*.jpg'))),'hero states')
shots={s['id']:{'plate':'../visual/track2/plates/'+s['id']+'.jpg','hero':s['plate']} for s in blue['shots']}
(root/'manifest.json').write_text(json.dumps({'shots':shots,'usage':'plate paths relative to v4/motion. crop=9:16, masks can be paired by shot.'},ensure_ascii=False,indent=2))
