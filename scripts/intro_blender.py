"""The Leak Monitor intro, 8 seconds at 30 fps.

blender --background --python scripts/intro_blender.py -- OUT_DIR [frame ...]
With frame numbers, only those stills are rendered; otherwise the whole animation.
"""

import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import render_blender as kit

FPS, LAST = 30, 240
WIDTH = 15.0  # world units across the frame

args = sys.argv[sys.argv.index("--") + 1 :]
out, stills = Path(args[0]), [int(a) for a in args[1:]]

scene = kit.reset((1920, 1080))
scene.render.film_transparent = False
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, LAST
background = scene.world.node_tree.nodes["Background"]
# The world colour is what the camera sees, so it is the brand's dark aubergine.
background.inputs[0].default_value = (0.017, 0.011, 0.043, 1)
background.inputs[1].default_value = 1.0


def key(obj, frame, **values):
    for name, value in values.items():
        setattr(obj, name, value)
        obj.keyframe_insert(name, frame=frame)


def shown(obj, first, last=LAST):
    for frame, hidden in ((1, first > 1), (first, False), (last + 1, True)):
        key(obj, frame, hide_render=hidden)


def empty(name):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    return obj


board = kit.material("board", (0.06, 0.035, 0.18), roughness=0.4)
steel = kit.material("steel", (0.55, 0.56, 0.62), metallic=1.0, roughness=0.28)
brass = kit.material("brass", (0.8, 0.45, 0.08), metallic=1.0, roughness=0.35)

array = empty("array")
slab = kit.box((6.4, 6.4, 0.35), (0, 0, -0.18), board)
slab.parent = array
random.seed(4)
caps = []
for index in range(16):
    row, column = divmod(index, 4)
    x, y = -2.1 + column * 1.4, -2.1 + row * 1.4
    sensor = empty(f"sensor{index}")
    sensor.parent = array
    cap = kit.material(f"cap{index}", (0.09, 0.08, 0.12), metallic=0.6, roughness=0.5)
    for radius, depth, z, mat in (
        (0.56, 0.12, 0.06, brass), (0.48, 0.62, 0.43, steel), (0.34, 0.06, 0.76, cap)
    ):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth, location=(x, y, z))
        kit.paint(mat, sensor)
    caps.append((cap, x))
    landing = 16 + index * 2
    key(sensor, 1, location=(0, 0, 14))
    key(sensor, landing - 12, location=(0, 0, 14))
    key(sensor, landing, location=(0, 0, -0.08))
    key(sensor, landing + 5, location=(0, 0, 0))


def glow(mat, frame, colour, strength):
    shader = mat.node_tree.nodes["Principled BSDF"]
    for name, value in (("Emission Color", (*colour, 1)), ("Emission Strength", strength)):
        shader.inputs[name].default_value = value
        shader.inputs[name].keyframe_insert("default_value", frame=frame)


GREEN, RED = (0.05, 0.9, 0.45), (1.0, 0.04, 0.12)
for cap, x in caps:
    hit = 92 + int((x + 2.1) * 6)  # the gas reaches the left-hand sensors first
    glow(cap, 1, GREEN, 0)
    glow(cap, hit - 8, GREEN, 0)
    glow(cap, hit, GREEN, 3.5)
    glow(cap, 132, GREEN, 2.0)
    glow(cap, 142, RED, 5.0)
    glow(cap, 188, RED, 2.0)

gas = kit.material("gas", (0.35, 0.16, 1.0), glow=0.9)
for i in range(90):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.04, 0.11))
    dot = kit.paint(gas)
    start = 68 + random.randint(0, 34)
    end_point = (random.uniform(-2.8, 2.8), random.uniform(-2.8, 2.8), random.uniform(0.8, 1.8))
    key(dot, start, location=(random.uniform(-13, -8), random.uniform(-4, 4), random.uniform(1, 5)))
    key(dot, start + 34, location=end_point)
    key(dot, 150, location=(end_point[0] * 0.3, end_point[1] * 0.3, 3.2))
    shown(dot, start, 147)

molecule = empty("molecule")
shape = kit.MOLECULES["acetone"]
points = [Vector(a[1:]) for a in shape["atoms"]]
atoms = {s: kit.material(s, c, roughness=0.22) for s, (c, _) in kit.ELEMENTS.items()}
bond = kit.material("bond", (0.55, 0.55, 0.65), metallic=0.3)
parts = []
for (symbol, *_), point in zip(shape["atoms"], points):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=kit.ELEMENTS[symbol][1], location=point)
    parts.append(kit.paint(atoms[symbol], molecule))
for i, j, order in shape["bonds"]:
    a, b = points[i], points[j]
    side = (b - a).orthogonal().normalized() * 0.13
    for offset in ([side, -side] if order == 2 else [Vector()]):
        kit.stick(a + offset, b + offset, 0.11, bond, molecule)
        parts.append(bpy.context.object)
for part in parts:
    shown(part, 140, 188)
key(molecule, 140, location=(0, 0, 1.0), scale=(0.1, 0.1, 0.1), rotation_euler=(0, 0, 0))
key(molecule, 158, location=(0, 0, 2.7), scale=(0.9, 0.9, 0.9))
key(molecule, 188, location=(0, 0, 2.9), rotation_euler=(0, 0, math.radians(200)))

# The array sinks away to leave room for the title.
key(array, 182, location=(0, 0, 0), scale=(1, 1, 1))
key(array, 208, location=(0, 0, -2.6), scale=(0.62, 0.62, 0.62))

# Camera circles the array; the captions are its children, so they stay put on screen.
rig = empty("rig")
position = Vector((0, -18, 12))
kit.camera(scene, position, WIDTH)
camera = scene.camera
camera.parent = rig
key(rig, 1, rotation_euler=(0, 0, math.radians(-38)))
key(rig, LAST, rotation_euler=(0, 0, math.radians(30)))


def caption(text, size, height, first, last, colour=(1, 1, 1)):
    curve = bpy.data.curves.new(text, "FONT")
    curve.body, curve.size = text, size
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    font = Path("C:/Windows/Fonts/segoeuib.ttf")
    if font.is_file():
        curve.font = bpy.data.fonts.load(str(font), check_existing=True)
    obj = bpy.data.objects.new(text, curve)
    scene.collection.objects.link(obj)
    obj.parent = camera
    mat = bpy.data.materials.new(text)
    mat.use_nodes = True
    emission = mat.node_tree.nodes.new("ShaderNodeEmission")
    emission.inputs[0].default_value = (*colour, 1)
    mat.node_tree.links.new(emission.outputs[0], mat.node_tree.nodes["Material Output"].inputs[0])
    curve.materials.append(mat)
    key(obj, first, location=(0, height - 0.3, -4))
    key(obj, first + 10, location=(0, height, -4))
    shown(obj, first, last)


caption("16 sensors", 0.62, -3.4, 24, 72)
caption("Something is in the air", 0.62, -3.4, 82, 134)
caption("Acetone detected", 0.72, -3.4, 148, 186, (1.0, 0.25, 0.3))
caption("Leak Monitor", 1.7, 1.9, 196, LAST)
caption("Real sensor recordings. A demo, not a safety device.", 0.5, 0.45, 206, LAST, (0.62, 0.58, 0.82))

if stills:
    for frame in stills:
        scene.frame_set(frame)
        scene.render.filepath = str(out / f"still_{frame:03d}.png")
        bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(out / "frame_")
    bpy.ops.render.render(animation=True)
