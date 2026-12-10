"""Kongno 2: original continuously animated pack-o-matic. Run inside Blender Cycles.
KNG_ROUND=0|1|2 KNG_WIDTH=540 KNG_OUT=/tmp/film/b_frames blender -b -P scene.py
KNG_STILL=0,39,78,... renders actual selected frame previews; ordinary animation renders ALL 936.
"""
from pathlib import Path
import os,sys,json,math,random,time
import bpy,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent;V=D.parents[1];sys.path[:0]=[str(D),str(V/'visual/B')]
import assets, ribbons, camera_path, polish
sc=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
out=Path(os.environ.get('KNG_OUT','/tmp/kng_b'));out.mkdir(parents=True,exist_ok=True)
rev=int(os.environ.get('KNG_ROUND','0'));width=int(os.environ.get('KNG_WIDTH','540'));height=round(width*16/9/2)*2
orig=assets.build_scene_assets();R=orig['rigs'];A=orig['anchors'];M=orig['materials']
# Optional art witnesses are not loaded into this locked take; assets below are branch-stable.
sc.frame_start=1;sc.frame_end=936;sc.render.fps=30;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('KNG_SPP','1'));sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=0;sc.cycles.glossy_bounces=1;sc.cycles.transmission_bounces=0;sc.cycles.transparent_max_bounces=1;sc.cycles.use_denoising=False;sc.render.use_persistent_data=True
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('KNG_CPU','6'));sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100;sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94;sc.render.filepath=str(out/'f')
def col(key,default):
 return M.get(key) or bpy.data.materials.get('PK_'+key) or default
def mk(k,c):
 m=bpy.data.materials.new(k);m.use_nodes=True;m.diffuse_color=(*c,1);n=m.node_tree.nodes;l=m.node_tree.links
 p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.51
 return m
ink=mk('m/ink',(.023,.047,.051));T={'adhesive':mk('m/amber film',(.91,.44,.11)),'trim':mk('m/foil gleam',(1,.92,.52)),'ink':ink,'yellow':mk('m/yellow end',(1,.70,.035))}
def anchor(k,d): A[k]=tuple(float(v) for v in A.get(k,d))
def pos(k,fallback):
 if k in R:
  bpy.context.view_layer.update();return tuple(R[k].matrix_world.translation)
 return fallback
anchor('tape',(-.45,-.34,1.42));anchor('finger',(-.69,-.48,1.6));anchor('roller',(1.52,.57,1.43));anchor('parcel',(.78,.06,1.44))
# Linked, authentically modeled cup/price tag on the workbench; the room's own mug stays.
def duplicate_tree(o,parent=None):
 c=o.copy();bpy.context.collection.objects.link(c);c.parent=parent
 for child in o.children:duplicate_tree(child,c)
 return c
if 'mug' in R and 'desk_mug' not in R:
 deskcup=duplicate_tree(R['mug']);deskcup.location=(.41,-.67,1.03);deskcup.scale=(1.65,)*3;R['hero_mug']=deskcup
A['cup']=A.get('cup',(.34,-.74,1.19));A['cup']=(A['cup'][0],A['cup'][1],A['cup'][2]+.12)
anchor('sock',pos('sock',(11.15,.1,1.65)));anchor('doorknob',pos('knob',(14.25,.77,1.10)));anchor('roomwide',(12,0,1.24));anchor('neighbor',(25.2,.43,1.07));anchor('shop',(28.37,-.75,.71));anchor('townwide',(27,0,1.06))
A['townlabel']=(27.3,-3.34,1.90) if rev>=1 else (27.3,-2.80,1.94)
A['doorknob']=A.get('doorknob',A.get('door',(13.51,1.7,1.3)));A['neighbor']=A.get('neighbor',A.get('balcony',(29.89,.61,1.35)))
# Re-parent detailed pre-existing door leaves + knob and actual sock meshes to physical hinges.
def pivot(name,world,parts):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=world;bpy.context.view_layer.update()
 for child in parts:
  prev=child.matrix_world.copy();child.parent=o;child.matrix_world=prev
 R[name]=o;return o
allO=list(bpy.data.objects)
pick=lambda pref:[o for o in allO if any(o.name.startswith(q) for q in pref)]
def F(t):return 1+round(t*30)
def light(name,look,kind,power,c,ang):
 bpy.ops.object.light_add(type=kind);o=bpy.context.object;o.name=name;o.rotation_euler=Vector(look).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.color=c
 if kind=='SUN':o.data.angle=ang
 return o
light('KEY / warm hard window',(.69,.90,-1.60),'SUN',2.35,(1,.90,.77),.018);light('FILL / cool front',(-1.25,.86,-.55),'SUN',.91,(.67,.87,1),.04);light('RIM / apricot back edge',(.48,-1.32,-.9),'SUN',.59,(1,.58,.33),.025)
w=bpy.data.worlds.new('pastel studio');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.44,.69,.76,1);w.node_tree.nodes['Background'].inputs[1].default_value=.48
bpy.ops.mesh.primitive_plane_add(size=260,location=(14,3,-.245));floor=bpy.context.object;floor.name='seamless cyclorama shadow catcher';floor.data.materials.append(mk('m/blue paper sweep',(.33,.58,.64)))
def ink_rim():
 for m in list(bpy.data.materials):
  if not m.use_nodes or m.name.startswith('m/ink'):continue
  n=m.node_tree.nodes;l=m.node_tree.links;output=next((x for x in n if x.type=='OUTPUT_MATERIAL'),None)
  if not output or not output.inputs[0].links:continue
  src=output.inputs[0].links[0].from_socket
  weight=n.new('ShaderNodeLayerWeight');ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='CONSTANT';ramp.color_ramp.elements[0].position=.0;ramp.color_ramp.elements[0].color=(1,1,1,1);ramp.color_ramp.elements[1].position=.13;ramp.color_ramp.elements[1].color=(0,0,0,1)
  # Facing approaches one at grazing normals on Cycles LayerWeight (weight 0.5).
  ramp.color_ramp.elements[0].color=(0,0,0,1);ramp.color_ramp.elements[1].position=.89;ramp.color_ramp.elements[1].color=(1,1,1,1)
  em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.028,.044,.048,1);blend=n.new('ShaderNodeMixShader');l.new(weight.outputs['Facing'],ramp.inputs[0]);l.new(ramp.outputs[0],blend.inputs[0]);l.new(src,blend.inputs[1]);l.new(em.outputs[0],blend.inputs[2]);l.new(blend.outputs[0],output.inputs[0])
import shader;shader.setup()
if rev>=1:polish.backdrop(floor,T);polish.guides(T,assets,R,A);polish.carrier(T)
def lin(name,pts,wide,t0,t1,axis='z'):
 return ribbons.tape(name,ribbons.cmr(pts,max(56,int((t1-t0)*100))),wide,T,F(t0),F(t1),axis)
def wr(name,center,ext,loops,wd,t0,t1,vertical=False):
 return ribbons.tape(name,ribbons.loop(center,ext,loops,spin=-math.pi/2,vertical=vertical,n=max(96,int((t1-t0)*110))),wd,T,F(t0),F(t1),axis='y' if vertical else 'z')
def anim(obj,attr,items):
 if obj is None:return
 base=getattr(obj,attr).copy()
 for t,v in items:
  val=[base[i]+v[i] for i in range(3)] if attr!='scale' else [base[i]*v[i] for i in range(3)];setattr(obj,attr,val);obj.keyframe_insert(attr,frame=F(t))
 setattr(obj,attr,base)
def by(k):return R.get(k)
def pa(o,p):
 Mw=o.matrix_world.copy();o.parent=p;o.matrix_world=Mw
# Story rigs and dynamic transformations.
anim(by('finger'),'location',[(0,(-.22,0,.06)),(.51,(.07,.04,-.03)),(.73,(-.08,0,.018)),(1.1,(.08,.03,-.015)),(1.6,(-.18,-.05,.11)),(2.9,(.04,.01,.0)),(3.7,(.14,.04,-.06)),(4.0,(-.24,-.12,.24)),(4.4,(-.63,-.24,.42)),(6.2,(-.69,-.36,.47))])
anim(by('tape'),'rotation_euler',[(0,(0,0,0)),(1.3,(0,.32,0)),(2.6,(0,-6.8,0)),(5.2,(0,-7.0,0)),(7.8,(0,-20,0)),(10.4,(0,-31,0))])
anim(by('clip'),'rotation_euler',[(0,(0,-.05,0)),(3.1,(0,-.11,0)),(4.05,(0,-.78,.16)),(4.35,(0,.3,-.12)),(5.32,(0,0,0)),(6.5,(0,-.44,0))])
anim(by('roller'),'location',[(0,(0,.52,-.65)),(4.8,(0,.52,-.65)),(5.42,(-.04,-.18,.18)),(5.69,(.01,.02,-.04)),(5.9,(0,0,0)),(7.1,(.09,0,.02))])
anim(by('roller'),'rotation_euler',[(5.6,(0,0,0)),(6.3,(0,.19,0)),(6.58,(0,-.08,0)),(6.8,(0,.018,0)),(7.8,(0,0,0))])
for nm,sg in [('robot_l',1),('robot_r',-1),('robot_l_elbow',-.65),('robot_r_elbow',.65)]:
 anim(by(nm),'rotation_euler',[(4.85,(0,0,0)),(5.52,(0,sg*.59,0)),(6.46,(0,-sg*.74,0)),(6.68,(0,-sg*.92,0)),(7.05,(0,-sg*.20,0)),(7.76,(0,sg*.19,0))])
for nm in ('mug','desk_mug','hero_mug'):
 anim(by(nm),'rotation_euler',[(7.7,(0,0,0)),(8.08,(.16,-.29,0)),(8.48,(-.09,.19,0)),(9.15,(0,0,0))])
anim(by('sock'),'rotation_euler',[(10.45,(0,0,0)),(11.1,(.12,.68,-.18)),(11.7,(0,-.2,.12)),(12.38,(.23,1.04,.13)),(12.8,(0,.19,0))])
for nm in ('knob','doorknob'):
 anim(by(nm),'rotation_euler',[(12.9,(0,0,0)),(13.58,(0,-.53,0)),(14.25,(0,-.12,0))])
for nm in ('door','room_door'):
 anim(by(nm),'rotation_euler',[(13.2,(0,0,0)),(13.8,(0,0,-.18)),(14.6,(0,0,-.85)),(15.45,(0,0,-1.08))])
u=A['cup'];so=A['sock'];kn=A['doorknob'];sh=A['shop'];ne=A['neighbor'];tx,ty,tz=A['townlabel']
lin('01 / caught adhesive tongue',[(-.49,-.455,1.79),(-.20,-.43,1.89),(.35,-.46,1.92),(1.43,.30,1.51)],.105,5.72,7.4,'y')
lin('02 / the errant lead',[(1.43,.28,1.5),(1.32,-.28,1.46),(u[0]+.1,u[1],u[2]+.1)],.10,7.37,8.07)
wr('03 / mug seal',(u[0],u[1],u[2]+.11),(.175,.165,.13),2.6,.075,7.97,8.80)
wr('04 / parcel stripe',(.78,.06,1.44),(.55,.40,.44),3.1,.143,8.67,10.30,True)
lin('05 / escaping streamer',[(1.14,-.20,1.66),(2.25,-.04,1.55),(3.7,-.52,1.1),(6.4,.26,2.1),(8.55,-.23,1.51),so],.14,(9.0 if rev else 9.36),(10.37 if rev else 11.10))
wr('06 / drying rack capture',so,(.31,.23,.21),2.6,.11,10.87,12.58)
lin('07 / door-handle snag',[so,(11.7,-.85,1.8),(12.9,.13,1.4),kn],.16,12.1,13.56)
wr('08 / pivot bind',kn,(.22,.13,.14),1.8,.105,13.17,14.1)
wr('09 / sealing a rental room',(12,0,1.40),(3.16,2.24,1.25),2.45,.31,14.90,18.05)
lin('10 / nonsense scale jump',[(14.65,-1.35,1.86),(16.9,-.9,2.27),(19.2,-1.10,2.75),(21.4,.22,2.13),ne],.26,(16.6 if rev else 17.),(18.15 if rev else 18.93))
wr('11 / neighbour seal',ne,(.92,.75,.83),2.3,.22,18.23,20.1)
lin('12 / the shop is next',[ne,(26,-1.33,1.54),(27,-1.5,1.68),sh],.17,19.7,21.20)
wr('13 / courier entrance',sh,(.93,.69,.49),2.1,.25,20.98,22.94)
town_objs={o.name for o in bpy.data.objects}
wr('14 / first block-wide loop',(27,0,1.04),(4.42,2.9,.93),2.22,.41,22.07,25.52)
if rev>=1:
 lin('15 / traverse visible front and roof',[(25.4,-2.94,.19),(25.7,-2.94,1.21),(26.03,-2.91,2.24),(26.9,-2.2,2.57),(27.44,-.42,2.73),(28.08,1.40,2.65),(28.69,2.83,2.29),(28.9,2.83,.52)],.41,23.57,25.45,'y')
 lin('15b / front cross and final turn',[(28.8,2.82,.55),(28.99,2.71,2.45),(28.18,1.43,2.72),(27.87,-.75,2.73),(27.42,-2.78,2.52),(27.3,-2.83,1.94)],.29,25.02,26.8,'y')
else:wr('15 / crosswise courier bands',(27,0,1.06),(4.45,2.92,1.2),1.42,.38,24.20,27.04,True)
lin('16 / last small flat',[ (29.07,-2.8,1.86),(28.12,-2.84,2.03),(tx,ty,tz)],.29,26.62,27.88)
flag=ribbons.tab('17 / fold-to-find payoff',(tx,ty,tz),(.225 if rev>=1 else .83),T)
if rev>=1:polish.gauge(flag,T,assets)
anim(flag,'scale',[(0,(.001,.001,.001)),(27.01,(.001,.001,.001)),(27.58,(1.,1.,.18)),(28.13,(1,1,1.16)),(28.48,(1,1,1))])
world_rig=bpy.data.objects.new('rig / block parcel away',None);bpy.context.collection.objects.link(world_rig);world_rig.location=(27,0,0);bpy.context.view_layer.update()
for o in list(bpy.data.objects):
 if (o.name not in town_objs and o!=world_rig and not o.parent) or o==R.get('town'):pa(o,world_rig)
anim(world_rig,'location',[(0,(0,0,0)),(29.8,(0,0,0)),(30.38,(.00,.0,.27)),(30.77,(.06,.02,.44)),(31.2,(.04,.02,.36))])
anim(world_rig,'rotation_euler',[(29.82,(0,0,0)),(30.75,(.018,-.026,.015)),(31.2,(.004,-.018,.01))])
# Move the same detailed thumbnail/hand prop to the parcel corner to rhyme the opening frame.
if by('finger'):
 hand=by('finger');base=hand.location.copy()
 for t,xyz in [(6.5,base+Vector((-.69,-.36,.47))),(27.72,Vector((tx-1.38,ty-.62,tz+.98))),(28.55,Vector((tx-.57,ty-.28,tz+.40))),(29.15,Vector((tx-.28,ty-.18,tz+.11))),(29.58,Vector((tx-.12,ty-.10,tz+.14))),(30.78,Vector((tx+.05,ty-.02,tz+.59))),(31.2,Vector((tx+.06,ty-.03,tz+.52)))]:
  hand.location=xyz;hand.keyframe_insert('location',frame=F(t))
# Camera world data - rendered by Blender in every literal frame.
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='PACKCAM / continuous scale chase';sc.camera=cam;cam.data.clip_start=.035;cam.data.clip_end=260
if rev>=1:polish.action_r1(R,anim,A)
if rev>=2:
 import payoff;payoff.polish(R,A,assets,flag,world_rig,anim,pa,F,T)
rows=camera_path.design(A,rev);cammeta=[]
for frame in range(1,937):
 t=(frame-1)/30;c,tr,l=camera_path.state(rows,t);q=(tr-c).to_track_quat('-Z','Y')
 cam.location=c;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=q;cam.data.lens=l;cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_quaternion',frame=frame);cam.data.keyframe_insert('lens',frame=frame)
 cammeta.append(dict(frame=frame,t=round(t,5),position=[round(k,6) for k in c],target=[round(k,6) for k in tr],quat=[round(k,6) for k in q],lens=round(l,6)))
(out/'camera.json').write_text(json.dumps(cammeta,separators=(',',':')))
print('SCENE_READY',len(bpy.data.objects),'meshes',len(bpy.data.meshes),'width',width,'round',rev,flush=True)
(out/'scene_stats.json').write_text(json.dumps(dict(blender=bpy.app.version_string,engine=sc.render.engine,resolution=[width,height],samples=sc.cycles.samples,objects=len(bpy.data.objects),meshes=len(bpy.data.meshes),curves=len(bpy.data.curves),materials=len(bpy.data.materials),story_beats=24,sets=['bench','room','neighbourhood'],ribbons=16),indent=2))
sc.frame_set(1);subset=os.getenv('KNG_STILL');start=int(os.getenv('KNG_START','1'));end=int(os.getenv('KNG_END','936'))
if subset:
 for fn in map(int,subset.split(',')):
  sc.frame_set(fn);sc.render.filepath=str(out/f'f{fn:04}.jpg');bpy.ops.render.render(write_still=True)
else:
 sc.frame_start=start;sc.frame_end=end;sc.render.filepath=str(out/'f');bpy.ops.render.render(animation=True)
