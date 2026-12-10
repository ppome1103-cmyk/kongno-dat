"""Animate objects in the original Blender dioramas and render only the moving tile.
Run blender -b -t 2 --python animate.py -- /absolute/track_dir shot_numbers ...
No original plates are overwritten. All times are loop phases, not output FPS.
"""
import sys,math,json,bpy
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:]; folder=Path(args[0]).resolve(); track=int(folder.name[-2:]); shots=list(map(int,args[1:])); current=-1; fan_groups=[]
def render_motion(scene,i):
    out=folder/'motion'/('s%02d'%i);out.mkdir(exist_ok=True,parents=True)
    objs=list(scene.objects); base={o.name:o.matrix_world.copy() for o in objs}
    def trans(o,v):o.matrix_world=Matrix.Translation(Vector(v))@base[o.name]
    def rotation(o,c,a):o.matrix_world=Matrix.Translation(c)@Matrix.Rotation(a,4,'Y')@Matrix.Translation(-c)@base[o.name]
    def scale_local(o,s):
        loc,rot,sc=base[o.name].decompose()
        o.matrix_world=Matrix.LocRotScale(loc,rot,Vector([s[k]*sc[k] for k in range(3)]))
    group=[]
    if track==2: group=[o for center,os in fan_groups for o in os]
    elif i==0:group=[o for o in objs if o.name.startswith(('sleep torso','mouth','Text')) and (o.location.y>.6 and o.location.z<2.1 and o.location.x>0)]
    elif i==2:group=[o for o in objs if o.name.startswith('pillow fort') and o.location.z>.6]
    elif i==4:group=[o for o in objs if o.name.startswith('folded towel')]
    elif i==9:group=[o for o in objs if o.name.startswith('egg')]
    assert group, f'empty subject {i}'
    print('ACTORS',i,[o.name for o in group],flush=True)
    # Bound moving mesh at full poses, with breathing room for shadows and bounces.
    def pose(t):
        a=t*math.tau
        if track==2:
            for c,blades in fan_groups:
                for o in blades:rotation(o,c,a/3)
        elif i==0:
            wave=.5-.5*math.cos(a)
            for o in group:
                if o.name.startswith('sleep torso'):scale_local(o,(1,1+.14*wave,1+.65*wave));o.location.z+=.09*wave
                elif o.name.startswith('Text'):trans(o,(0,0,.34*wave))
                else:scale_local(o,(1+.6*wave,1,1+.6*wave))
        elif i==2:
            for k,o in enumerate(sorted(group,key=lambda o:o.location.y)):
                wave=max(0,math.sin(a-k*.51))**4
                trans(o,(0,0,.49*wave))
        elif i==4:
            for k,o in enumerate(sorted(group,key=lambda o:o.location.x)):
                val=math.sin(a-k*.56)
                loc,rot,sc=base[o.name].decompose()
                pivot=loc+Vector((0,0,.5))
                o.matrix_world=Matrix.Translation(pivot)@Matrix.Rotation(val*.32,4,'X')@Matrix.Translation(-pivot)@base[o.name]
        elif i==9:
            for k,o in enumerate(sorted(group,key=lambda o:o.name)):
                rise=max(0,math.sin(a-k*.66))**2
                trans(o,(0,0,.33*rise))
        bpy.context.view_layer.update()
    coords=[]
    for j in range(10):
        pose(j/10)
        for o in group:
            if o.type not in ('FONT','MESH'):continue
            for corner in o.bound_box:
                p=world_to_camera_view(scene,scene.camera,o.matrix_world@Vector(corner));coords.append((p.x,p.y))
    x0=max(0,min(x for x,y in coords)-.07);x1=min(1,max(x for x,y in coords)+.07)
    y0=max(0,min(y for x,y in coords)-.045);y1=min(1,max(y for x,y in coords)+.045)
    scene.render.use_border=True;scene.render.use_crop_to_border=True
    scene.render.border_min_x=x0;scene.render.border_max_x=x1;scene.render.border_min_y=y0;scene.render.border_max_y=y1
    scene.render.resolution_percentage=60;scene.cycles.samples=5;scene.cycles.seed=2;scene.render.image_settings.color_mode='RGB'
    W,H=648,1152
    # Blender uses floor for both raster endpoints.
    xx=int(x0*W);yy=H-int(y1*H)
    (out/'geometry.json').write_text(json.dumps(dict(virtual=[W,H],xy=[xx,yy],phases=12,cycles=4 if track==2 else 2)))
    for j in range(12):
        pose(j/12);scene.render.filepath=str(out/('%02d.png'%j));bpy.ops.render.render(write_still=True)
for current in shots:
    text=(folder/'render.py').read_text()
    if track==2: text=text.split("args=sys.argv[sys.argv.index('--')")[0]
    else: text=text.split("if __name__=='__main__':")[0]
    text=text.replace('bpy.ops.render.render(write_still=True)','render_motion(bpy.context.scene,i)')
    env={'__file__':str(folder/'render.py'),'render_motion':render_motion};exec(compile(text,'authored-renderer','exec'),env)
    if track==2:
        fan_groups.clear(); orig=env['fan']
        def livefan(p,s=1):
            before=set(bpy.data.objects);orig(p,s)
            now=set(bpy.data.objects)-before
            blades=[o for o in now if o.type=='MESH' and abs(o.scale.x-.18*s)<.0001 and abs(o.scale.z-.5*s)<.0001]
            assert len(blades)==3
            fan_groups.append((Vector(p)+Vector((0,0,1.5*s)),blades))
        env['fan']=livefan
    env['scene' if track==2 else 'setup'](current)
