"""Optional independent Korean ASR on the delivered audio (no remote speech upload).
Needs faster-whisper and a local multilingual CTranslate2 Whisper model.
Does not replace listening or imply all phonemes were independently aligned.
"""
import argparse, json, difflib, pathlib, statistics, unicodedata, re
from faster_whisper import WhisperModel
import subprocess, numpy as np
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s) if c.isalnum()).lower()
def expand(words):
    string=''; starts=[];lookup=[]
    for i,w in enumerate(words):
        chars=norm(w['text'])
        if not chars: continue
        starts.append((len(string),i)); string+=chars;lookup.extend([i]*len(chars))
    return string,starts,lookup
def audit(movie,wordpath,model,out):
    source=json.loads(pathlib.Path(wordpath).read_text())['words']
    asr=WhisperModel(str(model),device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
    pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(movie),'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1']),dtype=np.float32).copy()
    segments,details=asr.transcribe(pcm,language='ko',word_timestamps=True,beam_size=4,vad_filter=False,condition_on_previous_text=False)
    heard=[{'text':w.word.strip(),'start':w.start,'end':w.end,'probability':round(w.probability,4)} for s in segments for w in s.words if w.word.strip()]
    expected,starts,lookup=expand(source);observed,astarts,alookup=expand(heard)
    correspondence={};matches=difflib.SequenceMatcher(None,expected,observed,autojunk=False)
    for bl in matches.get_matching_blocks():
        if bl.size>=4:
            for k in range(bl.size):correspondence[bl.a+k]=bl.b+k
    anchors=[];aset=dict(astarts)
    for ci,i in starts:
        ai=correspondence.get(ci)
        if ai is None or ai not in aset:continue
        j=aset[ai]; w=source[i]; a=heard[j]
        if norm(w['text'])!=norm(a['text']) or a['probability']<.65:continue
        anchors.append({'text':w['text'],'native':round(w['start'],3),'independent':round(a['start'],3),'delta_s':round(a['start']-w['start'],3),'probability':a['probability']})
    d=[abs(x['delta_s']) for x in anchors]
    report={'method':'Independent audio-only faster-whisper Korean decoder; no prompt, no transcript supplied. Global character match; only exact segmented word matches with p>=0.65 retained. Its word boundaries are estimates, not ground truth. Inspect >250ms disagreements by ear.','model':pathlib.Path(model).name,'source_n':len(source),'decoded_n':len(heard),'exact_anchors':len(anchors),'median_abs_delta_s':round(statistics.median(d),3) if d else None,'anchors_above_250ms':[x for x in anchors if abs(x['delta_s'])>=.25],'coverage':round(len(anchors)/max(1,len(source)),3),'anchors':anchors,'decoded_words':heard}
    pathlib.Path(out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['source_n','decoded_n','exact_anchors','coverage','median_abs_delta_s']},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('movie');p.add_argument('words');p.add_argument('model');p.add_argument('out');a=p.parse_args();audit(a.movie,a.words,a.model,a.out)
