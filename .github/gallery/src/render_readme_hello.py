"""readme "hello, friend" loop for fiona, rendered on the gpu box.

never passes through the bind or the arms-down rest wrap. loop:
hello from the forehead salute -> hold -> blend into friend -> friend ->
hold with a small nod -> blend straight back up to the hello salute.
the free arm in hello comes from stand-idle-rest, the face carries a
smile on top of face_idle, one blink during the friend hold.
transparent film plus a shadow-catcher backdrop, so the shadow can be
composited onto a winter plate later.

blender -b ... -P render_readme_hello.py -- --clips DIR --rest GLB --face GLB
    --blink GLB --host GLB --out DIR [--size 720x480] [--samples 64] [--frames a,b]
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--clips", required=True)
ap.add_argument("--rest", required=True)
ap.add_argument("--face", required=True)
ap.add_argument("--blink", required=True)
ap.add_argument("--host", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--size", default="720x480")
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--frames", default="")
ap.add_argument("--cpu", action="store_true")
A = ap.parse_args(argv)

FACE_KEYS = ("jaw", "chin", "Lip", "tongue", "nose", "brow", "cheek", "ear", "eye", "Eye", "Lid", "nostril", "temple", "zygomatic")
ARM_KEYS = ("clav", "shoulder", "elbow", "forearm", "wrist", "fng")


def is_face(n):
    return any(k in n for k in FACE_KEYS)


def is_arm(n, side):
    return f"def_{side}_" in n and any(k in n for k in ARM_KEYS)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def capture(path, frames=None):
    """{frame: {bone: matrix_basis}} from a clip glb, plus world wrist heights."""
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=path)
    new = [bpy.data.objects[n] for n in bpy.data.objects.keys() if n not in before]
    arm = [o for o in new if o.type == "ARMATURE"][0]
    act = arm.animation_data.action
    f0, f1 = int(act.frame_range[0]), int(round(act.frame_range[1]))
    out, wz = {}, {}
    for f in frames or range(f0, f1 + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        out[f] = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
        wp = {s: arm.matrix_world @ arm.pose.bones[f"char:def_{s}_wrist"].head for s in "lr"}
        wz[f] = {"l": wp["l"].z, "r": wp["r"].z, "d": (wp["l"] - wp["r"]).length}
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    return out, wz, (f0, f1)


hello, hz, hr = capture(os.path.join(A.clips, "sign-hello.glb"))
friend, fz, fr = capture(os.path.join(A.clips, "sign-friend.glb"))
rest, _, rr = capture(A.rest, [0])
face, _, far = capture(A.face)
blink, _, br = capture(A.blink)
rest = rest[0]

# hello salute start: first frame the signing (right) wrist is within 3 cm of its peak
rpk = max(v["r"] for v in hz.values())
h_a = min(f for f, v in hz.items() if v["r"] >= rpk - 0.03)
# friend start: both wrists 60 percent of the way up
lo = {s: fz[fr[0]][s] for s in "lr"}
pk = {s: max(v[s] for v in fz.values()) for s in "lr"}
f_a = min(f for f, v in fz.items() if all(v[s] >= lo[s] + 0.6 * (pk[s] - lo[s]) for s in "lr"))
# hello end: last frame before the signing wrist falls 16 cm under its peak
peak_f = max(hz, key=lambda f: hz[f]["r"])
h_b = next((f - 1 for f in range(peak_f, hr[1] + 1) if hz[f]["r"] < rpk - 0.16), hr[1])
# friend end: last frame of the hooked hold, wrists up and close together
up = [f for f, v in fz.items() if f >= f_a and all(v[s] >= lo[s] + 0.6 * (pk[s] - lo[s]) for s in "lr")]
dmin = min(fz[f]["d"] for f in up)
f_b = max(f for f in up if fz[f]["d"] <= dmin + 0.03)
print("SPANS", "hello", h_a, h_b, "friend", f_a, f_b, "of", fr[1])


def dec(m):
    l, q, s = m.decompose()
    return l, q, s


def mix(pa, pb, t):
    out = {}
    for n, ma in pa.items():
        mb = pb.get(n, ma)
        la, qa, sa = dec(ma)
        lb, qb, sb = dec(mb)
        if qa.dot(qb) < 0:
            qb = -qb
        q = qa.slerp(qb, t)
        out[n] = Matrix.LocRotScale(la.lerp(lb, t), q, sa.lerp(sb, t))
    return out


def ease(t):
    return t * t * (3 - 2 * t)


def hello_pose(f):
    p = dict(hello[f])
    for n in p:
        if is_arm(n, "l"):
            p[n] = rest[n]
    return p


# timeline: list of (pose, gloss, nod, blink_frame or None)
TL = []
for f in range(h_a, h_b + 1):
    TL.append((hello_pose(f), "hello", 0.0))
for _ in range(8):
    TL.append((hello_pose(h_b), "hello", 0.0))
for i in range(1, 12):
    TL.append((mix(hello_pose(h_b), friend[f_a], ease(i / 12)), "", 0.0))
for f in range(f_a, f_b + 1):
    TL.append((friend[f], "friend", 0.0))
HOLD = 16
for i in range(HOLD):
    TL.append((friend[f_b], "friend", math.sin(math.pi * i / (HOLD - 1))))
BACK = 16
for i in range(1, BACK + 1):
    TL.append((mix(friend[f_b], hello_pose(h_a), ease(i / (BACK + 1))), "", 0.0))
for _ in range(4):
    TL.append((hello_pose(h_a), "hello", 0.0))
N = len(TL)
BLINK_AT = next(i for i, t in enumerate(TL) if t[1] == "friend") + 6
blink_frames = sorted(blink)
blink_len = len(blink_frames)
print("FRAMES", N, "BLINK_AT", BLINK_AT)

# host
before = set(bpy.data.objects.keys())
bpy.ops.import_scene.gltf(filepath=A.host)
host_objs = [bpy.data.objects[n] for n in bpy.data.objects.keys() if n not in before]
arm = [o for o in host_objs if o.type == "ARMATURE"][0]
meshes = [o for o in host_objs if o.type == "MESH" and "Ico" not in o.name]
if arm.animation_data:
    arm.animation_data.action = None
for o in host_objs:
    if o.type == "MESH" and "Ico" in o.name:
        o.hide_render = True

SMILE_GAIN = 3.0
SMILE = {  # armature-space offsets in metres: x out (sign by side), y back, z up
    "cornerLip": (0.0045, 0.0015, 0.0055),
    "cheekUpA": (0.001, 0.0, 0.0025),
    "cheekUpB": (0.001, 0.0, 0.0025),
    "cheekUpC": (0.0, 0.0, 0.002),
    "cheekDwnA": (0.0015, 0.0, 0.002),
    "lowerLid1": (0.0, 0.0, 0.0012),
    "lowerLid2": (0.0, 0.0, 0.0012),
    "upLipA": (0.0008, 0.0, 0.0012),
    "upLipB": (0.0015, 0.0, 0.0018),
    "lowLipB": (0.0012, 0.0, 0.0008),
    "browA": (0.0, 0.0, 0.0012),
}


def apply_pose(i):
    pose, gloss, nod = TL[i]
    fface = face[sorted(face)[int(i / N * (len(face) - 1))]]
    for pb in arm.pose.bones:
        n = pb.name
        if is_face(n):
            pb.matrix_basis = fface.get(n, pose.get(n, Matrix()))
        else:
            pb.matrix_basis = pose.get(n, Matrix())
    k = i - BLINK_AT
    if 0 <= k < blink_len:
        bp = blink[blink_frames[k]]
        for n, m in bp.items():
            if "Lid" in n and n in arm.pose.bones:
                arm.pose.bones[n].matrix_basis = m
    if nod:
        nb = arm.pose.bones.get("char:def_c_neckB")
        if nb:
            l, q, s = nb.matrix_basis.decompose()
            nb.matrix_basis = Matrix.LocRotScale(l, Quaternion((1, 0, 0), math.radians(5) * nod) @ q, s)
    bpy.context.view_layer.update()
    for key, off in SMILE.items():
        for side, sx in (("l", 1), ("r", -1)):
            pb = arm.pose.bones.get(f"char:def_{side}_{key}")
            if not pb:
                continue
            m = pb.matrix.copy()
            m.translation += Vector((off[0] * sx, off[1], off[2])) * SMILE_GAIN
            pb.matrix = m
            bpy.context.view_layer.update()


# framing from the rest-like hello salute pose
apply_pose(0)
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
top = max(p.z for p in pts)
cx = sum(p.x for p in pts) / len(pts)
cy = sum(p.y for p in pts) / len(pts)
W, H = (int(v) for v in A.size.split("x"))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 55
tz = top - 0.42
cam.location = (cx + 0.05, cy - 2.6, tz + 0.04)
d = Vector((cx, cy, tz)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

# shadow-catcher backdrop behind her, plus a floor-ish lip so the shadow reads as space
bpy.ops.mesh.primitive_plane_add(size=6, location=(cx, cy + 0.55, tz))
wall = bpy.context.object
wall.rotation_euler = (math.radians(90), 0, 0)
wall.is_shadow_catcher = True


def area(name, loc, energy, size, color):
    lt = bpy.data.lights.new(name, "AREA")
    lt.energy = energy
    lt.size = size
    lt.color = color
    ob = bpy.data.objects.new(name, lt)
    ob.location = loc
    ob.rotation_euler = (Vector((cx, cy, tz)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(ob)


area("key", (cx - 1.4, cy - 1.8, tz + 1.3), 260, 0.8, (1.0, 0.92, 0.82))
area("fill", (cx + 1.8, cy - 1.6, tz + 0.2), 70, 2.0, (0.75, 0.85, 1.0))
area("rim", (cx + 0.9, cy + 1.2, tz + 0.9), 220, 0.6, (0.7, 0.85, 1.0))

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.07, 0.11, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35

sc.render.engine = "CYCLES"
sc.cycles.samples = A.samples
sc.cycles.use_denoising = True
if not A.cpu:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == dt
                sc.cycles.device = "GPU"
                print("DEVICE", dt)
                break
        except TypeError:
            continue
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"
os.makedirs(A.out, exist_ok=True)
pick = [int(x) for x in A.frames.split(",") if x] or range(N)
for i in pick:
    apply_pose(i)
    sc.render.filepath = os.path.join(A.out, f"f{i:03d}.png")
    bpy.ops.render.render(write_still=True)
json.dump({"frames": N, "fps": 24, "gloss": [t[1] for t in TL], "hello_span": [h_a, h_b], "friend_span": [f_a, f_b], "blink_at": BLINK_AT}, open(os.path.join(A.out, "timeline.json"), "w"), indent=1)
print("DONE", N)
