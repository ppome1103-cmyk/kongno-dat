"""Kongno v2: shot-aware multidepth render; source artwork, not stills scaled in FFmpeg.
Input manifest: duration(seconds), shots[{image, optional mask, start,end,focus,action}],
words[{text,start,end}]. Paths relative to manifest. 30fps CFR. Render plus optional audio mix.
"""
import os,sys,json,math,functools,hashlib,subprocess as sp,tempfile,shutil,argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np
try: import cv2 as cv
except ModuleNotFoundError:
    sys.path.insert(0,str(Path(__file__).resolve().parent/'.deps'));import cv2 as cv
from captions import build
cv.setNumThreads(1)
FPS=30
ACTIONS=['push','slide','rack','orbit','follow','reach','whip','dolly','tension','reverse']
def sf(v):return max(0.,min(1.,v))
def ease(t):return t*t*(3-2*t)
def cover(im,w,h,focus,nearest=False):
    hh,ww=im.shape[:2]
    if ww/hh>w/h:
        xspan=round(hh*w/h); left=round((ww-xspan)*focus[0]); im=im[:,left:left+xspan]
    else:
        yspan=round(ww*h/w); top=round((hh-yspan)*focus[1]); im=im[top:top+yspan]
    return cv.resize(im,(w,h),interpolation=cv.INTER_NEAREST if nearest else cv.INTER_AREA if im.shape[1]>=w else cv.INTER_CUBIC)
def matrix(w,h,scale,dx,dy,roll,focus):
    m=cv.getRotationMatrix2D((w*focus[0],h*focus[1]),roll,scale);m[:,2]+=[dx,dy];return m
def warp(im,m,w,h,interp=cv.INTER_LINEAR):
    return cv.warpAffine(im,m,(w,h),flags=interp,borderMode=cv.BORDER_REFLECT_101)
def setup_layers(img,mask,focus,w,h):
    fx,fy=focus
    if mask is None:
        # A wide shot with no bounded prop uses 3 smoothly varying optical depth planes.
        # Foreground remains optically seated in the source; never paste a floating cutout.
        y,x=np.mgrid[0:h,0:w].astype(np.float32);x/=w;y/=h
        mask=np.clip(.95*(y-.43)+.16*np.exp(-((x-fx)**2/.09+(y-fy)**2/.10)),0,.62)
        return img,img,(mask*255).astype(np.uint8),'continuous floor-depth field'
    edge=cv.threshold(mask,80,255,cv.THRESH_BINARY)[1]
    if cv.countNonZero(edge)<.004*w*h or cv.countNonZero(edge)>.88*w*h:
        return setup_layers(img,None,focus,w,h)
    # Erase both sides of silhouette, keeping the unexposed interior. Only the rim can
    # become disoccluded (parallax is limited); do this at working scale once per shot.
    k=max(11,2*round(w*.024)+1)
    inner=cv.erode(edge,cv.getStructuringElement(cv.MORPH_ELLIPSE,(k,k)))
    outer=cv.dilate(edge,cv.getStructuringElement(cv.MORPH_ELLIPSE,(7,7)))
    seam=cv.subtract(outer,inner)
    small=(max(2,w//2),max(2,h//2)); lo=cv.resize(img,small)
    seamlo=cv.resize(seam,small,interpolation=cv.INTER_NEAREST)
    restored=cv.resize(cv.inpaint(lo,seamlo,5,cv.INPAINT_TELEA),(w,h),interpolation=cv.INTER_CUBIC)
    bg=img.copy(); bg[seam>0]=restored[seam>0]
    matte=cv.GaussianBlur(mask,(0,0),1.2)
    return bg,img,matte,'inpainted holdout + independent segmented prop'
def mechanics(u,tm,idx,act,fx,fy,intensity):
    # Independent optical centre, dolly, lateral track, roll and impact cues.
    d=1 if idx%2==0 else -1
    t=.18*u+.82*ease(u)
    speed=.9+.12*math.sin(idx*2.3)
    if act=='reverse': t=1-t
    sx,sy=(.016*d*(t-.5),-.006*(t-.5))
    z=1.065+.042*t*speed; roll=.3*d*(t-.5)
    if act in ('track_left','track_right'):
        d=-1 if act=='track_left' else 1
        sx=.053*d*(t-.5);sy=.004*math.sin(math.pi*t);z=1.077+.011*t
    elif act in ('tilt','rake'):
        sx=.007*d*(t-.5);sy=.033*(t-.5);z=1.085+.013*(1-t)
    elif act=='handheld':
        sx=.023*d*(t-.5);sy=.009*math.sin(math.pi*t);roll=.45*math.sin(math.pi*t)
    elif act in ('slide','follow','whip','reach'):
        sx=.046*d*(t-.5);sy=.008*math.sin(math.pi*t);z=1.076+.009*t
    elif act in ('orbit','glitch'):
        sx=.041*d*(t-.5);sy=.008*math.cos(math.pi*t);roll=.9*d*math.sin(math.pi*(t-.5));z=1.086-.014*math.cos(math.pi*t)
    elif act in ('dolly','push','tension','reverse','hit'):
        z=1.055+.073*t; sx=.010*d*(t-.5);sy=.013*(t-.5)
    elif act=='rack':z=1.064+.027*t;sx=.025*d*(t-.5)
    impulse=0
    if act=='hit':
        impulse=.085*math.exp(-11*max(0,u-.12))*(1 if u>=.12 else 0)
        z+=impulse;sx+=.023*d*math.sin(49*u)*math.exp(-4*u)
    # one designed handheld movement; generic exposure effects are deliberately small
    shx=(math.sin(2.2*tm+idx)+.36*math.sin(7.9*tm+.5*idx))*.0018*intensity
    shy=(math.sin(2.7*tm+.9*idx)+.38*math.sin(8.1*tm+.2*idx))*.0014*intensity
    return z,sx+shx,sy+shy,roll,impulse
def render_shot(job):
    idx,sht,path,stage,w,h,rev,crf=job;cv.setNumThreads(1)
    source=cv.imread(sht['image']);assert source is not None,sht['image']
    focus=sht.get('focus',[.50,.48]);focus=[sf(float(focus[0])),sf(float(focus[1]))]
    img=cover(source,w,h,focus); maskpath=sht.get('mask');mask=None
    if maskpath:
        ms=cv.imread(str(maskpath),cv.IMREAD_GRAYSCALE);assert ms is not None,maskpath;mask=cover(ms,w,h,focus)
    bg,fg,m,method=setup_layers(img,mask,focus,w,h)
    if mask is None: method += ' (not object segmentation)'
    prop=sht.get('prop_motion','')
    fixed_frame=None; walkers=None
    if sht.get('walk_mattes'):
        import walk
        walkers=walk.setup(img,sht['walk_mattes'],w,h);method='separated walking mother and son, foreground keyring, restored concourse'
    if prop=='cross_window' and mask is not None:
        # Actor crosses a real rolling-glass partition. Restore the interrupted jacket
        # under the narrow front mullion, then restore the mullion OVER the actor.
        poly=np.asarray([(.338,0),(.406,0),(.404,1),(.34,1)],dtype=float)*[w,h]
        fixed_frame=np.zeros((h,w),np.uint8);cv.fillPoly(fixed_frame,[poly.astype(np.int32)],255)
        metal=cv.bitwise_and(fixed_frame,cv.dilate(m,np.ones((9,9),np.uint8)))
        sw,sh=w//3,h//3
        _f=cv.resize(fg,(sw,sh));_metal=cv.resize(metal,(sw,sh))
        restored=cv.resize(cv.inpaint(_f,_metal,6,cv.INPAINT_TELEA),(w,h))
        fg=np.where((metal>0)[:,:,None],restored,fg)
        # Full holdout: as foreground slides 8% of frame, a normal thin rim is insufficient.
        full=cv.resize(cv.dilate(m,np.ones((19,19),np.uint8)),(sw,sh))
        repaired=cv.resize(cv.inpaint(cv.resize(img,(sw,sh)),full,7,cv.INPAINT_TELEA),(w,h))
        mix=cv.GaussianBlur(cv.dilate(m,np.ones((17,17),np.uint8)),(0,0),5).astype(np.float32)/255
        bg=cv.blendLinear(bg,repaired,1-mix,mix)
        method+='; forward crossing behind fixed inpainted glass mullion'
    n=sht['nframes'];act=sht.get('action',ACTIONS[idx%len(ACTIONS)]);seed=np.random.default_rng(1856+idx)
    photo=(sht.get('light','fluorescent')!='none')
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);xx/=w;yy/=h
    vig=np.clip(1-.11*np.power(((xx-.5)/.74)**2+((yy-.46)/.82)**2,1.1),.83,1)
    light=np.exp(-((xx-sht.get('lamp_x',.59))**2/.30+(yy-.17)**2/.19))
    # Limited film-grain amplitude (constant ISO; alternate seeded temporal phases).
    ng=seed.normal(0,1.9,(h+64,w+64)).astype(np.int16)
    blur_bg=cv.GaussianBlur(bg,(0,0),max(1,w/300)) if act=='rack' else None
    encoder=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','pipe:0','-an','-threads','2','-c:v','libx264','-crf',str(crf),'-preset','veryfast','-pix_fmt','yuv420p',str(path)]
    enc=sp.Popen(encoder,stdin=sp.PIPE)
    dxs=[];dys=[]
    try:
        for k in range(n):
            u=k/max(1,n-1);tm=sht['start']+k/FPS
            z,sx,sy,roll,hit=mechanics(u,tm,idx,act,*focus,sht.get('handheld',.85))
            sx*=sht.get('travel',1.0);sy*=sht.get('travel',1.0); roll*=sht.get('roll',1.0)
            z=1+(z-1)*sht.get('scale_gain',1.0)
            M0=matrix(w,h,z,w*sx,h*sy,roll,focus)
            # Foreground travels further/different azimuth than the hold-out plate.
            sep=.55 if mask is not None else .36
            dx=w*(sx*sep+.003*math.sin(u*math.pi));dy=h*sy*.30
            # Prop moves along its own action curve in addition to camera parallax.
            # Prop-only moves require a supplied matte to avoid smearing a wider shot.
            prop=sht.get('prop_motion','')
            if mask is not None and prop=='pass_photo':
                dx+=w*.022*(1-ease(min(1,u/.78)));dy-=h*.009*(1-ease(min(1,u/.78)))
            if mask is not None and prop=='nudge':
                dx+=w*.006*math.exp(-6*u)*math.sin(u*math.pi*6)
            if mask is not None and prop=='knock3':
                for at in (.15,.43,.70):
                    phase=(u-at)/.16
                    if 0<=phase<=1:
                        kick=math.sin(math.pi*phase)**2
                        dx+=w*.009*kick;dy-=h*.0065*kick
            if mask is not None and prop=='cover_button':
                dx+=w*.023*(ease(u)-.5);dy+=h*.019*(ease(u)-.52)
            if mask is not None and prop=='cross_window':
                dx+=w*.077*(u-.50);dy+=h*(.0029*math.sin(math.pi*4*u)-.005*(u-.5))
            if mask is not None and prop=='lower':
                dy-=h*.009*(1-ease(u))
            if mask is not None and prop=='swivel':
                dx+=w*.010*math.sin(u*math.pi)
            zfg=z+.010*(.18+.82*u)
            M1=matrix(w,h,zfg,w*sx+dx,h*sy+dy,roll*1.14,focus)
            _bg=bg if blur_bg is None else cv.addWeighted(blur_bg,.75*(1-ease(u)),bg,.25+.75*ease(u),0)
            a=warp(_bg,M0,w,h);b=warp(fg,M1,w,h);alpha=warp(m,M1,w,h)
            frame=cv.blendLinear(a,b,1.0-alpha.astype(np.float32)/255,alpha.astype(np.float32)/255)
            if walkers is not None:
                frame=walk.draw(walkers[0],img,walkers[1:],u,k/FPS,M0,w,h)
            if fixed_frame is not None:
                occluder=warp(fixed_frame,M0,w,h).astype(np.float32)/255
                frame=cv.blendLinear(frame,warp(img,M0,w,h),1-occluder,occluder)
            # Film grain and shaped lighting via one signed gain map.
            flick=(.0026*math.sin(2*math.pi*8.2*tm)+.0019*math.sin(2*math.pi*4.1*tm+.9)) if photo else 0
            flash=0
            if act=='glitch' and k in (2,4,7):
                y0=int(h*(.31+u*.22));frame[y0:y0+max(2,h//23)]=np.roll(frame[y0:y0+max(2,h//23)],int(w*.025),axis=1); flash=.11 if k==4 else -.06
            if act=='hit' and k==3:flash=.18
            if sht.get('dip') and k in (n-2,n-1):flash=-.14 if k==n-2 else -.23
            if sht.get('whiteflash') and k<2:flash=.27 if k==0 else .09
            if photo and sht.get('flicker') and k in (2,6):flick=-.075
            gain=(vig+(flick+flash)*light)
            effect=sht.get('practical','')
            if effect=='glass_knock':
                # Specular reflection reacts with two short decays, localized at hand level.
                kick=sum(math.exp(-18*max(0,u-a))*math.sin(55*max(0,u-a)) for a in (.18,.44,.73) if u>=a)
                gain=gain+.039*kick*light
            elif effect=='pa_cuts':
                # Extinguish only emissive red source pixels, strongest at the hot centre;
                # color-select prevents darkening an entire warm skin area.
                ch=frame.astype(np.int16); red=((ch[:,:,2]-ch[:,:,1]>43)&(ch[:,:,2]-ch[:,:,0]>49)&(ch[:,:,2]>149))
                frame[:,:,2]=np.clip(frame[:,:,2]*(1-red*(.56*ease(sf((u-.13)/.51)))),0,255).astype(np.uint8)
            elif effect=='mic_status':
                # A gloved hand occludes the lit rocker; practical red fades as it is covered.
                hot=np.exp(-(((xx-.841)/.040)**2+((yy-.648)/.042)**2))
                frame[:,:,2]=np.clip(frame[:,:,2].astype(np.float32)+75*hot*(1-ease(sf((u-.19)/.50))),0,255).astype(np.uint8)
            elif effect=='scar_rake':
                # Rake an elliptical highlight over the photographed scar and push local contrast;
                # no painted scar, silhouette change, or fabricated anatomy.
                hot=np.exp(-(((xx-.605-.046*u)/.12)**2+((yy-.476+.025*u)/.075)**2))
                gain=gain+.102*hot*(.4+.6*math.sin(math.pi*u))
                lab=cv.cvtColor(frame,cv.COLOR_BGR2Lab);lum=lab[:,:,0].astype(np.float32)
                hp=lum-cv.GaussianBlur(lum,(0,0),w*.005);lab[:,:,0]=np.clip(lum+2.8*hp*hot,0,255).astype(np.uint8);frame=cv.cvtColor(lab,cv.COLOR_Lab2BGR)
            elif effect=='raking_photo':
                # A narrow, very soft moving reflection makes shallow paper scratches legible.
                gain=gain+.035*np.exp(-((xx+.48*yy)-(.07+1.38*u))**2/.009)
            elif effect=='platform':
                gain=gain+.028*np.exp(-((xx-.72-.37*u)**2/.021+((yy-.35)/.6)**2))
            g=ng[(7*k)%59:(7*k)%59+h,(11*k)%57:(11*k)%57+w]
            g=g*sht.get('grain',.62)
            for ch in range(3):
                frame[:,:,ch]=np.clip(frame[:,:,ch]*gain+g,0,255).astype(np.uint8)
            enc.stdin.write(frame.tobytes());dxs.append(float(dx));dys.append(float(dy))
    finally:
        enc.stdin.close()
        if enc.wait()!=0:raise RuntimeError(f'encoder failed scene {idx+1}')
    return dict(shot=idx+1,frames=n,source=sht['source_label'],depth=method,action=act,fg_bg_dx_range=[min(dxs),max(dxs)],fg_bg_dy_range=[min(dys),max(dys)])
def main():
    p=argparse.ArgumentParser(); p.add_argument('--manifest',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--round',type=int,default=1)
    p.add_argument('--workers',type=int,default=3);p.add_argument('--work-width',type=int,default=720);p.add_argument('--audio',type=Path);p.add_argument('--audio-only-copy',action='store_true');p.add_argument('--cache',type=Path);p.add_argument('--prewarm',action='store_true')
    args=p.parse_args();root=args.manifest.resolve().parent; a=json.loads(args.manifest.read_text());shots=a['shots'];duration=float(a['duration']); n_total=round(duration*FPS)
    width=args.work_width;h=round(width*16/9/2)*2
    out=args.out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='kng_v2motion_')) if not args.cache else args.cache.resolve()
    tmp.mkdir(exist_ok=True,parents=True)
    for i,s in enumerate(shots):
        s['source_label']=str(s['image']);s['image']=str(root/s['image'])
        if s.get('mask'):s['mask']=str(root/s['mask'])
        e=round(shots[i+1]['start']*FPS) if i+1<len(shots) else n_total
        s['nframes']=e-round(s['start']*FPS);assert s['nframes']>=1
    assert abs(float(shots[0]['start']))<1/FPS and sum(s['nframes'] for s in shots)==n_total
    ass,words=build(a.get('words',[]),shots,duration);sub=tmp/'caption.ass';sub.write_text(ass)
    out.with_suffix('.ass').write_text(ass)
    jobs=[(i,s,tmp/f'cut{i:02}.mp4',tmp,width,h,args.round,15) for i,s in enumerate(shots)]
    # Never reuse a shot whose source artwork, matte, direction or implementation changed.
    # This lets a real colour/motion/caption revision be rendered quickly, without
    # fabricating a 'polish' by changing shots that QA already passed.
    def cachekey(job):
        i,sht,target,stage,w,h,rev,crf=job
        hsh=hashlib.sha256(Path(__file__).read_bytes())
        if sht.get('walk_mattes'):
            hsh.update(Path(__file__).with_name('walk.py').read_bytes())
            for m in sht['walk_mattes'].values():hsh.update(Path(m).read_bytes())
        for k in ('image','mask'):
            if sht.get(k):hsh.update(Path(sht[k]).read_bytes())
        hsh.update(json.dumps([i,sht,w,h,crf],sort_keys=True).encode())
        return hsh.hexdigest()
    diags=[]; pending=[]; sign={}
    for j in jobs:
        i,sht,target,*_=j
        if args.prewarm and (not Path(sht['image']).exists() or not sht.get('mask')):continue
        key=cachekey(j);sign[i+1]=key
        mark=target.with_suffix('.cache.json')
        if target.exists() and mark.exists():
            try: obj=json.loads(mark.read_text())
            except Exception: obj={}
            if obj.get('key')==key:
                diags.append(obj['result']); print('cached cut',i+1,flush=True);continue
        if args.prewarm and (not Path(sht['image']).exists() or not sht.get('mask')):continue
        pending.append(j)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs=[pool.submit(render_shot,j) for j in pending]
        for f in as_completed(futs):
            r=f.result();diags.append(r)
            (tmp/f"cut{r['shot']-1:02}.cache.json").write_text(json.dumps({'key':sign[r['shot']],'result':r}))
            print('rendered cut',r['shot'],r['frames'],flush=True)
    if args.prewarm:print('Prewarmed available complete art + matte sources; no deliverable claimed',flush=True);return
    clips=tmp/'cuts.ffconcat';clips.write_text('\n'.join(f"file '{j[2].as_posix()}'" for j in jobs)+'\n')
    cmd=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','2','-f','concat','-safe','0','-i',str(clips)]
    if args.audio:cmd+=['-i',str(args.audio),'-map','0:v:0','-map','1:a:0']
    cmd+=['-vf',f'scale=1080:1920:flags=lanczos,setsar=1,ass={sub.as_posix()}', '-frames:v',str(n_total),'-c:v','libx264','-crf','19','-maxrate','4200k','-bufsize','5000k','-threads','3','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart']
    if args.audio:cmd+=['-c:a','copy'] if args.audio_only_copy else ['-c:a','aac','-b:a','192k','-ar','48000']
    else:cmd+=['-an']
    cmd+=[str(out)]
    sp.run(cmd,check=True)
    out.with_suffix('.motion.json').write_text(json.dumps({'fps':30,'frames':n_total,'render_pass':args.round,'source_working_width':width,'output':[1080,1920],'shots':sorted(diags,key=lambda z:z['shot']),'caption_targets':words},ensure_ascii=False,indent=2))
    if not args.cache:shutil.rmtree(tmp)
    print(out,flush=True)
if __name__=='__main__':main()
