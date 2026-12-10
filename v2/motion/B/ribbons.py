"""Actual film-thickness ribbons built in space, not sprites: path-facing quads, matte edge stripes,
specular filament, UV adhesive diagonal marks; progressive face-order reveal timed to the real camera."""
import bpy, math, numpy as np
from mathutils import Vector
def strip(name, pts,width,mat,start,end,axis='z',stripe=0.,edge=False):
    pts=np.array(pts,float);n=len(pts);tang=np.gradient(pts,axis=0);tang/=np.maximum(np.linalg.norm(tang,axis=1,keepdims=True),1e-9)
    up=np.tile(np.array((0,0,1.) if axis=='z' else (0,1.,0)),(n,1))
    # A vertical tape ribbon wraps a box; width is axial along its surface, not camera-facing.
    up-=np.sum(up*tang,axis=1,keepdims=True)*tang;up/=np.maximum(np.linalg.norm(up,axis=1,keepdims=True),1e-9)
    cs=pts+stripe*up;verts=np.stack([cs-width*.5*up,cs+width*.5*up],axis=1).reshape(-1,3); faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)]
    me=bpy.data.meshes.new(name);me.from_pydata(verts.tolist(),[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(mat)
    mod=o.modifiers.new('directional adhesive drawn from actual spool','BUILD');mod.frame_start=start;mod.frame_duration=max(1,end-start);mod.use_random_order=False
    return o
def curve_tube(name,points,rad,mat):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=2;d.resolution_u=3
 s=d.splines.new('POLY');s.points.add(len(points)-1)
 for p,pt in zip(s.points,points):p.co=(*pt,1)
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(mat);return o
def cmr(pts,n=180):
 p=np.array(pts,float);P=np.vstack((p[0],p,p[-1]));nodes=[]
 for j in range(len(p)-1):
  a,b,c,d=P[j:j+4];nodes.extend([.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3) for t in np.linspace(0,1,max(4,n//(len(p)-1)),endpoint=False)])
 return np.array(nodes+[p[-1]])
def loop(center,extent,turns=3.3,spin=0,vertical=False,n=280,high=0.):
 c=np.array(center);rx,ry,rz=extent;u=np.linspace(0,1,n);a=u*2*np.pi*turns+spin;cp=np.cos(a);sp=np.sin(a)
 # Smooth, rounded rectangle path (superellipse): no material clipping through corners.
 xx=np.sign(cp)*abs(cp)**.34*rx; yy=np.sign(sp)*abs(sp)**.34*ry
 if vertical: pts=np.c_[xx,(u-.5)*2*ry,np.sign(sp)*abs(sp)**.34*rz]
 else: pts=np.c_[xx,yy,(u-.5)*2*rz+high*np.sin(u*math.pi)]
 return pts+c
def tape(name,pts,width,mat,start,end,axis='z'):
 out=strip(name,pts,width,mat['adhesive'],start,end,axis)
 strip(name+' / cream laminated edge',pts,width*.085,mat['trim'],start+.1,end+.1,axis,width*.435)
 strip(name+' / dark contact seam',pts,width*.039,mat['ink'],start+.1,end+.1,axis,-width*.476)
 return out
def tab(name,position,size,mat):
 # Actual folded adhesive end: two slopes and visible underside; hinge crease and embossed grip ribs.
 pos=Vector(position);d=size
 verts=[(-.58,-.38,0),(.52,-.38,0),(.66,-.10,.23),(.74,.21,.31),(-.46,.21,.31),(-.57,-.10,.23),(-.58,-.38,-.035),(.52,-.38,-.035),(.74,.21,.275),(-.46,.21,.275)]
 faces=[(0,1,2,5),(5,2,3,4),(6,9,8,7),(0,6,7,1),(1,7,8,3,2),(3,8,9,4),(4,9,6,0,5)]
 m=bpy.data.meshes.new(name);m.from_pydata([tuple(Vector(v)*d) for v in verts],[],faces);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);o.location=pos;m.materials.append(mat['yellow']);m.materials.append(mat['ink']);m.polygons[2].material_index=1
 b=o.modifiers.new('rolled adhesive edges','BEVEL');b.width=.017*d;b.segments=3
 for q in range(4):
  x=(-.32+q*.19)*d;stroke=curve_tube(name+'/grip',[(x,-.07*d,.251*d),(x+.09*d,.12*d,.306*d)],.008*d,mat['trim']);stroke.parent=o
 return o
