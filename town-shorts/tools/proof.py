"""Blender 4.3.2 background proof. Builds, saves and appends original collections."""
from pathlib import Path
import bpy
import json
import math
import random
import struct
import sys
import wave
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background process, not an open project.")
argv = sys.argv[sys.argv.index("--")+1:]
root = Path(argv[0]).resolve()
root.mkdir(parents=True, exist_ok=False)
(root / "frames").mkdir()
plan = json.loads((Path(__file__).resolve().parents[1] / "templates/episode.json").read_text(encoding="utf-8"))
n = plan["frames"]
fps, sr = plan["fps"], plan["sample_rate"]
bpy.ops.wm.read_factory_settings(use_empty=True)
box = bpy.data.collections.new("PROP_Box_v1")
ball = bpy.data.collections.new("PROP_Ball_v1")


def part(group, name, pos, size, rgb, parent=None, sphere=False):
    if sphere:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20)
    else:
        bpy.ops.mesh.primitive_cube_add()
    obj = bpy.context.object
    obj.name, obj.parent, obj.location = name, parent, pos
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if not sphere:
        bevel = obj.modifiers.new("Edge", "BEVEL")
        bevel.width, bevel.segments = min(0.055, min(size)*0.3), 3
    obj.color = (*rgb, 1)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    group.objects.link(obj)
    return obj


def pivot(col, name, pos):
    o = bpy.data.objects.new(name, None)
    o.location = pos
    col.objects.link(o)
    return o


teal, mint, gold = (.024, .47, .43), (.18, .87, .66), (1, .68, .09)
part(box, "Base", (0, 0, .085), (2.20, 1.58, .17), teal)
for side in (-1, 1):
    part(box, "Panel", (0, side*.73, .60), (2.20, .12, 1.10), teal)
    part(box, "End", (side*1.04, 0, .60), (.12, 1.34, 1.10), teal)
part(box, "Latch", (0, -.815, .97), (.33, .10, .33), gold)
lid = pivot(box, "LidHinge", (0, .78, 1.15))
part(box, "Lid", (0, -.78, .08), (2.32, 1.73, .16), mint, lid)
core = pivot(ball, "BallRoot", (0, 0, .67))
core.rotation_euler.z = .26
part(ball, "Ball", (0, 0, 0), (.96,)*3, (1, .31, .055), core, True)
for side in (-1, 1):
    part(ball, "Eye", (side*.155, -.453, .065), (.087, .058, .131), (.03, .017, .04), core, True)
    part(ball, "Cheek", (side*.27, -.394, -.06), (.116, .043, .066), (.98, .08, .09), core, True)
catalog = root / "props.blend"
bpy.data.libraries.write(str(catalog), {box, ball}, compress=True, fake_user=True)

# Start over: the shot cannot rely on any in-memory object from the asset build.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
with bpy.data.libraries.load(str(catalog), link=False) as (src, dst):
    dst.collections = ["PROP_Box_v1", "PROP_Ball_v1"]
for col in dst.collections:
    scene.collection.children.link(col)
if any(x.library for group in (dst.collections, bpy.data.objects, bpy.data.meshes) for x in group):
    raise RuntimeError("Expected local append")
lid, core = bpy.data.objects["LidHinge"], bpy.data.objects["BallRoot"]
part(scene.collection, "Floor", (0, 0, -.10), (80, 80, .20), (.83, .84, .96))
for f, angle in [(0,0),(7,0),(9,-7),(12,0),(17,0),(19,-11),(23,0),(31,0),
                 (36,-109),(40,-96),(45,-100),(50,-99),(56,0),(71,0)]:
    lid.rotation_euler.x = math.radians(angle)
    lid.keyframe_insert(data_path="rotation_euler", frame=1+f)
for f, z, squash in [(0,.45,.55),(29,.45,.55),(33,.67,1),(38,2.5,1.16),(45,3.69,1),
                     (50,3.48,1),(57,2.22,1.09),(59,1.67,.75),(63,2.10,1),
                     (67,1.75,.91),(71,1.79,1)]:
    core.location.z = z
    core.scale = (squash**-.5, squash**-.5, squash)
    core.keyframe_insert(data_path="location", frame=1+f)
    core.keyframe_insert(data_path="scale", frame=1+f)
bpy.ops.object.camera_add(location=(3.25,-8.2,4.45))
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
for shot, height, scale in zip(plan["shots"], (1.25, 1.89), (6.69, 8.35)):
    first, last = shot["start0"]+1, shot["end0"]
    scene.timeline_markers.new(shot["id"], frame=first)
    for f in (first, last):
        cam.rotation_euler = (Vector((0, 0, height))-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.ortho_scale = scale
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        cam.data.keyframe_insert(data_path="ortho_scale", frame=f)
scene.frame_start, scene.frame_end, scene.render.fps = 1, n, fps
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_specular_highlight = "STUDIO", "OBJECT", False
sh.show_cavity, sh.cavity_type = True, "BOTH"
sh.show_shadows, sh.shadow_intensity = True, .26
scene.display.render_aa = "FXAA"
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = (1080,1920) if "--full" in argv else (360,640)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = "//frames/####"
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root / "edit.blend"), compress=True)

# Small original, sample-free plucked score and four short taps. No voice synthesis.
rng = random.Random(737)
samples = n*sr//fps
music, dry = [0.0]*samples, [0.0]*samples


def pluck(bus, at, hz, level, damp, duration):
    line = [rng.uniform(-level, level) for _ in range(round(sr/hz))]
    count = min(round(duration*sr), samples-at)
    for i in range(count):
        p = i % len(line)
        bus[at+i] += line[p] * min(1, i/30, (count-i)/600)
        line[p] = damp * .5 * (line[p] + line[(p+1) % len(line)])


for i, key in enumerate([60,67,64,67,60,69,76,74,72,67,72,76]):
    pluck(music, i*sr//5, 440*2**((key-69)/12), .24, .992, .53)
for event, hz in zip([x for x in plan["marks"] if x["kind"] == "fx"], [172,205,715,128]):
    pluck(dry, event["at0"]*sr//fps, hz, .47, .92, .16)
for stem, bus in (("dry", dry), ("music", music)):
    with wave.open(str(root / (stem+".wav")), "wb") as w:
        w.setparams((2, 2, sr, samples, "NONE", ""))
        gain, drive = (.34, 6.15) if stem == "music" else (.30, 3.1)
        pcm = (round(32767*gain*math.tanh(drive*x)) for x in bus)
        w.writeframes(b"".join(struct.pack("<hh", x, x) for x in pcm))
print("PROOF: 2 collections appended, 0 links, 2 stems saved.")
bpy.ops.render.render(animation=True)
