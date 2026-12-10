"""Ink finishing, kinetic Korean type, actual synced Typecast master. Requires every native frame
and camera path; aborts if any 30fps scene frame is absent. No still-frame hold or zoompan fallback."""
from pathlib import Path
import json, argparse, sys, os, subprocess as sp, numpy as np, hashlib
B=Path(__file__).resolve().parent;D=B.parents[1];sys.path.insert(0,str(B.parent))
from captions import build
try:import cv2 as cv
except ModuleNotFoundError:sys.path.insert(0,str(B.parent/'.deps'));import cv2 as cv
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--round',type=int,default=0);p.add_argument('--workers',type=int,default=2);p.add_argument('--mix',type=Path);p.add_argument('--words',type=Path);a=p.parse_args()
 src=a.source;out=a.out.resolve();out.parent.mkdir(exist_ok=True,parents=True)
 wdata=json.loads((a.words or D/'sound/words_b.json').read_text());story=json.loads((D/'story/track_b.json').read_text());beats=json.loads((D/'story/track_b_shots.json').read_text())['shots'];n=round(float(wdata['duration'])*30);assert n==936
 cams=json.loads((src/'camera.json').read_text());assert len(cams)==n
 paths=[src/f'f{i:04}.jpg' for i in range(1,n+1)];assert all(f.is_file() and f.stat().st_size>500 for f in paths)
 shots=[dict(start=i*1.3,end=(i+1)*1.3,action='hit' if i in (0,3,11,12,17,22) else 'orbit',subtitle_y=1310,subtitle_size=82,storyboard_id=i+1,beat=sh.get('beat'),source='true Blender Cycles layered scene') for i,sh in enumerate(beats)]
 words=wdata['words']
 for w in words:w['keyword']=any(q in w['text'] or w['text'].strip('!?. ') in q for q in story['lines'][w['line']]['keyword'].split())
 ass,ww=build(words,shots,n/30);ass=ass.replace('41CAFF','65EAFF').replace('707CFF','81B0FF');out.with_suffix('.ass').write_text(ass)
 m=src/'scene_stats.json';dims=json.loads(m.read_text())['resolution'];width,height=dims
 def ink(frame):
  frame=cv.bilateralFilter(frame,5,22,2.2)
  hsv=cv.cvtColor(frame,cv.COLOR_BGR2HSV);l=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
  # Preserve small folds in kraft paper and dark teal metal silhouettes. Clip gradients
  # below the threshold so Cycles 1-spp micrograin never turns into a rainstorm of ink.
  edge=cv.max(cv.Canny(l,48,103,L2gradient=True),cv.Canny(cv.GaussianBlur(hsv[:,:,1],(3,3),.82),64,147,L2gradient=True))
  if width>=720:edge=cv.dilate(edge,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))
  alpha=cv.GaussianBlur(edge,(3,3),.46).astype(np.float32)/255*.60
  ink=np.array([60,52,35],np.float32);out=np.clip(frame*(1-alpha[:,:,None])+np.minimum(frame,ink)*alpha[:,:,None],0,255).astype('uint8')
  return out
 cv.setNumThreads(2);mix=a.mix or D/'sound/work_b/master.wav';assert mix.is_file()
 cmd=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','3','-f','rawvideo','-pix_fmt','bgr24','-r','30','-s',f'{width}x{height}','-i','pipe:0','-i',str(mix),'-map','0:v','-map','1:a','-vf',f'scale=1080:1920:flags=lanczos,setsar=1,ass={out.with_suffix(".ass")}', '-c:v','libx264','-crf','17','-maxrate','5000k','-bufsize','8000k','-preset','veryfast','-threads','3','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t',str(n/30),'-movflags','+faststart',str(out)]
 pr=sp.Popen(cmd,stdin=sp.PIPE);hs=[]
 try:
  for ff in paths:
   im=cv.imread(str(ff));assert im.shape[:2]==(height,width);hs.append(hashlib.sha256(im.tobytes()).hexdigest());pr.stdin.write(ink(im).tobytes())
 finally:
  pr.stdin.close();assert pr.wait()==0
 stats=json.loads(m.read_text());stats.update(dict(render_pass=a.round,fps=30,frames=n,caption_targets=ww,source_working_width=width,source_frame_hash_count=len(set(hs)),blender_rendered_frames=n,no_frame_holds=True));out.with_suffix('.motion.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2));out.with_suffix('.json').write_text(json.dumps(dict(duration=n/30,shots=shots,beats=beats),ensure_ascii=False,indent=2))
 out.with_suffix('.camera.json').write_text((src/'camera.json').read_text());print(str(out),stats['source_frame_hash_count'],'distinct native frames',flush=True)
if __name__=='__main__':main()
