"""Edit provider takes, retaining real acting, word timestamps and measured gaps. Inputs from local CMS decrypt only."""
import argparse,json,math,subprocess as sp
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.io import wavfile
SR=48000
def read(p):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-ac','1','-ar',str(SR),'-f','f32le','pipe:1']),'<f4').copy()
def wr(p,x):wavfile.write(p,SR,(np.clip(x,-.999,.999)*32767).astype('<i2'))
def speech_bounds(x):
 n=len(x);hop=144 # 3 ms bins; retain gentle consonants and breath
 pad=np.pad(x,(0,(-n)%hop));rr=np.sqrt(np.mean(pad.reshape(-1,hop)**2,axis=1)+1e-12)
 on=np.flatnonzero(rr>max(.00185,np.percentile(rr,90)*.037)); assert len(on)
 a=max(0,int(on[0]*hop)-160);b=min(n,int((on[-1]+1)*hop)+240)
 return a,b
def tighten(x):
 # Remove interior digital room between phrases, never shorten a voiced consonant.
 hop=144;rr=np.sqrt(np.mean(np.pad(x,(0,(-len(x))%hop)).reshape(-1,hop)**2,axis=1)+1e-12)
 mask=rr < max(.0015,np.quantile(rr,.88)*.014)
 edges=np.flatnonzero(np.diff(np.r_[False,mask,False])); cuts=[]
 for a,b in edges.reshape(-1,2):
  if a==0 or b==len(mask) or (b-a)*hop<.228*SR:continue
  i=a*hop+int(.089*SR);j=b*hop-int(.087*SR)
  if j-i<.035*SR:continue
  cuts.append((i,j))
 y=x.copy()
 for i,j in reversed(cuts):
  k=min(70,(j-i)//3);y[i-k:i]*=np.linspace(1,0,k);y[j:j+k]*=np.linspace(0,1,k)
  y=np.concatenate([y[:i],y[j:]])
 return y,cuts
def tmap(t,cuts):
 return t-sum(max(0,min(t-i/SR,(j-i)/SR)) for i,j in cuts)
def warp(x,target):
 if abs(target-1)<.0002:return x
 v=sp.run(['ffmpeg','-nostdin','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-af',f'rubberband=tempo={target:.7f}:pitch=1:formant=preserved:transients=smooth','-f','f32le','pipe:1'],input=x.astype('<f4').tobytes(),stdout=sp.PIPE,check=True)
 return np.frombuffer(v.stdout,'<f4').copy()
def main():
 p=argparse.ArgumentParser();p.add_argument('spec',type=Path);p.add_argument('raw',type=Path);p.add_argument('target',type=Path);p.add_argument('track',choices=['t1','t2']);p.add_argument('--length',type=float,default=0);a=p.parse_args();a.target.mkdir(parents=True,exist_ok=True)
 lines=[l for l in json.loads(a.spec.read_text())['lines'] if l['id'].startswith(a.track+'_')]
 pack=[]
 for i,l in enumerate(lines):
  stem=l['id'];m=json.loads((a.raw/(stem+'.json')).read_text());x=read(a.raw/(stem+'.mp3'))
  begin,end=speech_bounds(x); y,cuts=tighten(x[begin:end]); m.update(edit_cuts=cuts,orig_frames=len(x)); w=m['words']
  # Gentle 3-ms edges; gain only, no ducking/flattening of intentional emotional contours within one turn.
  nf=min(len(y)//2,125);y[:nf]*=np.linspace(0,1,nf);y[-nf:]*=np.linspace(1,0,nf)
  peak=float(np.quantile(np.abs(y),.988));gain=min(2.2,max(.48,.36/max(peak,.001)));y=np.tanh(y*gain*1.2)/1.2
  gap=float(l.get('gap',.14)) if i+1<len(lines) else 0
  assert gap==0 or .08<=gap<=.20 or .35<=gap<=.5
  pack.append((l,m,y,begin,end,gap,gain))
 rawdur=sum(len(y)/SR for l,m,y,bb,ee,g,gn in pack);reserved=.05+sum(v[-2] for v in pack)+.29
 size=rawdur+reserved;goal=a.length or np.clip(size,45.25,57.78)
 factor=rawdur/(goal-reserved)
 print(f'{a.track}: natural {size:.3f}s, project {goal:.3f}s, common tempo adjustment {factor:.5f}',flush=True)
 if not .81<=factor<=1.2:raise ValueError('Would require artificial pace: revise lines or cast, not excessive time stretching')
 items=[np.zeros(round(.05*SR),'f')];clock=.05;out=[]
 for l,m,y,bb,ee,gap,gn in pack:
  z=warp(y,factor);aa,ab=speech_bounds(z);z=z[aa:ab]; length=len(z)/SR; p=float(clock)
  words=[]
  for w in m['words']:
   f=max(0,min(length,tmap(w['start']-bb/SR,m['edit_cuts'])/factor-aa/SR));t=min(length,max(f+.001,tmap(w['end']-bb/SR,m['edit_cuts'])/factor-aa/SR));words.append(dict(text=w['text'],start=round(p+f,4),end=round(p+t,4)))
  out.append(dict(id=l['id'],speaker=l['speaker'],text=l['text'],start=round(p,4),end=round(p+length,4),gap_after=gap,words=words,actor=m['actor'],voice_id=m['request']['voice_id'],prompt=m['request']['prompt'],provider_pitch=l['pitch'],provider_tempo=l['tempo'],edit_tempo=round(factor,6),trim_start_ms=round(bb/SR*1000,1),trim_end_ms=round((m['orig_frames']-ee)/SR*1000,1),intraline_silence_trim_ms=round(sum(j-i for i,j in m['edit_cuts'])/SR*1000,1),linear_gain=round(gn,4),source_sha256=m['sha256']))
  items.append(z);items.append(np.zeros(round(gap*SR),'f'));clock+=length+gap
 D=max(45,math.ceil((clock+.29)*30-1e-6)/30)
 if D>58:raise ValueError('long project')
 y=np.concatenate(items);y=np.pad(y,(0,round(D*SR)-len(y)));wr(a.target/'dialogue.wav',y)
 meta=dict(duration=D,source='Typecast SSFM v3.1 + native word timings, audible boundary trim',natural_duration=round(size,5),timeline_fps=30,lines=out)
 (a.target/'timeline.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
