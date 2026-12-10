"""Read actual master+stem; verify timestamps, objective silences and stereo/loudness.
These checks do not establish listener preference or independently prove pronunciation."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from mix import measured
def gaps(samples,sr,scale,ms=10):
 y=samples.astype(np.float32)/scale
 if y.ndim==2:y=np.sqrt(np.mean(y*y,axis=1))
 w=int(sr*ms/1000);y=y[:len(y)//w*w]
 block=(np.sqrt(np.mean(y.reshape(-1,w)**2,axis=1)+1e-14)<.001)
 intervals=np.flatnonzero(np.diff(np.r_[False,block,False])).reshape(-1,2)
 return [[round(a*ms/1000,3),round(b*ms/1000,3)]for a,b in intervals if (b-a)*ms>250]
def main():
 track=sys.argv[1] if len(sys.argv)>1 else 'a';root=Path(__file__).resolve().parent;wk=root/('work_'+track)
 d=json.loads((root/f'words_{track}.json').read_text());c=json.loads((root/f'master_{track}.json').read_text())
 sr,y=wavfile.read(wk/'master.wav');sv,v=wavfile.read(wk/'dialogue.wav');assert sr==sv==48000 and y.ndim==2 and y.shape[1]==2 and len(y)==len(v)
 ws=d['words'];assert all(w['start']<w['end']<=d['duration']+.01 for w in ws)
 assert all(w['start']>=p['start']-.005 for w,p in zip(ws[1:],ws))
 fi=measured(wk/'master.wav');assert -16<=float(fi['input_i'])<=-14 and float(fi['input_tp'])<=-1
 rg=gaps(y,sr,2**31);statement={'duration':len(y)/sr,'stereo_audio_rate':sr,'weighted_lufs':fi['input_i'],'peak_dbtp':fi['input_tp'],'absolute_silence_threshold_dbfs':-60,'silences_over_threshold_seconds':rg,'dialogue_only_pauses':gaps(v,sr,32768),'aligned_word_count':len(ws),'samples_timed':c['layers'],'placed_cues':c['cue_count'],'voice_qa_scope':'Process and signal checks; no claim of human listener approval.'}
 if c.get('reveal_silence'):
  assert len(rg)==1 and max(abs(rg[0][j]-c['reveal_silence'][j]) for j in (0,1))<=.03
 assert c['cue_count']>=15
 (root/f'check_{track}.json').write_text(json.dumps(statement,ensure_ascii=False,indent=2));print(statement)
if __name__=='__main__':main()
