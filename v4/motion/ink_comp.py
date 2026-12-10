"""V4 photographed-art multiplane compositor. No generative input is synthesized by this renderer.
Call render_v4.py on a manifest prepared by conform.py. x/y axes and source crop are normalized.
"""
import math,os,sys
from pathlib import Path
import numpy as np
try:import cv2 as cv
except ImportError:
    # Optional colocated runtime from v2. The actual dependency is opencv-python-headless.
    trial=Path(__file__).resolve().parents[3]/'v2new/v2/motion/.deps'
    sys.path.insert(0,str(trial));import cv2 as cv
cv.setNumThreads(1)
def sstep(x):
    x=min(1.,max(0.,x));return x*x*(3.-2*x)
def cover(im,wh,crop=None,anchor=(.5,.5)):
    """Crop safely to frame; never stretch an atlas cell. Returns transform on source edges."""
    w,h=wh;oh,ow=im.shape[:2]
    if crop is None: crop=(0,0,1,1)
    a,b,c,d=crop
    lo=max(0,round(a*ow));hi=min(ow,round(c*ow))
    top=max(0,round(b*oh));bot=min(oh,round(d*oh))
    if hi-lo<10 or bot-top<10: raise ValueError('Source crop is empty')
    ww,hh=hi-lo,bot-top;ratio=w/h;ax,ay=anchor
    if ww/hh>ratio:
        cw=round(hh*ratio);lo+=round((ww-cw)*ax);hi=lo+cw
    else:
        ch=round(ww/ratio);top+=round((hh-ch)*ay);bot=top+ch
    img=im[top:bot,lo:hi]
    return cv.resize(img,(w,h),interpolation=cv.INTER_AREA if hi-lo>w else cv.INTER_CUBIC),[lo,top,hi,bot]
def inkmask(img,polygon):
    """Hand-spot foreground contour; use the local ink silhouette, not a hard poly edge."""
    h,w=img.shape[:2];ss=min(w,480)/w;w0,h0=round(w*ss),round(h*ss)
    thumb=cv.resize(img,(w0,h0),interpolation=cv.INTER_AREA)
    coarse=np.zeros((h0,w0),np.uint8)
    pts=np.int32(np.asarray(polygon)*[w0-1,h0-1])
    cv.fillPoly(coarse,[pts],255); k=max(5,round(w0*.018)//2*2+1)
    trim=np.zeros(coarse.shape,np.uint8)
    trim[cv.dilate(coarse,cv.getStructuringElement(cv.MORPH_ELLIPSE,(k*3,k*3)))>0]=2
    trim[coarse>0]=3
    trim[cv.erode(coarse,cv.getStructuringElement(cv.MORPH_ELLIPSE,(k,k)))>0]=1
    try:
        cv.grabCut(thumb,trim,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),2,cv.GC_INIT_WITH_MASK)
        mask=np.uint8((trim==1)|(trim==3))*255
    except cv.error:
        mask=coarse
    return cv.GaussianBlur(cv.resize(mask,(w,h),interpolation=cv.INTER_CUBIC),(0,0),max(.55,w*.00088))
def support_layers(img,mask):
    """Erase interior band before independent displacement (avoid doubled hair/hand edges).
    Direct mask is required for moving a real object. A no-mask shot has zero object displacement.
    """
    if mask is None:return img,None,None,{'mode':'single_camera','coverage':0}
    h,w=img.shape[:2];a=np.uint8(mask);edge=np.uint8(a>105)*255
    cover=np.mean(edge>0)
    if not .003<=cover<.956: raise ValueError(f'Degenerate matte coverage {cover}')
    # Move cap is below 1.5% of width. Restore wider band (>2% horizontally) outside each original silhouette.
    rad=max(9,int(w*.041)|1);ker=cv.getStructuringElement(cv.MORPH_ELLIPSE,(rad,rad))
    inner=cv.erode(edge,ker)
    # Patch the band entirely with nearest exterior paint, not interior stale ink (inpaint boundary at inner edge).
    # Distance-transform labels identify nearest actual background; only expose this restored rim.
    bw=max(160,round(w*.40));bh=round(h*bw/w);lo=cv.resize(img,(bw,bh),interpolation=cv.INTER_AREA)
    a_small=cv.resize(edge,(bw,bh),interpolation=cv.INTER_NEAREST)
    guard=cv.dilate(a_small,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
    if np.all(guard): raise ValueError('No background samples around matte')
    _,lab=cv.distanceTransformWithLabels(guard,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
    lookup=np.zeros((lab.max()+1,3),np.uint8);lookup[lab[guard==0]]=lo[guard==0]; sm=lookup[lab]
    # Smooth along the newly uncovered strip without softening actual, unoccluded paper.
    sm=cv.bilateralFilter(sm,5,19,3)
    filled=cv.resize(sm,(w,h),interpolation=cv.INTER_CUBIC)
    rim=(cv.dilate(edge,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))>0)&(inner==0)
    bg=img.copy();bg[rim]=filled[rim]
    bbox=cv.boundingRect(edge)
    return bg,img,cv.GaussianBlur(a,(0,0),max(.5,w*.00055)),{'mode':'restored_edge+segmented_actor','coverage':round(cover,5),'bbox':bbox,'repair_radius_px':rad//2}
def pose(n,i,t,kind,track):
    """A set camera; small hand-held and coordinated response only from selected action.
    Screen space delivered as fractions. Independent plane movement capped by the restored rim.
    """
    u=i/max(1,n-1);e=sstep(u);sgn=1 if kind not in ('left','withdraw','tilt_up') else -1
    role=kind if kind else 'breathe'
    compact=track==2
    z=1.051+.012*e;dx=.008*(e-.5)*sgn;dy=.003*(e-.5);roll=.13*(e-.5);az=0;ay=0;ax=.0028*(e-.5)
    if role in ('slide','right','left','follow','handheld','slide_r','slide_l'):
        if role=='slide_l':sgn=-1
        z=1.065+.008*e;dx=.045*sgn*(e-.5);dy=.006*math.sin(math.pi*u);roll=.22*sgn*(e-.5);ax=.009*sgn*(e-.5)
    elif role in ('press','push','dolly','withdraw','release','retreat','enter','punch'):
        if role in ('withdraw','release','retreat'):e=1-e
        z=1.035+(.118 if compact else .09)*e;dx=.011*(e-.5);dy=-.009*(e-.5);az=.006*e;ay=-.004*(e-.5)
    elif role in ('settle','drop','tilt','tilt_up','tilt_down','rake'):
        z=1.069-.012*e;dy=.036*sgn*(e-.5);dx=.006*(e-.5);ay=.007*sgn*(e-.5)
    elif role in ('doubt','swivel','rack','arc','pivot','orbit'):
        z=1.072+.017*e;dx=.030*(e-.5);dy=.005*math.cos(math.pi*u);ax=.01*(e-.5);roll=.85*(e-.5)
    elif role in ('deadpan','hold','lock'):
        z=1.032+.012*e;dx=.005*math.sin(math.pi*u);ay=-.005*math.sin(math.pi*u)
    elif role in ('hit','snap','impact','catch'):
        # Artist's ink impact/recoil, present once; not periodic vibration.
        kick=math.exp(-12*u)*math.sin(16*u)
        z=1.055+.052*kick+.028*e;dx=.012*kick+.006*(e-.5);dy=-.007*kick;roll=-.65*kick;ay=.007*kick
    if compact:
        # Deliberately asymmetric weight shift: character settles an instant after the camera.
        ax+=.0022*math.sin(math.pi*1.5*u);ay-=.0043*math.sin(math.pi*u)
    else:
        dx+=(math.sin(t*2.6)*.0009+math.sin(t*5.1)*.00045);dy+=math.sin(t*3.8)*.00065
    return z,dx,dy,roll,az,ax,ay
def matrix(w,h,z,dx,dy,r,focus):
    # Good edge cover even when the subject is near one edge (don't zoom around a border).
    anchor=(w*(.5+.55*(focus[0]-.5)),h*(.5+.55*(focus[1]-.5)))
    m=cv.getRotationMatrix2D(anchor,r,z)
    m[0,2]+=dx*w;m[1,2]+=dy*h
    return m
def warp(img,m,wh):
    return cv.warpAffine(img,m,wh,flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
def stage(img,mask,shot,track):
    bg,fg,a,md=support_layers(img,mask);h,w=img.shape[:2]
    if fg is not None:
        # premultiplied RGBA avoids light lines around black inks on bright paper.
        fg=cv.cvtColor(fg,cv.COLOR_BGR2BGRA);fg[:,:,3]=a
        fg[:,:,:3]=cv.multiply(fg[:,:,:3],cv.cvtColor(a,cv.COLOR_GRAY2BGR),scale=1/255)
    return bg,fg,md
def frame(layers,s,i,n,t,track,return_actor=False):
    bg,fg,md=layers;h,w=bg.shape[:2];z,dx,dy,r,az,ax,ay=pose(n,i,t,s.get('move','press'),track);focus=s.get('focus',[.5,.45])
    basezoom=s.get('zoom',1);dx+=s.get('offset_x',0);dy+=s.get('offset_y',0)
    m0=matrix(w,h,z*basezoom,dx,dy,r,focus); base=warp(bg,m0,(w,h))
    if fg is not None:
        # Actor local performance in addition to stereo parallax: lean/wince/nod, no fake lip sync.
        u=i/max(1,n-1);p=s.get('acting','')
        if p=='nod':
            ay+=.006*math.sin(math.tau*u)**2;ax+=.0014*math.sin(math.tau*u)
        if p=='lean':az+=.007*sstep(u);ax+=.005*(sstep(u)-.5)
        if p=='recoil':ax+=.005*math.exp(-5*u)*math.sin(17*u);ay-=.003*math.exp(-4*u)*math.sin(12*u)
        if p=='pass':ax+=.009*(sstep(u)-.5);ay-=.0035*(sstep(u)-.5)
        m1=matrix(w,h,z*basezoom+az,dx+ax,dy+ay,r*1.10,focus)
        b=warp(fg,m1,(w,h));alpha=b[:,:,3]
        base=cv.add(cv.multiply(base,cv.cvtColor(255-alpha,cv.COLOR_GRAY2BGR),scale=1/255),b[:,:,:3])
    if return_actor:return base,m0,(m1 if fg is not None else m0)
    return base,m0
