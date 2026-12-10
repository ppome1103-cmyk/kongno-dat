"""Sample-based foley and room acoustics. No oscillators. All source sound is CC0 Kenney.
Several named SFX are made of multiple recorded contacts, at independent timings, pitches and positions."""
import argparse,functools,json,hashlib,io,math,re,subprocess as sp,tempfile,zipfile
from pathlib import Path
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
from get_samples import obtain
from align import SR,write,fade
ROOT=Path(__file__).resolve().parent
@functools.lru_cache(maxsize=256)
def sample(name):
 if name.startswith('tape'):
  from props_b import TAPE_CLIPS
  a,b=TAPE_CLIPS[name];src=ROOT/'cc0'/'tape_dispenser.ogg'
  raw=sp.check_output(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',str(src),'-f','wav','pipe:1'])
 else:
  with zipfile.ZipFile(obtain()) as z: raw=z.read('OGG/'+name+'.ogg')
 p=sp.run(['ffmpeg','-nostdin','-v','error','-i','pipe:0','-f','f32le','-ar',str(SR),'-ac','1','pipe:1'],input=raw,stdout=sp.PIPE,check=True)
 y=np.frombuffer(p.stdout,'<f4').copy(); n=np.max(np.abs(y))
 # eliminate only sample-leader tail silence, preserve natural decay
 ix=np.flatnonzero(np.abs(y)>max(.0008,n*.004));return y[max(0,ix[0]-130):min(len(y),ix[-1]+600)]/max(.01,n) if len(ix) else y
def filt(x,band):
 lo,hi=band
 if lo>0:x=signal.sosfilt(signal.butter(2,lo,fs=SR,btype='high',output='sos'),x)
 if hi and hi<21000:x=signal.sosfilt(signal.butter(3,hi,fs=SR,btype='low',output='sos'),x)
 return x
@functools.lru_cache(maxsize=256)
def shaped(name,rate,lo,hi,reverse,loop_len=0):
 x=sample(name);y=signal.resample(x,int(len(x)/rate));y=filt(y,[lo,hi])
 if reverse:y=y[::-1].copy()
 fadel=min(400,len(y)//10);y=fade(y.copy(),fadel)
 if loop_len:
  # Overlap-add an independently offset, pitch-stretched room texture; no hard loops.
  total=int(loop_len*SR);z=np.zeros(total+len(y)); hop=max(1,round(len(y)*.45));rng=np.random.default_rng(1559)
  win=signal.windows.tukey(len(y),.42)
  for pos in range(0,total,hop):
   yp=y if rng.uniform()>.45 else y[::-1]
   z[pos:pos+len(y)] += np.roll(yp,int(rng.uniform(.1,.8)*len(y)))*win*rng.uniform(.55,1)
  y=z[:total];y=fade(y,min(16000,len(y)//8))
 return y.astype('f')
PRESETS={
 'rail_wheels':[('creak2',.45,115,1050,-2,0),('metalLatch',.54,240,3500,-10,.06),('footstep04',.30,40,180,-5,.12)],
 'door_runner':[('doorOpen_1',.86,110,4500,-1,0),('drawKnife2',.62,220,1800,-12,.05)],
 'tile_steps':[('footstep02',1.05,130,5100,0,0),('footstep07',.98,85,4600,-4,.27),('cloth1',.8,350,5000,-14,.18)],
 'lobby_knock':[('bookPlace3',1.18,200,6200,-1,0),('metalPot3',1.53,610,4700,-11,.009),('bookPlace3',1.15,210,6300,-7,.18)],
 'purse_open':[('clothBelt2',1.02,210,8500,-3,0),('beltHandle1',1.37,530,7600,-6,.11)],
 'photo_slide':[('bookFlip2',.88,900,10500,-1,0),('cloth4',1.33,310,4200,-9,.045)],
 'paper_corner':[('bookFlip3',1.31,940,8200,0,0),('metalClick',1.39,3000,8600,-14,.026)],
 'journal_open':[('bookOpen',.90,130,5300,-1,0),('bookFlip1',.92,790,8400,-7,.17)],
 'pen_tap':[('metalClick',1.70,850,7100,-4,0),('bookPlace2',1.65,120,2100,-8,.01)],
 'sleeve':[('cloth2',.93,290,4900,0,0),('cloth4',1.41,1050,6300,-9,.04)],
 'mic_down':[('metalClick',.94,430,6900,-2,0),('beltHandle2',.80,250,2900,-5,.015)],
 'mic_up':[('beltHandle1',1.37,650,4500,-2,0),('metalClick',1.53,680,7800,-7,.045)],
 'pa_crackle':[('clothBelt2',1.6,2500,6300,0,0),('creak1',1.91,1800,4500,-6,.033)],
 'pocket_jingle':[('handleCoins',.97,650,9300,-4,0),('cloth3',.87,240,3800,-3,.12)],
 'whale_charm':[('metalClick',1.44,480,5100,-5,0),('bookPlace1',1.92,800,5100,-3,.022),('beltHandle2',1.80,880,6600,-9,.085)],
 'drawer':[('doorOpen_2',1.16,240,4400,-3,0),('metalLatch',.98,200,5900,-4,.24)],
 'chair_wheel':[('creak3',.75,130,3100,-2,0),('footstep05',.77,80,900,-7,.14)],
 'wooden_edge':[('bookPlace2',.78,120,5500,-3,0),('clothBelt',.85,240,3500,-8,.03)],
 'heartbeat':[('footstep03',.45,38,135,0,0),('dropLeather',.51,50,180,-4,.17)],
 'late_riser':[('creak2',.38,120,2300,-3,0,True),('cloth3',.45,520,5500,-6,.1,True)],
 'fingerprint':[('cloth1',1.3,540,5700,-4,0),('bookFlip2',1.6,1100,6700,-10,.06)],
 'take_hand':[('handleSmallLeather2',.95,290,4300,-3,0),('cloth2',.83,290,6100,-3,.15)],
 'station_tail':[('doorClose_1',.38,37,460,-3,0),('metalPot2',.49,120,1200,-12,.035)],
 'glass_slide':[('drawKnife3',.70,650,4400,-7,0),('bookFlip3',.91,900,8400,-4,.09)],
 'button_double':[('metalClick',1.15,500,4000,-5,0),('metalClick',1.14,530,4200,-9,.14)],
 'clock_tick':[('metalClick',1.9,900,6200,-5,0),('bookPlace1',2.1,200,3100,-12,.012)]
}
def voice_envelope(y):
 block=480;n=len(y);q=np.pad(y,(0,(-n)%block))
 r=np.sqrt(np.mean(q.reshape(-1,block)**2,axis=1)+1e-9)
 up=ndimage.maximum_filter1d(r,11); smooth=ndimage.gaussian_filter1d(up,3.2)
 return np.interp(np.arange(n)/block,np.arange(len(smooth)),smooth)
def pan(line,p):
 return np.column_stack([line*np.sqrt((1-p)*.5),line*np.sqrt((1+p)*.5)])
def wet(stereo,decay,side):
 if decay<=0:return stereo
 # Early contacts from a long tiled service corridor; later reflections are filtered and asymmetric.
 taps=[(.014,.18),(.027,.13),(.044,.11),(.074,.087),(.102,.059),(.143,.043),(.207,.032),(.318,.020)]
 n=len(stereo)+int(.43*SR); acc=np.zeros((n,2),'f');acc[:len(stereo)]+=stereo
 for j,(dt,g) in enumerate(taps):
  o=int(SR*dt);src=stereo[:,::-1] if j%2 else stereo
  acc[o:o+len(stereo)]+=src*(g*decay*np.array([1-side*.15,1+side*.15]))
 return acc
def score_room(duration,profile='a'):
 total=int(round(duration*SR));out=np.zeros((total,2),'f')
 for fn,rate,lo,hi,amplitude,p in [('creak3',.14,37,168,.055,-.3),('cloth1',.38,180,820,.009,.67),('cloth3',.33,780,2100,.0035,-.58)]:
  y=shaped(fn,rate,lo,hi,False,duration); rms=np.sqrt(np.mean(y*y)+1e-7)
  y=np.tanh(y/rms*.43)/.43
  out[:len(y)]+=pan(y,p)*amplitude
 return out
def measured(input):
 s=sp.run(['ffmpeg','-nostdin','-v','info','-i',str(input),'-af','loudnorm=I=-15.0:LRA=7:TP=-1.8:print_format=json','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
 return json.JSONDecoder().raw_decode(s[s.rindex('{'):])[0]
def master(tmp,dst):
 j=measured(tmp)
 a='loudnorm=I=-15.0:LRA=7:TP=-1.8:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**j)
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(tmp),'-af',a,'-c:a','pcm_s24le','-ar',str(SR),str(dst)],check=True);return measured(dst)
def run(track='a'):
 root=ROOT;wk=root/f'work_{track}';cuesfile=root/('sfx_cues.json' if track=='a' else 'sfx_cues_b.json')
 cfg=json.loads(cuesfile.read_text()); D=cfg['duration'];total=round(SR*D);sr,raw=wavfile.read(wk/'dialogue.wav');assert sr==SR and len(raw)==total
 v=raw.astype('f')/32768;sc=np.zeros((total,2),'f');report=[];vol=voice_envelope(v)
 if track=='b':
  from score_b import score
  from props_b import B_PRESETS
  bg,score_log=score(D);presets=B_PRESETS
  (root/'score_b_events.json').write_text(json.dumps(score_log,ensure_ascii=False,indent=2))
 else: bg=score_room(D,track);presets=PRESETS
 for row in cfg['cues']:
  like=presets[row['sample']];pos=int(SR*row['at']); gain=10**(row['db']/20);spread=row.get('pan',0.0);pick=[]
  for j,e in enumerate(like):
   name,rate,lo,hi,db,delay,*r=e
   y=shaped(name,rate,lo,hi,bool(r and r[0]))
   xx=wet(pan(y, min(.98,max(-.98,spread+(j-1)*.08))),row.get('wet',.75),spread)
   begin=pos+int(delay*SR);take=min(len(xx),len(sc)-begin)
   if take>0:sc[begin:begin+take]+=xx[:take]*gain*10**(db/20)
   tape_range={}
   if track=='b' and name.startswith('tape'):
    from props_b import TAPE_CLIPS
    tape_range={'source_slice':list(TAPE_CLIPS[name]),'file':'cc0/tape_dispenser.ogg','derived_clip':name}
   pick.append({'file':name+'.ogg','pitch_rate':rate,'offset':delay,'gain_db':db,'hi_pass':lo,'lo_pass':hi,'reverse':bool(r and r[0]),**tape_range})
  report.append({**row,'layers':pick})
 if cfg.get('silence'):
  aa,bb=cfg['silence'];a=int(aa*SR);b=int(bb*SR)
  for st in [bg,sc]:
   st[a:b]=0; edge=min(600,a,len(st)-b)
   st[a-edge:a]*=np.linspace(1,0,edge)[:,None];st[b:b+edge]*=np.linspace(0,1,edge)[:,None]
  if np.max(np.abs(v[a:b]))>.001:print('WARNING: reveal silence contains voice')
 if track=='b':
  # R1: real waveform review identified VO masking over two neighborhood / tab-fold punchlines.
  # Keep wide low Foley but pull its upper mids back only while the words still need to read.
  time=np.arange(len(v),dtype='f')/SR;gate=np.zeros_like(time)
  for lo,hi in [(20.68,22.98),(26.76,28.57)]:
   gate=np.maximum(gate,np.minimum(np.clip((time-lo)/.09,0,1),np.clip((hi-time)/.09,0,1)))
  bg*=10**((-10.5*gate[:,None])/20)
  band=signal.sosfilt(signal.butter(2,(1000,5800),btype='bandpass',fs=SR,output='sos'),sc,axis=0)
  sc = (sc - band*.37*gate[:,None]) * (10**((-12.0*gate[:,None])/20))
 # Dialogue does not need to fight the effects. Both bed and foley remain stereo; voice stays center.
 mix=pan(v,0)*1.36+bg*np.clip(.75-vol*2.1,.35,.75)[:,None]+sc*np.clip(1.0-vol*1.15,.65,1.)[:,None]
 peak=np.max(np.abs(mix));mix*=min(1,.89/max(.001,peak))
 write(wk/'pre.wav',mix);data=master(wk/'pre.wav',wk/'master.wav')
 (wk/'pre.wav').unlink()
 report=dict(duration=D,cue_count=len(report),unique_events=len({x['sample'] for x in report}),layers=sum(len(x['layers']) for x in report),source='Kenney CC0 50 RPG sound effects',loudness_lufs=float(data['input_i']),peak_dbtp=float(data['input_tp']),reveal_silence=cfg.get('silence'),cues=report)
 if track=='b': report.update(foley_source_note='Kenney CC0 and megashroom real CC0 tape dispenser recording, subclips in props_b.py',music='Original sampled orchestral score, 6 CC0 VSCO instruments',music_events=score_log['event_count'],music_bpm=score_log['bpm'])
 for kind in ['master','dialogue']:report[kind+'_sha256']=hashlib.sha256((wk/(kind+'.wav')).read_bytes()).hexdigest()
 (root/f'master_{track}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print({k:report[k] for k in ('cue_count','unique_events','layers','loudness_lufs','peak_dbtp')})
if __name__=='__main__':
 import sys
 run(sys.argv[1] if len(sys.argv)>1 else 'a')
