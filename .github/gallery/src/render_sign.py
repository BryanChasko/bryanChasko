import bpy, sys, os, math, mathutils
a=sys.argv[sys.argv.index("--")+1:]
host,clip,outdir=a[0],a[1],a[2]; step=int(a[3]) if len(a)>3 else 1; only=int(a[4]) if len(a)>4 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=host)
host_arm=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]
before=set(bpy.data.objects.keys())
bpy.ops.import_scene.gltf(filepath=clip)
new=[bpy.data.objects[n] for n in bpy.data.objects.keys() if n not in before]
act=bpy.data.actions[-1]
c_arm=[o for o in new if o.type=="ARMATURE"][0]
for o in bpy.data.objects:
    if o.type=="MESH" and o not in new:
        for m in o.modifiers:
            if m.type=="ARMATURE": m.object=c_arm
for o in new:
    if o.type=="MESH": o.hide_render=True
sc=bpy.context.scene
f0,f1=int(act.frame_range[0]),int(act.frame_range[1]); sc.frame_start,sc.frame_end=f0,f1; sc.render.fps=24
# bounds of meshes at frame f0
bpy.context.view_layer.update()
meshes=[o for o in bpy.data.objects if o.type=="MESH" and o not in new and "Ico" not in o.name]
pts=[o.matrix_world@mathutils.Vector(c) for o in meshes for c in o.bound_box]
top=max(p.z for p in pts); bot=min(p.z for p in pts); h=top-bot
cx=sum(p.x for p in pts)/len(pts); cy=sum(p.y for p in pts)/len(pts)
print("BOUNDS",bot,top,cx,cy)
# camera front: character faces -y in blender after gltf import
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens=60
tz=top-h*0.25; dist=h*0.55*60/20.25
cam.location=(cx,cy-dist,tz); cam.rotation_euler=(math.radians(90),0,0)
for loc,en,rot in [((cx-1.5,cy-2.5,tz+1),400,0),((cx+2,cy-2,tz+0.5),250,0)]:
    l=bpy.data.lights.new("l","AREA"); l.energy=en; l.size=2; ob=bpy.data.objects.new("l",l); ob.location=loc; sc.collection.objects.link(ob)
    d=mathutils.Vector((cx,cy,tz))-ob.location; ob.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(0.04,0.045,0.06,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.6
sc.render.engine="CYCLES"; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.device="CPU"
sc.render.resolution_x=640; sc.render.resolution_y=360; sc.render.image_settings.file_format="PNG"
os.makedirs(outdir,exist_ok=True)
frames=[only] if only else range(f0,f1+1,step)
for f in frames:
    sc.frame_set(f); sc.render.filepath=f"{outdir}/f{f:03d}.png"; bpy.ops.render.render(write_still=True)
