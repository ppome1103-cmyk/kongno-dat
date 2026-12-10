"""Assemble Korean voice, timed captions, generated score, motion and QA frames."""
import argparse,json,subprocess,pathlib,math,re,os
from audio_mix import score
import numpy as np
import wave
R=pathlib.Path(__file__).resolve().parents[1]
def ff(*args):
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-filter_threads','1',*map(str,args)],check=True)
def secs(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
def ts(s):
    u=round(max(0,s)*100);return f'{u//360000}:{u//6000%60:02}:{u//100%60:02}.{u%100:02}'
def assheader():
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK KR,72,&H00FFFFFF,&H000000FF,&H00131313,&H88000000,-1,0,0,0,100,100,-2,0,1,6,2,2,130,195,428,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def caption_events(s,m,adjust,duration):
    caption=s.get('caption','').strip()
    if not caption:return []
    explicit=s.get('caption_cues',[])
    available=m.get('words',[])
    if explicit and available:
        cues=[(max(.02,available[min(len(available)-1,ix)]['start']*adjust),text) for ix,text in explicit]
        return [(st,cues[j+1][0] if j+1<len(cues) else min(duration,max(m['duration']*adjust+.22,st+.36)),c) for j,(st,c) in enumerate(cues)]
    words=caption.split()
    if re.search('[①②③④⑤]',caption):
        chunks=re.findall(r'[①②③④⑤][^①②③④⑤]*',caption)
        chunks=[x.strip() for x in chunks]
    elif len(words)<=3 and len(caption)<=13:
        chunks=[caption]
    else:
        chunks=[]
        for word in words:
            if chunks and len(chunks[-1].split())<3 and len(chunks[-1])+1+len(word)<=13:
                chunks[-1]+=' '+word
            else:chunks.append(word)
    marks=m.get('words',[]); real=m['duration']*adjust
    if len(marks)>=2:
        counts=[len(c.split()) for c in chunks]
        amount=sum(counts); ix=0; times=[]
        for j,k in enumerate(counts):
            slot=min(len(marks)-1,round(ix*len(marks)/amount))
            times.append(min(real-.03,marks[slot]['start']*adjust))
            ix+=k
    else:
        total=sum(map(len,chunks)); z=0; times=[]
        for c in chunks:times.append(z*real/max(total,1));z+=len(c)
    out=[]
    for j,c in enumerate(chunks):
        start=max(.02,times[j]); end=times[j+1] if j+1<len(times) else min(duration,max(real+.22,start+.36))
        if end-start<.09: continue
        out.append((start,end,c.replace('{','(').replace('}',')').replace('\\','／')))
    return out
def filelst(path,files):
    path.write_text(''.join(f"file '{x.resolve()}'\n" for x in files))
def trim_silence(src,dest,meta):
    if not meta['duration']:return meta
    sr=44100
    y=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(src),'-ac','1','-ar',str(sr),'-f','s16le','pipe:1']),dtype='<i2')
    step=441
    z=y[:(len(y)//step)*step].astype('float32').reshape(-1,step)
    sil=np.sqrt(np.mean(z*z,axis=1))<170
    edges=np.flatnonzero(np.diff(np.r_[False,sil,False]))
    chop=[]
    for a,b in zip(edges[::2],edges[1::2]):
        if a==0 and b-a>12: chop.append((0,(b-7)*step))
        elif b==len(sil) and b-a>20: chop.append(((a+12)*step,len(y)))
        elif b-a>49: chop.append(((a+12)*step,(b-11)*step))
    if chop:
        y=np.concatenate([y[a:b] for a,b in zip([0]+[q[1] for q in chop],[q[0] for q in chop]+[len(y)])])
    def shift(t):
        sample=t*sr
        return max(0,(sample-sum(max(0,min(sample,b)-a) for a,b in chop))/sr)
    clean={**meta,'duration':len(y)/sr,'words':[{**w,'start':shift(w['start']),'duration':max(0,shift(w['start']+w['duration'])-shift(w['start']))} for w in meta['words']]}
    with wave.open(str(dest),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(y.tobytes())
    return clean

def assemble(folder):
    folder=folder.resolve(); a=json.loads((folder/'track.json').read_text()); audio=json.loads((folder/'timestamps.json').read_text()); track=a['track']
    wk=folder/'scratch_render';wk.mkdir(exist_ok=True)
    audio=[trim_silence(folder/'scratch_audio'/f'{i:02}.mp3',wk/f'trim{i:02}.wav',m) for i,m in enumerate(audio)]
    starts=[]; clips=[]; wavs=[]; time=0; events=assheader(); result=[]
    target=a.get('target_seconds',[44,49,54,39,30][track-1])
    raw=sum(z['duration'] for z in audio); n=len(audio)
    if raw<=0:raise RuntimeError('No spoken audio')
    max_len=[50,55,60,45,35][track-1]
    min_len=[40,45,50,35,25][track-1]
    target=min(max_len-.15,max(min_len+.15,target))
    k=min(1,(target-n*.21)/raw); k=max(.66,k)
    extra=max(0,(target-k*raw)/n)
    for i,(s,au) in enumerate(zip(a['scenes'],audio)):
        holds=s.get('hold',0); elapsed=max(1.42,au['duration']*k+extra)
        frames=math.ceil(elapsed*30); elapsed=frames/30
        starts.append(time)
        wav=wk/f'a{i:02}.wav'; v=wk/f'v{i:02}.mp4'; sub=wk/f's{i:02}.ass'
        if au['duration']>0:
            ff('-i',wk/f'trim{i:02}.wav','-af',f'atempo={1/k:.7f},apad','-t',elapsed,'-ar',44100,'-ac',1,wav)
        else:ff('-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t',elapsed,wav)
        se=assheader()
        for st,en,c in caption_events(s,au,k,elapsed):
            se+=f'Dialogue: 0,{ts(st)},{ts(en)},Default,,0,0,0,,{c}\n'
            events+=f'Dialogue: 0,{ts(st+time)},{ts(en+time)},Default,,0,0,0,,{c}\n'
        sub.write_text(se)
        if 'video' in s:
            path=folder/s['video']; fd=secs(path)
            cmd=['-i',path,'-vf',f"setpts={(elapsed/fd):.8f}*PTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=0.5,ass={sub}"]
        else:
            path=folder/s['image']
            z=(f'1.16-0.001*on' if track==4 and i==len(audio)-1 else (f'1.015+0.00085*on' if i%2==0 else f'1.10-0.00058*on'))
            x='iw/2-iw/zoom/2' if i%3 else '(iw-iw/zoom)*0.38'
            y='(ih-ih/zoom)*0.32'
            cmd=['-i',path,'-vf',f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s=1080x1920:fps=30,ass={sub}"]
        ff(*cmd,'-frames:v',frames,'-an','-c:v','libx264','-threads',2,'-preset','veryfast','-crf',24,'-maxrate','1500k','-bufsize','3000k','-pix_fmt','yuv420p',v)
        clips.append(v);wavs.append(wav)
        result.append({'scene':i+1,'start':round(time,4),'end':round(time+elapsed,4),'engine':au['engine'],'timing_source':'native word offsets' if au.get('words') else 'estimated','words':[{'text':w['text'],'start':round(time+w['start']*k,4),'duration':round(w['duration']*k,4)} for w in au['words']]})
        time+=elapsed
    filelst(wk/'clips.txt',clips);filelst(wk/'wavs.txt',wavs)
    ff('-f','concat','-safe',0,'-i',wk/'wavs.txt','-c:a','pcm_s16le',wk/'voice.wav')
    score(wk/'score.wav',time,starts,track)
    output=R/'outputs'/f"track_{track:02}_{a['slug']}.mp4"
    ff('-f','concat','-safe',0,'-i',wk/'clips.txt','-i',wk/'voice.wav','-i',wk/'score.wav','-filter_complex','[1:a]highpass=f=65,acompressor=threshold=0.12:ratio=2:attack=8:release=160,volume=1.25,asplit[v][vsc];[2:a][vsc]sidechaincompress=threshold=0.035:ratio=5:attack=20:release=180[bg];[v][bg]amix=inputs=2:normalize=0,alimiter=limit=0.94[a]','-map','0:v:0','-map','[a]','-t',time,'-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',output)
    (folder/'caption.ass').write_text(events)
    (folder/'timeline.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    ff('-i',output,'-vf','fps=1/2,scale=180:320,tile=6x5:padding=4:margin=5','-frames:v',1,'-threads',1,folder/'qa_grid.png')
    print(output,secs(output),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=pathlib.Path);args=p.parse_args();assemble(args.folder)
