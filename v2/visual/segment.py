"""Artist-drawn foreground polygons are refined with locally seeded image-space GrabCut.
Coordinates refer to the 180x320 contact-frame preview. No learned depth assumed."""
from pathlib import Path
import sys,json
import numpy as np
try:import cv2 as cv
except ImportError:
 sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'motion'/'.deps'))
 import cv2 as cv
cv.setNumThreads(1)
D=Path(__file__).resolve().parent
def run(idx,polygon,imgpath=None,outpath=None):
 fn=f'A{idx:02d}';im=cv.imread(str(imgpath or D/'frames'/(fn+'.jpg')));im=cv.resize(im,(360,640));m=np.zeros((640,360),np.uint8); cv.fillPoly(m,[np.rint(np.asarray(polygon)*2).astype('int32')],255)
 ker=cv.getStructuringElement(cv.MORPH_ELLIPSE,(21,21));inner=cv.erode(m,ker);outer=cv.dilate(m,ker)
 # Hold clear inner/exterior seeds. Refine only 10px band at plate half-resolution.
 mk=np.zeros_like(m); mk[outer>0]=cv.GC_PR_BGD;mk[m>0]=cv.GC_PR_FGD;mk[inner>0]=cv.GC_FGD
 bg=np.zeros((1,65),np.float64);fg=bg.copy()
 cv.grabCut(im,mk,None,bg,fg,3,cv.GC_INIT_WITH_MASK)
 out=np.where(np.isin(mk,[cv.GC_FGD,cv.GC_PR_FGD]),255,0).astype('uint8');out=cv.GaussianBlur(out,(3,3),.4)
 out=cv.resize(out,(1080,1920),interpolation=cv.INTER_LINEAR);cv.imwrite(str(outpath or D/'masks'/(fn+'.png')),out,[cv.IMWRITE_PNG_COMPRESSION,8])
if __name__=='__main__':
 d=json.loads((D/'hand_mattes.json').read_text())
 for k,v in d.items():
  if len(sys.argv)<2 or k in sys.argv[1:]:run(int(k),v)
