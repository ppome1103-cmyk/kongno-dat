#!/usr/bin/env python3
"""Independent v4 output QA. Report measured values, rather than automatically approving creative quality.
python inspect_master.py movie.mp4 out.json [--render render_metrics.json] [--timeline timeline.json]
  [--dialogue dialogue.wav] [--mix mix_report.json] [--wave-image waveform.png]
"""
import argparse,collections,datetime,hashlib,json,math,re,subprocess as sp
from pathlib import Path
import numpy as np
from scipy import signal
from PIL import Image,ImageDraw

def run(args): return sp.check_output([str(x) for x in args])
def read(p): return json.loads(Path(p).read_text())
def ff(args,p):return run(['ffmpeg','-nostdin','-v','error','-threads','2','-i',p,*args])
def pcm(p,sr=16000):
    return np.frombuffer(ff(['-vn','-ac','1','-ar',str(sr),'-f','f32le','pipe:1'],p),'<f4')
def scalar_runs(seq):
    a=np.asarray(seq,bool); padded=np.r_[False,a,False]; b=np.flatnonzero(padded[1:]!=padded[:-1]);return [(int(x),int(y)) for x,y in zip(b[::2],b[1::2])]
def round_runs(seq,rate,filt=0,z=0):
    return [[round((a+z)/rate,3),round((b+z)/rate,3)] for a,b in scalar_runs(seq) if b-a>=rate*filt]
def vis(p):
    # 180x320 area sampled all frames (no fps filter). Low-res uniform strips do not prove single-pixel absence.
    w,h=180,320;buf=ff(['-map','0:v:0','-vf',f'scale={w}:{h}:flags=area,format=gray','-vsync','0','-threads','1','-f','rawvideo','pipe:1'],p)
    f=np.frombuffer(buf,'u1').reshape(-1,h,w);n=len(f)
    sides={'top':f[:,:2,:],'bottom':f[:,-2:,:],'left':f[:,:,:2],'right':f[:,:,-2:]}
    bb={k:round_runs((a<13).mean(axis=(1,2))>.985,30,.5) for k,a in sides.items()}
    # Compare subject/art area only; subtitles normally appear below 65% height, remove them from motion proxy.
    scene=f[:,18:205,10:157];m=[]
    for j in range(15,n):
        d=np.abs(scene[j].astype('i2')-scene[j-15]);m.append([float(d.mean()),float((d>7).mean())])
    m=np.array(m);rr=round_runs((m[:,0]<1.4)&(m[:,1]<.04),30,2.5,z=15)
    exact=np.all(f[:-1]==f[1:],axis=(1,2))
    return {'decoded_frame_count':n,'frame_compare_method':'Every delivered frame; downsampled 180x320; 0.5s scene lag, excludes lower caption area. Near-static = MAD<1.4 gray levels and <4% pixels move 8+; long candidates need human check. A camera move does not establish character acting.','edges_dark_bands_ge_half_second':bb,'downsample_duplicate_streaks_3s':round_runs(exact,30,3),'potential_static_3s_ending_intervals':rr,'median_halfsecond_art_change':round(float(np.median(m[:,0])),3),'halfsecond_change_p05':round(float(np.quantile(m[:,0],.05)),3)}
def loud(p):
    ss=sp.run(['ffmpeg','-nostdin','-nostats','-hide_banner','-i',str(p),'-map','0:a:0','-af','loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
    b=json.JSONDecoder().raw_decode(ss[ss.rindex('{'):])[0]
    return {k:float(b[k]) for k in ('input_i','input_tp','input_lra','input_thresh')}
def wavestat(w,sr):
    hop=int(sr*.01); b=np.pad(w,(0,(-len(w))%hop)).reshape(-1,hop);db=20*np.log10(np.maximum(np.sqrt(np.mean(b*b,axis=1)),1e-8));return db
def plot(out,mix,voice,sr):
    W,H=1500,240; im=Image.new('RGB',(W,H),'#fcf9f0');d=ImageDraw.Draw(im)
    for band,w,c in [(52,mix,'#32796c'),(172,voice,'#9a4d33')]:
        if w is None:continue
        n=len(w)
        for x in range(W):
            a=abs(w[int(x*n/W):max(int(x*n/W)+1,int((x+1)*n/W))]).max();v=min(47,47*a/.92);d.line((x,band-v,x,band+v),fill=c)
    for t in range(0,int(len(mix)/sr),2):
        x=int(t*sr/len(mix)*W);d.text((x+1,105),str(t),fill='#403d35')
    im.save(out)
def clipalign(w,v,start,end,sr):
    # Xcorr short internal snippet, +/-0.25s searching delivered AAC, independent of reported timecodes.
    width=.45
    if end-start<.56:return None
    a=int((start+.32*(end-start-width))*sr);n=round(width*sr);marg=round(.25*sr);base=max(0,a-marg);q=v[a:a+n];s=w[base:a+n+marg]
    if len(q)<n or len(s)<n or np.std(q)<.008:return None
    q=q-q.mean();c=signal.correlate(s,q,mode='valid',method='fft');den=np.sqrt(np.maximum(1e-10,signal.fftconvolve(s*s,np.ones(n),mode='valid')*(q@q)));val=c/den;i=int(np.argmax(val))
    return {'lag_ms':round(1000*(base+i-a)/sr,2),'corr':round(float(val[i]),3)}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('movie',type=Path);ap.add_argument('out',type=Path)
    for name in ('timeline','render','mix','dialogue','wave-image'):ap.add_argument('--'+name,type=Path)
    a=ap.parse_args();p=a.movie;probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]));vstream=next(s for s in probe['streams'] if s['codec_type']=='video');astream=next(s for s in probe['streams'] if s['codec_type']=='audio');duration=float(probe['format']['duration'])
    d={'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'geometry':{k:vstream.get(k) for k in ('width','height','avg_frame_rate','r_frame_rate','codec_name','pix_fmt','sample_aspect_ratio')},'audio_format':{k:astream.get(k) for k in ('codec_name','sample_rate','channels')},'seconds':duration,**vis(p)}
    sr=16000;w=pcm(p,sr);v=pcm(a.dialogue,sr) if a.dialogue else None; m=loud(p);d['loudnorm_measured_from_decoded_AAC']=m; d['aac_rms_below_minus48dB_intervals_ge_250ms']=round_runs(wavestat(w,sr)<-48,100,.25)
    if a.wave_image:plot(a.wave_image,w,v,sr)
    if a.timeline:
        tl=read(a.timeline);ll=tl['lines'];gaps=[round(float(n['start'])-float(l['end']),4) for l,n in zip(ll,ll[1:])]
        def fs(k):return [round(float(l[k]),4) for l in ll if k in l]
        d['voice_log']={'speakers':list(dict.fromkeys(l['speaker'] for l in ll)),'actors':list(dict.fromkeys(str(l.get('actor')) for l in ll)),'roles_lines':dict(collections.Counter(l['speaker'] for l in ll)),'provider_tempo':sorted(set(fs('provider_tempo'))),'edit_tempo':sorted(set(fs('edit_tempo'))),'full_chain_tempos':sorted(set(round(float(i.get('edit_tempo',1))*float(i.get('provider_tempo',1)),3) for i in ll)),'pitch_settings':sorted(set(fs('provider_pitch'))),'gaps_s':gaps,'nonstandard_indices':[i for i,g in enumerate(gaps) if not(.079<=g<=.201 or .349<=g<=.501)],'dramatic_gaps':[{'after':l['id'],'duration':g} for l,g in zip(ll,gaps) if g>.3],'word_count':sum(len(l.get('words',[])) for l in ll),'native_offset_collapse':sum(float(wd['end'])<=float(wd['start']) for l in ll for wd in l.get('words',[]))}
        if v is not None:
            d['source_vs_aac_corr']={l['id']:clipalign(w,v,l['start'],l['end'],sr) for l in ll};db=wavestat(v,sr);d['dialogue_rms_below_minus45dB_intervals_ge_350ms']=round_runs(db<-45,100,.35)
    if a.render:
        r=read(a.render);shots=r['shots'];caps={(str(c['text']),c['start'],c['end'],tuple(c['bbox_1080'])) for s in shots for c in s['captions']}; dur=[s['seconds'] for s in shots]
        d['render_sidecar_checks']={'source_note':'Official compositor glyph bounds, not independent OCR. Inspect each grid and tool-cut detail visually.','count_shots':len(shots),'mean_cut':round(sum(dur)/len(dur),4),'max_cut':round(max(dur),4),'depth_modes':dict(collections.Counter(s['depth']['mode'] for s in shots)),'unique_caption_events':len(caps),'unsafe_estimated_caption_boxes':[list(c) for c in sorted(caps) if c[3][0]<0 or c[3][1]<220 or c[3][2]>920 or c[3][3]>1500],'caption_lines_gt14_nonspace':[c[0] for c in sorted(caps) if any(len(re.sub(r'\s+','',x))>14 for x in c[0].splitlines())]}
    if a.mix:
        x=read(a.mix);d['mix_sidecar_checks']={'sfx_count':x['sfx_count'],'measured_physically_unique_not_asserted':len(set(str(l[0]) for c in x['spotting'] for l in c['layers'])),'duck_dB_target':x['duck_dB'],'sample_library':x['score']['sample_library'],'license_verification':'Compare sample filenames and credits manually. Timing manifest alone cannot prove each sound is audible.'}
    d['verdict']='PENDING manual frame/contact, payoff/sync/voice and licence review. Metrics are not overall creative PASS.'
    a.out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(f'{p.name}: {duration:.3f}s, {d["decoded_frame_count"]} frames, {m} -> {a.out}')
if __name__=='__main__':main()
