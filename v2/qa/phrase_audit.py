"""Blind ASR on isolated dialogue phrases to investigate full-mix alignment discrepancies."""
import json,pathlib,argparse,subprocess
import numpy as np
from faster_whisper import WhisperModel
from independent_asr import norm
def run(master,words,model,out):
 cfg=json.loads(pathlib.Path(words).read_text())
 pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(master),'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1']),'<f4').copy()
 m=WhisperModel(model,device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
 picks=['안','노란','선배가','왜','그런데','장갑을','엄마,']
 report=[]
 for ix in [4,5,7,12,16,20,21]:
  line=cfg['phrases'][ix]; a,b=line['start'],line['end']
  y=np.r_[np.zeros(6400,np.float32),pcm[round(16000*a):round(16000*b)],np.zeros(8000,np.float32)]
  ss,d=m.transcribe(y,language='ko',word_timestamps=True,beam_size=5,condition_on_previous_text=False)
  heard=[{'word':w.word.strip(),'s':round(a+w.start-.4,4),'e':round(a+w.end-.4,4),'p':round(w.probability,3)} for z in ss for w in z.words]
  tx=picks[len(report)]; target=next(x for x in cfg['words'] if x['line']==ix and norm(x['text'])==norm(tx))
  item={'line':ix,'actual_clip_starts':a,'target':target,'independent':heard,'delta':None}
  for w in heard:
   if norm(w['word'])==norm(tx):item['delta']=round(w['s']-target['start'],4);break
  report.append(item)
 pathlib.Path(out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print([(x['target']['text'],x['delta']) for x in report])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('master');p.add_argument('words');p.add_argument('model');p.add_argument('out');a=p.parse_args();run(a.master,a.words,a.model,a.out)
