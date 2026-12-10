"""Original, procedural, production Blender 4.3 object kit: 끝만 접어두랬더니.
World: XY table plane, +Z up, -Y audience. Run after read_factory_settings(use_empty=True).
Does not create cameras, lights, render settings or frames. Returns animator-facing pivots.
"""
import bpy, math, random
from mathutils import Vector
from math import sin, cos, pi
R={}; M={}; C=None
def rgb(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)/255>.04045 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))
def mat(k,h,toon=.68,rough=.6,metal=0):
 m=bpy.data.materials.new('PK_'+k); m.diffuse_color=(*rgb(h),1); m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links; p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 t=n.new('ShaderNodeBsdfToon'); t.inputs['Color'].default_value=m.diffuse_color;t.inputs['Size'].default_value=.73;t.inputs['Smooth'].default_value=.06
 mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=toon;l.new(p.outputs[0],mix.inputs[1]);l.new(t.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0]);M[k]=m
def rig(name,pos,parent=None):
 o=bpy.data.objects.new('rig_'+name,None);C.objects.link(o);o.parent=parent;o.location=pos;o.empty_display_size=.12;R[name]=o;return o
def mesh(k,vs,faces,ma,par,loc=(0,0,0),smooth=False):
 d=bpy.data.meshes.new(k);d.from_pydata(vs,[],faces);d.materials.append(M[ma]);d.update()
 o=bpy.data.objects.new(k,d);C.objects.link(o);o.parent=par;o.location=loc
 if smooth:
  for f in d.polygons:f.use_smooth=True
 return o
def bevel(o,w=.015):
 if w<=0:return o
 m=o.modifiers.new('cast edge','BEVEL');m.width=w;m.segments=2
 n=o.modifiers.new('weighted corners','WEIGHTED_NORMAL');n.keep_sharp=True
 return o
def box(k,p,loc,dim,ma,bev=.016):
 a,b,c=[x/2 for x in dim]
 v=[(x,y,z) for z in (-c,c) for y in (-b,b) for x in (-a,a)]
 return bevel(mesh(k,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],ma,p,loc),min(bev,a*.55,b*.55,c*.55))
def profile(k,p,pts,w,ma,loc=(0,0,0),bev=.008):
 # profiled XZ silhouette, extruded on Y. Outer face is winding-reversed for front.
 n=len(pts);vs=[(x,y,z) for y in (-w/2,w/2) for x,z in pts]
 return bevel(mesh(k,vs,[list(range(n)),list(range(n,2*n))[::-1]]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],ma,p,loc),bev)
def tube(k,p,pts,r,ma,close=False):
 d=bpy.data.curves.new(k,'CURVE');d.dimensions='3D';d.resolution_u=1;d.bevel_depth=r;d.bevel_resolution=1
 s=d.splines.new('POLY');s.points.add(len(pts)-1)
 for v,co in zip(s.points,pts):v.co=(*co,1)
 s.use_cyclic_u=close;d.materials.append(M[ma]);o=bpy.data.objects.new(k,d);C.objects.link(o);o.parent=p;return o
def lathe(k,p,loc,prof,ma,n=64,axis='Y'):
 # radial lathe; profiles may return to starting point to create an open bore
 xyz=lambda a,b,r:(r*cos(a),b,r*sin(a)) if axis=='Y' else (r*cos(a),r*sin(a),b)
 vs=[xyz(i*2*pi/n,h,r) for h,r in prof for i in range(n)]
 faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
 return mesh(k,vs,faces,ma,p,loc,True)
def circle(k,p,at,rad,wire,ma,axis='Y'):
 x,y,z=at;return tube(k,p,[(x+rad*cos(a*2*pi/64),y if axis=='Y' else y+rad*sin(a*2*pi/64),z+rad*sin(a*2*pi/64) if axis=='Y' else z) for a in range(64)],wire,ma,True)
def line(k,p,a,b,r,ma):return tube(k,p,[a,b],r,ma)
def text(k,p,pos,body,sz,ma,plane='front',align='CENTER'):
 d=bpy.data.curves.new(k,'FONT');d.body=body;d.align_x=align;d.align_y='CENTER';d.size=sz;d.extrude=.0005;d.materials.append(M[ma]);o=bpy.data.objects.new(k,d);C.objects.link(o);o.parent=p;o.location=pos
 if plane=='front':o.rotation_euler.x=pi/2
 return o
def screw(p,x,y,z,r):
 lathe('slotted head',p,(x,y,z),[(-.004,r*.8),(-.002,r),(0,r),(.01,r)],'steel',16)
 line('slot',p,(x-r*.6,y-.006,z+r*.3),(x+r*.6,y-.006,z-r*.3),r*.13,'ink')
def tape_roll():
 p=rig('tape',(-.45,-.34,1.42));rad=.39;w=.23
 lathe('pressure-sensitive amber outer winding',p,(0,0,0),[(-w/2,.238),(-w/2,.376),(-.109,rad),(.109,rad),(w/2,.376),(w/2,.238),(-w/2,.238)],'tape')
 lathe('rolled kraft liner recessed open bore',p,(0,0,0),[(-.119,.238),(-.119,.219),(.119,.219),(.119,.238),(-.119,.238)],'card')
 for side in (-1,1):
  for i in range(13):
   rr=.246+i*.0104;circle('wound layer edge',p,(0,side*.116,0),rr,.0014+(.0007 if i%3==0 else 0),'amber_dark' if i%3!=0 else 'glint')
  circle('cut core lips',p,(0,side*.1205,0),.223,.003,'ink')
  for i in range(16):
   a=2*pi*i/16+.1
   line('liner grain',p,(.226*cos(a),side*.1205,.226*sin(a)),(.238*cos(a+.006),side*.1205,.238*sin(a+.006)),.0018,'paper')
 # Extruded thin transparent-looking adhesive film with solid highlights, no costly transmission.
 for a0,da in [(.45,.34),(2.18,.55),(4.4,.18)]:
  for i in range(2):
   a=a0+i*.034;tube('gloss foil reflection',p,[(.391*cos(a+da*j/12),-.098+.188*j/12,.391*sin(a+da*j/12)) for j in range(13)],.0025+i*.001,'glint')
 return p
def dispenser():
 p=rig('dispenser',(-.45,-.22,1.015))
 # Cast weighted body with high heel, descending waist and upward blade nose, real wall silhouette.
 points=[(-.53,.022),(.60,.022),(.68,.075),(.67,.32),(.59,.37),(.48,.36),(.40,.20),(.25,.178),(.12,.215),(.025,.35),(-.07,.52),(-.185,.58),(-.37,.57),(-.51,.44),(-.56,.25)]
 for y in (.15,.34):
  profile('marine enamel cast dispenser side',p,points,.064,'mint_dark',(0,y,0),.013)
  tube('enamel casting ink edge',p,[(x,y-.034,z) for x,z in points],.006,'ink',True)
 box('weighted vulcanized bottom',p,(0,.23,.042),(1.14,.36,.08),'ink',.042)
 box('blade bed',p,(.535,.235,.315),(.16,.30,.045),'mint',.016)
 for i in range(13):
  yy=.077+i*.025
  mesh('stamped serration',[(.59,yy,.335),(.644,yy+.012,.382),(.59,yy+.024,.335),(.626,yy+.012,.332)],[(0,1,2),(0,3,1),(1,3,2)],'steel',p)
 for x,z in [(-.30,.405),(.46,.182)]:screw(p,x,.11,z,.026)
def boxparcel():
 p=rig('parcel',(.78,.06,1.44));w,d,h=1.06,.76,.88
 box('shipping carton solid folds',p,(0,0,0),(w,d,h),'card',.038)
 for i in [-1,1]:
  box('double-wall kraft top flap',p,(0,i*d*.25,h/2+.005),(w*.985,d*.495,.023),'card_light' if i==1 else 'card',.01)
 for x in (-.49,.49):line('corner scoring crease',p,(x,-d/2-.005,-.414),(x,-d/2-.005,.409),.004,'umber')
 for z in (-.4,.4):line('corrugation profile',p,(-.48,-.383,z),(.47,-.383,z),.004,'umber')
 box('thermal shipping label',p,(0,-.386,.055),(.53,.009,.29),'paper',.005)
 for i in range(28):
  off=.016*(i-13.5);box('barcode stripe',p,(off,-.392,.067),(.003+(i*11%7)*.0015,.005,.080+(i%5==0)*.015),'ink',0)
 text('label print',p,(0,-.393,-.038),'POST 018 / KNG',.044,'ink')
 text('carton stencil',p,(-.32,-.387,-.252),'UP',.087,'umber')
 for i in (-1,1):
  x=.35+.035*i; tube('orientation icon',p,[(x-.016,-.391,-.24),(x,-.391,-.20),(x+.016,-.391,-.24)],.006,'umber');line('arrow shaft',p,(x,-.391,-.267),(x,-.391,-.21),.006,'umber')
 return p
def boards():
 p=rig('desk',(0,0,0));box('full-size lacquered desk',p,(0,0,.92),(4.8,2.56,.16),'cream',.065)
 box('walnut ply edge piping',p,(0,0,.88),(4.79,2.55,.04),'umber',.018)
 for x in (-2.08,2.08):
  for y in (-.93,.93):box('square tubular workbench legs',p,(x,y,.42),(.11,.11,.84),'mint_dark',.015)
 # cutting mat and faded small engraved scale
 box('oversized workshop cutting mat',p,(-.02,-.08,1.006),(3.58,1.81,.012),'mat',.009)
 for i in range(35):
  x=-1.72+i*.10;line('cutting mat grid x',p,(x,-.94,1.013),(x,.78,1.013),.0017 if i%5 else .003,'grid')
 for i in range(18):
  y=-.93+.10*i;line('cutting mat grid y',p,(-1.73,y,1.013),(1.68,y,1.013),.0017 if i%5 else .003,'grid')
 text('mat format',p,(-1.38,-.825,1.017),'WORK / 03',.085,'cream','top')
def hand():
 p=rig('finger',(-.82,-.57,1.65))
 # Plausible simplified finger volume: irregular elliptical cross sections, nail inset and creases.
 sec=[(-.54,.085,.08),(-.42,.12,.106),(-.28,.124,.102),(-.176,.103,.095),(-.08,.105,.084),(.03,.09,.073),(.112,.07,.056),(.15,.025,.024),(.155,.006,.004)]
 vs=[(x,ry*cos(a*2*pi/24),rz*sin(a*2*pi/24)+.023*x) for x,ry,rz in sec for a in range(24)]
 f=[(j*24+i,j*24+(i+1)%24,(j+1)*24+(i+1)%24,(j+1)*24+i) for j in range(len(sec)-1) for i in range(24)]
 mesh('soft articulated index fingertip',vs,f,'skin',p,smooth=True)
 coords=[(-.071,0),(-.06,-.039),(-.025,-.052),(.057,-.045),(.099,-.03),(.110,0),(.096,.03),(.057,.045),(-.025,.052),(-.06,.039)]
 nail=mesh('thumbnail shell, almond lunula',[(x,y,.067-.014*(x+.07)/.18+.010*(1-abs(y)/.052)) for x,y in coords],[list(range(len(coords)))],'nail',p)
 tube('pale free nail edge',p,[(.099,-.030,.060),(.110,0,.066),(.096,.030,.060)],.004,'paper')
 for x in [-.16,-.195]:tube('knuckle flexion line',p,[(x+.012,-.101,.006),(x,-.095,.032),(x-.014,-.076,.060)],.0028,'rose')
def clip_and_roller():
 p=rig('clip',(-.73,-.45,1.52))
 # Slender bent metal tweezers, asymmetric jaws, real gap between tips.
 for s in (-1,1):
  profile('spring clip prong',p,[(-.405,.037),(-.408,.012),(-.18,.000),(.122,-.025),(.162,-.019),(.128,-.007),(-.16,.017)],.026,'steel',(0,s*.041,0),.004)
  line('dark steel clipped edge',p,(-.37,s*.041-.014,.03),(.125,s*.041-.014,-.016),.0022,'ink')
 p=rig('roller',(1.52,.67,1.04))
 profile('double roller bearing chassis',p,[(-.46,.03),(.44,.03),(.49,.11),(.48,.31),(.38,.38),(-.38,.38),(-.46,.31)],.51,'tomato')
 for x in (-.26,.18):
  lathe('knurled rubber roller',p,(x,0,.42),[(-.285,.11),(-.263,.15),(.268,.15),(.29,.108)],'rubber',48)
  for y in [-.24,-.18,-.12,-.06,0,.06,.12,.18,.24]:circle('rubber grip groove',p,(x,y,.42),.149,.004,'ink')
  for y in [-.301,.301]:lathe('brass spindle',p,(x,y,.42),[(-.025,.064),(-.012,.076),(.013,.076),(.025,.059)],'gold',32)
 for x in [-.32,.30]:screw(p,x,-.265,.17,.026)
 text('roller id',p,(.0,-.258,.15),'R-02',.082,'paper')
def mug(k,p,at,s=1):
 q=rig(k,at,p);q.scale=(s,s,s)
 lathe('enameled stoneware mug',q,(0,0,0),[(.005,.075),(.023,.114),(.25,.126),(.262,.126),(.264,.111),(.244,.107),(.03,.09)],'tomato',40,'Z')
 lathe('dark tea',q,(0,0,.228),[(0,0),(0,.106)],'umber',36,'Z')
 tube('ceramic cast handle',q,[(.117,.003,.205),(.185,.003,.205),(.224,.003,.172),(.223,.003,.100),(.197,.003,.083),(.115,.003,.097)],.022,'tomato')
def tab(k,loc):
 q=rig(k,loc);ob=profile('folded adhesive flag',q,[(-.071,.002),(.047,.004),(.08,.13),(.058,.14),(.02,.018),(-.071,.015)],.09,'lemon',bev=.003);q.hide_render=False
 return q
def window(p,k,x,y,z,w,h):
 box(k+' recessed night window',p,(x,y,z),(w,.065,h),'glass',.01)
 for off in [-w/2,w/2,0]:box('painted window sash',p,(x+off,y-.045,z),(.033,.055,h+.065),'paper',.004)
 for zz in [-h/2,h/2,-h*.15]:box('sash rail',p,(x,y-.046,z+zz),(w+.065,.055,.034),'paper',.003)
 for frac in [-.27,.16]:
  a=x+frac*w;line('drawn reflection',p,(a,y-.036,z+h*.32),(a+.11*w,y-.036,z+h*.45),.008,'sky')
def room():
 p=rig('room',(12,0,0));box('apartment slab / dollhouse cutaway',p,(0,0,-.02),(6.18,4.32,.26),'umber',.055)
 for j in range(11):
  y=-1.96+j*.39
  for i in range(5):
   x=-4.09+i*2.03+(j%2)*.53
   a=max(-3.07,x);b=min(3.07,x+2.025)
   if b>a:box('variegated tongue and groove floorboard',p,((a+b)/2,y,.112),(b-a-.012,.377,.022),['cream','card_light','wood'][((j*11+i*3)%7)//3],.005)
 box('mint open rear wall',p,(0,2.07,1.43),(6.2,.15,2.86),'mint',.023)
 box('cream right cutaway wall',p,(3.03,0,1.43),(.15,4.30,2.86),'pale',.023)
 for loc,dim in [((0,1.97,.224),(6,.075,.19)),((2.94,0,.224),(.075,4.18,.19))]:box('walnut skirting',p,loc,dim,'umber',.014)
 window(p,'living room',-1.94,1.97,1.78,1.36,1.16)
 # Alcove door/knob ridges with panel bevels. Front viewpoint keeps scene visible.
 box('oak interior door frame',p,(1.83,1.946,1.32),(1.10,.1,2.44),'umber',.038);box('lacquered apartment door',p,(1.83,1.87,1.30),(.98,.073,2.29),'blush',.025)
 for z in [.72,1.83]:box('door recessed panel',p,(1.83,1.818,z),(.76,.034,.62),'rose',.018)
 box('lock plate',p,(1.45,1.78,1.30),(.10,.032,.21),'steel',.018);tube('chrome lever door handle',p,[(1.45,1.77,1.3),(1.45,1.68,1.3),(1.59,1.68,1.3)],.025,'gold')
 text('flat door number',p,(1.83,1.786,2.10),'302',.13,'paper')
 # Thumbnail-scale work desk echo and upright tape spool. Do not draw props as flat decals.
 box('flat lacquer worktop',p,(-1.74,1.20,.99),(1.92,.75,.086),'cream',.033)
 for x in (-2.52,-.95):
  for y in (.95,1.44):box('light oak trestle',p,(x,y,.57),(.075,.075,.77),'wood',.008)
 mug('mug',p,(-1.19,1.11,1.035),1.05)
 lathe('miniature tape coil',p,(-1.93,1.10,1.20),[(-.055,.085),(-.055,.165),(.055,.165),(.055,.085),(-.055,.085)],'tape',32)
 # Tufted corduroy sofa with piping and splayed feet.
 so=rig('sofa',(-.64,-.40,.16),p)
 for x in (-.84,.84):
  for y in (-.36,.36):leg=box('tapered sofa feet',so,(x,y,.103),(.083,.096,.205),'umber',.015);leg.rotation_euler.y=.11*(1 if x>0 else -1)
 box('sofa plinth',so,(0,0,.38),(1.96,.94,.36),'mint_dark',.11)
 back=box('tapered sofa back',so,(0,.37,.76),(1.93,.26,.78),'sofa',.11);back.rotation_euler.x=-.07
 for x in [-.91,.91]:box('rounded upholstered sofa arm',so,(x,-.02,.61),(.24,1.00,.58),'sofa',.10)
 for x in [-.425,.425]:
  box('individually upholstered cushion',so,(x,-.06,.613),(.80,.68,.18),'mint',.07)
  tube('seat front piping',so,[(x-.33,-.387,.63),(x-.30,-.403,.60),(x+.31,-.403,.60),(x+.34,-.382,.63)],.008,'mint_dark')
 for xx in [-.59,-.23,.23,.59]:lathe('sofa button',so,(xx,.219,.86),[(0,.017),(.013,.022)],'mint_dark',12)
 # V-fold drying rack with a physically modeled pair of colorful socks.
 rack=rig('drying_rack',(1.36,-.20,.15),p)
 for x in [-.56,.56]:
  line('folding chrome scissor',rack,(x,-.36,0),(x,.33,1.07),.019,'steel');line('folding chrome scissor',rack,(x,.35,0),(x,-.36,1.07),.019,'steel')
 for y in [-.37,-.21,-.05,.11,.27,.35]:line('drying rack cable',rack,(-.59,y,1.065),(.59,y,1.065),.011,'steel')
 for i,(x,ma) in enumerate([(-.32,'blush'),(-.06,'tomato'),(.33,'lemon')]):
  prof=[(-.085,0),(.086,0),(.078,-.38),(.010,-.443),(-.134,-.431),(-.193,-.385),(-.172,-.348),(-.070,-.337)]
  profile('actual hanging sock knit',rack,prof,.045,ma,(x,-.38,1.066),.014);box('sock ribbed cuff',rack,(x,-.382,1.045),(.188,.06,.054),'paper',.009)
 return p
def house(p,k,x,y,w,d,h,facade,style):
 q=rig(k,(x,y,0),p);box('miniature stucco exterior',q,(0,0,.16+h/2),(w,d,h),facade,.037)
 base=.16
 # stepped parapet/ashphalt roof and flashing
 box('stepped stone course',q,(0,0,base+.05),(w+.035,d+.035,.10),'pale',.014);box('pressed-metal roof lip',q,(0,0,h+.18),(w+.14,d+.14,.10),'ink',.019)
 box('rooftop membrane',q,(0,0,h+.241),(w-.03,d-.03,.046),'mint_dark',.015)
 # rooftop water cistern with horizontal ribs
 if style%2==0:
  xx=w*.24; yy=.10
  lathe('roof tank cast barrel',q,(xx,yy,h+.26),[(0,.185),(.025,.20),(.34,.20),(.377,.17),(.38,.09),(.40,.085)],'sky',28,'Z')
  for zz in (.08,.21,.31):circle('water tank band',q,(xx,yy,h+.26+zz),.202,.009,'steel','Z')
 rows=2 if h>1.45 else 1
 for row in range(rows):
  for col in range(3):
   xx=(col-1)*w*.29;zz=base+.52+row*.57
   window(q,'street-facing',xx,-d/2-.026,zz,.24*w,.35)
 # Rear parapet chimney louver, rooftop vents, downpipe; clear silhouettes distant.
 line('rainwater downpipe',q,(w*.43,-d/2-.04,.19),(w*.43,-d/2-.04,base+h-.02),.018,'steel')
 if style==1:
  box('projecting shop awning',q,(0,-d/2-.14,.73),(w*.86,.31,.06),'tomato',.018)
  for i in range(7):
   x=(i-3)*w*.11;profile('scalloped shop awning hem',q,[(-.057,0),(.058,0),(.057,-.09),(.03,-.115),(-.029,-.115),(-.057,-.09)],.03,'cream' if i%2==0 else 'tomato',(x,-d/2-.279,.72),.004)
 if style==0:text('street room number',q,(0,-d/2-.080,base+h-.09),'302',.14,'paper')
 return q
def town():
 p=rig('town',(27,0,0));box('urban island cross section',p,(0,0,-.015),(8.58,5.49,.26),'umber',.12)
 box('asphalt avenue',p,(0,-.02,.10),(8.49,1.30,.08),'rubber',.028)
 for x in range(-4,5):
  if abs(x-2)>0:box('road centre dash',p,(x,0,.144),(.45,.043,.008),'lemon',.004)
 for y in (-1.64,1.64):
  box('cast curb / raised sidewalk',p,(0,y,.128),(8.45,1.91,.09),'pale',.038)
 for i in range(8):box('zebra paint marking',p,(2.0,-.52+i*.15,.144),(.67,.073,.009),'paper',.004)
 for k,x,y,w,d,h,ma,i in [('mini_302',-2.95,1.59,1.63,1.40,1.66,'mint',0),('store',-.98,1.52,1.67,1.36,1.30,'blush',1),('tower',1.10,1.69,1.45,1.61,2.20,'lemon',2),('studio',3.15,1.65,1.53,1.48,1.58,'sky',3),('workshop',-2.54,-1.75,2.04,1.16,.78,'card_light',1)]:
  house(p,k,x,y,w,d,h,ma,i)
 # Curved cantilever street lamps & curb sets.
 for i,x in enumerate([-3.6,-1.60,.47,2.65]):
  y=-.76 if i%2 else .78;dire=1 if y<0 else -1
  lathe('lamp bollard step',p,(x,y,.17),[(0,.10),(.04,.10),(.06,.066),(.12,.061)],'mint_dark',20,'Z')
  tube('bent municipal lamp arm',p,[(x,y,.24),(x,y,1.12),(x,y+.024*dire,1.21),(x,y+.078*dire,1.27),(x,y+.26*dire,1.28)],.021,'mint_dark')
  box('lamp head with luminous lens',p,(x,y+.256*dire,1.263),(.126,.21,.057),'ink',.019);box('frosted street lens',p,(x,y+.256*dire,1.231),(.097,.17,.012),'glint',.003)
 sign=rig('road_sign',(1.43,-.77,.16),p);line('shop road sign pole',sign,(0,0,0),(0,0,.93),.025,'steel');box('enamel sign backing',sign,(0,0,.84),(.68,.065,.24),'mint_dark',.03);text('tiny road sign',sign,(0,-.039,.84),'PACK ST.',.095,'paper')
 # Simplified cast kei delivery van with window gasket, tyres and rear cargo panel.
 car=rig('van',(-.74,-.30,.185),p)
 profile('step van side pressing',car,[(-.44,.06),(.45,.06),(.48,.14),(.37,.37),(.22,.42),(.18,.51),(-.42,.51),(-.46,.47)],.40,'lemon',bev=.026)
 for sx in (-.285,.29):
  for sy in (-.203,.203):lathe('mini van pneumatic tyre',car,(sx,sy,.105),[(-.035,.061),(-.031,.092),(.031,.092),(.035,.062)],'ink',24)
 profile('van windscreen tinted glass',car,[(.19,.375),(.358,.347),(.285,.420),(.175,.460)],.014,'glass',(0,-.205,0),.005)
 box('van logo decal',car,(-.125,-.208,.32),(.31,.008,.127),'paper',.012);text('fleet mark',car,(-.125,-.216,.32),'P  /  03',.050,'ink')
 return p
def build_scene_assets():
 global C;R.clear();M.clear();C=bpy.data.collections.new('PACKING_DEPT / original modeled assets');bpy.context.scene.collection.children.link(C)
 pal={'ink':'283340','rubber':'3B424D','steel':'87A2AD','gold':'DB9654','cream':'FAEBCF','paper':'F9F2DD','card':'C68856','card_light':'E3AC73','tape':'FFB83D','glint':'FFF2A7','amber_dark':'AD671F','umber':'78523F','mint':'88D4BF','mint_dark':'347875','mat':'377E76','grid':'76B5A3','tomato':'EB6254','lemon':'FFCA4A','skin':'F2A883','nail':'F7C1A8','rose':'C1766C','wood':'D3A076','pale':'E8DCBF','blush':'E9AF9C','glass':'417589','sky':'8FC6D3','sofa':'65AE99'}
 for k,h in pal.items():mat(k,h, .2 if k in ['steel','glint','tape','nail'] else .69, .32 if k in ['tape','nail','steel'] else .56, .32 if k in ['gold','steel'] else 0)
 boards();dispenser();tape_roll();boxparcel();hand();clip_and_roller();room();town()
 # Optional micro folded flags hidden until animated; actual unveiling, continuous ribbon, size escalation belong to animation.
 for k,loc in [('tab',(-.45,-.46,1.808)),('room_tab',(14.83,-1.80,2.58)),('town_tab',(30.9,-2.59,2.12))]:
  q=tab(k,loc);q.scale=(.0001,)*3
 return {'rigs':dict(R),'materials':dict(M),'anchors':{'tape':(-.45,-.34,1.42),'nail':(-.67,-.57,1.71),'roller':(1.52,.67,1.45),'parcel':(.78,.06,1.44),'table':(0,0,1),'roomset':(12,0,1),'townset':(27,0,1),'mug':(10.81,1.11,1.20),'sock':(13.36,-.58,1.0),'door':(13.53,1.69,1.3),'sofa':(11.36,-.4,.83),'shop':(26.02,1.42,1.1),'town_sign':(28.43,-.77,1.0),'town_edge':(30.86,-2.52,.25)},'wrap_bounds':{'parcel':((.78,.06,1.44),(.53,.38,.44)),'desk':((0,0,.57),(2.4,1.28,.54)),'room':((12,0,1.38),(3.12,2.20,1.50)),'town':((27,0,1.0),(4.37,2.84,1.10))}}

def extras():
 from math import atan2
 def mech_segment(k,p,a,b,width):
  x,z=a;xx,zz=b;ll=math.hypot(xx-x,zz-z);ang=math.atan2(zz-z,xx-x)
  pr=[(-.064,-width*.6),(.065,-width),(ll-.07,-width*.72),(ll+.015,-width*.32),(ll+.038,0),(ll+.016,width*.42),(ll-.07,width*.65),(.066,width),(-.064,width*.55)]
  q=profile(k,p,pr,.084,'mint',(x,0,z));q.rotation_euler.y=-ang
  for (sx,sz) in [a,b]:lathe('articulated brass hinge',p,(sx,-.055,sz),[(-.025,.046),(-.018,.066),(.015,.066),(.02,.046)],'gold',24);screw(p,sx,-.085,sz,.026)
 for side,name,flip in [(-1,'robot_l',1),(1,'robot_r',-1)]:
  # Bottom pivots anchored to either roller side, articulated independent for the animation controller.
  base=rig(name,(1.52+side*.42,.69,1.38));mech_segment('slotted shoulder linkage',base,(0,0),(flip*.23,.36),.056)
  fore=rig(name+'_elbow',(flip*.23,0,.36),base);mech_segment('tapered forearm linkage',fore,(0,0),(-flip*.32,.08),.046)
  lathe('rubber chaser on forearm',fore,(-flip*.33,0,.08),[(-.086,.045),(-.072,.071),(.069,.071),(.085,.045)],'rubber',24)
  tube('braided pneumatic hose',base,[(0,.055,-.014),(-flip*.09,.06,.11),(.02*flip,.053,.36),(flip*.23,.055,.37)],.012,'ink')
 p=R['mug']
 # Hangtag "₩3,000", including manually lettered won mark generated from strokes (portable in built-in Bfont).
 tag=rig('price_tag',(.14,-.13,.116),p)
 box('mug price tag card',tag,(.034,0,0),(.243,.009,.117),'lemon',.009);text('price',tag,(.051,-.009,.002),'3,000',.059,'ink')
 tube('won mark',tag,[(-.068,-.009,.017),(-.060,-.009,-.013),(-.052,-.009,.009),(-.046,-.009,-.013),(-.038,-.009,.017)],.0018,'ink')
 for z in [-.001,.005]:line('won crossbar',tag,(-.069,-.010,z),(-.037,-.010,z),.0016,'ink')
 tube('mug sale tag string',p,[(.14,-.14,.165),(.19,-.02,.205),(.185,.017,.160)],.0025,'umber')
 q=R['store'];box('convenience shop enamel header',q,(0,-.752,1.13),(1.22,.056,.26),'mint_dark',.022)
 text('invented shop trade-name',q,(-.10,-.789,1.13),'PICO  /  24',.130,'paper')
 # Origami parcel glyph, not an external trademark.
 tube('parcel store pictogram',q,[(.409,-.789,1.184),(.507,-.789,1.144),(.507,-.789,1.058),(.411,-.789,1.087),(.318,-.789,1.058),(.318,-.789,1.143),(.409,-.789,1.184)],.007,'lemon')
 box('glass convenience store door',q,(.49,-.727,.466),(.35,.045,.53),'glass',.016);line('door pull',q,(.61,-.76,.372),(.61,-.76,.52),.009,'steel')
 q=R['studio'];box('projecting concrete balcony',q,(-.26,-.84,1.08),(.82,.45,.08),'pale',.015)
 for xx in [-.64,-.49,-.33,-.17,0,.13]:line('painted balcony uprights',q,(xx,-1.038,1.088),(xx,-1.038,1.39),.013,'mint_dark')
 line('balcony handrail',q,(-.68,-1.038,1.39),(.16,-1.038,1.39),.019,'mint_dark')
 # Tiny cartoon pennant adds color and visible cloth to neighbouring balcony.
 profile('hanging neighbour towel',q,[(-.14,0),(.14,0),(.128,-.243),(-.145,-.22)],.035,'tomato',(-.32,-1.062,1.39),.005)

_core_build=build_scene_assets
def build_scene_assets():
 d=_core_build();extras();d['rigs']=dict(R)
 d['anchors'].update(price_tag=(10.99,.98,1.16),arm=(1.52,.69,1.78),balcony=(29.89,.61,1.35),store_sign=(26.02,.76,1.13),van=(26.26,-.3,.49))
 return d
def final_rigs():
 # Stage mug before room-scale reveal. Reuses identical discount-tag geometry and the ceramic looping handle.
 mug('desk_mug',R['desk'],(.26,-.78,1.025),1.15)
 mug0=R['mug'];mug1=R['desk_mug'];tag0=R['price_tag'];tag1=rig('desk_price_tag',tag0.location,mug1)
 for o in tuple(tag0.children):
  n=o.copy();C.objects.link(n);n.parent=tag1
 # Stylized sleeve, palm, and curled fingers continue the same silhouette through the wrist in the wide shot.
 p=R['finger']
 profile('dorsum silhouette behind index',p,[(-.36,.059),(-.53,.127),(-.72,.157),(-.90,.112),(-.916,-.077),(-.81,-.143),(-.57,-.134),(-.49,-.073),(-.44,-.055)],.212,'skin',(0,.018,0),.046)
 for i in range(2):
  x=-.55-i*.125
  profile('folded finger knuckle',p,[(0,.045),(.086,.028),(.105,-.039),(.091,-.145),(.052,-.172),(-.022,-.143),(-.055,-.084),(-.049,.018)],.13,'skin',(x,-.077,-.010),.025)
 profile('denim cuff sleeve',p,[(-1.55,.185),(-.85,.152),(-.77,.09),(-.782,-.104),(-.91,-.165),(-1.55,-.13)],.30,'mint_dark',(0,.022,0),.035)
 # Move the real door panel/knob geometry into local hinge pivots without touching room's fixed jamb.
 def reparent_piece(o,fromp,top):
  old=o.location.copy();o.parent=top;o.location=old-top.location
 room0=R['room'];pieces=list(room0.children)
 door=rig('door',(2.27,1.87,.12),room0);knob=rig('knob',(-.82,-.10,1.18),door)
 for o in pieces:
  n=o.name
  if n.startswith(('lacquered apartment door','door recessed panel','flat door number','lock plate','chrome lever door handle')):
   if n.startswith(('lock plate','chrome lever')):
    old=o.location.copy();o.parent=knob;o.location=old-door.location-knob.location
   else:reparent_piece(o,room0,door)
 rack=R['drying_rack'];pieces=list(rack.children);sock=rig('sock',(-.06,-.38,1.06),rack)
 for o in pieces:
  if o.name.startswith(('actual hanging sock','sock ribbed cuff')) and abs(o.location[0]+.06)<.02:reparent_piece(o,rack,sock)
 p=R['town']
 for x in (.45,2.62):
  q=rig('tree_'+str(x),(x,-1.60,.16),p)
  lathe('street tree soil well',q,(0,0,0),[(0,.235),(.022,.235),(.024,.19)],'mint_dark',32,'Z');lathe('trunk tapered',q,(0,0,0),[(.01,.063),(.24,.052),(.84,.041)],'umber',12,'Z')
  # Each tree is a custom asymmetrically faceted canopy with three uneven horizontal tiers.
  rng=random.Random(int(180*x));n=9;vs=[(0,0,.50)]
  for zz,rad in [(.63,.27),(.87,.35),(1.10,.25),(1.24,.115)]:
   for j in range(n):
    a=j*2*pi/n+zz;r=rad*(.90+.18*rng.random());vs.append((r*cos(a),r*sin(a),zz+.09*rng.random()))
  vs.append((.035,.02,1.36));faces=[(0,1+j,1+(j+1)%n) for j in range(n)]
  for row in range(3):
   for j in range(n):
    a=1+row*n+j;b=1+row*n+(j+1)%n;faces.extend([(a,b,a+n),(b,b+n,a+n)])
  faces += [(1+3*n+j,1+3*n+(j+1)%n,len(vs)-1) for j in range(n)]
  ob=mesh('tailored faceted street canopy',vs,faces,'mint',q)
  ob.data.materials.append(M['sofa']);ob.data.materials.append(M['mint_dark'])
  for f in ob.data.polygons:f.material_index=0 if f.index%5 else (1 if f.index%3 else 2)
 for i in range(4):
  x=1.10+i*.18;tube('municipal bicycle rack bent tubing',p,[(x,-2.12,.175),(x,-2.12,.45),(x,-2.10,.48),(x,-1.93,.48),(x,-1.90,.45),(x,-1.90,.175)],.013,'steel')
 # Practical lamp kerbs, tactile paving and metal drain grate on foreground pavement.
 for j in range(13):
  x=-3.86+j*.64
  for y in [-1.04,-2.39]:line('subtle pavement scoring',p,(x,y,.174),(x,y+.30,.174),.004,'card_light')
 for i in range(8):
  x=2-.29+i*.082
  for y in (-.775,.775):box('crosswalk tactile ridges',p,(x,y,.178),(.030,.19,.013),'lemon',.004)
 box('street drain surround',p,(.51,-.73,.182),(.35,.18,.014),'ink',.004)
 for i in range(7):box('street drain slots',p,(.37+i*.044,-.73,.193),(.019,.142,.008),'steel',.003)
_base_with_extras=build_scene_assets
def build_scene_assets():
 d=_base_with_extras();final_rigs();d['rigs']=dict(R)
 d['anchors'].update(cup=(.26,-.78,1.07),desk_price_tag=(.46,-.94,1.16),doorknob=(13.53,1.69,1.30),neighbor=(29.89,.61,1.35),shop=(26.02,.77,.90),sock=(13.30,-.58,1.04))
 return d
