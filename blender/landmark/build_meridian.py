"""The Tidemark Meridian / 달물금. Original model, Blender 4.3, no external asset dependencies.
Usage: blender -b -t 3 -P build_meridian.py -- --out DIRECTORY [--draft] [--view hero|detail]
All dimensions in metres. Geometry is grouped by craft/assembly, with moving parts parented at their bearings.
"""
import bpy, math, os, sys, random, argparse, json, time
from math import sin,cos,pi,tau
from mathutils import Vector, Euler, Matrix, Quaternion, noise
P=argparse.ArgumentParser(); P.add_argument('--out',default='.'); P.add_argument('--draft',action='store_true'); P.add_argument('--scene',action='store_true'); P.add_argument('--view',default='hero',choices=['hero','detail']); P.add_argument('--percent',type=int,default=100); P.add_argument('--samples',type=int,default=24); P.add_argument('--norender',action='store_true'); args=P.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
out=os.path.abspath(args.out); os.makedirs(out,exist_ok=True); rr=random.Random(207725); V=Vector; DEG=pi/180
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.name="달물금 • The Tidemark Meridian"; sc.unit_settings.system='METRIC'
def C(n):
 c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
G=C('01 | Intertidal basalt · irregular shore'); W=C('02 | Water surface · breakers'); B=C('03 | Tide gallery · load-bearing stone'); F=C('04 | Causeway · stairs and ironwork'); R=C('05 | Split meridian · carved limestone'); K=C('06 | Brass movement · bearings, hand and hoops'); L=C('07 | Keeper’s station · fittings'); E=C('08 | People, canvas and wildlife'); D=C('09 | Haze · distant sea stacks'); LC=C('10 | Lighting & cameras')
sc.render.threads_mode='FIXED'; sc.render.threads=3
def col(hex):
 h=hex.lstrip('#'); vals=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals)+(1,)
def mixcol(a,b,t): return tuple((1-t)*x+t*y for x,y in zip(a,b))
def mat(n,color,dark=None,metal=0,rough=.65,tex=2,pits=24,strength=.18,em=0,scalez=1):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=col(color); N=m.node_tree.nodes.new; link=m.node_tree.links.new; p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=col(color);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if em:p.inputs['Emission Color'].default_value=col(color);p.inputs['Emission Strength'].default_value=em
 if dark:
  geom=N('ShaderNodeNewGeometry');vec=geom.outputs['Position'];vm=N('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(1,1,scalez);link(vec,vm.inputs[0]); a=N('ShaderNodeTexNoise');a.inputs['Scale'].default_value=tex;a.inputs['Detail'].default_value=3.6;a.inputs['Roughness'].default_value=.68;link(vm.outputs[0],a.inputs['Vector'])
  ramp=N('ShaderNodeValToRGB'); r=ramp.color_ramp;r.elements[0].position=.20;r.elements[0].color=col(dark);r.elements[1].position=.8;r.elements[1].color=col(color);link(a.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs['Color'],p.inputs['Base Color'])
  if strength>0:
   d=N('ShaderNodeTexNoise');d.inputs['Scale'].default_value=pits;d.inputs['Detail'].default_value=2;link(vm.outputs[0],d.inputs['Vector']);bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=strength;bp.inputs['Distance'].default_value=.035;link(d.outputs['Fac'],bp.inputs['Height']);link(bp.outputs[0],p.inputs['Normal'])
 return m
rock=[mat('Basalt · '+str(i),x,y,rough=.82,tex=1.1,pits=12,strength=.36,scalez=2.7) for i,(x,y) in enumerate([('#47565a','#26333c'),('#485355','#222f39'),('#58636a','#303b46'),('#55605e','#293742'),('#465053','#26333a'),('#626764','#374347')])]
wet=mat('Black algae at spring-tide line','#333e3c','#131e26',rough=.29,tex=2.4,pits=8,strength=.19,scalez=4)
distrock=mat('Fog · distant blue rock','#7e999f','#688790',rough=.98,tex=.24,pits=1,strength=0)
stone=[mat('Shell limestone / lot '+str(i+1),x,y,rough=.77,tex=1.45,pits=31,strength=.22,scalez=1.65) for i,(x,y) in enumerate([('#e0d4b8','#b8ae96'),('#cfc1a3','#a99c87'),('#e8dabe','#bbae90'),('#d0c6ad','#a09581'),('#d6cbb0','#b3a891'),('#ded2b4','#c0b29b')])]
sst=mat('Salt-stained grey podium','#9b9c92','#6d776e',rough=.88,tex=2,pits=21,strength=.26,scalez=2)
plinth=mat('Granite ashlar & mortar','#7a8987','#56605c',rough=.77,tex=2.6,pits=18,strength=.23,scalez=1.6)
floor=[mat('Travertine paving / '+str(i+1),a,b,rough=.66,tex=1.1,pits=20,strength=.22) for i,(a,b) in enumerate([('#c5b9a1','#a39e8e'),('#b2b1a0','#95988d'),('#cabfa9','#aba593'),('#beb9a5','#959e97')])]
verd=mat('Bronze · seawater patina','#547c77','#2d514f',metal=.64,rough=.39,tex=2.2,pits=19,strength=.14,scalez=1.25)
bronze=mat('Bronze · dark oxidised','#877256','#3a392f',metal=.76,rough=.37,tex=1.25,pits=36,strength=.115)
gold=mat('Brass · hand-burnished edge','#d7ac60','#9c723a',metal=.79,rough=.31,tex=1.75,pits=42,strength=.095)
goldlight=mat('Hammered pale brass','#ebce87','#b79150',metal=.74,rough=.29,tex=2.4,pits=30,strength=.1)
wrought=mat('Blackened ironwork','#394345','#1c2a2c',metal=.65,rough=.4,tex=2,pits=18,strength=.1)
slate=mat('Roof panels · sea-green copper','#6d8d80','#3c665d',metal=.59,rough=.46,tex=.9,pits=17,strength=.2)
cinn=mat('Faded vermilion canvas','#d65d44','#9d3b30',rough=.86,tex=3,pits=60,strength=.18)
red=mat('Keeper’s vermilion oilcloth','#e86e40','#bd3a24',rough=.39,tex=4,pits=34,strength=.075)
glass=mat('Ocher lit glass','#ffc777',metal=.12,rough=.22,em=1.05)
glassdark=mat('Sea glass transom','#435e60',metal=.26,rough=.21)
ivory=mat('Tide staff enamel','#e2d8bc',rough=.4)
foam=mat('Sea foam · aerated leading edge','#c2d3c9','#7caba7',rough=.47,tex=7,pits=30,strength=.11)
gull=mat('Blackwing gulls','#394650',rough=.8); cream=mat('Gull white & coat lining','#c9cabe',rough=.8)
pants=mat('Indigo canvas','#303e4b',rough=.78); skin=mat('Warm skin','#bd9279',rough=.62)
class M:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.mats=[];self.sm=[]
 def vert(self,q):self.v.append(tuple(q));return len(self.v)-1
 def face(self,inds,m,s=False):
  if m not in self.mats:self.mats.append(m)
  self.f.append(tuple(inds));self.mi.append(self.mats.index(m));self.sm.append(s)
 def poly(self,pts,m,s=False):self.face([self.vert(p) for p in pts],m,s)
 def obj(self,name,c,be=0,origin=None):
  if not self.f:return
  mv=V(origin) if origin is not None else V((0,0,0)); vs=self.v if origin is None else [tuple(V(v)-mv) for v in self.v];mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],self.f);mesh.materials.clear()
  for m in self.mats:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',self.mi);mesh.polygons.foreach_set('use_smooth',self.sm);mesh.update();o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.location=mv
  if be:
   mod=o.modifiers.new('Crafted arris | bevel','BEVEL');mod.width=be;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.44
   no=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');no.keep_sharp=True;no.weight=45
  return o
def prism(m,lo,hi,ma):
 n=len(lo);i=[m.vert(p) for p in lo];j=[m.vert(p) for p in hi];m.face(i[::-1],ma);m.face(j,ma)
 for a in range(n):b=(a+1)%n;m.face((i[a],i[b],j[b],j[a]),ma)
def box(m,c,sz,ma,az=0):
 x,y,z=c;a,b,d=[v*.5 for v in sz];cs,sn=cos(az),sin(az)
 def q(X,Y,Z):return (x+cs*X-sn*Y,y+sn*X+cs*Y,z+Z)
 prism(m,[q(u,v,-d) for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]],[q(u,v,d) for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]],ma)
def cyl(m,a,b,r,ma,r2=None,n=12,smooth=True):
 a,b=V(a),V(b);w=b-a
 if w.length<1e-7:return
 w.normalize(); u=w.cross(V((0,0,1)) if abs(w.z)<.996 else V((0,1,0))).normalized();v=w.cross(u);r2=r if r2 is None else r2
 lo=[m.vert(a+r*(u*cos(k*tau/n)+v*sin(k*tau/n))) for k in range(n)];hi=[m.vert(b+r2*(u*cos(k*tau/n)+v*sin(k*tau/n))) for k in range(n)];m.face(lo[::-1],ma);m.face(hi,ma)
 for k in range(n):m.face((lo[k],lo[(k+1)%n],hi[(k+1)%n],hi[k]),ma,smooth)
def ell(m,c,rs,ma,seg=20,rings=12):
 c=V(c);rx,ry,rz=rs;bottom=m.vert(c+V((0,0,-rz)));layers=[]
 for j in range(1,rings):
  a=-pi/2+pi*j/rings;layers.append([m.vert(c+V((rx*cos(a)*cos(tau*i/seg),ry*cos(a)*sin(tau*i/seg),rz*sin(a)))) for i in range(seg)])
 top=m.vert(c+V((0,0,rz)))
 for k in range(seg):
  kn=(k+1)%seg;m.face((bottom,layers[0][kn],layers[0][k]),ma,True);m.face((layers[-1][k],layers[-1][kn],top),ma,True)
 for l,l2 in zip(layers,layers[1:]):
  for k in range(seg):kn=(k+1)%seg;m.face((l[k],l[kn],l2[kn],l2[k]),ma,True)
def tube(m,pts,r,ma,n=8,closed=False):
 pts=[V(p) for p in pts];ln=len(pts);rings=[]
 for i,p in enumerate(pts):
  tang=pts[(i+1)%ln]-pts[(i-1)%ln] if closed or 0<i<ln-1 else (pts[1]-pts[0] if i==0 else pts[-1]-pts[-2]);tang.normalize();a=tang.cross(V((0,1,0)) if abs(tang.y)<.87 else V((1,0,0))).normalized();b=tang.cross(a);rings.append([m.vert(p+r*(a*cos(k*tau/n)+b*sin(k*tau/n))) for k in range(n)])
 for j in range(ln if closed else ln-1):
  for k in range(n):m.face((rings[j][k],rings[j][(k+1)%n],rings[(j+1)%ln][(k+1)%n],rings[(j+1)%ln][k]),ma,True)
 if not closed:m.face(rings[0][::-1],ma);m.face(rings[-1],ma)
def arc(m,c,u,v,r,R,a,b,t1,t2,ma,steps=12):
 c,u,v=V(c),V(u).normalized(),V(v).normalized();norm=u.cross(v).normalized();start=[]
 for j in range(steps+1):
  ang=a+(b-a)*j/steps;d=cos(ang)*u+sin(ang)*v;start.append([m.vert(c+d*k+norm*t) for k,t in [(r,t1),(R,t1),(R,t2),(r,t2)]])
 for j in range(steps):
  for k in range(4):kn=(k+1)%4;m.face((start[j][k],start[j+1][k],start[j+1][kn],start[j][kn]),ma)
 m.face(start[0],ma);m.face(start[-1][::-1],ma)
def txt(n,value,c,sz,ma,collection,angle=0):
 d=bpy.data.curves.new(n,'FONT');d.body=value;d.align_x='CENTER';d.align_y='CENTER';d.size=sz;d.extrude=.001;d.materials.append(ma);o=bpy.data.objects.new(n,d);collection.objects.link(o);o.location=c;o.rotation_euler=(Quaternion((0,1,0),angle)@Quaternion((1,0,0),pi/2)).to_euler();return o
def worldpoint(s,q,z,base,ux,uy):return (base[0]+ux[0]*s+uy[0]*q,base[1]+ux[1]*s+uy[1]*q,z)
def extrude_cross(m,profile,q1,q2,ma,mapper):
 # profile in increasing x along underneath contour, then back over upper surface; front winding is correct for +/- sides.
 lo=[mapper(s,q1,z) for s,z in profile];hi=[mapper(s,q2,z) for s,z in profile];prism(m,lo[::-1],hi[::-1],ma)
def archbay(m,dec,mapper,x,half,rad,spring,top,q0,q1,bottom):
 # Fill the spandrels, not the arch opening. A closed underside runs across the full depth of the bay.
 for side in (-1,1):
  x1,x2=sorted([x+side*half,x+side*rad]);extrude_cross(m,[(x1,bottom),(x2,bottom),(x2,top),(x1,top)],q0,q1,sst,mapper)
 for j in range(18):
  a=pi-pi*j/18;b=pi-pi*(j+1)/18;x1=x+rad*cos(a);x2=x+rad*cos(b);z1=spring+rad*sin(a);z2=spring+rad*sin(b);extrude_cross(m,[(x1,z1),(x2,z2),(x2,top),(x1,top)],q0,q1,sst,mapper)
 for front,q,sign in [('A',q0,-1),('B',q1,1)]:
  for j in range(13):
   a=pi*j/13+.0065;b=pi*(j+1)/13-.0065;push=.09 if j!=6 else .17;wid=.19 if j!=6 else .31
   pts=[(x+(rad-.025)*cos(a),spring+(rad-.025)*sin(a)),(x+(rad+wid)*cos(a),spring+(rad+wid)*sin(a)),(x+(rad+wid)*cos(b),spring+(rad+wid)*sin(b)),(x+(rad-.025)*cos(b),spring+(rad-.025)*sin(b))];extrude_cross(dec,pts,q+.025*sign,q+push*sign,rr.choice(stone),mapper)
  for side in (-1,1):
   rows=max(1,round((spring-bottom)/.53));h=(spring-bottom)/rows
   for j in range(rows):
    z=bottom+j*h;w=.21 if j!=rows-1 else .35;xx=x+side*(rad+w*.5)
    extrude_cross(dec,[(xx-w*.5,z+.012),(xx+w*.5,z+.012),(xx+w*.5,z+h-.012),(xx-w*.5,z+h-.012)],q+.02*sign,q+.09*sign,plinth if z<.44 else rr.choice(stone),mapper)
def sail(m,o,d,w,h,ma,phase=0):
 ox,oy,oz=o;dx,dy=d;nx=-dy;ny=dx;rights=[];count=18
 for i in range(count+1):
  t=i/count;fl=(.05*sin(t*12+phase)+.16*sin(t*8+phase))*t+sin(t*pi)*.13;cx=ox+dx*w*t+nx*fl;cy=oy+dy*w*t+ny*fl;z=oz-.14*t+.08*t*sin(t*8+phase);edges=[(cx,cy,z),(cx+nx*.06*t,cy+ny*.06*t,z-h*(1-.82*t**1.3)*(1+.055*sin(20*t)))]
  rights.append([m.vert(p) for p in edges])
 for q1,q2 in zip(rights,rights[1:]):m.face((q1[0],q1[1],q2[1],q2[0]),ma,True)
# ── I. Geological site & ocean ─────────────────────────────────────────────────
def swell(x,y):
 return .095*sin(.55*x+.63*y+.46*sin(y*.31))+.040*sin(.72*x-.36*y+1.2)+.024*sin(1.50*y+.62*x)+.013*sin(2.28*y-1.05*x)+.008*sin(3.8*y+.9*x)
watermat=bpy.data.materials.new('Ocean · green deepwater with crossing capillary waves');watermat.use_nodes=True; nt=watermat.node_tree;N=nt.nodes.new;link=nt.links.new;p=nt.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.24;p.inputs['Metallic'].default_value=.12;p.inputs['IOR'].default_value=1.333;p.inputs['Coat Weight'].default_value=.24;p.inputs['Coat Roughness'].default_value=.16
gp=N('ShaderNodeNewGeometry').outputs['Position'];vm=N('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(1,2.12,1.0);link(gp,vm.inputs[0]);a=N('ShaderNodeTexNoise');a.inputs['Scale'].default_value=.13;a.inputs['Detail'].default_value=3;link(gp,a.inputs['Vector']);rp=N('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.24;rp.color_ramp.elements[0].color=col('#174251');rp.color_ramp.elements[1].position=.79;rp.color_ramp.elements[1].color=col('#548986');link(a.outputs['Fac'],rp.inputs[0]);link(rp.outputs[0],p.inputs['Base Color'])
a=N('ShaderNodeTexNoise');a.inputs['Scale'].default_value=2.9;a.inputs['Detail'].default_value=3;a.inputs['Roughness'].default_value=.59;link(vm.outputs[0],a.inputs['Vector']);bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=.24;bp.inputs['Distance'].default_value=.064;link(a.outputs['Fac'],bp.inputs['Height']);link(bp.outputs['Normal'],p.inputs['Normal'])
sea=M();n=168;xs=[-72+144*i/n for i in range(n+1)];ys=[-68+145*i/n for i in range(n+1)]
for y in ys:
 for x in xs:sea.vert((x,y,swell(x,y)))
for j in range(n):
 for i in range(n):
  q=j*(n+1)+i;sea.face((q,q+1,q+n+2,q+n+1),watermat,True)
sea.obj('01 | Swell · hand-shaped crossing wave trains',W)
far=M();box(far,(0,120,-.31),(2200,2000,.12),watermat);far.obj('02 | Far tide to horizon',W)
def rockpile(label,center,rad,h,low=-1.25,far=False,clasts=True,seed=0):
 # Eroded basalt mantle with persistent stratification and coherent facies. Rounded scale and narrow hard joints coexist.
 rng=random.Random(976+seed);cx,cy=center;rx,ry=rad;m=M();columns=M();nn=37 if not far else 35;ph=[rng.uniform(0,tau) for _ in range(7)]
 ab=[i*tau/nn+rng.uniform(-.019,.019) for i in range(nn)]
 shape=[1+.09*sin(3*a+ph[0])+.074*sin(5*a+ph[1])+.033*sin(8*a+ph[2])+.014*sin(13*a+ph[3]) for a in ab]
 tops=[1+.112*sin(a*2+ph[4])+.06*sin(a*4+ph[3])+.05*sin(a*7+ph[6]) for a in ab]
 levels=[(0,1.02),(.12,1.07),(.21,1.06),(.34,1.016),(.47,1.025),(.58,.977),(.73,.937),(.84,.887),(.92,.819),(.972,.735),(1.0,.56),(1.026,.32)]
 rings=[]; stable=rng.choice(rock[1:4])
 for j,(zf,scal) in enumerate(levels):
  ring=[]
  for i in range(nn):
   a=ab[i]; aa=a+.054*sin(a*3+ph[4]+zf*2.2)*zf;rrad=shape[i]*scal+.023*sin(a*7+ph[2]+zf*4)+.013*sin(a*13+ph[5]+zf*7);zz=low+(h-low)*zf*(1+(tops[i]-1)*(0.25+.75*zf))+.024*sin(aa*11+j*.4);shift=(.46*zf if not far else .27*zf)
   ring.append(m.vert((cx+rx*rrad*cos(aa)+shift,cy+ry*rrad*sin(aa)-.15*zf,zz)))
  rings.append(ring)
 for j in range(len(rings)-1):
  for i in range(nn):
   k=(i+1)%nn;ma=distrock if far else (wet if j<2 else stable);m.face((rings[j][i],rings[j][k],rings[j+1][k],rings[j+1][i]),ma,True)
 top=m.vert((cx+.44,cy-.12,low+1.036*(h-low)))
 for i in range(nn):m.face((rings[-1][i],rings[-1][(i+1)%nn],top),distrock if far else stable,True)
 body=m.obj(label+' · eroded mantle',D if far else G)
 if not far:
  sub=body.modifiers.new('Abraded ledges','SUBSURF');sub.levels=1;sub.render_levels=1
  te=bpy.data.textures.get('Sea-hewn basalt | micro fracture') or bpy.data.textures.new('Sea-hewn basalt | micro fracture','CLOUDS');te.noise_scale=.42;te.noise_depth=2;dis=body.modifiers.new('Windcut surface','DISPLACE');dis.texture=te;dis.texture_coords='GLOBAL';dis.strength=.19*min(1,rx/1.7);dis.mid_level=.49
 if clasts and not far:
  phase=ph[0];num=int((rx+ry)*7)
  for i in range(num):
   a=tau*i/num+rng.uniform(-.015,.015);dx,dy=cos(a),sin(a);bank=1+.08*sin(3*a+ph[0])+.07*sin(5*a+ph[1]);v=rng.uniform(.94,1.12)
   ax=cx+rx*bank*dx*v;ay=cy+ry*bank*dy*v;ww=rng.uniform(.17,.42)*min(1,max(.55,rx/2));zt=low+(h-low)*(.56+.31*(.5+.5*sin(a*3+phase))+.10*rng.random())+.13*dx;bot=low;angs=[a+tau*k/6+rng.uniform(-.09,.09) for k in range(6)]
   lo=[(ax+ww*cos(b),ay+.83*ww*sin(b),bot) for b in angs];mid=[(ax+.074+ww*.96*cos(b),ay+ww*.79*sin(b),.19+rng.uniform(-.05,.05)) for b in angs];hi=[(ax+.18+ww*.91*cos(b),ay-.08+ww*.78*sin(b),zt+rng.uniform(-.085,.085)) for b in angs];prism(columns,lo,mid,wet);prism(columns,mid,hi,rng.choice(rock))
  columns.obj(label+' · hexagonal jointing',G,.025)
 return (cx,cy,rx,ry)
islands=[]
for it in [
 ('Main bed · west shoulder',(-8.1,.75),(3.35,5.0),2.8),('Main bed · east scarp',(8.6,1.95),(4.6,5.2),3.4),
 ('Causeway island · inland',(-13.9,-14.1),(2.0,2.9),1.45),('Cape, foreground left',(-21.5,-20.5),(4.95,4.4),2.28),
 ('Flat skerry I',(12,-7.3),(2.5,1.20),.75),('Flat skerry II',(15.8,-7.8),(1.1,.83),.43),
 ('Tide pool rock',(-3.9,-9.1),(.91,.50),.22),('Visitors’ skerry',(-16.1,3.9),(2.6,1.7),.95),
 ('Outer headland',(19,7.3),(5.2,2.3),2.6),('Basalt horizon ledge',(-28,12),(5.1,2.8),2.2)]:
 islands.append(rockpile(*it,seed=len(islands)*9))
for j,(x,y,r1,r2,h) in enumerate([(-50,29,5,2.4,4),(-62,33,13,4.3,5),(-42,49,8,3.1,2.5),(45,28,6,2,2.8),(57,33,11,3.2,4.8),(67,38,6,2,2),(14,68,9,2.5,2.2),(3,80,14,3,2.5),(-19,77,7,2,1.9)]):rockpile('Silhouette %02d | atmospheric headland'%j,(x,y),(r1,r2),h,far=True,clasts=False,seed=310+j)
crests=M()
def foamline(cx,cy,rx,ry,a,b,width,offset,phase):
 layer=[];steps=max(9,int(abs(b-a)*14))
 for i in range(steps+1):
  t=i/steps;ang=a+(b-a)*t;wig=1+.055*sin(ang*8+phase)+.035*sin(ang*18+phase*.43);x=cx+rx*wig*cos(ang);y=cy+ry*wig*sin(ang);w=width*(sin(pi*t)**.56)*(.57+.43*(.5+.5*sin(t*22+phase)));layer.append([crests.vert((x+cos(ang)*o,y+sin(ang)*o,swell(x+cos(ang)*o,y+sin(ang)*o)+offset)) for o in (0,w)])
 for i in range(steps):crests.face((layer[i][0],layer[i][1],layer[i+1][1],layer[i+1][0]),foam)
for x,y,rx,ry in islands:
 for j in range(7):
  a=rr.uniform(-pi,pi);b=a+rr.uniform(.21,1.03);v=rr.uniform(1.05,1.27);foamline(x,y,rx*v+.28,ry*v+.28,a,b,rr.uniform(.035,.14),.12,rr.random()*tau)
crests.obj('03 | Broken foam traces around skerries',W)
# ── II. Gallery on real open arches and diagonal climb ──────────────────────────
m=M();details=M();clad=M();trim=M()
map0=lambda s,q,z:(s,q,z)
for j in range(5):
 x=(j-2)*3.6;archbay(m,details,map0,x,1.8,1.32,1.40,4.26,-2.65,2.62,-1.45)
 for side in (-1,1):
  y=side*2.682
  for ro in range(2):
   for k in range(4):box(clad,(x+(k-1.5)*.89+(-.07 if ro else 0),y,3.55+ro*.38),(.865,.068,.355),rr.choice(stone if ro else floor))
  for z,sz,ma in [(4.0,.14,plinth),(4.17,.21,rr.choice(stone)),(4.35,.12,stone[0])]:box(trim,(x,side*2.69,z),(3.58,.27,sz),ma)
box(m,(0,0,4.38),(18.6,6.05,.34),stone[3]);box(trim,(0,0,4.60),(18.8,6.20,.15),stone[1]);m.obj('01 | Five tidal sluices · arch barrel & walls',B);details.obj('02 | Handcut voussoirs, keystones and jambs',B,.017);clad.obj('03 | Projecting ashlar bands',B,.016);trim.obj('04 | Water table mouldings and cornice',B,.026)
deck=M()
for j in range(7):
 for i in range(15):
  x=-8.73+i*1.24+(.32 if j%2 else 0)
  if abs(x)>.0 and x>9.34:continue
  box(deck,(x,-2.69+j*.89,4.697+rr.uniform(-.006,.006)),(1.223,.873,.072),rr.choice(floor))
deck.obj('05 | Individually laid travertine slabs',B,.012)
def railing(m,points,paired=True):
 for a,b in zip(points,points[1:]):
  a,b=V(a),V(b);k=max(1,round((b-a).length/1.45))
  for i in range(k+1):
   f=i/k;p=a.lerp(b,f);cyl(m,p,p+V((0,0,.77)),.036,wrought,n=8);cyl(m,p+V((0,0,.75)),p+V((0,0,.81)),.053,gold,n=8)
  cyl(m,a+V((0,0,.8)),b+V((0,0,.8)),.036,gold if paired else wrought,n=8);cyl(m,a+V((0,0,.48)),b+V((0,0,.48)),.018,wrought,n=6)
rails=M()
for a,b in [((-9.1,-2.93,4.73),(-7.4,-2.93,4.73)),((-4.1,-2.93,4.73),(9.1,-2.93,4.73)),((9.1,-2.93,4.73),(9.1,2.94,4.73)),((-9.1,2.94,4.73),(9.1,2.94,4.73)),((-9.1,-2.93,4.73),(-9.1,2.94,4.73))]:railing(rails,[a,b])
rails.obj('06 | Two-rail brass promenade',B)
# Long diagonal pedestrian aqueduct; top rails climb with the stairs.
p0=V((-21.1,-19.3,0));p1=V((-5.7,-2.82,0));U=(p1-p0).normalized();A=V((-U.y,U.x,0));L0=(p1-p0).length; az=math.atan2(U.y,U.x)
def wp(s,q,z):return tuple(p0+U*s+A*q+V((0,0,z)))
def deckz(s):return 2.78+(4.74-2.78)*(s/L0)
mm=M();md=M();stones=M();ra=M();win=M();nb=6;bw=L0/nb
for j in range(nb):
 x=bw*(j+.5);top=deckz(x)-.26;sp=top-1.85;archbay(mm,md,wp,x,bw*.5,1.36,sp,top,-.98,.98,-1.25)
 for f0 in [-1,1]:box(stones,wp(x,f0*.98,top-.13),(bw-.021,.18,.14),plinth,az)
steps=35;dl=L0/steps
for j in range(steps):
 s=(j+.5)*dl;z=deckz(s)
 box(stones,wp(s,0,z-.135),(dl+.003,2.24,.27),rr.choice(stone),az)
 for side in (-1,1):box(stones,wp(s,side*1.1,z+.047),(dl-.006,.15,.105),sst,az)
for side in (-1,1):
 railing(ra,[wp(0,side*1.08,deckz(0)+.098),wp(L0,side*1.08,deckz(L0)+.098)])
mm.obj('01 | Six-span diagonal pilgrimage causeway',F);md.obj('02 | Bridge arch frames · springing to keystone',F,.013);stones.obj('03 | Thirty-five broad risers · individual treads',F,.015);ra.obj('04 | Sloping handrail, cap nuts & stanchions',F)
# ── III. Cut-stone bearing towers and split observatory ring ─────────────────────
center=V((0,.16,12.14));PX=V((1,0,0));PZ=V((0,0,1));PY=V((0,1,0));basez=4.73
towers=M();bands=M();dressed=M();hyd=M()
for side in (-1,1):
 for q in [-.14,1.33]:
  def at(x,z):return (x*side,z)
  prof=[at(4.32,4.73),at(7.74,4.73),at(7.05,7.12),at(6.64,9.74),at(6.42,12.43),at(5.32,12.43),at(5.24,10.1),at(4.95,8.44)]
  extrude_cross(towers,prof,q-.47,q+.47,stone[3] if q>0 else stone[2],map0)
 for z,w,x in [(4.98,3.62,6.04),(5.32,3.35,6.02),(6.17,3.09,6.0),(8.75,1.86,6.05),(11.34,1.42,5.96),(12.2,1.53,5.98)]:
  box(bands,(side*x,.56,z),(w,2.68,.19 if z>6 else .24),rr.choice(stone))
 for j in range(9):
  z=5.60+j*.58;xf=5.04+.08*j;box(dressed,(side*xf,-.645,z),(.22,.07,.34),rr.choice(floor))
 # Riveted iron cleats and lifting chains attach the side hubs to the bearing towers.
 for j in range(6):
  x=side*(5.6+j*.15);cyl(hyd,(x,-.83,11.86),(x,-.95,11.86),.035,gold,n=8)
for z,w,d,ma in [(4.80,5.2,2.5,floor[2]),(5.0,4.45,2.24,stone[1]),(5.18,3.6,1.82,stone[2])]:box(bands,(0,.28,z),(w,d,.20),ma)
towers.obj('01 | Twin tapered shear buttresses',R,.075);bands.obj('02 | Tower collars, plinth and base mouldings',R,.032);dressed.obj('03 | Chisel courses at front joints',R,.025)
wheel=M();edge=M();joint=M();dial=M();narc=64
# Cut at 146 degrees: bronze maintenance stitches visibly span the gap.
for j in range(narc):
 a=tau*j/narc+.0027;b=tau*(j+1)/narc-.0027;deg=(j+.5)*360/narc
 if 130<deg<150:continue
 arc(wheel,center,PX,PZ,6.49,7.20,a,b,-.53,.56,rr.choice(stone),3)
 arc(edge,center,PX,PZ,6.40,6.57,a,b,.52,.69,stone[0 if j%3 else 2],3);arc(edge,center,PX,PZ,7.12,7.27,a,b,.49,.64,stone[0 if j%5 else 1],3)
 # Stone-to-metal joint cover plates every fourth radial cut.
 if j%4==0:
  arc(joint,center,PX,PZ,6.53,7.1,a+.005,a+.017,.562,.58,bronze,1)
for r0,R0,d0,d1,ma in [(6.37,6.48,.64,.72,bronze),(6.31,6.38,.67,.75,goldlight),(6.8,6.83,.56,.586,gold),(7.29,7.36,-.17,.20,bronze),(6.46,6.55,-.68,-.52,bronze)]:
 arc(dial,center,PX,PZ,r0,R0,0,tau,d0,d1,ma,176)
for j in range(144):
 a=tau*j/144;s=sin(a);c=cos(a);major=j%6==0;rr0=6.61 if major else 6.83 if j%3==0 else 6.95;rr1=7.055 if not major else 7.074
 if 130<j*360/144<150:continue
 arc(dial,center,PX,PZ,rr0,rr1,a-.0031*(1.45 if major else 1),a+.0031*(1.45 if major else 1),.568,.598,gold if major else bronze,1)
 if major and j%12==0:
  q=center+(PX*c+PZ*s)*6.69;cyl(dial,q+V((0,-.55,0)),q+V((0,-.602,0)),.057,bronze,n=12)
for j in range(4):
 a=(130.6+j*5.1)*DEG
 for r in (6.6,7.0):q=center+(PX*cos(a)+PZ*sin(a))*r;cyl(joint,q+PY*.52,q-PY*.71,.06,gold,n=12)
for r in (6.62,7.01):arc(joint,center,PX,PZ,r-.025,r+.028,127*DEG,152.5*DEG,-.12,.21,verd,17)
wheel.obj('04 | Stereotomy · 60 individual arc stones with service notch',R,.026);edge.obj('05 | Raised stone beads · inner and outer arris',R,.016);joint.obj('06 | Exposed joint stitches & bronze cramps',R,.009);dial.obj('07 | Engraved 24-hour tidal graduation',R,.006)
for s,label in [(-1,'WEST'),(1,'EAST')]:
 j=0 if s>0 else pi
 for r,dy,ma in [(.53,1.28,verd),(.42,1.39,gold),(.31,1.45,bronze),(.18,1.50,goldlight)]:
  q=center+PX*(s*5.99);cyl(hyd,q-PY*(dy-.19),q-PY*dy,r,ma,n=36)
 for i in range(8):
  q=center+PX*(s*5.99+.345*cos(tau*i/8))+PZ*(.345*sin(tau*i/8));cyl(hyd,q-PY*1.39,q-PY*1.44,.045,gold,n=6)
hyd.obj('01 | Eight-bolt sea bearings and clamps',K,.009)
# Inner astronomical ring assembly. Distinct tilt axes, visible gaps, paired flanges & machined teeth.
gimb=M();trim2=M();brace=M()
def hoop(c,u,v,rad,width,depth,ma,edgeM):
 u=V(u).normalized();v=(V(v)-u*u.dot(V(v))).normalized()
 arc(gimb,c,u,v,rad-width/2,rad+width/2,0,tau,-depth/2,depth/2,ma,152)
 for side in [-1,1]:arc(trim2,c,u,v,rad+width*.13,rad+width*.45,0,tau,side*depth*.50,side*depth*.50+.025,edgeM,152)
 return u,v
c0=center+PY*.38
u1,v1=hoop(c0,(.87,.37,.31),(-.18,-.36,.93),5.78,.27,.27,verd,gold)
u2,v2=hoop(c0,(.99,-.07,-.15),(.12,.88,.46),5.44,.34,.25,bronze,goldlight)
u3,v3=hoop(c0,(.78,-.29,.55),(-.42,-.89,.12),4.88,.105,.13,gold,bronze)
for u,v,ra,dep in [(u1,v1,5.78,.27),(u2,v2,5.44,.25)]:
 normal=u.cross(v)
 for j in range(72):
  a=tau*j/72;w=.04 if j%6 else .102;ofs=(c0+(cos(a)*u+sin(a)*v)*(ra+.16));cyl(trim2,ofs-normal*.117,ofs+normal*(.12+w),.028 if j%6 else .044,goldlight,n=8)
for side in (-1,1):
 e1=center+PX*(side*6.0);e2=c0+u1*(side*5.72);cyl(brace,e1,e2,.11,bronze,n=12);ell(brace,e2,(.20,.20,.20),gold,16,8)
gimb.obj('02 | Three independent declination hoops',K,.019,center);trim2.obj('03 | Gilt hoop edges & 144 projecting dial stops',K,.009,center);brace.obj('04 | Hoop trunnions and cross-pins',K,.016,center)
# Animated tidal hand and enamelled moon bushing, with a three-point suspension below it.
needle=M(); piv=center-PY*1.02
def hd(r,off,ang=47):
 a=ang*DEG;return piv+V((cos(a)*r-sin(a)*off,0,sin(a)*r+cos(a)*off))
def handplate(poly,shift,depth,ma):prism(needle,[hd(r,w)+PY*shift for r,w in poly],[hd(r,w)+PY*(shift-depth) for r,w in poly],ma)
handplate([(-2.21,-.17),(-.30,-.095),(4.94,-.105),(5.92,0),(4.94,.105),(-.30,.095),(-2.21,.17)],0,.16,gold)
for side in (-1,1):
 cyl(needle,hd(.35,.08*side),hd(4.15,.41*side),.055,bronze,n=8);cyl(needle,hd(4.15,.41*side),hd(5.74,0),.048,goldlight,n=8)
arc(needle,hd(-2.14,0),PX,PZ,.23,.38,0,tau,.09,.22,bronze,40)
for r,dep,ma in [(.73,.29,verd),(.58,.40,goldlight),(.45,.46,bronze)]:cyl(needle,piv-PY*(dep-.17),piv-PY*dep,r,ma,n=40)
q=piv-PY*.46;ell(needle,q,(.35,.20,.35),goldlight,28,14)
hand=needle.obj('05 | TIDE INDEX ▸ animated native bearing',K,.011,piv);hand.rotation_euler[1]=-.04;hand.keyframe_insert(data_path='rotation_euler',frame=1,index=1);hand.rotation_euler[1]=-.36;hand.keyframe_insert(data_path='rotation_euler',frame=180,index=1);hand.rotation_euler[1]=-.04;hand.keyframe_insert(data_path='rotation_euler',frame=360,index=1)
sus=M()
for ang in (217,321,90):
 q=c0+6.40*(cos(ang*DEG)*PX+sin(ang*DEG)*PZ);cyl(sus,q,c0,.053,bronze,n=8)
cyl(sus,c0+PY*.36,piv,.20,verd,n=24);sus.obj('06 | Three-point suspension for centre spindle',K,.012)
# ── IV. Keeper’s booth, scale, navigational furniture ──────────────────────────
cab=M();ro=M();metal=M();detail=M();windows=M();lightbox=M()
def footprint(cx,cy,w,d,cut):
 return [(cx+x,cy+y) for x,y in [(-w/2+cut,-d/2),(w/2-cut,-d/2),(w/2,-d/2+cut),(w/2,d/2-cut),(w/2-cut,d/2),(-w/2+cut,d/2),(-w/2,d/2-cut),(-w/2,-d/2+cut)]]
bx,by=8.12,1.95
def octslab(m,x,y,w,d,z,z2,ma,cut=.3,tw=None,td=None):
 lo=footprint(x,y,w,d,cut);hi=footprint(x,y,tw or w,td or d,cut);prism(m,[(a,b,z) for a,b in lo],[(a,b,z2) for a,b in hi],ma)
for w,d,z,z2,ma in [(3.05,2.02,4.73,4.99,stone[2]),(2.86,1.83,4.99,6.39,stone[3]),(2.93,1.92,6.39,6.57,bronze),(2.84,1.88,6.57,7.33,glassdark),(3.39,2.43,7.31,7.43,stone[2]),(3.58,2.64,7.42,7.49,gold)]:octslab(cab,bx,by,w,d,z,z2,ma)
octslab(ro,bx,by,3.72,2.77,7.49,8.02,slate,.32,2.06,1.1);octslab(ro,bx,by,2.12,1.15,8.02,8.14,verd,.18)
for i in range(9):
 x=bx-1.12+i*.28;box(metal,(x,by-.96,6.96),(.052,.072,.8),gold if i%3==0 else verd);cyl(metal,(x,by-1.27,7.49),(bx+(x-bx)*.63,by-.52,8.04),.018,gold,n=6)
for side in [-1,1]:
 x=bx+side*1.435
 for i in range(5):box(metal,(x,by-.59+i*.29,6.95),(.069,.052,.79),verd)
# door with panels, bollards, sweep of copper runs and roof vent.
box(detail,(bx,by-.935,5.66),(.94,.09,1.35),wrought);box(detail,(bx,by-1.001,5.67),(.78,.06,1.22),verd)
for z in [5.41,5.82]:box(detail,(bx,by-1.043,z),(.59,.022,.26),bronze)
ell(detail,(bx+.27,by-1.08,5.69),(.044,.027,.044),goldlight,10,6)
for i in range(4):box(lightbox,(bx-.99+i*.18,by-.966,6.96),(.109,.028,.53),glass if i in [1,2] else glassdark)
for r,z,h,ma in [(.13,8.13,.61,verd),(.16,8.70,.12,gold),(.12,8.82,.2,bronze),(.21,8.98,.09,slate)]:cyl(metal,(bx+.56,by,z),(bx+.56,by,z+h),r,ma,n=18)
for side in [-1,1]:
 points=[(side*5.31,-1.19,8.19),(side*5.31,-1.19,6.0),(side*5.15,-1.19,5.6),(side*5.15,-1.19,4.78)];tube(metal,points,.075,verd)
 for z in [6.42,7.19,7.97]:cyl(metal,(side*5.31,-1.19,z-.044),(side*5.31,-1.19,z+.044),.10,gold,n=14)
# Large readable staff at water level; hand-set native Roman hour numerals on wheel.
for x in [2.16]:
 box(detail,(x,-2.735,1.95),(.23,.08,4.30),ivory)
 for k in range(27):box(detail,(x+(.043 if k%3 else .025),-2.79,.06+.145*k),(.10 if k%3 else .18,.03,.032 if k%3 else .054),cinn if k%6<3 else wrought)
for ang,t in [(90,'XII'),(60,'II'),(30,'IIII'),(0,'VI'),(-30,'VIII'),(-60,'X'),(-90,'XII'),(-120,'II'),(-150,'IIII'),(180,'VI'),(150,'VIII'),(120,'X')]:
 a=DEG*ang;pt=center+6.76*(PX*cos(a)+PZ*sin(a))-PY*.61;txt('Hour cartouche '+str(ang),t,pt,.19,bronze,R,pi/2-a)
# Exposed ladder in western buttress, guide hoops, inspection platform.
lx=-6.12;ly=-1.10;z1,z2=4.73,11.45
for x in [lx-.24,lx+.24]:cyl(metal,(x,ly,z1),(x,ly,z2),.041,wrought,n=10)
for i in range(22):z=z1+.14+i*.31;cyl(metal,(lx-.24,ly,z),(lx+.24,ly,z),.024,gold,n=8)
for z in [6.47,7.71,8.95,10.19]:pts=[(lx+.36*cos(k*pi/18),ly-.025-.38*sin(k*pi/18),z) for k in range(19)];tube(metal,pts,.025,wrought)
for v in [.25,.5,.75]:a=pi*v;cyl(metal,(lx+.36*cos(a),ly-.025-.38*sin(a),6.47),(lx+.36*cos(a),ly-.025-.38*sin(a),10.19),.016,wrought,n=6)
# Storm flag with real folds and a safety ladder adds a single deep red accent.
flag=M();fs=(7.90,-1.42,4.73);cyl(metal,fs,(fs[0],fs[1],10.37),.087,bronze,.042,n=12);ell(metal,(fs[0],fs[1],10.38),(.09,.09,.12),goldlight,12,8)
sail(flag,(fs[0],fs[1],10.16),(.95,-.29),2.42,.64,cinn,.51);sail(flag,(fs[0],fs[1],9.57),(.92,-.39),1.81,.29,ivory,1.37)
# Lamps hold warm glass rods and protective bronze cages.
for x,y,z in [wp(3,1.08,deckz(3)),wp(L0*.59,-1.08,deckz(L0*.59)),(-2.29,-2.67,4.73),(5.09,-2.67,4.73)]:
 cyl(metal,(x,y,z),(x,y,z+1.23),.052,verd,n=10);cyl(metal,(x,y,z+1.14),(x,y,z+1.25),.12,bronze,n=12);cyl(lightbox,(x,y,z+1.25),(x,y,z+1.55),.082,glass,n=14);cyl(metal,(x,y,z+1.54),(x,y,z+1.61),.13,gold,n=12)
 for a in [0,2.094,4.188]:cyl(metal,(x+.098*cos(a),y+.098*sin(a),z+1.24),(x+.098*cos(a),y+.098*sin(a),z+1.55),.012,wrought,n=6)
cab.obj('01 | Octagonal keeper’s instrument room',L,.026);ro.obj('02 | Folded copper storm roof',L,.018);metal.obj('03 | Ladder cage, conduits, lanterns and roof seams',L,.006);detail.obj('04 | Bronzed hatch and spring-tide staff',L,.008);lightbox.obj('05 | Warm interior & promenade lights',L);flag.obj('01 | Cut swallow pennants · wind from west',E)
def person(label,xyz,height,rotation,coat,mood):
 # Full height silhouettes with brim, collar, raincoat folds, boots and hand shapes; no external characters.
 m=M();cx,cy,cz=xyz;k=height/1.75;sn=sin(rotation);cs=cos(rotation)
 def p(x,y,z):return V((cx+k*(x*cs-y*sn),cy+k*(x*sn+y*cs),cz+k*z))
 def segment(a,b,r,ma,r2=None):cyl(m,p(*a),p(*b),r*k,ma,(r2 if r2 is not None else r)*k,n=12)
 for ss in [-1,1]:
  dx=ss*.101;gy=ss*.11 if mood else 0
  ell(m,p(dx,gy-.06,.095),(.09*k,.137*k,.09*k),wrought,14,8);segment((dx,gy,.13),(ss*.086,gy*.43,.55),.063,pants,.081);segment((ss*.086,gy*.43,.55),(ss*.066,0,.85),.081,pants,.108)
 # Frustum of raincoat, irregular hem, shoulders and bent elbow for looking at the tide.
 N=16;layers=[]
 for z,rx,ry in [(.65,.247,.17),(.86,.196,.139),(1.09,.173,.126),(1.35,.23,.144),(1.405,.135,.12)]:
  l=[]
  for i in range(N):
   a=i*tau/N;r1=1+(.09 if z<.7 else .025)*sin(5*a+.3);l.append(m.vert(p(rx*r1*cos(a),ry*r1*sin(a),z+(.012*sin(5*a) if z<.7 else 0))))
  layers.append(l)
 for l,rn in zip(layers,layers[1:]):
  for i in range(N):m.face((l[i],l[(i+1)%N],rn[(i+1)%N],rn[i]),coat,True)
 m.face(layers[0][::-1],coat);m.face(layers[-1],coat)
 for side in [-1,1]:
  if mood and side==1:el=(.27,-.15,1.14);hand0=(.21,-.26,1.25)
  else:el=(side*.259,side*.035,1.12);hand0=(side*.234,-.08,.89)
  segment((side*.172,0,1.32),el,.092,coat,.079);segment(el,hand0,.079,coat,.059);ell(m,p(*hand0),(.055*k,.051*k,.069*k),skin,12,8)
 ell(m,p(0,0,1.525),(.115*k,.102*k,.145*k),skin,20,12);ell(m,p(0,-.006,1.633),(.157*k,.145*k,.052*k),coat,20,9);ell(m,p(0,.002,1.655),(.112*k,.108*k,.086*k),coat,18,10);segment((0,0,1.39),(0,0,1.44),.114,cream);m.obj(label,E)
person('02 | Surveyor in vermilion · 1.73 m',(-2.81,-2.40,4.744),1.73,.49,red,1);person('03 | Returning keeper · 1.69 m',wp(L0*.60,.2,deckz(L0*.60)+.015),1.69,-.84,verd,1)
birds=M()
for j,(x,y,z,scale,bend) in enumerate([(-8,8.1,16.5,.68,.19),(-8.84,7.4,16.10,.50,-.09),(10.8,8.3,15.0,.68,.12),(11.7,10.8,15.36,.55,-.05),(13.2,12.1,15.18,.43,.10)]):
 ell(birds,(x,y,z),(.09*scale,.24*scale,.07*scale),cream,10,6)
 for ss in [-1,1]:
  pts=[(x,y-.17*scale,z),(x+ss*.44*scale,y-.07*scale,z+bend*scale),(x+ss*.91*scale,y+.20*scale,z+.05*scale),(x+ss*.46*scale,y+.13*scale,z+.012*scale),(x,y+.13*scale,z)]
  birds.poly(pts,cream);birds.poly([pts[1],pts[2],pts[3]],gull)
birds.obj('04 | Five blackwing gulls over the strait',E)
# ── Provenance: second art-direction pass after examining the camera proof. ──
# Mist is depth-based, not a flat composited backdrop. It lets the sea meet the sky seamlessly.
def marine_haze(material,start,end,tone,intensity):
 nt=material.node_tree;N=nt.nodes.new;link=nt.links.new;o=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL');source=o.inputs['Surface'].links[0].from_socket
 camd=N('ShaderNodeCameraData');mrange=N('ShaderNodeMapRange');mrange.inputs['From Min'].default_value=start;mrange.inputs['From Max'].default_value=end;mrange.inputs['To Min'].default_value=0;mrange.inputs['To Max'].default_value=intensity;mrange.clamp=True
 link(camd.outputs['View Distance'],mrange.inputs[0]);emi=N('ShaderNodeEmission');emi.inputs['Color'].default_value=col(tone);emi.inputs['Strength'].default_value=.8
 mixsh=N('ShaderNodeMixShader');link(mrange.outputs[0],mixsh.inputs[0]);link(source,mixsh.inputs[1]);link(emi.outputs[0],mixsh.inputs[2]);link(mixsh.outputs[0],o.inputs['Surface'])
marine_haze(watermat,63,295,'#e4cfb6',.99);marine_haze(distrock,69,165,'#d8c8b6',.70)
# Saline staining and greens grow in a thin irregular band on the walls and the shore.
for mm in [sst,plinth]+rock:
 nt=mm.node_tree;N=nt.nodes.new;link=nt.links.new;p=nt.nodes.get('Principled BSDF');old=p.inputs['Base Color'].links[0].from_socket;gg=N('ShaderNodeNewGeometry');sp=N('ShaderNodeSeparateXYZ');link(gg.outputs['Position'],sp.inputs[0]);nn=N('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=2.8;nn.inputs['Detail'].default_value=3;link(gg.outputs['Position'],nn.inputs['Vector']);ma=N('ShaderNodeMath');ma.operation='ADD';link(sp.outputs['Z'],ma.inputs[0]);link(nn.outputs['Fac'],ma.inputs[1]);mq=N('ShaderNodeMapRange');mq.inputs['From Min'].default_value=.65;mq.inputs['From Max'].default_value=1.8;mq.inputs['To Min'].default_value=.78;mq.inputs['To Max'].default_value=0;mq.clamp=True;link(ma.outputs[0],mq.inputs[0]);ms=N('ShaderNodeMixRGB');link(mq.outputs[0],ms.inputs[0]);link(old,ms.inputs[1]);ms.inputs[2].default_value=col('#314640');link(ms.outputs[0],p.inputs['Base Color'])
# Three modular cast-bronze service eyes in the slip, tending the instrument from a clinker-built keeper's skiff.
hull=M();boat_trim=M();fix=M(); rope=M();bcentre=V((4.84,-7.88,.20));bangle=-.45;bu=V((cos(bangle),sin(bangle),0));bv=V((-sin(bangle),cos(bangle),0));buoy=mat('Skiff · oxblood antifouling','#8e493b','#653d31',rough=.54,tex=4,pits=28,strength=.10);hullmat=mat('Painted carvel strakes · petroleum blue','#426268','#2b4b51',rough=.47,tex=2,pits=22,strength=.12);wood=mat('Oiled southern pine','#ba8558','#826143',rough=.53,tex=2,pits=20,strength=.13,scalez=4);coir=mat('Tarred coir','#938469','#6d604a',rough=.91,tex=6,pits=45,strength=.14)
def bp(x,y,z):return bcentre+bu*x+bv*y+PZ*z
bn=42;sections=[];ribs=[[] for _ in range(6)];zlist=[0,.14,.30,.71,1];wl=[0,.34,.73,.92,1.0]
for i in range(bn+1):
 u=-1+2*i/bn;width=.64*(max(0,1-abs(u)**2.14)**.64)+.018;top=.59+.26*abs(u)**2.5;keel=-.36+.37*abs(u)**2.0
 ring=[]
 for sign in [-1,1]:
  row=[bp(2.25*u,sign*width*w,keel+(top-keel)*z) for w,z in zip(wl,zlist)];ring.append([hull.vert(p) for p in row])
  if sign==1:ribs[0].append(row[-1]);ribs[2].append(row[3]);ribs[4].append(row[2])
  else:ribs[1].append(row[-1]);ribs[3].append(row[3]);ribs[5].append(row[2])
 sections.append(ring)
for i in range(bn):
 for j in range(4):
  for side in [0,1]:
   a=sections[i][side];b=sections[i+1][side];poly=[a[j],b[j],b[j+1],a[j+1]];hull.face(poly if side else poly[::-1],buoy if j<2 else hullmat,True)
for line in ribs[:2]:tube(boat_trim,line,.045,wood,8)
for line in ribs[2:4]:tube(boat_trim,line,.024,ivory,6)
for line in ribs[4:]:tube(boat_trim,line,.016,buoy,6)
for xx in [-1.09,.04,.98]:
 u=xx/2.25;wd=.64*(max(0,1-abs(u)**2.14)**.64);box(boat_trim,bp(xx,0,.39),(.33,wd*1.76,.068),wood,bangle)
for xx in [-.42,-.12,.18,.48]:
 for u in [-1,1]:cyl(boat_trim,bp(xx,u*.015,-.18),bp(xx,u*.52,.35),.022,wood,n=8)
for sign in (-1,1):
 a=bp(-1.23,sign*.34,.49);b=bp(1.25,sign*.26,.57);cyl(boat_trim,a,b,.028,wood,n=8)
 profile=[bp(x,sign*(.28+w),z) for x,w,z in [(.85,0,.52),(1.53,.066,.55),(1.92,.050,.59),(1.93,-.040,.59),(1.24,-.045,.55)]]
 prism(boat_trim,profile,[p+PZ*.035 for p in profile],wood)
for xx in [-1.64,1.64]:tube(boat_trim,[bp(xx,-.18,.51),bp(xx,0,.66),bp(xx,.18,.51)],.026,coir,7)
r0=bp(2.21,0,.74);r1=V((6.22,-2.84,2.72));pts=[r0.lerp(r1,i/42)-PZ*(.49*sin(pi*i/42)) for i in range(43)];tube(rope,pts,.022,coir,7)
for qq in [2.35,6.22,7.72]:
 cy=-2.81;z=2.72;pa=[(qq+.14*cos(tau*j/28),cy-.04*sin(tau*j/28),z+.14*sin(tau*j/28)) for j in range(28)];tube(fix,pa,.027,bronze,7,True)
for q in [ribs[0][0],ribs[0][-1]]:cyl(boat_trim,q-PZ*.06,q+PZ*.14,.048,wood,n=10)
hull.obj('06 | Keeper’s clinker skiff · sculpted hull',L);boat_trim.obj('07 | Oars, timber knees, seats and strakes',L,.008);rope.obj('08 | Sagging hemp painter',L);fix.obj('09 | Mooring eyes on seaward face',L)
# Spring-tide bell: a hollow lathed shape, visible clapper; same patina as the movement.
bell=M();br=M();cx,cy,zz=-4.35,-1.65,6.74;profile=[(0,.57),(.10,.56),(.15,.48),(.21,.43),(.26,.33),(.28,.15),(.33,-.03),(.46,-.21),(.48,-.24),(.47,-.29),(.40,-.29),(.31,-.12),(.24,.14),(.19,.35),(.08,.42)]
rring=[]
for r,z in profile:rring.append([bell.vert((cx+r*cos(j*tau/40),cy+r*sin(j*tau/40),zz+z)) for j in range(40)])
for a,b in zip(rring,rring[1:]):
 for j in range(40):bell.face((a[j],a[(j+1)%40],b[(j+1)%40],b[j]),gold if a is rring[8] else bronze,True)
for ss in [-1,1]:cyl(br,(cx+ss*.56,cy,4.76),(cx+ss*.31,cy,7.53),.076,verd,n=12)
cyl(br,(cx-.44,cy,7.55),(cx+.44,cy,7.55),.091,bronze,n=12);cyl(br,(cx,cy,7.52),(cx,cy,6.34),.036,wrought,n=8);ell(br,(cx,cy,6.39),(.089,.089,.086),wrought,14,8)
bell.obj('10 | Hollow spring-tide bell',L);br.obj('11 | Bell yoke, strikers and forged supports',L,.008)
# Sculptural erosion: thin outlying shelves make distant heads read as coast, not isolated pebbles.
for j,(x,y,r1,r2,h) in enumerate([(-33,27,12.4,2.1,1.29),(-43,29,17.6,3.1,1.44),(47,39,20,3,1.55),(14,68,18,3.9,1.49)]):rockpile('Windcut horizon shelf '+str(j+1),(x,y),(r1,r2),h,far=True,clasts=False,seed=471+j)

# ── V. Atmosphere & lensing ────────────────────────────────────────────────────
sc.world=bpy.data.worlds.new('Polar maritime sky · layered dusk');world=sc.world;world.use_nodes=True;q=world.node_tree;N=q.nodes.new;link=q.links.new;bk=q.nodes.get('Background');geom=N('ShaderNodeTexCoord');vec=geom.outputs['Generated']; sep=N('ShaderNodeSeparateXYZ');link(vec,sep.inputs[0]);ramp=N('ShaderNodeValToRGB');r=ramp.color_ramp;r.elements.remove(r.elements[1]);r.elements[0].position=0;r.elements[0].color=col('#e4cfb6'); 
for pos,co in [(.029,'#f1ceac'),(.073,'#d2cabb'),(.14,'#8caebd'),(.29,'#567c99'),(1,'#567e93')]:
 el=r.elements.new(pos);el.color=col(co)
link(sep.outputs['Z'],ramp.inputs[0]);model=N('ShaderNodeVectorMath');model.operation='MULTIPLY';model.inputs[1].default_value=(1.8,2.1,13.5);link(vec,model.inputs[0]);ncc=N('ShaderNodeTexNoise');ncc.inputs['Scale'].default_value=3.1;ncc.inputs['Detail'].default_value=4.1;ncc.inputs['Roughness'].default_value=.68;link(model.outputs[0],ncc.inputs['Vector']);cr=N('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.54;cr.color_ramp.elements[0].color=(0,0,0,1);cr.color_ramp.elements[1].position=.8;cr.color_ramp.elements[1].color=(.78,.78,.78,1);link(ncc.outputs['Fac'],cr.inputs[0]);mix=N('ShaderNodeMixRGB');link(cr.outputs[0],mix.inputs[0]);link(ramp.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=col('#eee1cc');link(mix.outputs[0],bk.inputs['Color']);bk.inputs[1].default_value=.78
def sun(n,ll,target,strength,c,angle):
 d=bpy.data.lights.new(n,'SUN');o=bpy.data.objects.new(n,d);LC.objects.link(o);o.location=ll;o.rotation_euler=(V(target)-V(ll)).to_track_quat('-Z','Y').to_euler();d.energy=strength;d.color=col(c)[:3];d.angle=angle*DEG
sun('01 | Low western honey light',(-32,-10,22),(0,0,0),3.59,'#ffdfb9',5.5)
def camera(n,loc,tgt,lens):
 c=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,c);LC.objects.link(o);o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.sensor_width=36;c.clip_end=4000;return o 
hero=camera('02 | HERO · offshore / master',(18.0,-44.5,13.8),(-1.63,-.42,8.38),42.3)
close=camera('03 | DETAIL · looking up from the causeway',(-12.2,-19.4,8.0),(-.38,.1,11.70),39)
sc.camera=hero if args.view=='hero' else close;sc.frame_end=360;sc.render.fps=24;sc.frame_set(1)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=7 if args.draft else args.samples;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.055;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3;sc.cycles.transmission_bounces=2
sc.render.resolution_x,sc.render.resolution_y=((1600,1024) if args.view=='hero' else (1120,1080));sc.render.resolution_percentage=(35 if args.draft else args.percent);sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.film_transparent=False;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.12
# Open straight into the authored camera view; no external textures, fonts or caches.
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.region_3d.view_camera_zoom=2;area.spaces.active.shading.color_type='MATERIAL';area.spaces.active.overlay.show_overlays=False
desc=bpy.data.texts.new('START HERE | Scene notes');desc.write('THE TIDEMARK MERIDIAN — 달물금\nAn original intertidal observatory. Walk up the causeway from the black basalt reef. An annular stone chassis carries nested bronze instruments above five flood arches. Maintenance ladders, patinated fittings, a tide staff and two observers reveal its scale.\nCollections 01–09 are individually editable. Camera 02 = landscape master. Camera 03 = view from the causeway. The tidal index can be scrubbed from frame 1 to 360 (an artistic motion study, not an astronomical calculator). Camera views use world-space procedural surfaces, no downloaded meshes, asset fonts or linked textures. Render with Cycles.\n')
sc['Title']='달물금 • The Tidemark Meridian';sc['Purpose']='Original intertidal observatory for film backgrounds and art direction.';sc['Units']='1 Blender unit = 1 metre';sc['Originality']='All model, materials, people and environment procedurally authored for this work.'
sc.render.filepath='//tidemark_meridian_'+('hero' if args.view=='hero' else 'causeway')+'.png'
if args.scene:
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'tidemark_meridian.blend'),compress=True)
if not args.norender:
 sc.render.filepath=os.path.join(out,('draft_' if args.draft else '')+args.view+'.png');bpy.ops.render.render(write_still=True)
