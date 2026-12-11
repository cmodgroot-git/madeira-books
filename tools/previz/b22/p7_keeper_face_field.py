# Book 22 page 7: the goalkeeper was diving with his back to the camera (facing his own net). Turn him 180 degrees
# about the vertical through his hips so he faces the pitch and the penalty taker, diving across the goal mouth.
#   python3 -I p7_keeper_face_field.py <p7.blend> <out.blend>
import bpy, sys, math
from mathutils import Matrix, Vector
src, out = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src)
K = [a for a in bpy.data.objects if a.type == 'ARMATURE' and a.name.startswith('keeper') and not a.hide_render
     and any(c.hide_render is False for c in a.children)][0]
bpy.context.view_layer.update()
pivot = K.matrix_world @ K.pose.bones['hips'].head; pivot.z = 0
K.matrix_world = Matrix.Translation(pivot) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation(-pivot) @ K.matrix_world
bpy.context.view_layer.update()
print('turned', K.name, 'about', tuple(round(v, 2) for v in pivot))
bpy.ops.wm.save_as_mainfile(filepath=out)
