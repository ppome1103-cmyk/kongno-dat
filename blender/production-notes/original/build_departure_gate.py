"""Generate the original Night Ferry validator. Blender 4.3; pass -- [draft|final|detail|anim|build].
Run from any cwd. Optional source inputs live in ../free_sample; final blend is self-contained.
Requires Noto Sans CJK and DejaVu Sans Mono only to rebuild embossed artwork, not to open the blend."""
import bpy, math, sys, random
from math import pi, sin, cos, radians
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
base=P.parent; pre=base/'preview'; pre.mkdir(exist_ok=True)
SAMPLE=base/'free_sample'
mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv and sys.argv.index('--')+1<len(sys.argv) else 'build'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.threads_mode="FIXED";s.render.threads=2
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.0
s.render.fps=24;s.frame_start=1;s.frame_end=72
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Twilight with a real sky');s.world.use_nodes=True
w=s.world.node_tree;w.nodes.clear()
bg=w.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.38,.49,.58,1); bg.inputs[1].default_value=.36
o=w.nodes.new('ShaderNodeOutputWorld'); w.links.new(bg.outputs['Background'],o.inputs['Surface'])
def loadim(path,space=None):
    i=bpy.data.images.load(str(path),check_existing=True)
    if space:i.colorspace_settings.name=space
    i.pack();return i
sky=SAMPLE/'kloppenheim_06_puresky_1k.hdr'
if sky.exists():
    n=w.nodes.new('ShaderNodeTexEnvironment'); n.image=loadim(sky); w.links.new(n.outputs['Color'],bg.inputs[0])
    tex=w.nodes.new('ShaderNodeTexCoord'); mp=w.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value[2]=radians(118)
    w.links.new(tex.outputs['Generated'],mp.inputs[0]);w.links.new(mp.outputs[0],n.inputs[0])
def col(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
asset=col('JMH02 • Night Ferry Validator');stage=col('STUDIO • quay and light');cams=col('CAMERAS • review only')
asset.asset_mark();asset.asset_data.description='밤배 개찰대. 미터 단위, 정면 -Y, 원점 바닥. 24fps, 1-72f의 시각 전환과 승선권 배출.'
for t in ['prop','harbour','animated','Korea','ticket']:asset.asset_data.tags.new(t)
def place(obj,c):
    for oc in list(obj.users_collection):oc.objects.unlink(obj)
    c.objects.link(obj)
def empt(name,xyz,c=asset,par=None):
    o=bpy.data.objects.new(name,None);c.objects.link(o);o.empty_display_type='PLAIN_AXES';o.empty_display_size=.07
    o.parent=par;o.location=xyz;return o
root=empt('ROOT | JMH-02 • pier-mounted, 1 Blender unit = 1 m',(0,0,0))
def pose(o,name,xyz,c=asset,par=None,mat=None):
    o.name=name;place(o,c)
    o.parent=par if par is not None else (root if c==asset else None)
    o.location=xyz
    if mat is not None:o.data.materials.append(mat)
    return o
def lin(v):
    a=int(v,16)/255;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
def rgba(h):return tuple(lin(h[i:i+2]) for i in (0,2,4))+(1,)
def mat(name,h,rough=.4,metal=0,grain=0,coat=0,emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=rgba(h);m.use_nodes=True;nt=m.node_tree
    pr=nt.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=rgba(h)
    pr.inputs['Roughness'].default_value=rough;pr.inputs['Metallic'].default_value=metal
    pr.inputs['Coat Weight'].default_value=coat;pr.inputs['Coat Roughness'].default_value=.25
    if emission:pr.inputs['Emission Color'].default_value=rgba(h);pr.inputs['Emission Strength'].default_value=emission
    if grain:
        tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=170.0; n.inputs['Detail'].default_value=2.0
        b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=grain;b.inputs['Distance'].default_value=.0007
        nt.links.new(tc.outputs['Object'],n.inputs[0]);nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],pr.inputs['Normal'])
    return m
sea=mat('01 · blue-green fired enamel','377372',.33,.24,.22,.35)
navy=mat('02 · deep patrol petrol','183D43',.36,.33,.13,.22)
oat=mat('03 · steamed-milk porcelain','DDD6B6',.34,.16,.09,.2)
rust=mat('04 · vermilion marine enamel','B6553A',.33,.25,.09,.33)
dark=mat('05 · blackout gasket','15272A',.58,.05,.2)
brass=mat('06 · brushed aged brass','AA8257',.31,.77,.16)
lightbrass=mat('07 · satin gold lip','CAAF76',.29,.7)
ink=mat('08 · charcoal silk print','193C3E',.54)
white=mat('09 · warm ivory ink','F3E3C0',.43)
ticketbg=mat('10 · ticket paper edge','D0B585',.83)
flap=mat('11 · split-flap charcoal','263335',.55,.12,.09)
signal=mat('12 · amber prismatic lens','F5AD41',.25,.07,0,.24,.5)
lineblue=mat('13 · route ink','638E8C',.48)
gnd=mat('14 · cool concrete plinth','717B79',.85,.03,.55)
bgmat=mat('15 · charcoal blue cyclorama','526369',.78,.01,.12)
matdeck=mat('16 · old oiled teak','493F36',.65,.03,.3)
ver=mat('17 · recessed rubber vermilion','6C4435',.52,.15)
# Real CC0 material, kept as a small insert rather than pasted over the hero.
side=mat('18 · hardware hatch / ambientCG Painted Metal 002 (CC0)','375D6A',.48,.20)
maps=SAMPLE/'PaintedMetal002'
if maps.exists():
    nt=side.node_tree;pr=nt.nodes.get('Principled BSDF');uv=nt.nodes.new('ShaderNodeTexCoord')
    for kind,colors in [('Color','sRGB'),('NormalGL','Non-Color'),('Roughness','Non-Color'),('Metalness','Non-Color')]:
        path=maps/('PaintedMetal002_1K-JPG_'+kind+'.jpg')
        if not path.exists():continue
        n=nt.nodes.new('ShaderNodeTexImage');n.image=loadim(path,colors);nt.links.new(uv.outputs['UV'],n.inputs[0])
        if kind=='Color':
            mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.24;mix.inputs[1].default_value=rgba('456D6C')
            nt.links.new(n.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],pr.inputs['Base Color'])
        elif kind=='NormalGL':
            nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.16;nt.links.new(n.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],pr.inputs['Normal'])
        else:nt.links.new(n.outputs[0],pr.inputs['Metallic' if kind=='Metalness' else 'Roughness'])
def finish(o,amt=0,segments=3,weighted=True):
    if amt:
        b=o.modifiers.new('Light-catching rolled edges','BEVEL');b.width=amt;b.segments=segments;b.harden_normals=True
        if weighted:
            wn=o.modifiers.new('Face weighted normals','WEIGHTED_NORMAL');wn.keep_sharp=True
    return o
def box(name,xyz,size,m,b=.01,c=asset,par=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object
    for v in o.data.vertices:v.co.x*=size[0];v.co.y*=size[1];v.co.z*=size[2]
    return finish(pose(o,name,xyz,c,par,m),b)
def cyl(name,xyz,r,depth,m,axis='Z',v=40,b=.001,c=asset,par=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=depth)
    o=pose(bpy.context.object,name,xyz,c,par,m)
    if axis=='Y':o.rotation_euler.x=pi/2
    if axis=='X':o.rotation_euler.y=pi/2
    for q in o.data.polygons:q.use_smooth=len(q.vertices)==4
    return finish(o,b,2)
def raw(name,xyz,vs,fs,m,b=0,c=asset,par=None):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);c.objects.link(o)
    return finish(pose(o,name,xyz,c,par,m),b)
def curve(name,points,m,r=.004,c=asset,par=None,closed=False):
    d=bpy.data.curves.new(name,'CURVE'); d.dimensions='3D';d.resolution_u=2;d.bevel_depth=r;d.bevel_resolution=3
    sp=d.splines.new('POLY');sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*co,1)
    sp.use_cyclic_u=closed
    o=bpy.data.objects.new(name,d);c.objects.link(o);return pose(o,name,(0,0,0),c,par,m)
def profile(name,levels,m,bevel=.003,par=None):
    vs=[]; n=10
    for z,w,d,r,y in levels:
        for cx,cy,start in [(w*.5-r,d*.5-r,0),(-w*.5+r,d*.5-r,90),(-w*.5+r,-d*.5+r,180),(w*.5-r,-d*.5+r,270)]:
            for j in range(n):
                a=radians(start+j*90/(n-1));vs.append((cx+r*cos(a),y+cy+r*sin(a),z))
    N=n*4;fs=[tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))]
    for i in range(len(levels)-1):
        for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    o=raw(name,(0,0,0),vs,fs,m,bevel,par=par)
    for poly in list(o.data.polygons)[2:]:poly.use_smooth=True
    return o
fontfiles={'latin':'/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','bold':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','mono':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf','kr':'/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'}
fonts={k:(bpy.data.fonts.load(v) if Path(v).exists() else bpy.data.fonts.get('Bfont')) for k,v in fontfiles.items()}
def label(name,t,xyz,h,m=white,font='bold',align='CENTER',rot=(pi/2,0,0),par=None):
    cu=bpy.data.curves.new(name,'FONT');cu.body=t;cu.font=fonts[font];cu.size=1;cu.align_x=align;cu.align_y='CENTER'
    cu.resolution_u=8
    o=bpy.data.objects.new(name,cu);asset.objects.link(o);pose(o,name,xyz,asset,par,m);o.rotation_euler=rot
    # normalize graphic height in metres (CJK and Latin have different em boxes).
    xs=[q[1] for q in o.bound_box] if False else []
    bpy.context.view_layer.update()
    bds=[v[1] for v in o.bound_box];scale=h/max(.02,max(bds)-min(bds));o.scale=(scale,)*3
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.name=name+' • outlined lettering';new=bpy.data.objects.new(name+' ink',me);asset.objects.link(new);new.parent=o.parent;new.location=o.location;new.rotation_euler=o.rotation_euler;new.scale=o.scale
    bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(cu)
    return new
def bolt(name,x,y,z,face='front',r=.011):
    axis='Y' if face=='front' else 'X'
    cyl(name+' washer',(x,y,z),r*1.25,.0028,dark,axis,22,.0004);shift=.0027
    xyz=(x,y-shift,z) if face=='front' else (x+shift,y,z)
    cyl(name+' hex',xyz,r,.006,brass,axis,6,.0007)
def crease(name,x,y,z,w,h,m=dark):
    return box(name,(x,y,z),(w,.003,h),m,min(.001,h/4))
def meshfront(name,points,y,depth,m):
    vs=[(x,y,z) for x,z in points]+[(x,y+depth,z) for x,z in points];n=len(points)
    fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return raw(name,(0,0,0),vs,fs,m,.0025)
# Plinth: inset concrete, twin enamel uprights and hollow space under the machine.
profile('Anchor • chamfered cast concrete',[(0,.78,.56,.08,0),(.028,.82,.60,.08,0),(.111,.82,.60,.08,0),(.136,.78,.56,.08,0)],gnd)
profile('Floating shadow seal',[(.136,.64,.46,.075,0),(.151,.66,.47,.075,0)],dark)
profile('Pedestal • radiused collar',[(.145,.64,.45,.065,0),(.187,.66,.46,.06,0),(.22,.56,.36,.05,0)],navy)
for x in (-.231,.231):
    leg=box('Enamel pressed side foot',(x,.010,.376),(.108,.27,.37),sea,.035);leg.rotation_euler.y=(.055 if x<0 else -.055)
    for dy in (-.057,0,.057):box('Foot side fluting',(x+(.054 if x>0 else -.054),.01+dy,.378),(.005,.009,.252),navy,.002)
for x in (-.306,.306):
    for y in (-.180,.180):cyl('Anchor nut',(x,y,.155),.024,.019,brass,'Z',6,.002)
# Custom multi-section cabinet narrows over the open pedestal.
profile('Body • one formed enamel casting',[(.47,.68,.40,.075,.025),(.50,.76,.43,.08,.018),(.59,.84,.47,.095,.011),(.76,.88,.49,.105,.012),(1.46,.96,.50,.112,.012),(1.69,.94,.485,.105,.014),(1.77,.87,.452,.092,.018)],sea,.002)
profile('Lower scuff rail',[(.484,.709,.42,.075,.023),(.509,.77,.44,.085,.020),(.53,.788,.450,.085,.015)],navy)
profile('Milkglass top collar',[(1.715,.92,.493,.102,.014),(1.739,.919,.490,.099,.015)],oat)
# Oversailing hood: different front, rear and side profiles (no rectangular box roof).
hoodlvl=[(-.375,1.81,.48),(-.349,1.845,.515),(-.21,1.898,.532),(-.065,1.92,.526),(.079,1.905,.510),(.226,1.855,.472),(.304,1.808,.432)]
def canopy(name,delta,thick,m):
    vs=[];N=len(hoodlvl)
    for j in (0,1):
        for y,z,hw in hoodlvl:
            for x in (-hw,hw):vs.append((x,y,z+delta-j*thick))
    fs=[]
    for i in range(N-1):
        a=2*i;c0=N*2
        fs.extend([(a,a+1,a+3,a+2),(a+c0+2,a+c0+3,a+c0+1,a+c0),(a+2,a+2+c0,a+c0,a),(a+1,a+1+c0,a+c0+3,a+3)])
    fs.extend([(0,N*2,N*2+1,1),(N*2-2,N*2-1,N*4-1,N*4-2)])
    return raw(name,(0,0,0),vs,fs,m,.010)
canopy('Swept storm awning • shell',0,.041,rust);canopy('Awning • floating warm lining',-.044,.013,oat)
for sy in (-1,1):
    curve('Brass rolled hood piping',[(sy*(hw-.001),y,z-.032) for y,z,hw in hoodlvl],lightbrass,.005)
    curve('Cast hood bracket',[(sy*.39,-.202,1.665),(sy*.42,-.263,1.70),(sy*.439,-.298,1.785)],brass,.0104)
# Sign band under awning.
box('Header • warm enamel',(0,-.227,1.666),(.847,.045,.117),oat,.022)
label('Title','밤배',(-.21,-.252,1.665),.065,ink,'kr')
label('Header roman','NIGHT FERRY',(.133,-.252,1.689),.026,ink)
label('Header small','J A N M U L G Y E O L    /    0 2',(.13,-.252,1.641),.012,ink,'mono')
# Geometric swallows / wave mark, an original house crest.
for k in (0,1):
    x=-.353;z=1.681-k*.031
    curve('Twin gull emblem',[(x-.029,-.254,z+.006),(x-.013,-.254,z+.009),(x,-.254,z-.005),(x+.013,-.254,z+.009),(x+.029,-.254,z+.006)],rust,.0027)
# Graphic split drums: real discrete mesh leaves rotating in depth, not numbers added after rendering.
box('Mechanical readout • recess',(0,-.238,1.469),(.824,.045,.224),dark,.021)
for x in (-.395,.395):box('Gasket side stile',(x,-.284,1.465),(.031,.123,.235),navy,.012)
for z in (1.355,1.582):box('Gasket header/sill',(0,-.276,z),(.804,.131,.027),navy,.012)
box('Latch brow brass',(0,-.314,1.59),(.712,.05,.010),brass,.004)
for x in (-.306,-.105,.102,.303):
    cyl('Horizontal drum axle',(x,-.271,1.469),.012,.105,brass,'X',20,.001)
for x in (-.282,-.146,.146,.282):
    for ax in (-.058,.058):box('Readout • micro bearing ear',(x+ax,-.328,1.47),(.008,.017,.018),brass,.002)
for x,t,next_t,offset in [(-.264,'2','2',0),(-.124,'1','1',0),(.111,'3','4',1),(.251,'9','0',0)]:
    rotor=empt('DRUM '+t+' → '+next_t,(x,-.266,1.469),par=root)
    RR=.069
    for j,letter in enumerate([t,next_t,'–','–']):
        a=j*pi/2;co=cos(a);si=sin(a)
        leaf=box('Mechanical card '+letter,(0,-RR*co,-RR*si),(.124,.006,.137),flap,.004,par=rotor);leaf.rotation_euler.x=a
        rr=RR+.0038
        if j<2:label('Flap legend '+letter,letter,(0,-rr*co,-rr*si),.105,white,'mono',rot=(pi/2+a,0,0),par=rotor)
    if t!=next_t:
        for fr,val in [(1,0),(27+offset,0),(32+offset,-1.64),(36+offset,-pi/2),(72,-pi/2)]:
            rotor.rotation_euler.x=val;rotor.keyframe_insert(data_path='rotation_euler',frame=fr)
for z in (1.444,1.495):cyl('Readout colon',(-.006,-.335,z),.009,.005,oat,'Y',24,.0007)
# Route strip: physical silkscreen and inset rivets.
box('Enamel journey plate',(0,-.250,1.281),(.818,.026,.102),navy,.012)
label('Origin caption','잔물결항',(-.235,-.264,1.283),.030,oat,'kr')
label('End caption','달물금',(.247,-.264,1.283),.03,oat,'kr')
curve('Route • physical silk',[(-.087,-.266,1.282),(-.052,-.266,1.282),(-.027,-.266,1.301),(.023,-.266,1.301),(.049,-.266,1.282),(.075,-.266,1.282)],lightbrass,.0028)
for x in (-.091,.082):cyl('Route station bullet',(x,-.265,1.282),.007,.004,oat,'Y',20,.0005)
# Controls and curved ticket issuing from a real aperture.
box('Printer access • cream',(0,-.238,1.066),(.814,.058,.282),oat,.02)
label('Instruction','승선권',(-.128,-.27,1.164),.032,ink,'kr');label('Feed mark','BOARDING PASS',(-.127,-.27,1.122),.014,ink,'mono')
box('Printer grommet',(-.115,-.279,1.041),(.431,.051,.065),brass,.013)
box('Ticket aperture',(-.115,-.306,1.044),(.379,.008,.035),dark,.007)
for x in (-.352,.353):
    for z in (.967,1.165):bolt('Service panel screw',x,-.27,z,r=.007)
for x,z,r0,m0 in [(.268,1.081,.069,brass),(.268,1.081,.055,dark),(.268,1.081,.048,signal)]:
    y=-.278 if m0==brass else (-.291 if m0==dark else -.300);cyl('Press-to-issue lens',(x,y,z),r0,.020,m0,'Y',48,.004)
label('Illuminated press','발권',(.268,-.311,1.081),.021,ink,'kr')
label('Switch note','PUSH',(.268,-.270,.984),.012,ink,'mono')
for ax in (-.010,0,.010):crease('Arrow key groove',-.35+ax,-.269,1.048,.005,.019,brass)
# Drowned paper edge and curling print with explicit UV coordinates.
pm=bpy.data.materials.new('19 · original screen printed boarding pass');pm.use_nodes=True;nt=pm.node_tree;pbr=nt.nodes.get('Principled BSDF');pbr.inputs['Roughness'].default_value=.74
tex=nt.nodes.new('ShaderNodeTexImage');tex.image=loadim(P/'ticket_print.png');nt.links.new(tex.outputs['Color'],pbr.inputs['Base Color'])
w0=.231; rows=26; vs=[];fs=[]
for j in range(rows+1):
    t=j/rows
    y=-.367*t+.068*t*t;z=.009*sin(t*pi)-.195*t*t
    for xx in (-.5,.5):vs.append((xx*w0,y,z+xx*.004*t))
for j in range(rows):fs.append((2*j+1,2*j,2*j+2,2*j+3))
paper=raw('PASS • curved ticket with serial print',(-.115,-.309,1.048),vs,fs,pm)
paper.data.materials.append(ticketbg);uv=paper.data.uv_layers.new(name='Original Ticket')
for poly in paper.data.polygons:
    for li in poly.loop_indices:
        vi=paper.data.loops[li].vertex_index;uv.data[li].uv=(1.0 if vi%2 else 0.0,1.0-(vi//2)/rows)
so=paper.modifiers.new('Physical paper', 'SOLIDIFY');so.thickness=.0015;so.material_offset=1
for fr,scale in [(1,.11),(23,.11),(34,.42),(47,1.0),(72,1.0)]:
    paper.scale=(1,scale,scale);paper.keyframe_insert(data_path='scale',frame=fr)
# Enamel return tray: original curved U cross-section; vertical flanges separate the paper from wind.
for x in (-.275,.045):
    curve('Bent wire catcher • side',[(x,-.249,.89),(x,-.337,.842),(x,-.50,.785),(x,-.575,.795),(x,-.59,.82)],brass,.007)
for j in range(5):
    x=-.265+j*.074
    curve('Ticket tray • bent longitudinal rod',[(x,-.258,.863),(x,-.35,.826),(x,-.508,.770),(x,-.57,.783),(x,-.58,.809)],navy,.0042)
curve('Front catcher rail',[(-.282,-.58,.809),(.052,-.58,.809)],navy,.006)
# Bottom panel with louvers and service tag.
box('Low intake • inset',(0,-.222,.68),(.62,.03,.126),navy,.014)
for i in range(15):
    x=-.265+i*.0376; o=box('Acoustic drain louver',(x,-.244,.683),(.010,.014,.081),sea,.003);o.rotation_euler.y=-.23
label('Serial badge','P / 02',(.288,-.25,.88),.024,oat,'mono')
# Side service hatch is camera-facing at +X; far side/rear also finished.
box('Starboard screwed service hatch',(.464,.028,1.163),(.041,.318,.457),side,.014)
for yy in (-.087,.146):
    for zz in (.997,1.331):bolt('Hatch',.486,yy,zz,'side',.008)
for yy in (-.045,-.011,.023,.057,.091):
    sl=box('Side recessed rib',(.486,yy,1.06),(.005,.010,.105),dark,.002)
for j in range(3):box('Rear fluted service rib',(0,.253,1.1+j*.048),(.539,.012,.011),navy,.003)
box('Rear access emboss',(0,.239,.79),(.600,.034,.288),navy,.021)
for x in (-.25,.25):
    for z in (.70,.88):cyl('Rear screw',(x,.259,z),.007,.005,brass,'Y',18,.001)
# Double-sided projecting stop marker, readable from down the pier.
for zz in (1.36,1.57):
    bar=box('Sign bracket',(.50,.095,zz),(.213,.052,.035),brass,.006);bar.rotation_euler.y=-.09
o=cyl('Roundel • marine finish',(.611,.049,1.551),.142,.038,navy,'Y',72,.008)
cyl('Roundel • outer brass ring',(.611,.0255,1.551),.129,.007,lightbrass,'Y',64,.002)
cyl('Roundel • enamel face',(.611,.020,1.551),.117,.006,rust,'Y',64,.002)
label('Stop number','02',(.611,.0150,1.571),.068,white,'mono')
label('Stop subtitle','PIER',(.611,.015,1.501),.018,white,'bold')
cyl('Reverse roundel',(.611,.072,1.551),.124,.005,oat,'Y',64,.002)
label('Reverse stop mark','02',(.611,.075,1.551),.069,ink,'mono',rot=(pi/2,0,pi))
# Back side on approach: different graphic mark; no detailed industrial mechanism is represented.
for f in fonts.values():
    if f and f.users==0 and f.name!='Bfont':bpy.data.fonts.remove(f)
# Simple studio environment; optional use only. No outside asset has been photographed and pasted in.
plane=box('Cyclorama ground',(0,0,-.12),(220,220,.22),bgmat,.0,c=stage)
def light(name,loc,color,power,size,target):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size
    ob=bpy.data.objects.new(name,d);stage.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def camera(name,loc,target,d):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=d;data.clip_start=.01;data.clip_end=400
    o=bpy.data.objects.new(name,data);cams.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
light('Key • large window',(-2.3,-3.4,4.4),(1.0,.88,.72),330,3.1,(0,0,.92))
light('Fill • cool quay canopy',(2.3,-1.6,2.7),(.62,.84,1.0),180,2.5,(0,0,1.15))
light('Rim • amber from pier',(.9,2.2,3.1),(1.0,.71,.43),270,1.9,(0,0,1.24))
hero=camera('A • whole / product portrait',(2.5,-5.55,2.60),(.035,-.04,.96),2.67)
detail=camera('B • reader and ticket insert',(.92,-3.16,1.92),(-.012,-.22,1.33),1.40)
s.timeline_markers.new('Paper at rest; next boat 21:39',frame=1);s.timeline_markers.new('Minute drums turn',frame=28);s.timeline_markers.new('21:40 / ticket out',frame=47)
s.camera=hero;s.frame_set(54);s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=44;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.sample_clamp_indirect=2.0
s.render.resolution_x=1024;s.render.resolution_y=870;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False;s.render.filepath='//../preview/gate_hero.png'; s['EDITOR NOTES']='Append collection JMH02 only. Cameras/lighting separate. Front -Y; MCUs 28–47 @24fps. This original is fictional. No purchased source geometry.'
s['THIRD_PARTY']='Lighting: Kloppenheim 06 (Pure Sky), Greg Zaal / Jarod Guest (CC0); hatch maps: ambientCG Painted Metal 002 (CC0). Original signs rendered into artwork / curves converted to mesh.'
bpy.context.view_layer.objects.active=root;root.select_set(True)
# User opens into a correctly framed scene, not an arbitrary world-origin view.
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
for img in bpy.data.images:
    if img.packed_file:img.filepath='//packed/'+Path(img.filepath).name
if mode=='draft':
    s.cycles.samples=5;s.render.resolution_percentage=52;s.render.filepath=str(pre/'_draft.png');bpy.ops.render.render(write_still=True)
elif mode=='final' or mode=='build':
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'night_ferry_gate.blend'),compress=True)
    if mode=='final':
        s.render.filepath=str(pre/'gate_hero.png');bpy.ops.render.render(write_still=True)
        s.camera=detail;s.render.resolution_x=960;s.render.resolution_y=660;s.cycles.samples=44;s.render.filepath=str(pre/'gate_detail.png');bpy.ops.render.render(write_still=True)
elif mode=='detail':
    s.camera=detail;s.cycles.samples=8;s.render.resolution_percentage=62;s.render.filepath=str(pre/'_detaildraft.png');bpy.ops.render.render(write_still=True)
