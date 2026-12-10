"""v4 mix. All sounds and the score use licensed physical recordings, never oscillators. Inputs are events from the locked beat sheet and actual take word timestamps."""
import argparse,functools,hashlib,io,json,math,os,subprocess as sp,tempfile,zipfile
from pathlib import Path
import numpy as np
from scipy import ndimage,signal
from scipy.io import wavfile
from prepare_dialogue import SR,read
HERE=Path(__file__).resolve().parent
BASE=next((p for p in [HERE.parents[2]/'v2/sound/cc0',HERE.parents[2].parent/'v2new/v2/sound/cc0',HERE.parents[2]/'v2new/v2/sound/cc0',Path(os.getenv('V2_CC0','/nonexistent'))] if (p/'kenney-rpg.zip').exists()),None)
def envread(data):
 b=sp.run(['ffmpeg','-nostdin','-v','error','-i','pipe:0','-ac','1','-ar',str(SR),'-f','f32le','pipe:1'],input=data,stdout=sp.PIPE,check=True).stdout
 return np.frombuffer(b,'<f4').copy()
@functools.lru_cache(160)
def raw(n):
 assert BASE, 'set V2_CC0 to v2/sound/cc0 after unpacking legacy source ZIPs'
 mus=n.startswith('i:'); tape=n=='tape'
 if n.startswith('new:'):sample=(HERE/'cc0'/(n.split(':')[1]+'.mp3')).read_bytes()
 elif mus or tape:
  with zipfile.ZipFile(BASE/'track_b_cc0.zip') as z: sample=z.read('vsco/'+n[2:]+'.wav' if mus else 'tape_dispenser.ogg')
 else:
  with zipfile.ZipFile(BASE/'kenney-rpg.zip') as z:sample=z.read('OGG/'+n+'.ogg')
 x=envread(sample);ix=np.flatnonzero(np.abs(x)>np.max(np.abs(x))*.012)
 x=x[max(0,ix[0]-260):min(len(x),ix[-1]+700)] if len(ix) else x
 return x/max(.01,np.quantile(np.abs(x),.997))
@functools.lru_cache(800)
def sound(n,rate,lo,hi,duration,rev,start):
 x=raw(n)
 if start:x=x[round(SR*start):]
 x=x[:round(SR*duration*rate)+16]
 if len(x)<16:return np.zeros(16,dtype='f')
 x=signal.resample(x,int(len(x)/rate)).astype('f');x=x[::-1].copy() if rev else x
 if lo:x=signal.sosfilt(signal.butter(2,lo,'high',fs=SR,output='sos'),x)
 if hi:x=signal.sosfilt(signal.butter(2,hi,'low',fs=SR,output='sos'),x)
 nf=min(len(x)//3,round(.045*SR)); x[-nf:]*=np.linspace(1,0,nf)
 k=min(len(x)//3,80);x[:k]*=np.linspace(0,1,k)
 return x.astype('f')
def add(dst,x,t,gain,pan):
 i=round(t*SR)
 if i<0:x=x[-i:];i=0
 n=min(len(x),len(dst)-i)
 if n<=0:return
 gain=10**(gain/20)
 dst[i:i+n,0]+=x[:n]*gain*math.sqrt((1-pan)*.5)
 dst[i:i+n,1]+=x[:n]*gain*math.sqrt((1+pan)*.5)
def snap(line,w,fraction=0):
 if isinstance(w,str) and w:
  w=w.replace(' ','')
  for wd in line['words']:
   if w in wd['text'].replace(' ',''):return wd['start']
 return line['start']+fraction*(line['end']-line['start'])
def measure(p):
 s=sp.run(['ffmpeg','-nostdin','-v','info','-i',str(p),'-af','loudnorm=I=-14:TP=-1.7:LRA=7:print_format=json','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
 return json.JSONDecoder().raw_decode(s[s.rindex('{'):])[0]
def master(tmp,path):
 m=measure(tmp);p='loudnorm=I=-14:TP=-1.7:LRA=7:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**m)
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(tmp),'-af',p,'-ar',str(SR),'-c:a','pcm_s24le',str(path)],check=True);return measure(path)
def score(track,tl,bed):
 # Separate compositions in different meters. Notes are re-pitched CC0 orchestral recordings, not synthesized oscillators.
 D=tl['duration'];ev=[];rng=np.random.default_rng(20261210+track)
 def hit(name,t,pitch,gate,level,pan):
  if t>D-.32:return
  roots={'pizz':45,'marimba':60,'bassoon':45};rate=2**((pitch-roots[name])/12) if name in roots else 1.+rng.uniform(-.04,.04)
  z=sound('i:'+name,round(rate,5),90 if name=='shaker' else 42,6300 if name=='shaker' else 4700,gate,False,0)
  add(bed,z,t,level,pan);ev.append([round(t,3),name,pitch,round(gate,3),round(level,1)])
 if track==1:
  # Standoff: little 6/8 picked-cellos that hesitate and change voicing; shutter the ostinato before the reveal.
  q=.28;b=0
  while b*6*q<D-1:
   t=b*q*6;r=[50,50,46,48,50,53,46,45][b%8]
   if t<D*.75:
    for off,interval,gate,vol in [(0,0,.48,-20.8),(3.5,7,.23,-26.6),(5,12,.18,-28.5)]:hit('pizz',t+off*q,r+interval,gate,vol,-.15)
    if b%2==1:hit('marimba',t+2*q,r+19,.42,-31,.29)
    if b%4==2:hit('claves',t+4.5*q,1,.11,-34,.2)
   if t>D*.84 and b%2==0:
    hit('pizz',t,r,.42,-24,-.2);hit('marimba',t+.06,r+17,.64,-27,.16)
   b+=1
 else:
  # A lopsided walk: brush/shoe reply to three offbeat notes, stopped at the character's button.
  q=.40;b=0
  while b*4*q<D-.8:
   t=b*q*4;r=[48,48,53,55,48,45,50,55][b%8]
   if t<D*.84:
    for off,n,g,db in [(0,r,.22,-22.5),(1.5,r+7,.125,-24),(2.75,r+12,.2,-26)]:hit('pizz',t+q*off,n,g,db,-.2)
    for off,n in ([(.75,r+24),(2.5,r+19),(3.5,r+22)] if b%2==0 else [(1.25,r+24),(3,r+17)]):hit('marimba',t+q*off,n,.20,-26+(1 if b%4==3 else 0),.30)
    if b%2:hit('bassoon',t+2.0*q,r+12,.19,-26,-.32)
    if b%2==0:hit('claves',t+3.5*q,1,.13,-31,.37)
    if 2<=b and t<D*.69:
     for j in [.5,1.5,3.5]:hit('shaker',t+q*j,1,.10,-33,.12)
   b+=1
  # Last three notes, logo signature without a blanket canned sting.
  for off,n in [(0,67),(.19,64),(.48,60)]:hit('marimba',D-1.05+off,n,.43,-23,.17)
 return ev
def run(which,folder,cuefile):
 tl=json.loads((folder/'timeline.json').read_text());D=tl['duration'];n=round(SR*D);speech=read(folder/'dialogue.wav');assert abs(n-len(speech))<=1
 speech=speech[:n];bed=np.zeros((n,2),'f');fx=np.zeros_like(bed);ev=score(which,tl,bed);cues=json.loads(cuefile.read_text());reports=[];mapping={l['id']:l for l in tl['lines']}
 for c in cues:
  l=mapping[c['line']];t=(l['end'] if c.get('align')=='line_end' else snap(l,c.get('word',''),c.get('frac',0)))+c.get('offset',0)
  for layer in c['layers']:
   name,rate,hp,lp,dur,dB,pan,delay=layer[:8];rev=layer[8] if len(layer)>8 else False;start=layer[9] if len(layer)>9 else 0
   z=sound(name,rate,hp,lp,dur,rev,start);add(fx,z,t+delay,dB,pan)
  reports.append({**c,'t':round(t,3)})
 # Perspective: real, low-passed offscreen crowd seen through a door (not another speaking role);
 # salon dryer only in a few spaces, never a continuous broadband mask.
 amb=[]
 source='hall' if which==1 else 'dryer'
 for line_id,dt,tail,cut,at,g in ([('t1_01',0,1.7,1250,0,-27),('t1_08',-.14,3.6,1800,2.3,-25),('t1_10',.12,3.0,1600,5.9,-27),('t1_12',-.05,1.3,850,7.6,-31),('t1_16',.05,1.5,1100,4.1,-30),('t1_18',.31,1.25,1050,8.3,-30)] if which==1 else [('t2_01',-.04,2.1,1130,2.4,-29),('t2_06',.08,1.4,1800,4.7,-32),('t2_12',.11,1.1,980,1.6,-30),('t2_13',.1,1.2,950,7.1,-27),('t2_15',.18,1.1,1060,3.5,-31)]):
  t=mapping[line_id]['start']+dt;z=sound('new:'+source,1,170,cut,tail,False,at).copy()
  k=min(len(z)//3,round(.16*SR));z[:k]*=np.linspace(0,1,k);z[-k:]*=np.linspace(1,0,k)
  add(bed,z,t,g,.42 if which==1 else -.46);amb.append({'anchor':line_id,'time':round(t,3),'s':round(len(z)/SR,3),'asset':source,'gain_dB':g})
 assert 20<=len(reports)<=35, f'{len(reports)} cues'
 h=240;rms=np.sqrt(np.mean(np.pad(speech,(0,(-len(speech))%h)).reshape(-1,h)**2,axis=1)+1e-12)
 act=ndimage.gaussian_filter1d(ndimage.maximum_filter1d((rms>.018).astype(float),size=27),sigma=6)
 duck=np.interp(np.arange(n)/h,np.arange(len(act)),act)
 # Wider room between voices and very small actor position offset. Dry/near mics; intelligibility prioritized.
 M=np.zeros_like(bed)
 for l in tl['lines']:
  a=round(l['start']*SR);b=round(l['end']*SR);pan=l.get('pan',-.07 if which==1 and l['speaker']==tl['lines'][0]['speaker'] else .07 if which==1 else 0)
  M[a:b,0]+=speech[a:b]*math.sqrt(1-pan);M[a:b,1]+=speech[a:b]*math.sqrt(1+pan)
 bed*=10**((-9*duck)[:,None]/20);fx*=10**((-3.5*duck)[:,None]/20)
 for l in tl['lines']:
  if l.get('gap_after',0)>=.35:
   a=round(l['end']*SR);b=round((l['end']+l['gap_after'])*SR);r=min(round(.026*SR),(b-a)//2)
   env=np.concatenate([np.linspace(1,0,r),np.zeros(b-a-2*r),np.linspace(0,1,r)])[:,None];bed[a:b]*=env;fx[a:b]*=env
 mix=M+bed+fx
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'mix.wav'; wavfile.write(path,SR,mix.astype('f'));loud=master(path,folder/'master.wav')
 (folder/'mix_report.json').write_text(json.dumps(dict(measured=loud,loudness_target=-14,sfx_count=len(reports),score={'name':['','봉투의 무게','주머니에 든 박자'][which],'notes':ev,'sample_library':'VSCO 2 CE'},duck_dB=9,foley_duck_dB=3.5,recorded_atmos=amb,spotting=reports),ensure_ascii=False,indent=2))
 print(D,loud,len(reports),'cues',len(ev),'music notes')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('track',type=int,choices=[1,2]);p.add_argument('folder',type=Path);p.add_argument('cuefile',type=Path);args=p.parse_args();run(args.track,args.folder,args.cuefile)
