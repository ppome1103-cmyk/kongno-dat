"""Extract starts, middles and ends of takes >=2 s, preserving actual encoded frames."""
from pathlib import Path
import subprocess, sys, json, math
import numpy as np
from PIL import Image,ImageDraw
mp4=Path(sys.argv[1]); timeline=Path(sys.argv[2]); fn=Path(sys.argv[3])
shots=json.loads(timeline.read_text())['shots']
takes=[(i+1,float(x['start']),float(x['end'])) for i,x in enumerate(shots) if float(x['end'])-float(x['start'])>=2-1e-4]
if not takes: print('All takes below 2.0s');sys.exit(0)
indices=sorted(set(round(t*30) for i,a,b in takes for t in (a+.10,(a+b)*.5,b-.10)))
expr='+'.join('eq(n\\,%d)'%i for i in indices)
raw=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(mp4),'-an','-vf',f'select={expr},scale=115:204:flags=area','-threads','1','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
frames=np.frombuffer(raw,'uint8').reshape(-1,204,115,3);maps=dict(zip(indices,frames))
canvas=Image.new('RGB',(2*357,math.ceil(len(takes)/2)*230),'#18222a');d=ImageDraw.Draw(canvas)
for k,(i,a,b) in enumerate(takes):
 x=(k%2)*357; y=(k//2)*230
 ids=[round(t*30) for t in (a+.10,(a+b)*.5,b-.10)]
 for j,n in enumerate(ids):canvas.paste(Image.fromarray(maps[n]),(x+2+j*117,y))
 d.text((x+4,y+206),f'{i:02d}  {a:.2f} to {b:.2f} s',fill='white')
canvas.save(fn)
