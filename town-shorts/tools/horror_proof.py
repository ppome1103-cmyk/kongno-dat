"""Render an original two-figure exercise; no imported rig, audio or film assets."""
import json
import math
from pathlib import Path
import random
import struct
import sys
import wave

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from horror_motion import Cue, FPS, RATE, SAMPLES, direct_town, gate_wav

if not bpy.app.background or bpy.data.filepath or "--" not in sys.argv:
    raise RuntimeError("Use a fresh Blender background process and supply a new output folder")
args = sys.argv[sys.argv.index("--")+1:]
out = Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=False)
(out/"frames").mkdir()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
n = 96
cue = Cue()


def make(name, xyz, size=None, color=None, parent=None, radius=0.035):
    mesh = None
    if size:
        mesh = bpy.data.meshes.new(name)
        x,y,z = [v/2 for v in size]
        mesh.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
                          (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                         [], [(3,2,1,0),(4,5,6,7),(0,1,5,4),
                              (1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    o.parent = parent
    o.location = xyz
    if size:
        o.color = (*color,1)
        if radius:
            bevel = o.modifiers.new("Round corners","BEVEL")
            bevel.width, bevel.segments = min(radius, min(size)*.26), 3
    else:
        o.empty_display_size = .17
    return o


# Coordinates in a small independent test room; front faces point along +Y.
dark = (.016,.029,.032)
jade = (.091,.20,.174)
ivory = (.79,.80,.68)
rust = (.47,.155,.048)
steel = (.25,.295,.29)
make("Floor",(0,0,-.08),(18,22,.16),steel)
make("Rear",(0,-3.6,4.5),(17,.27,9),jade)
make("Ceiling",(0,1.8,8.61),(16,12,.16),(.14,.205,.19))
for y in (-2.9, -.4, 2.1, 4.6):
    make("Housing",(0,y,8.41),(7.5,.76,.25),steel)
    for dy in (-.16,.16):
        make("Tube",(0,y+dy,8.23),(6.8,.22,.14),(.83,.94,.88))
for x in range(-5,6):
    make("Panel seam",(x,-3.45,4.3),(.019,.026,8.6),dark,radius=0)
for z in (.37, 2.08, 6.62, 7.08):
    make("Trim",(0,-3.4,z),(16,.19,.087),steel)
make("Light",(0,-3.32,6.84),(14,.17,.24),(.85,.99,.96))
for side in (-1,1):
    make("Wall",(4.45*side,.7,4.1),(.21,14,8.2),(.19,.28,.27))
    for y in range(-2,6,2):
        make("Post",(4.27*side,y,4.0),(.28,.21,8),steel)
    make("Call panel",(side*3.39,-3.28,3.84),(.65,.23,1.37),dark)
    for z in [3.49,3.82,4.15]:
        make("Button",(side*3.39,-3.132,z),(.31,.12,.19),rust if z>4 else ivory)
    make("Side rail",(3.71*side,0,2.66),(.17,9,.17),steel)
make("Lift indicator",(0,-3.22,5.83),(2.22,.36,.78),dark)
for x in (-.76,-.38,0,.38,.76):
    make("Status",(x,-3.019,5.83),(.19,.069,.23),rust if x==0 else jade)
# Foreground edges make the change in viewing height visible.
for side in (-1,1):
    make("Near box",(side*2.58,2.12,1.28),(1.28,1.22,2.56),jade)
    make("Near rim",(side*2.58,2.12,2.54),(1.38,1.33,.12),steel)
    make("Near stripe",(side*2.58,2.754,1.94),(1.28,.061,.18),rust)


def figure(label, x, y, coat):
    root = make(label,(x,y,0))
    ink = (.029,.019,.019)
    face = (.75,.502,.312)
    for side in (-1,1):
        make("Boot",(.417*side,.07,.22),(.77,.94,.44),dark,root,.081)
        make("Leg",(.417*side,0,1.1),(.755,.79,1.64),(.055,.081,.10),root,.05)
        make("Sleeve",(1.045*side,0,2.97),(.42,.84,1.53),coat,root,.075)
        make("Hand",(1.045*side,.02,2.056),(.424,.73,.392),face,root,.069)
    make("Work jacket",(0,0,2.82),(1.66,.98,1.97),coat,root,.108)
    make("Zipper",(0,.51,2.8),(.055,.067,1.8),dark,root,.01)
    make("Patch",(-.431,.514,3.3),(.451,.064,.174),ivory,root)
    make("Collar",(0,0,3.76),(1.39,1.06,.204),dark,root)
    head = make("Neck",(0,0,3.84),parent=root)
    make("Head",(0,0,.595),(1.335,1.075,1.212),face,head,.153)
    make("Cap",(0,0,1.154),(1.485,1.221,.328),dark,head,.063)
    make("Brim",(0,.417,1.021),(1.495,.708,.107),coat,head)
    make("Cap label",(0,.625,1.196),(.456,.052,.123),ivory,head)
    make("Mouth",(0,.55,.301),(.226,.046,.041),ink,head)
    eyes = []
    for side in (-1,1):
        sx = side*.297
        make("Eye",(sx,.547,.643),(.36,.053,.211),ivory,head)
        make("Brow",(sx,.561,.819),(.342,.044,.047),ink,head)
        iris = make("Pupil",(sx,.586,.64),(.135,.048,.183),ink,head)
        eyes.append((iris, sx))
    return root, head, eyes


rigs = {"A":figure("A",-1.285,.14,rust), "B":figure("B",1.285,-.57,(.085,.22,.318))}
cam = bpy.data.objects.new("Dolly", bpy.data.cameras.new("Perspective"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit = "HORIZONTAL"
cam.data.lens = 52
# A synthetic bake exercises exactly the same adapter as a real Town Story scene.
bake = {"fps":FPS,"frames":[]}
for i in range(n):
    u = i/(n-1)
    actors = {}
    for k, (root, _, _) in rigs.items():
        actors[k] = {"loc":tuple(root.location), "yaw":0.0, "vis":True,
                     "joints":{"Head":[0,0,math.radians(38 if k=="A" else 31)],
                               "Torso":[0,0,0]}}
    bake["frames"].append({"actors":actors, "cam":{"target":(0,0,3.97),
                          "pos":(.39-.65*u,9.23-.83*u,6.46)}})
edited, eyes = direct_town(bake, rigs, cue=cue, drop=2.079, aim_fraction=.125)
for i, fr in enumerate(edited["frames"]):
    cam.location = fr["cam"]["pos"]
    cam.rotation_euler = (Vector(fr["cam"]["target"])-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.keyframe_insert(data_path="location",frame=i+1)
    cam.keyframe_insert(data_path="rotation_euler",frame=i+1)
    for name, (_, head, pupils) in rigs.items():
        head.rotation_euler = fr["actors"][name]["joints"]["Head"]
        head.keyframe_insert(data_path="rotation_euler",frame=i+1)
        for pupil, center in pupils:
            pupil.location.x = center + .092*eyes[i][name]
            pupil.keyframe_insert(data_path="location",frame=i+1)
scene.frame_start, scene.frame_end, scene.render.fps = 1,n,FPS
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_specular_highlight = "STUDIO","OBJECT",False
sh.show_cavity, sh.cavity_type, sh.show_shadows = True,"BOTH",True
sh.shadow_intensity = .29
scene.display.render_aa = "FXAA"
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = (1080,1920) if "--full" in args else (360,640)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = "//frames/####"
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"edit.blend"),compress=True)
plan = {"schema":"town/1","frames":n,"fps":FPS,"sample_rate":RATE,
        "shots":[{"id":"dip","start0":0,"end0":n,"view":"낮아지는 카메라",
                  "action":"잠깐 떠올랐다 다시 내려온다. 두 사람이 시선부터 돌린다."}],
        "captions":[], "marks":[{"kind":"music","at0":0,"note":"높이에 따라 들리는 승강기 음악"},
                                {"kind":"action","at0":cue.descend[0],"note":"하강"},
                                {"kind":"action","at0":cue.rise[0],"note":"잠깐 상승"},
                                {"kind":"action","at0":cue.settle[0],"note":"다시 하강"},
                                {"kind":"action","at0":cue.eye0,"note":"눈동자 이동 시작"},
                                {"kind":"action","at0":cue.eye0+cue.head_lag,"note":"고개 회전 시작"}]}
(out/"plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# A locally generated test signal: plucked notes, ventilation and a low resonator.
rng = random.Random(28)
count = n*SAMPLES
music = [0.0]*count
room, low = [], []
a = b = 0.
for i in range(count):
    noise = rng.uniform(-1,1)
    a += .037*(noise-a)
    b += .0035*(noise-b)
    room.append(a*.18)
    low.append(b*.81)
for j, pitch in enumerate((60,64,67,71,69,67,64,62,60,64,67,71,72)):
    line = [rng.uniform(-.47,.47) for _ in range(round(RATE/(440*2**((pitch-69)/12))))]
    for _ in range(6):
        line = [(.4*line[p]+.3*line[p-1]+.3*line[(p+1)%len(line)]) for p in range(len(line))]
    start = j*RATE//4
    for t in range(min(count-start, RATE)):
        p = t%len(line)
        music[start+t] += line[p]*min(1,t/832,(RATE-t)/1024)
        line[p] = .498*(line[p]+line[(p+1)%len(line)])
sources = []
for name, signal in (("score",music), ("room",room), ("low",low)):
    path = out/(name+".wav")
    sources.append(path)
    with wave.open(str(path),"wb") as w:
        w.setparams((2,2,RATE,count,"NONE","not compressed"))
        w.writeframes(b"".join(struct.pack("<hh",v,v) for i,x in enumerate(signal)
                      for v in [round(15100*math.tanh(x*3.15)*min(1,i/144,(count-i)/720))]))
gate_wav(*sources, out/"mix", cue=cue)
bpy.ops.render.render(animation=True)
