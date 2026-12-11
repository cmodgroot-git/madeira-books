import bpy, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/p4bg/p4_bg.blend'); sc=bpy.context.scene; cam=sc.camera
f=(cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
target=cam.location+f*14.0                       # keep what was 14 m ahead (the goal mouth) where it was in the frame
cam.location.z=1.75
d=(target-cam.location).normalized()
cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
w=bpy.data.objects['back_wall']; print('wall', w.dimensions[:], w.location[:])
# lower the wall to 45 cm
import bmesh
me=w.data; zs=[(w.matrix_world@v.co).z for v in me.vertices]; zmin=min(zs)
for v in me.vertices:
    wc=w.matrix_world@v.co
    if wc.z>zmin+0.01: wc.z=zmin+0.45; v.co=w.matrix_world.inverted()@wc
print('wall now', w.dimensions[:])
r=bpy.data.objects.get('rail'); print('rail', r.dimensions[:], r.location[:] if r else None)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/p4bg/p4_bg2.blend')
