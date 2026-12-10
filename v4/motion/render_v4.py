#!/usr/bin/env python3
"""Render original Korean T1/T2 art as actual two-plane animation. See README for schema."""
import argparse, math, os, json, subprocess as sp,sys, time, hashlib, tempfile, shutil
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np
from ink_comp import cv,cover,inkmask,stage,frame
from ink_events import act,prepare_loose_ink,move_loose_ink,get_entering_prop,fly_from_margin,prepare_pupils,move_pupils
from type_layer import groups,cap_sprite,cap_placement,overlay,evidence_layer
FPS=30
def load(p):return json.loads(Path(p).read_text())
def path(base,p):return str((Path(base)/p).resolve())
def meta(file):return sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',str(file)])
def task(args):
    idx,s,tr,g,work,w,crf,key=args;cv.setNumThreads(1)
    outf=Path(work)/f'{idx:03}_shot.mp4';stat=outf.with_suffix('.json')
    if outf.is_file() and stat.is_file():
        prior=load(stat)
        if prior.get('key')==key:return prior
    h=round(w*16/9/2)*2;im=cv.imread(s['plate']);assert im is not None,s['plate']
    bi,rect=cover(im,(w,h),s.get('crop'),s.get('anchor',(.5,.5)))
    prop=get_entering_prop(im,s.get('entering_prop'))
    if 'evidence' in s:bi=evidence_layer(bi,s['evidence'])
    if s.get('mask'):
        mk=cv.imread(s['mask'],cv.IMREAD_GRAYSCALE);assert mk is not None
        if mk.shape==im.shape[:2]: mk,_=cover(mk,(w,h),s.get('crop'),s.get('anchor',(.5,.5)))
        elif abs(mk.shape[1]/mk.shape[0]-w/h)<.01:mk=cv.resize(mk,(w,h))
        else:raise ValueError(f'{idx} incompatible mask dimensions')
    elif s.get('subject_poly'):mk=inkmask(bi,s['subject_poly'])
    else:mk=None
    bi,eyes=prepare_pupils(bi,s.get('gaze'));bi,ink_piece=prepare_loose_ink(bi,s)
    ly=stage(bi,mk,s,tr);t0,t1=s['f0']/FPS,s['f1']/FPS;n=s['f1']-s['f0']
    if n<=0:raise ValueError(f'empty shot {idx}: {n}')
    local=[];guards=[]
    for c in g:
        if c['start']<t1 and c['end']>t0:
            spr=cap_sprite(c,tr);bounds=cap_placement(spr,tr,s.get('caption_anchor'));local.append((c,spr,bounds));guards.append(dict(text=c['text'],start=c['start'],end=c['end'],bbox_1080=bounds))
    enc=sp.Popen(['ffmpeg','-v','error','-hide_banner','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','pipe:','-an','-threads','2','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf',str(crf),'-preset','veryfast','-pix_fmt','yuv420p','-r','30','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(outf)],stdin=sp.PIPE)
    select_idx=[0,max(0,n//2),n-1];deltas=[];prev=None
    try:
        for i in range(n):
            t=(s['f0']+i)/FPS;f,view,actor_view=frame(ly,s,i,n,t,tr,return_actor=True); f=move_pupils(f,eyes,actor_view,t);f=act(f,s.get('events',[]),view,t,i/max(1,n-1),n);f=move_loose_ink(f,ink_piece,view,t,i/max(1,n-1));f=fly_from_margin(f,prop,view,rect,i/max(1,n-1))
            thumb=cv.resize(f,(90,160),interpolation=cv.INTER_AREA)
            if prev is not None:deltas.append(float(np.abs(prev.astype(float)-thumb).mean()))
            prev=thumb
            for c,spr,bounds in local:
                if c['start']-1e-8<=t<c['end']-1e-8:overlay(f,spr,bounds,w);break
            if i in select_idx:cv.imwrite(str(Path(work)/f'{idx:03}_{i:04}.jpg'),cv.resize(f,(270,480),interpolation=cv.INTER_AREA))
            enc.stdin.write(f.tobytes())
    finally:
        enc.stdin.close()
        if enc.wait():raise RuntimeError(f'encoder failed {idx}')
    doc={'key':key,'shot':s.get('id',idx+1),'range':[s['f0'],s['f1']],'seconds':n/FPS,'source':Path(s['plate']).name,'source_size':[im.shape[1],im.shape[0]],'cover_rect':rect,'depth':ly[2],'action':s.get('move','press'),'acting':s.get('acting',''),'frame_MAD_motion_median':round(float(np.median(deltas) if deltas else 0),3),'captions':guards,'file':str(outf)}
    stat.write_text(json.dumps(doc,ensure_ascii=False,indent=2));return doc
def main():
    p=argparse.ArgumentParser()
    for k in ('manifest','out','work'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--workers',type=int,default=3);p.add_argument('--width',type=int,default=1080);p.add_argument('--crf',type=int,default=18)
    p.add_argument('--synthetic-test',action='store_true');p.add_argument('--allow-offline',action='store_true',help='render muted draft only under work, not outputs_v4')
    a=p.parse_args();m=load(a.manifest);root=a.manifest.resolve().parent;dur=m['duration'];tr=m['track'];g=groups(m['lines'],m.get('palette'))
    if not a.synthetic_test:
        if not (45<=dur<=58 and a.width==1080):raise ValueError(f'{dur}s at {a.width}')
        if not m.get('audio') and not a.allow_offline:raise ValueError('Missing approved Typecast mix')
        if a.allow_offline and '/outputs_v4/' in str(a.out.resolve()):raise ValueError('Never publish a muted temp')
    if m.get('audio'):
        ap=path(root,m['audio']);real=float(json.loads(meta(ap))['format']['duration'])
        if abs(real-dur)>.14:raise ValueError(f'mix and picture lengths disagree {dur}, {real}')
    t0=time.time();a.work.mkdir(parents=True,exist_ok=True);a.out.parent.mkdir(parents=True,exist_ok=True)
    if not a.synthetic_test and not a.allow_offline and not g:raise ValueError('no real Korean captions')
    shots=m['shots'];jobs=[];N=round(dur*FPS)
    def code_sig():
        return b''.join((Path(__file__).parent/n).read_bytes() for n in ('render_v4.py','ink_comp.py','ink_events.py','type_layer.py'))
    cs=hashlib.sha256(code_sig()).hexdigest()
    for i,orig in enumerate(shots):
        s=dict(orig);s['f0']=round(s['start']*FPS);s['f1']=round(shots[i+1]['start']*FPS) if i+1<len(shots) else N
        s['plate']=path(root,s['plate'])
        if s.get('mask'):s['mask']=path(root,s['mask'])
        if s.get('entering_prop'):s['entering_prop']={**s['entering_prop'],'path':path(root,s['entering_prop']['path'])}
        locg=[c for c in g if c['start']<s['f1']/FPS and c['end']>s['f0']/FPS]
        ref=[(os.stat(z).st_size,os.stat(z).st_mtime_ns) for z in [s['plate'], *([s['mask']] if s.get('mask') else []),*([s['entering_prop']['path']] if s.get('entering_prop') else [])]]
        key=hashlib.sha256(json.dumps([cs,s,tr,locg,a.width,a.crf,ref],sort_keys=True).encode()).hexdigest()
        jobs.append((i,s,tr,locg,str(a.work.resolve()),a.width,a.crf,key))
    if shots[0]['start']!=0:raise ValueError('first start != 0')
    lens=[(j[1]['f1']-j[1]['f0'])/FPS for j in jobs]
    if not a.synthetic_test and (max(lens)>=3 or not 1.2<=np.mean(lens)<=2.6):raise ValueError(f'shot rhythm: {max(lens)}, {np.mean(lens)}')
    results=[]
    with ProcessPoolExecutor(a.workers) as pool:
        fs=[pool.submit(task,j) for j in jobs]
        for f in as_completed(fs):
            res=f.result();results.append(res);print(res['shot'], 'frames',res['range'],res['depth']['mode'],flush=True)
    results.sort(key=lambda r:r['range'][0])
    tmpcon=a.work/'concat.txt';tmpcon.write_text(''.join("file '%s'\n"%r['file'].replace("'","'\\''") for r in results))
    cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(tmpcon)]
    if m.get('audio'):cmd+=['-i',ap,'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','224k','-ar','48000']
    else:cmd+=['-an']
    cmd+=['-c:v','copy','-movflags','+faststart','-t',str(N/30),str(a.out)];sp.run(cmd,check=True)
    doc={'track':tr,'width':a.width,'height':round(a.width*16/9/2)*2,'out':a.out.name,'nframes':N,'duration':N/FPS,'actual_probe':json.loads(meta(a.out)),'cut_count':len(shots),'caption_count':len(g),'shot_mean':float(np.mean(lens)),'shot_max':max(lens),'cpu_wall_s':round(time.time()-t0,1),'shots':[{k:v for k,v in s.items() if k not in ('file','key')} for s in results]}
    # Decode the actual container timeline (B-frames reordered). Frame sampling is constant and
    # technically auditable; provider timings do not guarantee perfect phonetic perception.
    q=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',str(a.out)],text=True)
    pts=[float(t.strip().split(',')[0]) for t in q.splitlines() if t.strip() and t.split(',')[0].strip()]
    frames=np.asarray(pts)
    if len(pts)!=N or len(frames)>1 and np.max(np.abs(np.diff(frames)-1/30))>.002:raise ValueError('Nonconformant encoded frames')
    bad=[];lead=[]
    for c in g:
        gstart=np.searchsorted(frames,c['start']-1e-8)
        if gstart>=len(frames):bad.append(c['text']);continue
        err=float(frames[gstart]-c['start'])
        lead.append(err)
        for w0 in c['source_words']:
            if c['start']>w0['start']+.001 or c['end']<w0['end']-.002:bad.append(w0['text'])
    doc.update(captions_container_onset_max_ms=round(1000*max(lead,default=0),2),caption_source_token_coverage_errors=bad,actual_decoded_frame_count=len(frames))
    if bad:raise ValueError('Native word not covered by its caption: '+str(bad))
    (a.work/'render_metrics.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2));print(a.out, doc['cpu_wall_s'],flush=True)
if __name__=='__main__':main()
