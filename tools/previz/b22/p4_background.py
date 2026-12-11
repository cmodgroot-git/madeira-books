import bpy, sys
sys.path.insert(0,'/home/claude/madeira-books/tools/previz')
import bg_camara as B
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/p4v4/p4.blend'); sc=bpy.context.scene
cam, al, ar = B.frame_of(sc); print('frame', cam, al, ar)
n=B.build(cam, al, ar); print('houses', n)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/p4bg/p4_bg.blend')
