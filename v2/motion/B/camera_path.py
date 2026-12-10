"""A single spatial path through scale-changing sets. Camera and look-at targets are
cubic-Hermite interpolated with a monotonic guard; three-quarter angles keep silhouettes
readable. All 936 actual rendered frames log evaluated location, measured orientation, lens."""
import math
from mathutils import Vector
# (time, target name or world XYZ, camera offset, focal length). Offset is in the same real 3D space.
def design(A,rev=0):
 rows=[
 (0,'tape',(.15,-1.28,.51),38),(1.30,'tape',(-.27,-1.57,.64),38),(2.60,'finger',(-.34,-1.40,.40),34),
 (3.90,'cup',(-.35,-1.41,.59),38),(5.20,'roller',(-.62,-2.55,.91),36),(6.50,'roller',(.27,-1.94,.88),36),
 (7.8,'parcel',(1.2,-3.45,1.77),37),(9.10,'parcel',(-.52,-4.42,1.92),34),
 (9.78,(2.29,.13,1.3),(-.88,-5.15,2.4),34),(10.4,'sock',(-1.1,-3.9,1.63),34),(11.7,'sock',(.54,-3.55,1.09),36),
 (13.,'doorknob',(-.72,-3.06,1.05),36),(14.3,'doorknob',(.46,-2.52,.77),35),
 (15.6,'roomwide',(2.58,-7.35,4.19),32),(16.9,'roomwide',(4.2,-9.2,5.35),32),
 (18.2,'neighbor',(-2.6,-6.15,3.51),34),(19.5,'neighbor',(.36,-5.67,3.43),34),
 (20.8,'shop',(-1.48,-5.29,2.0),34),(22.1,'shop',(.91,-5.51,2.57),34),
 (23.4,'townwide',(.82,-10.7,7.55),32),(24.7,'townwide',(3.13,-12.18,8.36),32),
 (26.,'townwide',(5.25,-13.5,9.25),32),(27.3,'townlabel',(2.42,-6.2,3.86),35),
 (28.6,'townlabel',(1.02,-2.31,1.47),37),(29.9,'townlabel',(-.20,-1.91,1.21),39),(30.50,'townlabel',(-.16,-3.80,1.45),36),(31.2,'townwide',(1.3,-13.50,7.85),33)]
 if rev>=1:
  override={0:('tape',(-.45,-1.47,.57),37),3.90:('cup',(-.01,-1.14,.51),40),5.20:('roller',(1.42,-2.65,1.36),37),6.50:('roller',(.86,-2.28,.97),37),
    7.8:((.53,-.30,1.75),(.71,-3.1,1.62),37),9.10:((.78,.06,1.98),(-.65,-2.88,1.37),36),
    9.78:((4.21,-.31,1.37),(-.56,-3.63,1.47),35),10.4:('sock',(-.44,-2.56,.85),38),11.7:('sock',(.39,-2.01,.81),39),
    18.2:('neighbor',(.91,-4.48,2.35),37),20.8:('shop',(.58,-3.71,1.48),37),22.1:('shop',(-.25,-4.00,1.72),37),
    24.7:('townwide',(2.85,-12.1,8.55),35),26.:('townwide',(4.05,-12.36,8.95),35),
    27.3:('townlabel',(1.55,-3.17,1.95),34),28.6:('townlabel',(.49,-.99,.63),37),29.9:('townlabel',(-.15,-.75,.62),39),30.50:('townlabel',(-.31,-2.58,1.66),35)}
  rows=[(t,*override[t]) if t in override else (t,k,v,l) for t,k,v,l in rows]
  rows.extend([(10.08,(8.18,.04,1.55),(-.52,-3.39,1.36),35),(17.69,(20.08,-.62,2.30),(-.63,-6,2.27),34)]);rows.sort(key=lambda x:x[0])
 if rev>=2:
  tx,ty,tz=A['townlabel']
  pay={27.3:((tx,ty+.08,tz+.02),(.92,-3.1,1.64),37),28.6:((tx-.05,ty,tz+.09),(.51,-.91,.56),37),29.9:((tx-.05,ty-.01,tz+.085),(.40,-.72,.42),42),30.50:((tx-.10,ty+.28,tz+.54),(-.08,-3.25,1.31),37),31.2:((27,-.17,1.18),(1.40,-18.80,6.8),31)}
  rows=[(t,*pay[t]) if t in pay else (t,k,v,l) for t,k,v,l in rows]
 out=[]
 for t,k,v,l in rows:
  p=Vector(A[k] if isinstance(k,str) else k);out.append((t,p,p+Vector(v),l))
 return out
def sample(rows,t,j):
 i=next((i for i in range(len(rows)-1) if t<rows[i+1][0]),len(rows)-2)
 a,b=rows[i],rows[i+1];f=(t-a[0])/(b[0]-a[0]);f=min(1,max(0,f))
 A,B=a[j],b[j];delta=B-A
 if j==3:return A+delta*f
 prev=rows[max(0,i-1)][j];nxt=rows[min(len(rows)-1,i+2)][j]
 def tangent(l,r,d):
  if l.length*r.length<1e-6 or l.dot(r)<=0:return d*.075
  v=(l.normalized()+r.normalized()).normalized();return v*min(l.length,r.length)*.76
 m1=tangent(A-prev,delta,delta);m2=tangent(delta,nxt-B,delta)
 return A*(2*f**3-3*f*f+1)+m1*(f**3-2*f*f+f)+B*(-2*f**3+3*f*f)+m2*(f**3-f*f)
def state(rows,t):
 p=sample(rows,t,1);c=sample(rows,t,2);l=sample(rows,t,3)
 # Camera operator travels even at action extrema, without a global orbit masquerading as character motion.
 ph=t*math.pi*.78;c.x+=.012*math.sin(ph);c.z+=.009*math.cos(ph*.76)
 return c,p,l
