"""Render three witness frames (true Cycles CPU) of the unanimated source kits; developer helper."""
from pathlib import Path
import sys,math
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assets import build_scene_assets
b=bpy;b.ops.wm.read_factory_settings(use_empty=True);d=build_scene_assets();s=b.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=440;s.render.resolution_y=440;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.world=b.data.worlds.new('pastel ambient');s.world.color=(.45,.47,.46)
s.view_settings.view_transform='Standard';s.view_settings.exposure=0
for name,target,pos,lens in [('desk',(0,0,1.22),(2.9,-4.4,3.5),39),('room',(12,0,1.12),(8,-8.4,5.1),38),('town',(27,0,.77),(23,-8.5,6),36)]:
 tar=Vector(target)
 lights=[]
 for off,col,pow,sz in [((-3,-4,7),(1,.88,.74),870,5),((3,-1,4),(.65,.85,1),330,4),((2,4,5),(1,.76,.55),420,4)]:
  b.ops.object.light_add(type='AREA',location=tar+Vector(off));o=b.context.object;o.data.energy=pow;o.data.color=col;o.data.shape='DISK';o.data.size=sz;o.rotation_euler=(tar-o.location).to_track_quat('-Z','Y').to_euler();lights.append(o)
 b.ops.object.camera_add(location=pos);c=b.context.object;s.camera=c;c.rotation_euler=(tar-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens
 s.render.filepath='/tmp/kng_b_assets_'+name+'.png';b.ops.render.render(write_still=True)
 for o in lights:b.data.objects.remove(o,do_unlink=True)
