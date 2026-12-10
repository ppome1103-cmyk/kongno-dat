"""Align streamed Typecast phrase clips to the cut timeline. Output a full scene dialogue stem and native word offsets remapped through edits. Input per line text plus start/end in seconds."""
import argparse,json,subprocess as sp,wave,math,hashlib
from pathlib import Path
import numpy as np
from scipy import signal
SR=48000
def dec(p):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-vn','-ac','1','-ar',str(SR),'-f','f32le','pipe:1']),'<f4').copy()
def ffx(x,chain):
 raw=sp.run(['ffmpeg','-nostdin','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-af',chain,'-f','f32le','pipe:1'],input=x.astype('<f4').tobytes(),stdout=sp.PIPE,check=True)
 return np.frombuffer(raw.stdout,'<f4').copy()
def fade(x,count=160):
 n=min(count,len(x)//2)
 if n: x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
 return x
def write(p,x):
 with wave.open(str(p),'wb') as f:
  f.setparams((1 if x.ndim==1 else x.shape[1],2,SR,0,'NONE','not compressed'))
  f.writeframes((np.clip(x,-.999,.999)*32767).astype('<i2').tobytes())
def trim(x,marks):
 win=240;pad=np.pad(x,(0,(-len(x))%win));rms=np.sqrt((pad.reshape(-1,win)**2).mean(1)+1e-12)
 # Source file is clean TTS: identify joint silent intervals, remove only inner regions.
 quiet=rms<min(.0025,max(.0008,np.percentile(rms,74)*.033))
 pairs=np.flatnonzero(np.diff(np.r_[False,quiet,False])).reshape(-1,2)
 cut=[]
 for a,b in pairs:
  if a==0 and b>8: cut.append((0,(b-5)*win))
  elif b==len(rms) and b-a>10:cut.append(((a+6)*win,len(x)))
  elif b-a>=32:cut.append(((a+9)*win,(b-9)*win))
 if cut:
  parts=[fade(x[a:b].copy(),60) for a,b in zip([0]+[z[1] for z in cut],[z[0] for z in cut]+[len(x)]) if b>a]
  clean=np.concatenate(parts)
 else:clean=fade(x.copy(),80)
 def tmark(t):
  n=t*SR
  return max(0,min(len(clean),n-sum(max(0,min(n,b)-a) for a,b in cut)))/SR
 return clean,[dict(text=w['text'],start=tmark(w['start']),end=tmark(w['end'])) for w in marks]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('track',choices='ab');ap.add_argument('raw',type=Path);a=ap.parse_args();root=Path(__file__).resolve().parent;out=root/f'work_{a.track}';out.mkdir(exist_ok=True);plan=json.loads((root/f'lines_{a.track}.json').read_text())
 timing=root/f'timing_{a.track}.json'
 if timing.exists():
  fixes=json.loads(timing.read_text()); assert len(fixes['lines'])==len(plan['lines']);plan['duration']=fixes['duration']
  for line,patch in zip(plan['lines'],fixes['lines']):line.update(patch)
 canvas=np.zeros(round(float(plan['duration'])*SR),dtype='float32');words=[];phr=[];diag=[]
 for i,line in enumerate(plan['lines']):
  meta=json.loads((a.raw/f'{i:02}.json').read_text()); assert meta['engine']=='Typecast' and meta['source']==line['text']
  src,marks=trim(dec(a.raw/f'{i:02}.mp3'),meta['words'])
  start=float(line['start']);end=float(line['end']);pad1=float(line.get('pre',.015));pad2=float(line.get('post',.045))
  avail=end-start-pad1-pad2;rate=(len(src)/SR)/avail
  if not .50<rate<2.85:raise ValueError(f'Unusable sentence fit: {i} pace={rate:.2f}')
  chain=f'rubberband=tempo={rate:.7f}:transients=mixed:detector=soft:phase=laminar:window=short:smoothing=on:pitchq=quality:channels=together'
  y=ffx(src,chain); n=round(avail*SR)
  # Rubberband generally emits the expected exact sample count; preserve the few remaining tail samples at the boundary.
  if abs(len(y)/SR-avail)>.05: y=signal.resample(y,n).astype('float32')
  else:y=y[:n] if len(y)>=n else np.pad(y,(0,n-len(y)))
  y=fade(y,220)
  dst0=round((start+pad1)*SR);canvas[dst0:dst0+len(y)]+=y
  scale=avail/(len(src)/SR)
  for w in marks:
   ws=start+pad1+w['start']*scale;we=start+pad1+w['end']*scale
   words.append(dict(text=w['text'],start=round(ws,4),end=round(we,4),line=i))
  phr.append(dict(text=line['text'],start=start,end=end))
  diag.append(dict(index=i,seconds=round(avail,4),original_audio_seconds=round(meta['duration'],4),source_after_trim=round(len(src)/SR,4),provider_tempo=meta['tempo'],additional_time_stretch=round(rate,4)))
 write(out/'dialogue.wav',canvas)
 (root/f'words_{a.track}.json').write_text(json.dumps(dict(duration=plan['duration'],sr=SR,engine='Typecast ssfm-v31',words=words,phrases=phr,alignment=diag),ensure_ascii=False,indent=2))
 print(f"{len(phr)} lines, {len(words)} native-timed words. Rubbed pace extrema:",min(x['additional_time_stretch'] for x in diag),max(x['additional_time_stretch'] for x in diag))
if __name__=='__main__':main()
