"""B-only QA on an actual MP4. <stem>.captions.json and optional <stem>.camera.json; stems can differ per round."""
from pathlib import Path
import argparse, subprocess as sp,sys
p=argparse.ArgumentParser()
p.add_argument('movie');p.add_argument('round');p.add_argument('--captions');p.add_argument('--camera');p.add_argument('--master');p.add_argument('--words');p.add_argument('--dialogue')
a=p.parse_args()
h=Path(__file__).resolve().parent; root=h.parent; f=Path(a.movie).resolve();s=root/'sound';ws=s/'work_b'
frozen=ws/('round'+a.round.removeprefix('R'))
base=frozen if (frozen/'words_b.json').is_file() else s
def prefer(spec,options):
 for p in ([Path(spec)] if spec else options):
  if p.exists():return p
args=[sys.executable,str(h/'verify.py'),str(f),'--track','b','--round',a.round]
for flag,file in [('--captions',prefer(a.captions,[f.with_suffix('.captions.json')])),('--source-words',prefer(a.words,[base/'words_b.json',s/'words_b.json'])),('--sfx',prefer(a.master,[base/'master_b.json',s/'master_b.json'])),('--stem',prefer(a.dialogue,[base/'dialogue.wav',ws/'dialogue.wav']))]:
 if file: args += [flag,str(file)]
sp.run(args,check=True)
cam=prefer(a.camera,[f.with_suffix('.camera.json')])
sp.run([sys.executable,str(h/'motion_3d.py'),str(f),str(h/f'motion_b_{a.round}.json')]+([str(cam)] if cam else []),check=True)
