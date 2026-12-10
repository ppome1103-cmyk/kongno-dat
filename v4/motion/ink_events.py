"""Micro-acting after camera/plane animation, masked strictly to inspected art.
Drawing-preserving mesh deformations use the artist's original marks; no redrawn synthetic anatomy.
"""
import numpy as np,math
from ink_comp import cv,sstep
def refocus(img,p):
    if p>.64:return img
    u=sstep((p-.05)/.59)
    if u>=.999:return img
    w=img.shape[1];hh=img.shape[0];sigma=(1-u)*w*.0065
    if sigma<.14:return img
    # Conserve edge texture outside optically soft blink.
    tmp=cv.resize(img,(w//2,hh//2),interpolation=cv.INTER_AREA);sm=cv.resize(cv.GaussianBlur(tmp,(0,0),max(.1,sigma/2)),(w,hh))
    return cv.addWeighted(sm,(1-u)*.64,img,.36+.64*u,0)
def act(img,events,m,abs_t,u,n):
    if not events:return img
    h,w=img.shape[:2]
    for v in events:
        k=v['type']
        if k=='refocus':
            t=v.get('time')
            img=refocus(img,u if t is None else (abs_t-t+v.get('lead',.17))/v.get('seconds',.58))
            continue
        # Position follows transformed coordinates. The tiny locally shifting ink volume travels within
        # a soft elliptical support and the outside of the bounding patch is an exact identity.
        cx0,cy0=v['center'];rx0,ry0=v['radii']
        ctr=(m@np.array([cx0*w,cy0*h,1.]));scale=(float(m[0,0]**2+m[0,1]**2))**.5
        cx,cy=ctr;rx,ry=rx0*w*scale,ry0*h*scale
        x0=max(0,int(cx-rx-3));x1=min(w,int(cx+rx+4));y0=max(0,int(cy-ry-3));y1=min(h,int(cy+ry+4))
        if x0>=x1 or y0>=y1 or rx<2 or ry<2:continue
        phase=u if 'time' not in v else (abs_t-v['time']+v.get('lead',.1))/v.get('seconds',.7)
        env=0
        if k=='blink':env=max(0.,1-abs(2*phase-1))**1.3
        elif k=='nod':env=math.sin(math.pi*max(0,min(1,phase)))**2
        elif k=='shift':env=sstep(phase)
        elif k=='release':env=1-sstep(phase)
        elif k=='moveback':env=math.sin(2*math.pi*max(0,min(1,phase)))*.82
        else:continue
        if abs(env)<.007:continue
        y,x=np.ogrid[y0:y1,x0:x1]
        X=np.broadcast_to(x,(y1-y0,x1-x0)).astype('float32');Y=np.broadcast_to(y,X.shape).astype('float32')
        X-=x0;Y-=y0
        warp=np.maximum(1-((x-cx)/rx)**2-((y-cy)/ry)**2,0).astype('float32')**2
        if k=='blink':invx=X;invy=Y+(Y-(cy-y0))*(float(v.get('amount',.8))*env*warp)
        else:
            vx,vy=v.get('shift',[0,.004]);invx=X-(vx*w*scale*env)*warp;invy=Y-(vy*h*scale*env)*warp
        roi=img[y0:y1,x0:x1];roi[:]=cv.remap(roi,invx.astype('float32'),invy.astype('float32'),interpolation=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    return img
def prepare_loose_ink(img,shot):
    """Lift a real loose hair/black stroke from its marked path and restore paper below.
    After the camera transform it can independently slide out of an actor's way.
    No source stroke in the marked corridor => fail; never invent a hair."""
    definition=shot.get('loose_ink')
    if not definition:return img,None
    h,w=img.shape[:2]
    pp=np.asarray(definition['line'],np.float64)*[w,h];width=max(2,round(definition.get('width',.01)*w))
    x0=max(0,int(pp[:,0].min()-width*3));x1=min(w,int(pp[:,0].max()+width*3))
    y0=max(0,int(pp[:,1].min()-width*3));y1=min(h,int(pp[:,1].max()+width*3))
    pp=np.int32(np.rint(pp-[x0,y0]));roi=img[y0:y1,x0:x1];gray=cv.cvtColor(roi,cv.COLOR_BGR2GRAY)
    corridor=np.zeros(gray.shape,np.uint8);cv.polylines(corridor,[pp],False,255,width,lineType=cv.LINE_AA)
    local=cv.morphologyEx(gray,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(width*2+1,width*2+1)))
    edge=cv.bitwise_and(np.uint8(np.clip((local.astype(float)-gray-5)*9,0,255)),corridor)
    if 'component_window' in definition:
        xa,ya,xb,yb=definition['component_window'];xa,ya,xb,yb=round(xa*w)-x0,round(ya*h)-y0,round(xb*w)-x0,round(yb*h)-y0
        xa,ya=max(0,xa),max(0,ya);xb,yb=min(gray.shape[1],xb),min(gray.shape[0],yb)
        window=np.zeros_like(gray);window[ya:yb,xa:xb]=np.uint8(gray[ya:yb,xa:xb]<138)*255
        n,lab,stats,_=cv.connectedComponentsWithStats(window,connectivity=8)
        if n<2:raise ValueError('No isolated art in clipping measurement window')
        label=1+int(np.argmax(stats[1:,cv.CC_STAT_AREA]));ink=np.uint8(lab==label)*255
        edge=cv.dilate(ink,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
    if np.count_nonzero(edge>65)<10:raise ValueError('No existing ink stroke found on director corridor')
    support=cv.dilate(np.uint8(edge>48)*255,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
    repaired=cv.inpaint(roi,support,3,cv.INPAINT_TELEA)
    # Original color/antialias restored at u=0, no unrelated pixels outside observed hair.
    a=cv.GaussianBlur(support,(0,0),.65)
    img=img.copy();img[y0:y1,x0:x1]=repaired
    rgba=np.dstack([roi,a])
    return img,(rgba,float(x0),float(y0),definition)
def move_loose_ink(base,piece,m,t,u):
    if piece is None:return base
    rgba,x,y,d=piece;h,w=base.shape[:2]
    start=d.get('time');p=sstep((t-start)/d.get('seconds',.28)) if start is not None else sstep((u-.26)/.27)
    if p>=1:return base
    vx,vy=d.get('delta',[.14,-.022])
    # Join camera and sprite pixel coordinates then crop output bounds for efficient native edges.
    m=m.copy(); m[:,2]+=m[:,:2]@np.array([x+w*vx*p,y+h*vy*p])
    ih,iw=rgba.shape[:2];q=(m@np.array([[0,0,1],[iw,0,1],[iw,ih,1],[0,ih,1]]).T).T
    l=max(0,int(q[:,0].min()-2));r=min(w,int(q[:,0].max()+3));a=max(0,int(q[:,1].min()-2));b=min(h,int(q[:,1].max()+3))
    if r<=l or b<=a:return base
    m[0,2]-=l;m[1,2]-=a;layer=cv.warpAffine(rgba,m,(r-l,b-a),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
    f=layer[:,:,3].astype('float32')/255*min(1.,(1-p)*3.5)
    base[a:b,l:r]=cv.blendLinear(base[a:b,l:r],np.ascontiguousarray(layer[:,:,:3]),1-f,f)
    return base
def get_entering_prop(src,opts):
    """Cut a real printed prop using its authored silhouette. Output only the small nontransparent region."""
    if not opts:return None
    mask=cv.imread(opts['path'],0)
    if mask is None or mask.shape!=src.shape[:2]:raise ValueError('Prop alpha does not match original print')
    x,y,w,h=cv.boundingRect(np.uint8(mask>10))
    if w*h==0:raise ValueError('Empty object')
    a=mask[y:y+h,x:x+w];b=src[y:y+h,x:x+w]
    rgba=np.dstack([cv.multiply(b,cv.cvtColor(a,cv.COLOR_GRAY2BGR),scale=1/255),a])
    return rgba,x,y,opts
def fly_from_margin(base,obj,cam,rect,u):
    if obj is None:return base
    src,x,y,opts=obj;h,w=base.shape[:2];l,t,r,b=rect;ih,iw=src.shape[:2]
    travel=opts.get('travel_y',-.24);ph=sstep((u-opts.get('start',0.03))/(opts.get('end',.84)-opts.get('start',.03)))
    src_per_frame=np.array([[w/(r-l),0,(x-l)*w/(r-l)],[0,h/(b-t),(y-t+travel*opts['original_h']*ph)*h/(b-t)],[0,0,1]],float)
    m=cam@src_per_frame
    pts=(m@np.array([[0,0,1],[iw,0,1],[iw,ih,1],[0,ih,1]]).T).T
    x0=max(0,int(pts[:,0].min()-1));x1=min(w,int(pts[:,0].max()+2));y0=max(0,int(pts[:,1].min()-1));y1=min(h,int(pts[:,1].max()+2))
    if x1<=x0 or y1<=y0:return base
    m[:,2]-=[x0,y0]
    render=cv.warpAffine(src,m,(x1-x0,y1-y0),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
    a=render[:,:,3];old=base[y0:y1,x0:x1]
    old[:]=cv.add(cv.multiply(old,cv.cvtColor(255-a,cv.COLOR_GRAY2BGR),scale=1/255),np.ascontiguousarray(render[:,:,:3]))
    return base
def prepare_pupils(img,cfg):
    """Lift only existing dry-ink pupils below a painted lid; sample adjacent REAL skin/paper texture."""
    if not cfg:return img,[]
    h,w=img.shape[:2];im=img.copy();out=[]
    for x0,y0,x1,y1 in cfg['patches']:
        x,r=round(x0*w),round(x1*w);y,b=round(y0*h),round(y1*h)
        old=img[y:b,x:r].copy();g=cv.cvtColor(old,cv.COLOR_BGR2GRAY)
        a=np.uint8(np.clip((150.-g)*2.7,0,255));a=cv.GaussianBlur(a,(0,0),.35)
        # Reconstruct skin from the closest blank under-eye patch, not generative fill or straight vector lines.
        yd=b+round(h*.014);skin=img[yd:yd+(b-y),x:r]
        if old.shape!=skin.shape:raise ValueError('Pupil donor outside plate')
        ww=a.astype('float32')/255.;im[y:b,x:r]=cv.blendLinear(old,skin,1-ww,ww)
        rgba=np.dstack([cv.multiply(old,cv.cvtColor(a,cv.COLOR_GRAY2BGR),scale=1/255),a]);out.append((rgba,x,y,cfg))
    return im,out
def move_pupils(img,eyes,m,t):
    h,w=img.shape[:2]
    for rgba,x,y,opt in eyes:
        a1,b1=opt['left_at'],opt['right_at'];delta=opt.get('left_dx',-.018)*sstep((t-a1)/.16)+opt.get('right_dx',.064)*sstep((t-b1)/.14)
        M=m.copy();M[:,2]+=m[:,:2]@np.array([x+w*delta,y+.02*abs(w*delta)]);ih,iw=rgba.shape[:2]
        pts=(M@np.array([[0,0,1],[iw,0,1],[iw,ih,1],[0,ih,1]]).T).T
        x0=max(0,int(pts[:,0].min()-2));x1=min(w,int(pts[:,0].max()+3));y0=max(0,int(pts[:,1].min()-2));y1=min(h,int(pts[:,1].max()+3))
        if x1<=x0 or y1<=y0:continue
        M[:,2]-=[x0,y0];res=cv.warpAffine(rgba,M,(x1-x0,y1-y0),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
        a=res[:,:,3];roi=img[y0:y1,x0:x1];roi[:]=cv.add(cv.multiply(roi,cv.cvtColor(255-a,cv.COLOR_GRAY2BGR),scale=1/255),np.ascontiguousarray(res[:,:,:3]))
    return img
