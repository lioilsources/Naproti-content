"""Pool balls in Blender (drawn by code, no model): cue ball + 1-15 with exact numbers, top view, shared by all worlds.
usage: blender -b -P pool.py -- <out_dir>   -> <out_dir>/pool_cue_ball.png, pool_1.png … pool_15.png (RGBA 512 x 512)
1-8 solid, 9-15 white with a wide band; the number sits on a white disc facing the camera."""
import math
import os
import sys

import bpy
from mathutils import Euler

OUT = sys.argv[sys.argv.index("--") + 1]
COLORS = {1: (0.95, 0.75, 0.05), 2: (0.05, 0.20, 0.70), 3: (0.80, 0.08, 0.06), 4: (0.35, 0.10, 0.55),
          5: (0.95, 0.40, 0.05), 6: (0.05, 0.45, 0.20), 7: (0.45, 0.06, 0.08), 8: (0.03, 0.03, 0.03)}
WHITE = (0.92, 0.90, 0.84)


def mat(name, rgb, rough=0.18):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.object.camera_add(location=(0, 0, 10))
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.3
    bpy.context.scene.camera = cam
    bpy.ops.object.light_add(type="AREA", location=(-1.5, 1.5, 5))
    key = bpy.context.object
    key.data.energy, key.data.size = 400, 2.5
    key.rotation_euler = Euler((math.radians(-15), math.radians(-15), 0))
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    s = bpy.context.scene
    s.world = w
    s.render.engine = "CYCLES"
    s.cycles.samples = int(os.environ.get("POOL_SAMPLES", "96"))
    s.cycles.use_denoising = True
    try:
        if os.environ.get("POOL_CPU"):
            raise RuntimeError("cpu requested")
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        s.cycles.device = "GPU"
    except Exception:
        pass
    s.render.resolution_x = s.render.resolution_y = 512
    s.render.film_transparent = True
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"


def ball(n):
    for o in [o for o in bpy.data.objects if o.type in ("MESH", "FONT")]:
        bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=96, ring_count=48)
    sp = bpy.context.object
    bpy.ops.object.shade_smooth()
    white = mat("white", WHITE)
    sp.data.materials.append(white)
    if n:
        col = mat(f"c{n}", COLORS[n if n <= 8 else n - 8])
        sp.data.materials.append(col)
        # tilt the band so the ball does not look flat from the top: band axis leans towards the camera
        sp.rotation_euler = Euler((math.radians(55), 0, math.radians(20)))
        for p in sp.data.polygons:  # solid: all colour; stripe: |local z| < 0.5 coloured
            if n <= 8 or abs(p.center.z) < 0.5:
                p.material_index = 1
        # number disc + digits, facing the camera, slightly above the top of the ball
        bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=0.01, vertices=64, location=(0, 0, 1.0))
        disc = bpy.context.object
        disc.data.materials.append(white)
        bpy.ops.object.text_add(location=(0, 0, 1.01))
        t = bpy.context.object
        t.data.body = str(n)
        t.data.align_x, t.data.align_y = "CENTER", "CENTER"
        t.data.size = 0.5 if n < 10 else 0.42
        t.data.materials.append(mat("ink", (0.02, 0.02, 0.02), 0.5))
    bpy.context.scene.render.filepath = os.path.join(OUT, f"pool_{n}.png" if n else "pool_cue_ball.png")
    bpy.ops.render.render(write_still=True)


scene()
for n in range(16):
    ball(n)
print("DONE", flush=True)
