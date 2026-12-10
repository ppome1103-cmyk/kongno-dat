"""Before any production scene: real moving 3D camera, indexed frames 1..30.
BLENDER_ENGINE default CYCLES; CPU fallback avoids headless display dependencies.
"""
import bpy,math,os,sys
from mathutils import Vector
b=bpy; b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
engine=os.environ.get('KNG_ENGINE','CYCLES');s.render.engine=engine
if engine=='CYCLES':s.cycles.device='CPU';s.cycles.samples=1;s.cycles.use_denoising=False
s.render.threads_mode='FIXED';s.render.threads=5
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.render.fps=30;s.frame_start=1;s.frame_end=30
s.render.image_settings.file_format='PNG';s.render.filepath=os.environ['KNG_TEST']+'/f'
s.world=b.data.worlds.new('milky teal');s.world.color=(.28,.34,.32)
def mat(name,c):
 m=b.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.62;return m
b.ops.mesh.primitive_torus_add(major_radius=.84,minor_radius=.18,major_segments=48,minor_segments=12,location=(0,0,1.12),rotation=(1.12,.12,0));o=b.context.object;o.data.materials.append(mat('tangerine',(.85,.12,.035)))
b.ops.mesh.primitive_plane_add(size=200);b.context.object.data.materials.append(mat('pool',(.03,.46,.47)))
for i,(xyz,power,hue) in enumerate([((2,-3,6),420,(1,.8,.5)),((-4,-1,3),240,(.4,.8,1)),((1,4,4),410,(1,.55,.28))]):
 b.ops.object.light_add(type='AREA',location=xyz);l=b.context.object;l.data.energy=power;l.data.color=hue;l.data.shape='DISK';l.data.size=3;l.rotation_euler=(Vector((0,0,.9))-l.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add();s.camera=b.context.object;s.camera.data.lens=40
for i in range(1,31):
 t=(i-1)/29;ang=-1.67+.67*t;c=s.camera;c.location=(3.6*math.cos(ang),3.6*math.sin(ang),1.85+.52*t);c.rotation_euler=(Vector((0,0,1.05))-c.location).to_track_quat('-Z','Y').to_euler();c.keyframe_insert('location',frame=i);c.keyframe_insert('rotation_euler',frame=i)
b.ops.render.render(animation=True)
# Evaluated camera, no subject/scene data; allows third-party motion verification.
import json
rows=[]
for f in range(1,31):
 s.frame_set(f);c=s.camera.evaluated_get(b.context.evaluated_depsgraph_get());rows.append(dict(frame=f,t=round((f-1)/30,5),position=list(c.matrix_world.translation),quat=list(c.matrix_world.to_quaternion()),target=[0,0,1.05],lens_mm=c.data.lens))
open(os.path.join(os.environ['KNG_TEST'],'camera.json'),'w').write(json.dumps(rows))
