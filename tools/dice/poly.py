"""d4, d8, d10, d12, d20 and the colour die in Blender (drawn by code, no model), same look and camera as d6.py:
wooden rounded polyhedron, dark inked numbers (opposite faces sum to n + 1), top-down orthographic.
The colour die is a wooden cube with a painted round patch per face; face_<n> is colour n of
design/tokens.json -> color.sneci.lane1..6 (the order the colour die uses in the app).
usage: blender -b -P poly.py -- <out_dir> [type ...]     (types default to all)
writes <out_dir>/<type>/roll/0001..0016.png and <type>/face_<n>/0001..0005.png, RGBA 256 x 256, no cast shadow."""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, TYPES = ARGS[0], ARGS[1:] or ["d4", "d8", "d10", "d12", "d20", "color"]
SIZE, ROLL, SETTLE = 256, 16, [18, -8, 3, -1, 0]
RADIUS = 1.62  # circumradius after scaling; the d6 cube (size 2, bevelled) reads about the same on screen
LANES = ["#E0483A", "#F4C430", "#4E9A3A", "#3F7FD8", "#9B5BC9", "#F08A2B"]
PHI = (1 + 5 ** 0.5) / 2


def points(kind):
    if kind == "d4":
        return [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    if kind == "d8":
        return [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    if kind == "d10":  # pentagonal trapezohedron; belt height keeps every kite planar
        c = math.cos(math.pi / 5)
        h = (1 - c) / (1 + c)
        pts = [(0, 0, 1), (0, 0, -1)]
        for k in range(10):
            a = k * math.pi / 5
            pts.append((math.cos(a), math.sin(a), h if k % 2 == 0 else -h))
        return pts
    if kind == "d12":
        pts = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for a in (-1, 1):
            for b in (-1, 1):
                pts += [(0, a / PHI, b * PHI), (a / PHI, b * PHI, 0), (a * PHI, 0, b / PHI)]
        return pts
    if kind == "d20":
        pts = []
        for a in (-1, 1):
            for b in (-1, 1):
                pts += [(0, a, b * PHI), (a, b * PHI, 0), (a * PHI, 0, b)]
        return pts
    raise ValueError(kind)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def settings():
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


def flat(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def srgb(hexcol):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(hexcol[i:i + 2], 16) / 255) for i in (1, 3, 5))


def hull(kind):
    """Convex hull with coplanar triangles merged; returns the object and its faces as (center, normal, inradius)."""
    pts = [Vector(p) for p in points(kind)]
    scale = RADIUS * (1.25 if kind == "d4" else 1.0) / max(p.length for p in pts)  # a tetrahedron looks small
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p * scale)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts, edges=bm.edges)
    me = bpy.data.meshes.new(kind)
    bm.to_mesh(me)
    faces = []
    for f in bm.faces:
        c = f.calc_center_median()
        r = min((c - (e.verts[0].co + e.verts[1].co) / 2).length for e in f.edges)
        faces.append((c.copy(), f.normal.copy(), r))
    bm.free()
    ob = bpy.data.objects.new(kind, me)
    bpy.context.collection.objects.link(ob)
    return ob, faces


def number_faces(faces):
    """Face index per value 1..n, opposite faces summing to n + 1 when the solid has opposite faces (all but d4)."""
    n = len(faces)
    order = sorted(range(n), key=lambda i: (-faces[i][1].z, -faces[i][1].y, -faces[i][1].x))
    value, used = {}, set()
    low = 1
    for i in order:
        if i in used:
            continue
        rest = [j for j in range(n) if j != i and j not in used]
        opp = min(rest, key=lambda j: faces[i][1].dot(faces[j][1])) if rest else None
        used.add(i)
        value[low] = i
        if opp is not None and faces[i][1].dot(faces[opp][1]) < -0.99:
            used.add(opp)
            value[n + 1 - low] = opp
        low += 1
    assert sorted(value) == list(range(1, n + 1)), value
    return {v: faces[i] for v, i in value.items()}


def up_quat(normal):
    """Rotation that brings this face normal to +Z with the same 12 degree yaw as d6.py."""
    return Quaternion((0, 0, 1), math.radians(12)) @ normal.rotation_difference(Vector((0, 0, 1)))


def label(text, center, normal, size, mat, parent):
    bpy.ops.object.text_add()
    t = bpy.context.object
    t.data.body = text
    t.data.align_x, t.data.align_y = "CENTER", "CENTER"
    t.data.size = size
    t.data.extrude = 0.012
    if FONT:
        t.data.font = bpy.data.fonts.load(FONT, check_existing=True)
    bpy.ops.object.convert(target="MESH")
    t = bpy.context.object
    # text plane faces +Z and reads along +Y; turn it so it reads upright once the face is rotated to the camera
    q = normal.rotation_difference(Vector((0, 0, 1)))
    up = q.inverted() @ Vector((0, 1, 0))
    t.rotation_mode = "QUATERNION"
    t.rotation_quaternion = _frame(normal, up)
    t.location = center + normal * 0.004
    t.data.materials.append(mat)
    t.parent = parent


def _frame(z, y):
    z = z.normalized()
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()


FONT = next((p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",) if os.path.exists(p)), None)


def build_poly(kind):
    die, faces = hull(kind)
    bev = die.modifiers.new("bevel", "BEVEL")
    bev.width, bev.segments, bev.limit_method = 0.09 if kind in ("d12", "d20", "d10") else 0.14, 4, "ANGLE"
    die.data.materials.append(wood())
    for p in die.data.polygons:
        p.use_smooth = True
    ink = flat("ink", (0.08, 0.05, 0.03))
    nums = number_faces(faces)
    for v, (c, nrm, r) in nums.items():
        text = str(v) + ("." if v in (6, 9) and len(nums) >= 9 else "")
        label(text, c, nrm, r * (1.3 if len(text) == 1 else 1.0), ink, die)
    return die, {v: n for v, (c, n, r) in nums.items()}


def build_color():
    bpy.ops.mesh.primitive_cube_add(size=2)
    die = bpy.context.object
    bev = die.modifiers.new("bevel", "BEVEL")
    bev.width, bev.segments = 0.28, 6
    die.data.materials.append(wood())
    bpy.ops.object.shade_smooth()
    normals = {1: (0, 0, 1), 6: (0, 0, -1), 2: (0, 1, 0), 5: (0, -1, 0), 3: (1, 0, 0), 4: (-1, 0, 0)}
    for v, nrm in normals.items():
        nv = Vector(nrm)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.62, depth=0.04, vertices=64, location=nv * 0.995)
        patch = bpy.context.object
        patch.rotation_euler = nv.to_track_quat("Z", "Y").to_euler()
        patch.data.materials.append(flat(f"lane{v}", srgb(LANES[v - 1]), 0.5))
        patch.parent = die
    return die, {v: Vector(n) for v, n in normals.items()}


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


def run(kind):
    reset()
    die, normals = build_color() if kind == "color" else build_poly(kind)
    rig()
    settings()
    axis = Vector((1, 0.35, 0.15)).normalized()
    base = up_quat(normals[1])
    for f in range(ROLL):  # one full turn over 16 frames: frame 17 == frame 1
        render(die, Quaternion(axis, 2 * math.pi * f / ROLL) @ base, os.path.join(OUT, kind, "roll", f"{f + 1:04d}.png"))
    tilt = Vector((1, -0.6, 0)).normalized()
    for v in sorted(normals):
        for i, deg in enumerate(SETTLE):
            q = Quaternion(tilt, math.radians(deg)) @ up_quat(normals[v])
            render(die, q, os.path.join(OUT, kind, f"face_{v}", f"{i + 1:04d}.png"))
    print("DONE", kind, flush=True)


for k in TYPES:
    run(k)
