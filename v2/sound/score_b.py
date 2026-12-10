"""Original apartment-to-city comic underscoring. Real CC0 orchestral samples, not tone generators.
Compose and audit every onset separately. No MIDI synthesizer or external API required.
"""
from pathlib import Path
from functools import lru_cache
import json,math,subprocess as sp
import numpy as np
from scipy import signal
SR=48000
ROOT=Path(__file__).resolve().parent
# sample tuning is from the recording session labels, not generated tones.
@lru_cache(40)
def raw(name):
 p=ROOT/'cc0'/'vsco'/(name+'.wav')
 a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','2','-ar',str(SR),'-f','f32le','pipe:1']),'<f4').reshape(-1,2).copy()
 amp=np.max(np.abs(a),axis=1);ix=np.flatnonzero(amp>np.max(amp)*.016);a=a[max(0,ix[0]-80):ix[-1]+1];return a/(np.max(np.abs(a))+1e-8)
@lru_cache(256)
def voice(name,pitch,seconds):
 roots={'pizz':45,'bassoon':45,'marimba':60}
 a=raw(name);ratio=2**((pitch-roots[name])/12)if name in roots else pitch
 a=signal.resample(a,max(1,int(len(a)/ratio)),axis=0)
 n=min(len(a),round(seconds*SR));a=a[:n].copy();nr=min(n//2,round(SR*.055));a[-nr:]*=np.linspace(1,0,nr)[:,None]
 return a
def score(D):
 total=round(SR*D);out=np.zeros((total,2),'f');events=[];beat=.375;dbar=4*beat;rng=np.random.default_rng(875910);end=D-2.0
 def emit(name,t,note,secs,vel,pan):
  s=round(t*SR)
  if s<0 or s>=total:return
  x=voice(name,note,round(secs,3));n=min(total-s,len(x));x=x[:n]*(10**(vel/20))*np.array([math.sqrt(1-pan),math.sqrt(1+pan)])*.77;out[s:s+n]+=x
  events.append({'instrument':name,'at':round(t,3),'pitch':note,'gate':round(secs,3),'gain':round(vel,1)})
 # original six-note waltzing/pursuit motif in 4/4; A Dorian -> D minor -> E7 -> A.
 bass=[45,45,50,52,45,48,50,52];mel=[[(0,69),(.75,72),(2.5,74)],[(.5,72),(1.5,69),(3,67)],[(0,65),(1.5,69),(2.75,74)],[(.5,71),(1.25,68),(2.5,64)]]
 for bar in range(1+int(D/dbar)):
  at=bar*dbar;stage=0 if at<D*.23 else 1 if at<D*.50 else 2 if at<D*.72 else 3
  if at>=end:break
  r=bass[bar%8]
  for j,(b,p) in enumerate([(0,r),(1.5,r+7),(2.75,r+12)]if stage>=2 else[(0,r),(2,r+7)]):
   t=at+b*beat
   if t<end:emit('pizz',t,p,.44 if j==0 else .22,-16.8+(1.0 if stage>=2 else 0)+rng.normal(0,.6),-.18)
  for j,(b,p) in enumerate(mel[bar%4]):
   t=at+b*beat+.014
   if t<end and (stage>=1 or j==0):emit('marimba',t,p,.28 if j<2 else .47,-23+stage*.7+rng.normal(0,.85),.3)
  if stage>=1:
   for b,p in [(1,r+12),(3.5,r+7)]:
    t=at+b*beat+.03
    if t<end:emit('bassoon',t,p,.21,-22+stage*.6,-.33)
   for b in ([1,3]if stage==1 else [.5,2,3.5]):
    if at+b*beat<end:emit('claves',at+b*beat,1+rng.normal(0,.023),.10,-27+stage*.6,.48)
  if stage>=2:
   for b in (np.arange(0,4,.5)if stage==3 else np.arange(.5,4,1)):
    t=at+b*beat+(float(b)%1)*.025
    if t<end:emit('shaker',t,1.06 if b%1 else .98,.15,-29+(2 if b%1 else 0),-.56)
   for b in [1,3,3.75] if stage==3 else[3]:
    if at+b*beat<end:emit('snare',at+b*beat,1.08,.20,-25 if b%1==0 else -30,.12)
 # Punchline: kill the bustle, expose one dry adhesive pop, then answer it with a tidy cadence.
 for b,p in [(0,64),(.5,68),(1,69)]:
  at=D-1.02+b*.32
  emit('marimba',at,p,.36,-19+2*b,.2);emit('pizz',at+.014,p-24,.31,-18,-.16)
 return out,dict(title='접어 놓을걸',bpm=160,quarter_seconds=beat,form='소형 첼로/마림바 → 바순/클라베스 → 셰이커/스네어 기계 → 마감 정적·종지',recorded_instruments=sorted({z['instrument']for z in events}),event_count=len(events),events=events)
