"""Render before/after pairs around a sequenced 3D beat for independent visible-behavior QA.
Usage: beat_sheet.py input.mp4 marks.json output.jpg; marks=[{"at":2.5,"label":"…"}].
"""
import sys,json,subprocess as sp,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from verify import probe
p=Path(sys.argv[1]); marks=json.loads(Path(sys.argv[2]).read_text())
if isinstance(marks,dict):marks=marks.get('beats',marks.get('events',[]))
v=next(x for x in probe(p)['streams'] if x.get('codec_type')=='video'); last=int(v['nb_frames'])-1
def t(x):
 if isinstance(x,(int,float)):return x
 return x.get('at',x.get('start',x.get('t',x.get('time',None))))
def ix(z):return min(last,max(0,round(z*30)))
pairs=[(ix(float(t(m))-.12),ix(float(t(m))+.46)) for m in marks if t(m) is not None]
indices=sorted({i for pair in pairs for i in pair})
expr='+'.join('eq(n\\,%d)'%i for i in indices)
raw=sp.check_output(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-vf',f'select={expr},scale=110:196:flags=area','-threads','1','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
imgs=np.frombuffer(raw,'uint8').reshape(-1,196,110,3); dct=dict(zip(indices,imgs));canvas=Image.new('RGB',(230*4,math.ceil(len(pairs)/4)*221),'#17212b');d=ImageDraw.Draw(canvas)
for k,(a,b) in enumerate(pairs):
 x=k%4*230;y=k//4*221;canvas.paste(Image.fromarray(dct[a]),(x,y));canvas.paste(Image.fromarray(dct[b]),(x+112,y));d.text((x+2,y+198),f'{k+1:02d}. {a/30:.2f} | {b/30:.2f} s',fill='white')
canvas.save(sys.argv[3])
