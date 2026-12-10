"""Render diegetic Korean arrival lettering into the four measured corners of the photographed LED matrix.
This is a perspective-projected graphics overlay; the generated source camera plate is preserved.
"""
from pathlib import Path
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
try:import cv2 as cv
except ModuleNotFoundError:sys.path.insert(0,str(Path(__file__).resolve().parent/'.deps'));import cv2 as cv
def board(bg,out):
    im=cv.imread(str(bg));h,w=im.shape[:2]
    oft=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',68,index=1)
    coords=np.float32([(29/320,251/568),(295/320,244/568),(305/320,324/568),(17/320,327/568)])*[w,h]
    letter=Image.new('L',(1000,250));d=ImageDraw.Draw(letter)
    d.text((500,118),'첫차  04:10',font=oft,fill=255,anchor='mm',stroke_width=1)
    letter=np.asarray(letter).astype(np.float32)/255
    y,x=np.mgrid[:250,:1000];di=(np.hypot(x%5-2,y%5-2)<1.9).astype(np.float32);light=letter*(.18+.82*di)
    light=cv.GaussianBlur(light,(3,3),.47)
    H=cv.getPerspectiveTransform(np.float32([(0,0),(999,0),(999,249),(0,249)]),coords.astype(np.float32))
    landed=cv.warpPerspective(light,H,(w,h))
    glow=cv.GaussianBlur(landed,(0,0),2)
    add=np.array([62,143,204],np.float32)[None,None,:]*landed[:,:,None]+np.array([3,8,13],np.float32)[None,None,:]*glow[:,:,None]
    cv.imwrite(str(out),np.clip(im.astype(np.float32)+add,0,255).astype(np.uint8),[cv.IMWRITE_JPEG_QUALITY,97])
def pa(bg,out):
    """Scuffed control-panel silk print placed on the actual lower bezel (not a title card)."""
    im=cv.imread(str(bg));h,w=im.shape[:2]
    mat=Image.new('L',(670,120));d=ImageDraw.Draw(mat)
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',85,index=1)
    d.text((403,58),'구내방송',font=f,fill=237,anchor='mm',stroke_width=1)
    d.polygon([(20,50),(44,50),(75,21),(75,95),(44,68),(20,68)],fill=237)
    for n in (18,31):
        d.arc((52-n,56-n,72+n,56+n),-52,52,fill=237,width=5)
    a=np.asarray(mat).astype(np.float32)/255
    a*=np.random.default_rng(1103).uniform(.69,1, a.shape)
    dst=np.float32([(30/270,374/480),(182/270,381/480),(179/270,405/480),(24/270,395/480)])*[w,h]
    T=cv.getPerspectiveTransform(np.float32([(0,0),(669,0),(669,119),(0,119)]),dst.astype(np.float32))
    A=cv.warpPerspective(a,T,(w,h));A=cv.GaussianBlur(A,(3,3),.45)
    base=im.astype(np.float32)
    # Extremely shallow embossed shadow on the far side of ink, then weathered ivory lettering.
    shadow=np.roll(A,2,axis=0);base*=1-.41*shadow[:,:,None]; ink=np.array([174,186,195],dtype=np.float32)
    g=A[:,:,None]*.95;outim=np.clip(base*(1-g)+ink*g,0,255).astype(np.uint8);cv.imwrite(str(out),outim,[cv.IMWRITE_JPEG_QUALITY,97])
