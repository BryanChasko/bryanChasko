"""snowscape: one hero hexagonal snowflake turning 60 degrees (seamless, 6-fold),
small flakes falling one full period so the loop wraps. toon look with an
inverted-hull ink outline, cpu cycles, 24 frames, 480x320.

blender -b --factory-startup --python-exit-code 1 -P build_snow.py -- <outdir>
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
N = 24
random.seed(1213)


def mat(name, color, emit=0.0, toon=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if toon:
        t = nt.nodes.new("ShaderNodeBsdfToon")
        t.inputs["Color"].default_value = color
        t.inputs["Size"].default_value = 0.6
        t.inputs["Smooth"].default_value = 0.05
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = color
        e.inputs["Strength"].default_value = emit
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(t.outputs[0], add.inputs[0])
        nt.links.new(e.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs[0])
    else:
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = color
        e.inputs["Strength"].default_value = emit
        nt.links.new(e.outputs[0], out.inputs[0])
    return m


def ink():
    m = bpy.data.materials.new("ink")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0.0, 0.02, 0.05, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(e.outputs[0], mix.inputs[1])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def bar(length, width, depth):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale = (width, length, depth)
    bpy.ops.object.transform_apply(scale=True)
    return o


def flake(scale, ice, inkm, seed):
    rnd = random.Random(seed)
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.18, depth=0.06)
    parts.append(bpy.context.object)
    branch_t = [rnd.uniform(0.35, 0.5), rnd.uniform(0.6, 0.75)]
    branch_l = [rnd.uniform(0.25, 0.35), rnd.uniform(0.15, 0.22)]
    for k in range(6):
        a = k * math.pi / 3
        arm = bar(1.0, 0.07, 0.05)
        arm.location = (0, 0.5, 0)
        bpy.ops.object.transform_apply(location=True)
        arm.rotation_euler = (0, 0, a)
        parts.append(arm)
        for t, bl in zip(branch_t, branch_l):
            for s in (1, -1):
                b = bar(bl, 0.05, 0.04)
                b.location = (0, bl / 2, 0)
                bpy.ops.object.transform_apply(location=True)
                b.rotation_euler = (0, 0, s * math.radians(55))
                bpy.ops.object.transform_apply(rotation=True)
                b.location = (0, t, 0)
                bpy.ops.object.transform_apply(location=True)
                b.rotation_euler = (0, 0, a)
                parts.append(b)
        tip = bar(0.14, 0.14, 0.05)
        tip.rotation_euler = (0, 0, math.pi / 4)
        bpy.ops.object.transform_apply(rotation=True)
        tip.location = (0, 1.0, 0)
        bpy.ops.object.transform_apply(location=True)
        tip.rotation_euler = (0, 0, a)
        parts.append(tip)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.join()
    o = bpy.context.object
    o.data.materials.append(ice)
    o.data.materials.append(inkm)
    sol = o.modifiers.new("ink", "SOLIDIFY")
    sol.thickness = 0.035
    sol.offset = 1
    sol.use_flip_normals = True
    sol.material_offset = 1
    o.scale = (scale, scale, scale)
    return o


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
ice = mat("ice", (0.6, 0.95, 1.0, 1), 0.9)
ice_far = mat("icefar", (0.45, 0.8, 0.95, 1), 1.2)
inkm = ink()

hero = flake(1.0, ice, inkm, 1)
hero.rotation_euler = (math.radians(90), 0, 0)
hero.keyframe_insert("rotation_euler", frame=1)
hero.rotation_euler = (math.radians(90), math.radians(60), 0)
hero.keyframe_insert("rotation_euler", frame=N + 1)

# falling flakes: each drops PERIOD in N frames, twins one PERIOD above, so frame N+1 == frame 1
PERIOD = 4.0
for i in range(16):
    s = random.uniform(0.08, 0.2)
    x = random.uniform(-3.4, 3.4)
    if abs(x) < 1.3:
        x += 2.2 * (1 if x >= 0 else -1)
    z0 = random.uniform(-2, 2)
    y = random.uniform(0.5, 2.5)
    spin = random.choice((1, -1)) * math.radians(60)
    for twin in (0, PERIOD):
        f = flake(s, ice_far, inkm, 100 + i)
        f.rotation_euler = (math.radians(90), 0, 0)
        f.location = (x, y, z0 + twin)
        f.keyframe_insert("location", frame=1)
        f.keyframe_insert("rotation_euler", frame=1)
        f.location = (x + 0.15, y, z0 + twin - PERIOD)
        f.rotation_euler = (math.radians(90), spin, 0)
        f.keyframe_insert("location", frame=N + 1)
        f.keyframe_insert("rotation_euler", frame=N + 1)

for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        for layer in ad.action.layers:
            for st in layer.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = "LINEAR"

# ground drift: low snow bank
bpy.ops.mesh.primitive_uv_sphere_add(radius=6, location=(0, 3, -8.1))
bank = bpy.context.object
bank.scale = (1.6, 1, 1)
bank.data.materials.append(mat("bank", (0.75, 0.85, 0.95, 1), 0.05))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0, -6.5, 0.1)
cam.rotation_euler = (math.radians(90), 0, 0)
cam.data.lens = 40

for loc, en in (((-3, -4, 3), 900), ((3, -3, 1), 300)):
    lt = bpy.data.lights.new("l", "AREA")
    lt.energy = en
    lt.size = 3
    lo = bpy.data.objects.new("l", lt)
    lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo)

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.02, 0.045, 1)
bg.inputs[1].default_value = 1.0

sc.render.engine = "CYCLES"
sc.cycles.samples = 16
sc.cycles.use_denoising = True
sc.cycles.device = "CPU"
sc.render.resolution_x = 480
sc.render.resolution_y = 320
sc.render.film_transparent = False
sc.render.image_settings.file_format = "PNG"
os.makedirs(OUT, exist_ok=True)
only = [int(a.split("=")[1]) for a in sys.argv if a.startswith("--frame=")]
for fr in only or range(1, N + 1):
    sc.frame_set(fr)
    sc.render.filepath = "%s/f%02d.png" % (OUT, fr)
    bpy.ops.render.render(write_still=True)
