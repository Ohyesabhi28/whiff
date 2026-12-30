"""Run with: blender --background --python scripts/render_blender.py -- OUT_DIR"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--") + 1])  # also read by intro_blender.py
MOLECULES = json.loads(Path(__file__).with_name("molecules3d.json").read_text())
FRAMES = 36
ELEMENTS = {  # colour, radius
    "C": ((0.06, 0.05, 0.09), 0.42),
    "H": ((0.85, 0.85, 0.9), 0.27),
    "O": ((0.75, 0.04, 0.07), 0.40),
    "N": ((0.08, 0.1, 0.8), 0.41),
}


def reset(size):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.62, 0.75, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    scene.world = world
    for direction, energy in (((-4, -6, 6), 3.0), ((6, -2, 2), 1.2), ((0, 5, 4), 2.0)):
        light = bpy.data.lights.new("sun", "SUN")
        light.energy, light.angle = energy, math.radians(25)
        obj = bpy.data.objects.new("sun", light)
        obj.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(obj)
    return scene


def material(name, colour, metallic=0.0, roughness=0.3, glow=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if glow:
        shader.inputs["Emission Color"].default_value = (*colour, 1)
        shader.inputs["Emission Strength"].default_value = glow
    return mat


def paint(mat, parent=None):
    obj = bpy.context.object
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if parent:
        obj.parent = parent
    return obj


def camera(scene, position, scale):
    cam = bpy.data.cameras.new("cam")
    cam.type, cam.ortho_scale = "ORTHO", scale
    obj = bpy.data.objects.new("cam", cam)
    obj.location = position
    obj.rotation_euler = Vector(position).to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(obj)
    scene.camera = obj


def stick(a, b, radius, mat, parent):
    middle, axis = (a + b) / 2, b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=axis.length, location=middle)
    obj = paint(mat, parent)
    obj.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()


def molecule(gas, data):
    scene = reset((360, 360))
    spin = bpy.data.objects.new("spin", None)
    scene.collection.objects.link(spin)
    mats = {s: material(s, c, roughness=0.22) for s, (c, _) in ELEMENTS.items()}
    bond_mat = material("bond", (0.55, 0.55, 0.65), metallic=0.3, roughness=0.3)
    points = [Vector(a[1:]) for a in data["atoms"]]
    for (symbol, *_), point in zip(data["atoms"], points):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=48, ring_count=24, radius=ELEMENTS[symbol][1], location=point
        )
        paint(mats[symbol], spin)
    for i, j, order in data["bonds"]:
        a, b = points[i], points[j]
        side = (b - a).orthogonal().normalized() * 0.13
        offsets = [side, -side] if order == 2 else [Vector()]
        for offset in offsets:
            stick(a + offset, b + offset, 0.09 if order == 2 else 0.13, bond_mat, spin)
    reach = max(p.length for p in points) + 0.5
    camera(scene, (0, -20, 5), 2 * reach)
    for frame in range(FRAMES):
        spin.rotation_euler = (0, 0, 2 * math.pi * frame / FRAMES)
        scene.render.filepath = str(OUT / f"{gas}_{frame:02d}.png")
        bpy.ops.render.render(write_still=True)


def box(size, location, mat, bevel=0.12):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.scale = tuple(s / 2 for s in size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    modifier = obj.modifiers.new("bevel", "BEVEL")
    modifier.width, modifier.segments = bevel, 4
    return paint(mat)


def device():
    """The 16-sensor array the recordings came from, as a stylised model."""
    scene = reset((720, 600))
    board = material("board", (0.05, 0.03, 0.14), roughness=0.45)
    steel = material("steel", (0.55, 0.56, 0.62), metallic=1.0, roughness=0.28)
    mesh = material("mesh", (0.09, 0.08, 0.12), metallic=0.8, roughness=0.5)
    brass = material("brass", (0.8, 0.45, 0.08), metallic=1.0, roughness=0.35)
    led = material("led", (0.2, 0.9, 0.55), glow=4.0)
    box((6.4, 6.4, 0.35), (0, 0, -0.18), board)
    for row in range(4):
        for column in range(4):
            x, y = -2.1 + column * 1.4, -2.1 + row * 1.4
            for radius, depth, z, mat in (
                (0.56, 0.12, 0.06, brass), (0.48, 0.62, 0.43, steel), (0.34, 0.06, 0.76, mesh)
            ):
                bpy.ops.mesh.primitive_cylinder_add(
                    vertices=64, radius=radius, depth=depth, location=(x, y, z)
                )
                obj = paint(mat)
                bevel = obj.modifiers.new("bevel", "BEVEL")
                bevel.width, bevel.segments = 0.025, 3
    for i in range(4):
        box((0.12, 0.12, 0.08), (-2.9, -2.9 + i * 0.3, 0.04), led, bevel=0.02)
    camera(scene, (9, -12, 11), 9.6)
    scene.render.filepath = str(OUT / "device.png")
    bpy.ops.render.render(write_still=True)


def main():
    device()
    for name, shape in MOLECULES.items():
        molecule(name, shape)


if __name__ == "__main__":
    main()
