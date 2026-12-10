"""Separated mother/son, foreground mascot and rear station plates for the final follow-out.
2.5D body motion and gait oscillation; this isn't reconstructed live action or skeletal mocap.
"""
from pathlib import Path
import numpy as np,math,cv2 as cv
def setup(source,masks,w,h):
    read=lambda k:cv.resize(cv.imread(masks[k],0),(w,h))
    mom,son,key=[read(k) for k in ('mother','son','keyring')]
    couple=cv.max(mom,son);joint=cv.max(couple,key)
    sw,sh=w//3,h//3
    wide=cv.dilate(joint,cv.getStructuringElement(cv.MORPH_ELLIPSE,(13,13)))
    mid=cv.resize(wide,(sw,sh)); base=cv.resize(source,(sw,sh))
    # Occluded floor and platform revealed behind receding actors.
    recovered=cv.resize(cv.inpaint(base,mid,7,cv.INPAINT_TELEA),(w,h))
    a=cv.GaussianBlur(wide,(0,0),3).astype(np.float32)/255
    return cv.blendLinear(source,recovered,1-a,a),mom,son,key
def layer(im,mask,m,w,h):
    F=cv.warpAffine(im,m,(w,h),borderMode=cv.BORDER_REFLECT_101); A=cv.warpAffine(mask,m,(w,h),borderMode=cv.BORDER_CONSTANT).astype(np.float32)/255
    return F,A
def draw(bg,src,ms,u,t,M0,w,h):
    frame=cv.warpAffine(bg,M0,(w,h),borderMode=cv.BORDER_REFLECT_101)
    M=np.vstack([M0,[0,0,1]])
    for tag,mask,phase in [('son',ms[1],.9),('mother',ms[0],3.6),('ring',ms[2],0)]:
        if tag=='ring':
            m=np.eye(3);m[0,2]=w*.015*(u-.5);m[1,2]=h*.007*(u-.5)
        else:
            # Recession along perspective + unsynchronized near/far strides while arms remain linked.
            rate=1.62 if tag=='son' else 1.49;stride=t*math.tau*rate+phase
            m=cv.getRotationMatrix2D((w*.535,h*.285),.41*math.sin(stride),1-.063*u)
            m[:,2]+=[w*(.004*math.sin(stride)+(.002 if tag=='son' else -.002)*u),h*(.0021*math.cos(stride*2)-.017*u)]
            m=np.vstack([m,[0,0,1]])
        fg,a=layer(src,mask,(M@m)[:2],w,h);frame=cv.blendLinear(frame,fg,1-a,a)
    return frame
