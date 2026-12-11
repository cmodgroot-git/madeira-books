# Book 22 page 4b (second picture of page 4, from "Corre para as bancadas"): after the header goal Tiago runs to the
# stand, one arm in the air, blowing Rita a kiss with the other hand; Rita blushes and claps; the ball lies in the net.
# Same set and background as 4a, new camera from the pitch toward the stand.
#   python3 -I p4b_kiss.py <p4a.blend> <out.blend>
import bpy, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cast_scene as CS
src, out = sys.argv[-2:]
CAM = eval(os.environ.get('CAM', '((-1.5,-5.6,1.45),(-4.3,-1.3,1.35),26)'))
bpy.ops.wm.open_mainfile(filepath=src); sc = bpy.context.scene
def rig(n): return [a for a in bpy.data.objects if a.type == 'ARMATURE' and a.name.startswith(n) and any(not c.hide_render for c in a.children)][0]
R, T, K = rig('rita'), rig('tiago'), rig('keeper')
def wp(a, b, tail=False): bpy.context.view_layer.update(); pb = a.pose.bones[b]; return a.matrix_world @ (pb.tail if tail else pb.head)
# ---- Tiago: running in toward the stand
CS.reset(T)
for pb in T.pose.bones:
    for c in pb.constraints: c.influence = 1.0
stand_pt = wp(R, 'hips'); stand_pt.z = 0
at = Vector((-2.55, -2.45, 0)); d = stand_pt - at
CS.place(T, (at.x, at.y, 0), math.degrees(math.atan2(d.y, d.x)))
CS.jog(T, 0)
l, f, u = CS.body_dirs(T)
CS.to_arm(T, 'hand_ik.R', (-0.30, -0.05, 1.98))                      # right arm high in the air
CS.relax_hand(T, 'R', -f, bend=0, fingers=85, thumb=60)                # a fist
CS.to_arm(T, 'hand_ik.L', (0.22, -0.42, 1.48))                         # left hand out from the lips: the kiss
CS.relax_hand(T, 'L', u, bend=-10, fingers=10, thumb=5)                # open, palm up, toward Rita
CS.face(T, smile=1.0, mouth_open=0.2, brows=0.4); CS.look_at(T, wp(R, 'head', True))
# ---- Rita: blushing, still clapping, now looking at Tiago
CS.look_at(R, wp(T, 'head', True)); CS.face(R, smile=0.9, mouth_open=0.2, brows=0.5)
# ---- ball in the back of the net, keeper getting up behind (off to the side)
ball = bpy.data.objects['ball']; ball.location = Vector((1.2, 0.85, 0.11))
# ---- camera from the pitch toward the stand
cam = sc.camera; cam.location = Vector(CAM[0]); dv = Vector(CAM[1]) - cam.location
cam.rotation_mode = 'XYZ'; cam.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = CAM[2]
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
