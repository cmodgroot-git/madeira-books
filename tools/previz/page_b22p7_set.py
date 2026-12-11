# Book 22 page 7: the same pitch set and Câmara de Lobos background as page 4 (one world for the whole book):
# the low wall with the ball-stop fence, the leafy trees, and the background built from page 4's camera, with the
# terrain grid widened so page 7's camera (looking more toward the sea) sees the same town, Cabo Girão and sea.
#   python3 -I page_b22p7_set.py <p7.blend> <p4_with_set.blend> <out.blend>
import bpy, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bg_camara as B
p7, p4, out = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=p4); sc = bpy.context.scene
P4 = B.frame_of(sc)
bpy.ops.wm.open_mainfile(filepath=p7); sc = bpy.context.scene
cam7, al7, ar7 = B.frame_of(sc)
# set pieces from page 4
for n in ('trees', 'ball_fence'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
with bpy.data.libraries.load(p4, link=False) as (src, dst):
    dst.objects = ['trees', 'ball_fence']
for o in dst.objects: sc.collection.objects.link(o)
w = bpy.data.objects['back_wall']; zmin = min((w.matrix_world @ v.co).z for v in w.data.vertices)
for v in w.data.vertices:
    wc = w.matrix_world @ v.co
    if wc.z > zmin + 0.01: wc.z = zmin + 0.45; v.co = w.matrix_world.inverted() @ wc
# the background in page 4's world, widened for page 7's view
n = B.build(P4[0], P4[1], P4[2], cover=(ar7 - 10, al7 + 10))
print('houses', n, 'p4 frame', P4, 'p7 frame', (cam7, al7, ar7))
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
