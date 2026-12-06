"""d6 dice frames in Blender (drawn by code, no model): wooden rounded cube, dark inset pips, top-down orthographic.
usage: blender -b -P d6.py -- <out_dir>
writes <out_dir>/d6/roll/0001..0016.png (seamless roll loop) and d6/face_<n>/0001..0005.png (settle onto face n),
RGBA 256 x 256, transparent background, no cast shadow (the app draws shadows)."""
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
SIZE, ROLL, SETTLE = 256, 16, [18, -8, 3, -1, 0]  # settle tilt in degrees per frame

# face n -> outward normal; opposite faces sum to 7
FACES = {1: (0, 0, 1), 6: (0, 0, -1), 2: (0, 1, 0), 5: (0, -1, 0), 3: (1, 0, 0), 4: (-1, 0, 0)}
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def settings():
    """Render settings; D6_CPU=1 skips the GPU (quick test), D6_SAMPLES overrides samples."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = int(os.environ.get("D6_SAMPLES", "64"))
    s.cycles.use_denoising = True
    try:
        if os.environ.get("D6_CPU"):
            raise RuntimeError("cpu requested")
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        s.cycles.device = "GPU"
    except Exception:
        pass
    s.render.resolution_x = s.render.resolution_y = SIZE
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"
    return s


def wood():
    m = bpy.data.materials.new("wood")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 6.0)
    wv = n.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.inputs["Scale"].default_value = 2.2
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.36, 0.20, 0.09, 1)
    ramp.color_ramp.elements[1].color = (0.66, 0.42, 0.20, 1)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], wv.inputs["Vector"])
    l.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def pip_mat():
    m = bpy.data.materials.new("pip")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.08, 0.05, 0.03, 1)
    b.inputs["Roughness"].default_value = 0.8
    return m


def build():
    bpy.ops.mesh.primitive_cube_add(size=2)
    die = bpy.context.object
    bev = die.modifiers.new("bevel", "BEVEL")
    bev.width, bev.segments = 0.28, 6
    die.data.materials.append(wood())
    bpy.ops.object.shade_smooth()
    pm = pip_mat()
    for n, normal in FACES.items():
        nv = Vector(normal)
        # two in-plane axes for this face
        u = Vector((1, 0, 0)) if abs(nv.x) < 0.5 else Vector((0, 1, 0))
        v = nv.cross(u)
        for a, c in PIPS[n]:
            p = nv * 0.995 + u * (a * 0.5) + v * (c * 0.5)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=0.04, vertices=32, location=p)
            pip = bpy.context.object
            pip.rotation_euler = nv.to_track_quat("Z", "Y").to_euler()
            pip.data.materials.append(pm)
            pip.parent = die
    return die


def rig():
    bpy.ops.object.camera_add(location=(0, 0, 10))
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 3.9
    bpy.context.scene.camera = cam
    bpy.ops.object.light_add(type="SUN", location=(2, -3, 8))
    sun = bpy.context.object
    sun.data.energy = 3.0
    sun.data.angle = math.radians(25)
    sun.rotation_euler = Euler((math.radians(25), math.radians(15), 0))
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    bpy.context.scene.world = w


def render(die, q, path):
    die.rotation_mode = "QUATERNION"
    die.rotation_quaternion = q
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def face_up(n):
    """Rotation that brings face n to +Z, with a small yaw so faces are not perfectly square to the frame."""
    q = Vector(FACES[n]).rotation_difference(Vector((0, 0, 1)))
    return Quaternion((0, 0, 1), math.radians(12)) @ q


def main():
    reset()
    die = build()
    rig()
    settings()
    axis = Vector((1, 0.35, 0.15)).normalized()
    base = face_up(1)
    for f in range(ROLL):  # one full turn over 16 frames: frame 17 == frame 1
        q = Quaternion(axis, 2 * math.pi * f / ROLL) @ base
        render(die, q, os.path.join(OUT, "d6/roll", f"{f + 1:04d}.png"))
    tilt_axis = Vector((1, -0.6, 0)).normalized()
    for n in FACES:
        for i, deg in enumerate(SETTLE):
            q = Quaternion(tilt_axis, math.radians(deg)) @ face_up(n)
            render(die, q, os.path.join(OUT, f"d6/face_{n}", f"{i + 1:04d}.png"))
    print("DONE", flush=True)


main()
