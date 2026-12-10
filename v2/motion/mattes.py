"""Hand-directed silhouette seeds. A trimap and GrabCut snap polygons to the real art.
Source JPEGs are immutable. Per-silhouette output is only an alpha channel and never changes anatomy.
"""
from pathlib import Path
import sys,json,numpy as np
try:import cv2 as cv
except ImportError:sys.path.insert(0,str(Path(__file__).resolve().parent/'.deps'));import cv2 as cv
cv.setNumThreads(1)
D=Path(__file__).resolve().parents[1];DEST=Path(__file__).resolve().parent/'mattes'
# Points on true prop/foreground shapes in normalized frame coordinates; not bounding ellipses.
SHAPES={
 1:[(0,0),(.28,0),(.50,.24),(.70,.35),(.64,.42),(.48,.45),(.25,.40),(0,.29)],
 2:[(0,0),(.35,0),(.47,.45),(.45,.72),(.36,1),(0,1)],
 3:[(.20,.92),(.01,.76),(.19,.65),(.32,.56),(.36,.49),(.42,.45),(.48,.43),(.56,.43),(.63,.46),(.60,.55),(.48,.62),(.43,.77)],
 4:[(.35,.55),(.70,.56),(.79,.73),(.32,.72)],
 9:[(.00,.41),(.21,.49),(.49,.63),(.67,.57),(.85,.56),(.96,.59),(.98,.63),(.82,.68),(.54,.75),(.22,.87),(0,.88)],
 10:[(.15,.62),(.39,.58),(.43,.49),(.61,.39),(.91,.32),(.96,.37),(.86,.51),(.64,.59),(.50,.60),(.45,.65),(.72,.68),(.84,.77),(.71,.81),(.40,.73),(.14,.91),(.08,.89),(.26,.69)],
 13:[(.86,0),(1,0),(1,.49),(.85,.49),(.54,.45),(.58,.35),(.74,.10)],
 14:[(.03,.40),(.95,.40),(.98,.56),(.94,.62),(.05,.62),(0,.56)],
 15:[(.005,.67),(.09,.55),(.34,.35),(.73,.20),(.78,.20),(.75,.44),(.46,.60),(.20,.73),(.1,.82),(0,.88)],
 17:[(0,.19),(.08,.21),(.16,.35),(.11,.47),(.18,.65),(.21,.78),(.31,1),(0,1)],
 20:[(0,.39),(.41,.40),(.76,.31),(1,.23),(1,.32),(.78,.57),(.68,.63),(0,.53)],
 16:[(.72,0),(1,0),(1,.27),(.90,.25),(.76,.15)],
}
def emit(i):
    inp=D/'visual/frames'/f'A{i:02}.jpg'
    if not inp.exists() or i not in SHAPES:return
    out=DEST/f'A{i:02}.png';out.parent.mkdir(exist_ok=True,parents=True)
    im=cv.imread(str(inp));h,w=im.shape[:2];ww=360;hh=round(h*ww/w);thumb=cv.resize(im,(ww,hh),interpolation=cv.INTER_AREA)
    pts=np.int32([[round(x*(ww-1)),round(y*(hh-1))] for x,y in SHAPES[i]]);base=np.zeros((hh,ww),np.uint8);cv.fillPoly(base,[pts],255)
    er=cv.erode(base,cv.getStructuringElement(cv.MORPH_ELLIPSE,(9,9)));ex=cv.dilate(base,cv.getStructuringElement(cv.MORPH_ELLIPSE,(23,23)))
    trim=np.zeros((hh,ww),np.uint8);trim[ex!=0]=cv.GC_PR_BGD;trim[base!=0]=cv.GC_PR_FGD;trim[er!=0]=cv.GC_FGD
    try:
        cv.grabCut(thumb,trim,None,np.zeros((1,65),float),np.zeros((1,65),float),2,cv.GC_INIT_WITH_MASK)
        result=((trim==cv.GC_FGD)|(trim==cv.GC_PR_FGD)).astype(np.uint8)*255
    except cv.error: result=base
    result=cv.GaussianBlur(cv.resize(result,(w,h),interpolation=cv.INTER_CUBIC),(0,0),1.5)
    cv.imwrite(str(out),result);return str(out)
if __name__=='__main__':
    for n in (map(int,sys.argv[1:]) if len(sys.argv)>1 else sorted(SHAPES)):
        ans=emit(n)
        if ans:print(ans)
