#!/usr/bin/env python3
"""Independent QA of the actual final mux (not the planned edit).
QA flags are evidence for review, not a sufficient artistic pass.
python verify.py X.mp4 --track a --round R0 [--captions C.json --source-words W.json --sfx S.json --stem V.wav]
"""
import sys, argparse, hashlib, json, math, re, subprocess as sp, statistics, unicodedata
from fractions import Fraction
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import signal, ndimage

HERE=Path(__file__).resolve().parent
FPS_SAMPLE=6
def pipe(args,**kw): return sp.check_output(args,**kw)
def probe(p): return json.loads(pipe(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]))
def audio(p): return np.frombuffer(pipe(['ffmpeg','-v','error','-threads','1','-i',str(p),'-vn','-ac','1','-ar','12000','-f','f32le','pipe:1']), np.float32)
def read(p): return json.loads(Path(p).read_text())
def ent(key,arr):
    if isinstance(arr,list): return arr
    return next((arr[k] for k in key if isinstance(arr.get(k),list)),[])
def nrm(t): return ''.join(c for c in unicodedata.normalize('NFKC',t) if c.isalnum())
def hashfile(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def contact(p,dur,out):
    # select decoded frames at t=0,1,... rather than fps filter's half-window centre
    raw=pipe(['ffmpeg','-v','error','-threads','2','-i',str(p),'-vf',"select='not(mod(n,30))',scale=180:320,setsar=1",'-fps_mode','passthrough','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1'])
    fr=np.frombuffer(raw,'uint8').reshape(-1,320,180,3)
    canvas=Image.new('RGB',(6*186+6,math.ceil(len(fr)/6)*346+6),'#15222c')
    d=ImageDraw.Draw(canvas)
    for i,a in enumerate(fr):
        x=6+(i%6)*186; y=6+(i//6)*346
        canvas.paste(Image.fromarray(a),(x,y));d.text((x+2,y+321),f'{i:02d}:00  F{i*30:04d}',fill='#fafbfd')
    canvas.save(out,optimize=True);return len(fr)
def visual(p):
    raw=pipe(['ffmpeg','-v','error','-threads','2','-i',str(p),'-vf',"fps=6,scale=162:288:flags=area",'-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1'])
    rgb=np.frombuffer(raw,'uint8').reshape(-1,288,162,3)
    lum=rgb.astype(np.float32)@np.array([.21,.72,.07],dtype=np.float32)
    l=ndimage.gaussian_filter(lum,sigma=(0,1.7,1.7)); n=len(l)
    # Top 2/3: a moving burned-in caption cannot alone make a static plate pass.
    # Flag contiguous windows where foreground/background spatial structure changes little.
    sl=l[:,17:179,12:147]
    def change(offset):
        z=np.abs(sl[offset:]-sl[:-offset]);tiles=z.reshape(-1,6,27,5,27).mean(axis=(2,4))
        return np.mean(z,axis=(1,2)),np.max(tiles,axis=(1,2))
    means,tiles=change(3)
    quiet=(means<1.55)&(tiles<4.5) # 0.5s change after smoothing
    cand=[]; runs=np.where(np.diff(np.r_[False,quiet,False]))[0]
    for a,b in zip(runs[::2],runs[1::2]):
        t0=a/6;t1=(b-1+3)/6
        if t1-t0>=1.98:cand.append([round(t0,3),round(t1,3)])
    plate=[] # 2 s maximum endpoints and midpoint (no slow drift masked by grain)
    for i in range(0,len(sl)-12,3):
        z0=np.mean(np.abs(sl[i]-sl[i+6]));z1=np.mean(np.abs(sl[i]-sl[i+12]))
        if max(z0,z1)<1.8:plate.append(round(i/6,2))
    # At source resolution sample the exact first/last pixels of each border, every second,
    # not just the downsampled version (the latter can hide 1px matte lines).
    edgefilter='[0:v]select=not(mod(n\\,30)),format=gray,split=4[t][b][l][r];[t]crop=iw:2:0:0[ta];[b]crop=iw:2:0:ih-2[ba];[l]crop=2:ih:0:0,transpose=1,scale=1080:2[la];[r]crop=2:ih:iw-2:0,transpose=1,scale=1080:2[ra];[ta][ba][la][ra]vstack=inputs=4[v]'
    edge_raw=pipe(['ffmpeg','-v','error','-threads','2','-i',str(p),'-filter_complex_threads','1','-filter_complex',edgefilter,'-map','[v]','-fps_mode','passthrough','-pix_fmt','gray','-threads','1','-f','rawvideo','pipe:1'])
    e=np.frombuffer(edge_raw,'uint8').reshape(-1,4,2,1080)
    hits=((e<12).mean(axis=(2,3))>.985)
    return dict(samples=len(rgb),motion_sample_fps=6,near_static_windows_s=cand,near_static_endpoint_pairs_s=plate,
                edge_black_fraction=dict(zip(('top','bottom','left','right'),np.round(hits.mean(0),3).tolist())),black_frame_times_s=[round(i/6,2) for i in np.flatnonzero((lum<8).mean((1,2))>.985)])
def meter(p):
    s=sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-vn','-af','loudnorm=print_format=json','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
    q=json.JSONDecoder().raw_decode(s[s.rindex('{'):])[0];return {'integrated_lufs':float(q['input_i']),'true_peak_dbtp':float(q['input_tp'])}
def merge_spans(mask,step):
    marks=np.where(np.diff(np.r_[False,mask,False]))[0]
    return [[round(a*step,3),round(b*step,3)] for a,b in zip(marks[::2],marks[1::2])]
def silence(a):
    samples=120;z=a[:len(a)//samples*samples].reshape(-1,samples)
    level=np.sqrt(np.mean(z*z,axis=1));mask=level<10**(-48/20)
    return [x for x in merge_spans(mask,.01) if x[1]-x[0]>.25+1e-6]
def align(stem,mix):
    # Direct waveform correlation verifies the actual rendered dialogue delay after mixing.
    # This does not independently prove the TTS provider identified each phoneme correctly.
    sr=12000; st=audio(stem); length=min(len(st),len(mix))
    sos=signal.butter(3,[380,3400],btype='bandpass',fs=sr,output='sos')
    st=signal.sosfilt(sos,st);mix=signal.sosfilt(sos,mix)
    pad=int(.45*sr);win=int(.64*sr); records=[]
    for a in range(pad,length-win-pad,sr):
        x=st[a:a+win];y=mix[a-pad:a+win+pad]; eng=np.sum(x*x)
        if eng<.003:continue
        c=signal.correlate(y,x,mode='valid',method='fft')/np.sqrt(eng*np.maximum(signal.fftconvolve(y*y,np.ones(win),mode='valid'),1e-12))
        ix=int(c.argmax());records.append({'s':round(a/sr,2),'lag_ms':round(1000*(ix-pad)/sr,1),'r':round(float(c[ix]),3)})
    good=[r for r in records if r['r']>.28]
    return {'matched_windows':len(good),'total_windows':len(records),'max_abs_lag_ms':max((abs(r['lag_ms']) for r in good),default=None),'windows':records}
def bounds(c,r,h,w):
    sample=ent(['captions','words','events','entries'],c)
    invalid=[];mx=0; ids=[];no_box=[]; skipped=[]
    for i,e in enumerate(sample):
        box=e.get('max_bbox',e.get('bbox'))
        if not box:no_box.append(i);continue
        l,t,rr,b=map(float,box)
        if t<220 or b>h-420 or rr>w-160 or l<0: invalid.append({'word':e.get('text'),'box':box})
        if e.get('actual_start') is not None and e.get('source_start') is not None:
            lag=abs(float(e['actual_start'])-float(e['source_start']));mx=max(mx,lag);ids.append(i)
        else:skipped.append(i)
    return {'n':len(sample),'visible_boxes':len(sample)-len(no_box),'natively_anchored':len(ids),'max_onset_offset_s':round(mx,4),'unsafe_boxes':invalid,'missing_boxes':no_box,'missing_timing':skipped}
def procedure(a):
    p=Path(a.movie); out=HERE;meta=probe(p)
    v=next((s for s in meta['streams'] if s['codec_type']=='video'),{});snd=next((s for s in meta['streams'] if s['codec_type']=='audio'),{})
    dur=float(v.get('duration',meta['format']['duration']))
    fail=[];manual=[]
    if [v.get('width'),v.get('height'),v.get('codec_name'),snd.get('codec_name')]!=[1080,1920,'h264','aac'] or Fraction(v.get('avg_frame_rate',0))!=30:fail.append('encoding')
    if a.track=='a' and not(35<=dur<=45):fail.append('duration')
    adev=round(abs(float(snd.get('duration',0))-dur),4)
    if adev>.08:fail.append('A/V end delta')
    result={'file':p.name,'track':a.track,'round':a.round,'sha256':hashfile(p),'duration_s':dur,'frames':int(v.get('nb_frames',0)),'resolution':[v['width'],v['height']],'pixel_format':v['pix_fmt'],'fps':v['avg_frame_rate'],'codecs':[v['codec_name'],snd.get('codec_name')],'av_end_delta_s':adev}
    if a.round=='final': grid=out/f'grid_track_{a.track}.png'
    else: grid=out/f'grid_track_{a.track}_{a.round}.png'
    result['grid_frames']=contact(p,dur,grid)
    result['visual']=visual(p)
    if result['visual']['near_static_windows_s'] or result['visual']['near_static_endpoint_pairs_s']:manual.append('visually inspect flagged low-motion windows')
    if max(result['visual']['edge_black_fraction'].values())>=.85:manual.append('inspect persistent matte edge on source')
    result['audio']=meter(p)
    if not -16<=result['audio']['integrated_lufs']<=-14:fail.append('integrated loudness')
    if result['audio']['true_peak_dbtp']>=0: fail.append('true peak overload')
    mix=audio(p);result['audio']['mix_below_-48dBFS_over_250ms']=silence(mix)
    if result['audio']['mix_below_-48dBFS_over_250ms']:manual.append('check silence only one intentional 0.4s before reveal')
    if a.stem:
        result['dialogue_xcorr']=align(a.stem,mix)
        result['audio']['narration_below_-48dBFS_over_250ms']=silence(audio(a.stem))
        ac=result['dialogue_xcorr']
        if ac['max_abs_lag_ms'] is not None and ac['max_abs_lag_ms']>=250:manual.append('acoustic stream correlation mismatch >=250ms: listen to outlier')
        if not ac['matched_windows']:manual.append('no independent correlated dialogue windows')
    else:manual.append('dialogue-only stem not provided for independent acoustic alignment')
    if a.captions:
        result['captions']=bounds(read(a.captions),None,v['height'],v['width']);cp=result['captions']
        if cp['unsafe_boxes'] or cp['max_onset_offset_s']>=.25:fail.append('caption bounds or word sync')
        if not cp['n'] or cp['missing_boxes'] or cp['missing_timing']: manual.append('incomplete per-word caption footprint/timing evidence')
    else:manual.append('actual rendered subtitle matte timing needed')
    if a.sfx:
        raw=read(a.sfx);ev=ent(['events','cues','sfx','placed'],raw)
        result['sfx_count']=len(ev)
        if len(ev)<15:fail.append('SFX fewer than 15')
    else:manual.append('no actual SFX placement manifest')
    if a.source_words:
        doc=read(a.source_words);result['typecast_word_evidence_file_sha256']=hashfile(Path(a.source_words))
        result['typecast_evidence_top_level']=list(doc)[:12] if isinstance(doc,dict) else f'list[{len(doc)}]'
        sw=ent(['words','items'],doc); result['source_words']=len(sw);result['engine']=doc.get('engine','unverified') if isinstance(doc,dict) else 'unverified'
        if 'Typecast' not in result['engine']:manual.append('Typecast engine not independently evidenced')
        if a.captions:
            cpw=ent(['captions','words','events','entries'],read(a.captions))
            cc=[nrm(w.get('word',w.get('text',''))) for w in cpw]; sc=[nrm(w.get('text',w.get('word',''))) for w in sw]
            result['caption_words_match_source']=bool(sc and sc==cc)
            if not result['caption_words_match_source']:manual.append('displayed words differ from dialogue source; audit before pass')
            elif sw:
                measured=[abs(float(c['actual_start'])-float(w['start'])) for c,w in zip(cpw,sw) if c.get('actual_start') is not None]
                result['actual_highlight_vs_source_max_s']=round(max(measured),4) if measured else None
                if len(measured)!=len(sw):manual.append('some true caption onsets unavailable')
                if measured and max(measured)>=.25:fail.append('actual displayed word vs source >=250ms')
        if a.shots:
            sh=ent(['shots','scenes'],read(a.shots));result['cuts']=len(sh);result['mean_cut_s']=round(dur/max(1,len(sh)),4)
            if a.track=='a' and not(24<=len(sh)<=28 and 1.3<=dur/len(sh)<=1.6):fail.append('A cut count/mean cut length')
        if a.script:
            script=read(a.script); words=''.join(str(l.get('tts',l.get('text',''))) for l in ent(['lines','phrases'],script))
            chars=len(re.sub(r'\s+','',words));result['script_nonspace_characters']=chars
            if a.track=='a' and not 320<=chars<=380:fail.append('A script length')
    else:manual.append('no native dialogue provenance supplied')
    result['hard_metric_failures']=fail;result['requires_human_review']=manual
    result['gate']='FAIL' if fail else 'HOLD_FOR_VISUAL_AND_SOUND_REVIEW'
    dest=out/f'metrics_{a.track}_{a.round}.json';dest.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:result[k] for k in ('gate','duration_s','frames','grid_frames','audio','hard_metric_failures','requires_human_review')},ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('movie');p.add_argument('--track',choices=('a','b'),default='a');p.add_argument('--round',required=True);p.add_argument('--captions');p.add_argument('--source-words');p.add_argument('--sfx');p.add_argument('--stem');p.add_argument('--shots');p.add_argument('--script');procedure(p.parse_args())
