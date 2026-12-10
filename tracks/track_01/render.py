import bpy, math, os, random
from mathutils import Vector
ROOT=os.path.dirname(__file__)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
S=bpy.context.scene
S.render.engine='CYCLES'; S.cycles.samples=8; S.cycles.use_denoising=False; S.cycles.max_bounces=3; S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=1
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=100
S.world.color=(.22,.22,.22)
S.view_settings.view_transform='AgX'
M={}
for n,c in {'wood':(.52,.22,.09),'lightwood':(.83,.52,.26),'cream':(.95,.86,.66),'peach':(.95,.55,.37),'orange':(.91,.25,.07),'mint':(.23,.59,.51),'blue':(.12,.32,.48),'skin':(.85,.52,.33),'black':(.035,.025,.025),'white':(.96,.95,.87),'egg':(.92,.74,.44),'pink':(.9,.42,.43),'bg':(.12,.22,.27),'yellow':(.98,.68,.08)}.items():
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*c,1); bs.inputs['Roughness'].default_value=.46; M[n]=m

def cube(n,loc,scale,mat,bevel=.07):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object;o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(M[mat]);
 if bevel: mod=o.modifiers.new('soft edges','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('normals','WEIGHTED_NORMAL')
 return o

def ball(n,loc,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc);o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(M[mat]);bpy.ops.object.shade_smooth();return o

def text(t,loc,size=.3,mat='white',rot=(math.pi/2,0,0)):
 bpy.ops.object.text_add(location=loc,rotation=rot);o=bpy.context.object;o.data.body=t;o.data.align_x='CENTER';o.data.size=size;o.data.extrude=.006;o.data.materials.append(M[mat]);return o

def human(x,y,shirt='orange',sleep=False):
 if sleep:
  cube('sleep torso',(x,y,.45),(1.12,.65,.37),shirt,.17);ball('head',(x-.8,y,.49),(.36,.32,.32),'skin');cube('sleep leg',(x+.76,y,.38),(.52,.52,.25),shirt,.12)
  ball('nose',(x-.85,y-.29,.51),(.09,.09,.08),'skin');ball('mouth',(x-.68,y-.28,.45),(.075,.024,.08),'black')
  cube('towel head',(x-.8,y,.77),(.52,.48,.09),'cream',.04)
 else:
  cube('sitting body',(x,y,.64),(.56,.42,.69),shirt,.15);ball('head',(x,y,1.22),(.29,.27,.31),'skin');cube('feet',(x,y-.25,.25),(.68,.56,.25),shirt,.12)
  for dx in [-.1,.1]:ball('eyes',(x+dx,y-.25,1.26),(.025,.02,.035),'black')
  ball('nose',(x,y-.28,1.17),(.06,.045,.05),'skin');cube('towel',(x,y,1.51),(.5,.38,.11),'cream',.05)
  for dx in [-.24,.24]:ball('sheep towel',(x+dx,y,1.5),(.11,.16,.12),'cream')

def egg(x,y,z):ball('egg',(x,y,z),(.12,.12,.17),'egg')

def setup(i):
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 cube('infinite studio',(0,0,-.36),(200,200,.2),'bg',0)
 cube('thick cutaway foundation',(0,0,-.05),(6.6,5.5,.45),'cream',.2)
 for x in range(13):
  for y in range(11):cube('floor tile',(-3+x*.5,-2.5+y*.5,.2),(.485,.485,.07),'lightwood' if (x+y)%2 else 'wood',.015)
 cube('back cutaway wall',(0,2.5,1.4),(6.5,.17,2.7),'wood')
 cube('left cutaway wall',(-3.2,.4,1.4),(.17,4.4,2.7),'wood')
 for x in range(26):cube('wood vertical groove',(-3.1+x*.25,2.39,1.45),(.22,.04,2.6),'lightwood',.01)
 for y in range(18):cube('wood vertical groove',(-3.09,-1.7+y*.24,1.45),(.04,.21,2.6),'lightwood',.01)
 cube('back bench',(0,1.98,.6),(5.8,.63,.22),'cream')
 for x in [-2.5,0,2.5]:cube('bench leg',(x,2,.38),(.14,.4,.4),'wood')
 cube('clock',(-1.7,2.25,2.2),(.7,.13,.65),'cream');text('02:00',(-1.7,2.16,2.12),.17,'black')
 cube('vent',(2.2,2.25,2.12),(.82,.12,.55),'wood')
 for z in range(5):cube('vent slit',(2.2,2.16,1.92+z*.09),(.7,.025,.025),'black',.005)
 for x in [-2.5,2.5]:
  ball('warm wall lamp',(x,2.13,2.4),(.14,.14,.18),'yellow')
  bpy.ops.object.light_add(type='POINT',location=(x,1.9,2.3));bpy.context.object.data.energy=20;bpy.context.object.data.color=(1,.55,.22)
 # hero orange mat / snorer blue mat
 cube('hero mat',(.1,-.2,.28),(2.6,1.5,.09),'mint')
 cube('snorer mat',(1.7,1.15,.28),(2.2,1.1,.09),'blue')
 human(1.9,1.15,'blue',True)
 if i not in [5,6,9,10,11,12,13,14]:human(-.55,-.45,'orange',i in [0,7,8])
 else:human(-.55,-.45,'orange',False)
 if i>=2:
  for k in range(4):
   for level in range(2 if i<12 else 1):cube('pillow fort',(1.25,-1.05+k*.52,.48+level*.3),(.45,.48,.28),'cream',.12)
  for k in range(4):cube('pillow back wall',(-.8+k*.52,.55,.57),(.5,.4,.5),'cream',.14)
 if i>=4 and i<12:
  for x in [-1.5,1.5]:cube('curtain post',(x,.65,1.25),(.07,.07,2.1),'wood')
  cube('curtain beam',(0,.65,2.27),(3.2,.09,.09),'wood')
  for k in range(6):cube('folded towel curtains',(-1.3+k*.5,.63,1.75),(.46,.08,1.0),'peach' if k%2 else 'cream',.025)
 if i>=5:
  for x in [-1.15,-.78]:cube('slippers',(x,-1.65,.32),(.24,.52,.12),'pink',.1)
 if i>=6:
  ball('decoy teddy head',(-1.7,-.65,.78),(.24,.23,.23),'cream');cube('decoy teddy body',(-1.7,-.6,.45),(.4,.4,.45),'cream',.15)
  for x in [-1.86,-1.54]:ball('teddy ears',(x,-.6,.99),(.095,.08,.09),'cream')
  for x in [-1.77,-1.63]:ball('teddy eyes',(x,-.87,.8),(.02,.02,.02),'black')
 if i>=9:
  cube('food crate',(-.1,-1.05,.48),(.8,.55,.3),'wood')
  for x in range(3):
   for y in range(2):egg(-.35+x*.24,-1.2+y*.22,.7)
 if i>=10: human(-2,-1.5,'pink')
 if i>=11: human(2,-1.25,'mint')
 if i>=12:
  cube('table',(0,-.7,.75),(2,1.1,.18),'cream');cube('tablecloth',(0,-.7,.85),(2.02,1.11,.04),'peach')
  for x in [-.7,0,.7]:
   egg(x,-.7,1.03);ball('tea cup',(x,-1.0,.99),(.12,.12,.15),'cream')
 if i>=13:human(.6,.45,'blue')
 # floating illustrative comic symbols; no burned subtitles
 if i in [0,3]:
  for k in range(3):text('Z',(2.1-k*.18,1.1,1.1+k*.35),.23+k*.08,'yellow')
 if i in [3,8,10,11]: text('!' if i!=8 else '?!',(-.7,-.45,2.05),.5,'yellow')
 if i==1:text('01',(-.2,-.4,2.4),.65,'yellow')
 bpy.ops.object.light_add(type='AREA',location=(2,-4,8));bpy.context.object.data.energy=1200;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=7
 bpy.ops.object.light_add(type='AREA',location=(-4,-1,5));bpy.context.object.data.energy=650;bpy.context.object.data.size=5;bpy.context.object.data.color=(.65,.83,1)
 bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam
 frames={0:((7,-10,9),(0,0,.9),8.7),1:((7,-10,9),(0,0,.9),8.7),2:((6,-9,7),(.1,-.2,.7),6.8),3:((7,-10,9),(.6,.2,.9),7.5),4:((7,-10,8),(0,.2,1),7.4),5:((3,-7,7),(-.8,-1.2,.4),4.5),6:((3,-7,5),(-1.4,-.6,.8),4.5),7:((4,-8,8),(-.4,-.3,.6),5.8),8:((4,-8,6),(-.4,-.3,.7),5.5),9:((3,-8,7),(-.2,-.7,.6),4.6),10:((7,-10,9),(0,-.3,.8),8),11:((5,-10,8),(-.4,-1,.6),7),12:((7,-10,9),(0,-.3,.8),8),13:((7,-10,7),(.3,.1,1),7.3),14:((7,-10,10),(0,0,1),9)}
 pos,target,scale=frames[i];cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale*(1.5 if i in [0,1,3,4,10,11,12,13,14] else 1.2);cam.data.shift_y=-.12
 S.render.image_settings.file_format='PNG';S.render.filepath=f'{ROOT}/{i:02d}.png';bpy.ops.render.render(write_still=True)

if __name__=='__main__':
 import sys
 inds=list(range(15)) if '--' not in sys.argv else [int(x) for x in sys.argv[sys.argv.index('--')+1:]]
 for i in inds:setup(i)
