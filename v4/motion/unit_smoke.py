"""Generate test signals only; these pixels are NOT used in any final artwork."""
from PIL import Image,ImageDraw
from pathlib import Path
import json,tempfile,subprocess,time
r=Path('/tmp/v4_motion_smoke');r.mkdir(exist_ok=True)
p=Image.new('RGB',(450,800),'#dbbd92');d=ImageDraw.Draw(p)
for j in range(18):d.line((j*60-220,0,j*60+100,800),fill='#943e34',width=9)
d.rounded_rectangle((55,183,330,657),radius=58,fill='#315658',outline='#192c31',width=9);p.save(r/'signal.png')
mask=Image.new('L',p.size);md=ImageDraw.Draw(mask);md.rounded_rectangle((55,183,330,657),radius=58,fill=255);mask.save(r/'mask.png')
m={'track':1,'duration':3.1,'palette':{'A':'#D3EDF1','B':'#FED69D'},'lines':[{'id':1,'speaker':'A','text':'그게 진짜야?','words':[{'text':'그게','start':.04,'end':.4},{'text':'진짜야?','start':.41,'end':1.4}],'accent':'진짜야'},{'id':2,'speaker':'B','text':'모른 척하지 마.','words':[{'text':'모른','start':1.65,'end':2.0},{'text':'척하지','start':2.02,'end':2.4},{'text':'마.','start':2.5,'end':2.9}]}],'shots':[{'id':'test-A','plate':'signal.png','mask':'mask.png','start':0,'focus':[.49,.4],'move':'left','acting':'nod'},{'id':'test-B','plate':'signal.png','mask':'mask.png','start':1.6,'focus':[.49,.5],'move':'snap','acting':'recoil','evidence':{'quad':[[.18,.31],[.69,.34],[.67,.48],[.18,.46]],'text':['영수증','15:30'],'color':'#FFF0A0'}}]}
(r/'manifest.json').write_text(json.dumps(m))
subprocess.run(['python',str(Path(__file__).with_name('render_v4.py')),'--synthetic-test','--workers','2','--width','1080','--manifest',str(r/'manifest.json'),'--work',str(r/'work'),'--out',str(r/'probe.mp4')],check=True)
doc=json.loads((r/'work/render_metrics.json').read_text());assert doc['nframes']==93 and doc['cut_count']==2 and doc['width']==1080 and doc['height']==1920
assert all(c['bbox_1080'][0]>=68 and c['bbox_1080'][2]<=920 and c['bbox_1080'][3]<=1500 for s in doc['shots'] for c in s['captions'])
assert all(s['depth']['mode'].startswith('restored') and s['frame_MAD_motion_median']>.05 for s in doc['shots'])
print('OK 2 real depth pans, 93 display frames, 2 raster-audited Korean phrases, 1 perspective prop; technical smoke only')
