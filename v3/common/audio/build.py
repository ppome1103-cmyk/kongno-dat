"""Frame-addressable mix of CC0 recordings. No oscillator, narration or TTS."""
import argparse,functools,hashlib,json,math,re,subprocess,tempfile,zipfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
ROOT=Path(__file__).resolve().parent
RATE=48000
def run(cmd,**kwargs): return subprocess.run(cmd,check=True,**kwargs)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
@functools.lru_cache(None)
def raw(key):
    # WAV samples are distributed losslessly; Kenney's CC0 OGGs retain their original encoding.
    if key.startswith('k/'):
        with zipfile.ZipFile(ROOT/'cc0/kenney-rpg.zip') as z:
            data=z.read(f'OGG/{key[2:]}.ogg')
        inp=['-i','pipe:0']
    else:
        path=ROOT/'cc0/vsco'/f'{key}.wav'; data=None; inp=['-i',str(path)]
    x=np.frombuffer(run(['ffmpeg','-v','error',*inp,'-f','f32le','-ac','1','-ar',str(RATE),'pipe:1'],input=data,stdout=subprocess.PIPE).stdout,dtype='<f4').copy()
    # Align recording onset with requested frame. Preserve the quiet pre-transient.
    threshold=np.max(np.abs(x))*.013
    inds=np.flatnonzero(abs(x)>threshold)
    return x[max(0,int(inds[0])-96):] if len(inds) else x
@functools.lru_cache(maxsize=768)
def timbre(key,semi,window,reverse,hp,lp,start,decay):
    buf=raw(key)
    offset=int(start*RATE)
    step=2**(semi/12)
    n=min(math.ceil(max(0,len(buf)-offset)/step),round(window*RATE))
    if n<64:raise ValueError(f'empty sample {key} start {start}')
    x=np.interp(offset+np.arange(n)*step,np.arange(len(buf)),buf).astype('f')
    if reverse:x=x[::-1].copy()
    if hp:x=sosfilt(butter(2,hp,fs=RATE,btype='high',output='sos'),x).astype('f')
    if lp:x=sosfilt(butter(3,lp,fs=RATE,btype='low',output='sos'),x).astype('f')
    if decay:x*=np.exp(-np.arange(n)/(RATE*decay))
    atk=min(72,n//8); tail=min(650,n//4)
    x[:atk]*=np.linspace(0,1,atk); x[-tail:]*=np.linspace(1,0,tail)
    return x/max(.035,np.max(abs(x)))
def pos(e):return round(e['s']*RATE) if 's' in e else int(round(e['f']*RATE/30))
def place(out,start,spec,amp=1,pan=0):
    key=spec['key']
    x=timbre(key,spec.get('semi',0),spec.get('length',2.),spec.get('reverse',False),spec.get('hp',0),spec.get('lp',0),spec.get('start',0),spec.get('decay',0))
    t=start+round(spec.get('delay',0)*RATE)
    if t<0 or t>=len(out):raise ValueError(f'event out of bounds: {key} at {t/RATE}')
    amplitude=amp*spec.get('gain',1)
    theta=(max(-1,min(1,pan+spec.get('pan',0)))+1)*np.pi/4
    def put(t,scale,angle):
        n=min(len(x),len(out)-t)
        if n<=0:return
        out[t:t+n,0]+=x[:n]*amplitude*scale*np.cos(angle)
        out[t:t+n,1]+=x[:n]*amplitude*scale*np.sin(angle)
    put(t,1,theta)
    if spec.get('echo'):put(t+round(spec['echo']*RATE),spec.get('echo_gain',.17),np.pi/2-theta)
    return key
def loud(file):
    p=run(['ffmpeg','-hide_banner','-nostats','-i',str(file),'-af','loudnorm=I=-15:TP=-1.6:LRA=9:print_format=json','-f','null','-'],stderr=subprocess.PIPE)
    return json.loads(re.findall(r'\{[^{}]+\}',p.stderr.decode())[-1])
def perform(plan,wav,aac,audit):
    dur=plan['duration']; n=round(dur*RATE); music=np.zeros((n,2),'f'); fx=music.copy(); duct=np.ones(n,'f')
    cues=[]; beats=[]; assets=plan.get('palette',{})
    from collections import Counter
    for e in plan['notes']:
        s=dict(assets.get(e.get('instrument'),{})); s.update({k:v for k,v in e.items() if k not in ['instrument']})
        t=pos(e); place(music,t,s); beats.append((round(t/RATE,4),s['key']))
    seen=set()
    for e in plan['cues']:
        if not e.get('name') or e['name'] in seen:raise ValueError('Duplicate or unnamed cue '+str(e))
        seen.add(e['name']); t=pos(e); keys=[]
        for layer in e['layers']:keys.append(place(fx,t,layer,e.get('gain',.5),e.get('pan',0)))
        cues.append({'name':e['name'],'second':round(t/RATE,4),'frame_30':round(t/RATE*30),'sources':keys,'layer_count':len(keys)})
        # Dip the music slightly before the editorial accent. A cue is counted once, irrespective of layers.
        for k,stop in enumerate([round(.015*RATE),round(.05*RATE),round(.14*RATE)]):
            start=[t-round(.015*RATE),t,t+round(.05*RATE)][k]; end=min(n,start+stop)
            a,b=[(1,.78),(.78,.78),(.78,1)][k]
            if start<0:start=0
            if end>start:duct[start:end]=np.minimum(duct[start:end],np.linspace(a,b,end-start))
    if len(cues)<15:raise ValueError('Fewer than 15 independently named editorial accents')
    x=music*duct[:,None]*plan.get('music_gain',.42)+fx
    x[-min(n,round(.026*RATE)):]*=np.linspace(1,0,min(n,round(.026*RATE)))[:,None]
    for p in (wav,aac,audit):p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        draft=Path(d)/'premix.wav'; wavfile.write(draft,RATE,x.astype('f'))
        m=loud(draft)
        filt='loudnorm=I=-15:TP=-1.6:LRA=9:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}'.format(**m)
        run(['ffmpeg','-v','error','-y','-i',str(draft),'-af',filt,'-ar',str(RATE),'-c:a','pcm_s24le',str(wav)])
    run(['ffmpeg','-v','error','-y','-i',str(wav),'-c:a','aac','-b:a','192k','-ar',str(RATE),str(aac)])
    final=loud(aac)
    ok=-16<=float(final['input_i'])<=-14 and float(final['input_tp'])<=0
    audit.write_text(json.dumps({'title':plan.get('title'),'duration_s':dur,'cue_count':len(cues),'independent_cues':cues,'music_hits':len(beats),'instruments':dict(Counter(key for _,key in beats)),'aac_lufs_i':float(final['input_i']),'aac_true_peak_dbtp':float(final['input_tp']),'aac_lra_lu':float(final['input_lra']),'master_pass':ok,'m4a_sha256':sha(aac),'s24_wav_sha256':sha(wav)},indent=2,ensure_ascii=False)+'\n')
    if not ok:raise RuntimeError(f'Outside loudness or peak bounds: {final}')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('plan',type=Path);p.add_argument('--wav',type=Path,required=True);p.add_argument('--aac',type=Path,required=True);p.add_argument('--audit',type=Path,required=True);a=p.parse_args();perform(json.loads(a.plan.read_text()),a.wav,a.aac,a.audit)
