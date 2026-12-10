import bpy, math, os, sys
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
M={}
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.3;p.inputs['Metallic'].default_value=metal;M[n]=m
for n,c in {'cream':(.94,.81,.55),'red':(.85,.075,.035),'blue':(.055,.37,.65),'white':(.96,.98,1),'black':(.015,.02,.035),'yellow':(1,.57,.025),'green':(.13,.54,.25),'gray':(.28,.37,.42),'pink':(1,.39,.4),'water':(.08,.65,.85),'orange':(1,.25,.025)}.items():mat(n,c)
def apply(o,n):o.data.materials.append(M[n]);return o
def cube(p,s,n,bevel=.12):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);apply(o,n)
 if bevel: mod=o.modifiers.new('soft edges','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('smooth normals','WEIGHTED_NORMAL')
 return o
def ball(p,s,n):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=p);o=bpy.context.object;o.scale=(s,s,s) if isinstance(s,(float,int)) else s;apply(o,n)
 for f in o.data.polygons:f.use_smooth=True
 return o
def cyl(p,r,d,n):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=d,location=p);o=bpy.context.object;apply(o,n);mod=o.modifiers.new('edge','BEVEL');mod.width=.05;mod.segments=3;o.modifiers.new('normals','WEIGHTED_NORMAL');return o
def line(points,r,n):
 c=bpy.data.curves.new('pipe','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;sp=c.splines.new('POLY');sp.points.add(len(points)-1)
 for p,v in zip(sp.points,points):p.co=(*v,1)
 o=bpy.data.objects.new('pipe',c);bpy.context.collection.objects.link(o);apply(o,n);return o
def bowl(p=(0,0,.8),s=1,noodles=True):
 x,y,z=p;bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=.7*s,radius2=1.15*s,depth=.65*s,location=p);apply(bpy.context.object,'red');cyl((x,y,z+.28*s),1.08*s,.12*s,'cream');cyl((x,y,z+.36*s),.96*s,.03*s,'orange')
 if noodles:
  for j in range(5):line([(x+(-.65+k*.12)*s,y+(-.5+j*.24+.07*math.sin(k*2))*s,z+.42*s) for k in range(12)],.035*s,'yellow')
 for dx in [-.35,.35]:ball((x+dx*s,y-.98*s,z+.05*s),.075*s,'white')
def fan(p,s=1):
 x,y,z=p;cube((x,y,z+.08*s),(1.1*s,.7*s,.15*s),'blue');cyl((x,y,z+.6*s),.11*s,1.1*s,'blue');ball((x,y,z+1.5*s),.17*s,'yellow')
 for j in range(3):
  a=j*2.094; o=ball((x+.44*s*math.sin(a),y,z+1.5*s+.44*s*math.cos(a)),(.18*s,.08*s,.5*s),'blue');o.rotation_euler[1]=a
 # guard ring in XZ
 line([(x+.88*s*math.sin(k*math.tau/64),y-.1*s,z+1.5*s+.88*s*math.cos(k*math.tau/64)) for k in range(65)],.055*s,'white')
def person(p,s=1,flying=False):
 x,y,z=p;ball((x,y,z+1.4*s),(.43*s,.37*s,.47*s),'cream');ball((x,y,z+.7*s),(.42*s,.28*s,.6*s),'yellow')
 for d in [-1,1]:
  ball((x+d*.16*s,y-.34*s,z+1.5*s),.13*s,'white');ball((x+d*.16*s,y-.45*s,z+1.5*s),.055*s,'black');line([(x+d*.4*s,y,z+1*s),(x+d*.8*s,y-.12*s,z+(1.4 if flying else .6)*s)],.095*s,'cream');line([(x+d*.19*s,y,z+.3*s),(x+d*.28*s,y-.1*s,z-.2*s)],.13*s,'blue')
 ball((x,y-.36*s,z+1.2*s),(.12*s,.035*s,.07*s),'black')
def factory(p,s=1):
 x,y,z=p;cube((x,y,z+.65*s),(2*s,1.4*s,1.3*s),'red');
 for dx in [-.6,.1,.8]:cube((x+dx*s,y-.72*s,z+.65*s),(.35*s,.06*s,.45*s),'yellow')
 for dx in [-.5,.5]:cyl((x+dx*s,y,z+1.7*s),.18*s,1.5*s,'gray')
def cloud(p,s=1):
 x,y,z=p
 for dx,dz,ss in [(-.65,0,.6),(0,.25,.8),(.65,0,.6)]:ball((x+dx*s,y,z+dz*s),ss*s,'white')
def city():
 for x,y,h in [(-1.5,.7,1.7),(0,1,2.5),(1.4,.7,1.2),(-1.2,-.8,1),(1,-.7,1.8)]:
  cube((x,y,h/2+.1),(.9,.8,h),'blue')
  for z in range(int(h*3)):cube((x,y-.415,.35+z*.3),(.5,.03,.12),'yellow',.02)
def world():
 ball((0,0,2),2,'blue')
 for p,s in [((-1,-1.4,2.5),(.7,.4,.6)),((.5,-1.7,1.5),(.6,.3,.9)),((1.4,-.8,3),(.5,.5,.4))]:ball(p,s,'green')
def scene(i):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 cube((0,0,-.2),(200,200,.3),'cream',0)
 if i==0:bowl();person((1.8,.6,.5));fan((-2,.2,0),.65)
 elif i==1:bowl((1,-.5,.8));fan((-1.4,.6,0),2);person((2,1,.4),.8)
 elif i==2:fan((-1.7,.8,0),1.6);person((1.7,0,2),1,True);cube((1.7,0,.7),(1,1,.2),'blue');line([(1.7,0,.7),(1.7,0,2)],.1,'gray');bowl((0,-1,.6),.6)
 elif i==3:fan((-2,0,0));fan((1.6,1,0),1.8);line([(-2,0,0),(-2,-1,.1),(1.6,-1,.1),(1.6,1,.1)],.09,'yellow');bowl((0,-1,.6),.6)
 elif i==4:factory((0,1,0),1.3);fan((-2,-.3,0),.8);[bowl((x,-1,.6),.45) for x in [-1,0,1,2]]
 elif i==5:factory((0,1,0));cloud((0,0,3.4),1.6);fan((-2,0,0));cube((0,0,2.3),(2.8,1,.3),'blue');bowl((1,-1,.5),.6)
 elif i==6:bowl((0,0,.8),1.6);cloud((0,.5,4),1.5);[line([(x,-.2,3.5),(x+.1,-.2,2.5)],.035,'water') for x in [-1.2,-.6,0,.6,1.2]];person((2,0,0),.7)
 elif i==7:bowl((0,-.7,.7),1.1);cube((0,.8,1.5),(4,.6,3),'gray');cube((0,1.6,1.5),(4,1,.15),'water');fan((0,.35,1.3),.45);cloud((0,1,4),1.2)
 elif i==8:factory((-1.5,.5,0));factory((1.2,1,0),1.1);fan((0,-1,0));[bowl((x,-1,.5),.35) for x in [-2,-1,1,2]]
 elif i==9:city();cube((-2.5,0,2.1),(.35,4,4.4),'white');cube((2.5,0,2.1),(.35,4,4.4),'white');cube((0,0,4.3),(5.3,4,.3),'white');cube((0,2,2.1),(5.3,.3,4.4),'white');person((3,-1,0),.6)
 elif i==10:cube((0,1,2),(3,2,4),'white');[line([(-1,-.1,z),(1,-.1,z),(1,-.1,z+.25),(-1,-.1,z+.25)],.07,'black') for z in [.5,1.2,1.9,2.6]];[ball((x,-.4,3.8),(.25,.25,.65),'orange') for x in [-.8,0,.8]];person((2,-1,0),.8)
 elif i==11:city();cyl((0,0,3),.5,5,'gray');[ball((0,0,z),(.6,.6,.9),'orange') for z in [5.7,6.5]];ball((2,1,6),.7,'white')
 elif i==12:ball((0,0,2.8),1.6,'cream');ball((0,0,.3),(1.8,1,.12),'cream');fan((1.8,-.6,1.5),1.3);[ball((x,-.4,1),(.12,.12,.5),'cream') for x in [-.7,0,.7]]
 elif i==13:world();cube((-2.2,-.2,2),(.6,1.3,2),'red');cube((2.2,-.2,2),(.6,1.3,2),'red');line([(-2.2,0,2),(-3,0,2),(-3,0,.1),(3,0,.1),(3,0,2),(2.2,0,2)],.17,'gray');person((0,-2.4,0),.5)
 elif i==14:bowl((0,0,.7),1.6);ball((0,0,1.8),(1.4,1.2,.7),'yellow');person((2.2,.5,.2),1);fan((-2,.7,0),.65)
 else:
  cube((0,.5,1.6),(4,2.5,3),'white');cube((-.4,-.8,1.6),(2.9,.12,2.1),'black');bowl((-.4,-1,1.1),.65);cube((1.45,-.83,2),(.5,.12,.5),'green');cyl((1.45,-.9,1),.22,.2,'gray').rotation_euler[0]=math.pi/2;person((-2.5,-.4,0),.8)
 # studio lighting camera
 worlddata=bpy.data.worlds.new('world');worlddata.use_nodes=True;worlddata.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.8,1);worlddata.node_tree.nodes['Background'].inputs[1].default_value=.45;bpy.context.scene.world=worlddata
 for p,power,size in [((3,-5,10),1600,7),((-5,-1,6),1100,5),((1,5,8),1800,4)]:
  bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add(location=(8,-14,10));cam=bpy.context.object;target=Vector((0,0,1.2 if i!=11 else 2.3));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=11.8 if i!=11 else 13;cam.data.shift_y=-.12;bpy.context.scene.camera=cam
 sc=bpy.context.scene;sc.render.engine=os.environ.get('RENDER_ENGINE','CYCLES');sc.cycles.samples=32;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=1;sc.cycles.use_denoising=False;sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.filepath=os.path.join(OUT,f'{i:02}.png');sc.view_settings.view_transform='AgX';sc.render.film_transparent=False;bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for i in ([int(args[0])] if args else range(16)):scene(i)
