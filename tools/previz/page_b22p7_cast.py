# Book 22 page 7 with the rebuilt cast, in the approved layout "f" (p7_layout.blend): João (white kit) has just scored
# the penalty and cheers with both arms up; the ball is in the bottom right corner; the goalkeeper lies low across the
# middle of the goal, having dived the wrong way; at the stand Dona Graça and Ana cheer from the front seats and Rita
# stands with both arms up.
#   python3 -I page_b22p7_cast.py [out.blend]
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast_scene as CS
out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/p7cast/p7_cast.blend'
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/p4lay/p7_layout.blend')
sc = bpy.context.scene; bpy.context.view_layer.update()
S = {n: bpy.data.objects[f'{n}_rig'] for n in ('tiago', 'keeper', 'ana', 'graca')}
def facing(o):
    f = o.matrix_world.to_3x3() @ o.pose.bones['root'].matrix.to_3x3() @ Vector((0, -1, 0))
    return math.degrees(math.atan2(f.y, f.x))
# João turns to face the camera (and the crowd) as he celebrates: spin the stand-in about its root first
from mathutils import Matrix
T0 = S['tiago']; r0 = T0.matrix_world @ T0.pose.bones['root'].head
cam = sc.camera.location; want = math.degrees(math.atan2(cam.y - r0.y, cam.x - r0.x)) - 15
T0.matrix_world = Matrix.Translation(Vector((r0.x, r0.y, 0))) @ Matrix.Rotation(math.radians(want - facing(T0)), 4, 'Z') @ Matrix.Translation(-Vector((r0.x, r0.y, 0))) @ T0.matrix_world
bpy.context.view_layer.update()
snap = {n: CS.snapshot(S[n]) for n in ('tiago', 'keeper')}
root = {n: S[n].matrix_world @ S[n].pose.bones['root'].head for n in S}
face = {n: facing(S[n]) for n in S}
seat = {n: S[n].matrix_world @ S[n].pose.bones['hips'].head for n in ('ana', 'graca')}
ball = bpy.data.objects['ball'].matrix_world.translation.copy()
for o in S.values():
    if o.animation_data: o.animation_data.action = None
CS.hide_group(['tiago', 'keeper', 'ana', 'graca'])
# ---- João: the stand-in's arms-up cheer, retargeted
J = CS.append('joao'); CS.place(J, (root['tiago'].x, root['tiago'].y, 0), face['tiago']); CS.retarget(J, snap['tiago'])
CS.curl(J, 'L', 85, 40); CS.curl(J, 'R', 85, 40)                 # fists
CS.face(J, smile=1.0, mouth_open=0.7, brows=0.6); CS.rot(J, 'head', x=12)
# ---- goalkeeper: low across the middle of the goal
K = CS.append('keeper'); CS.place(K, (root['keeper'].x, root['keeper'].y, 0), face['keeper'] + 180); CS.retarget(K, snap['keeper'])
CS.face(K, smile=0.0, mouth_open=0.3, brows=-0.4); CS.look_at(K, ball)
# ---- Ana and Dona Graça on the front seats, cheering
def sit(A, hips_world):
    CS.reset(A); k = A['scale_k']
    CS.place(A, (hips_world.x + 0.06 * k, hips_world.y, 0), 0)
    hz = hips_world.z / k
    CS.to_arm(A, 'hips', (0, 0.06, hz)); CS.rot(A, 'spine', x=2)
    for s, sx in (('L', 1), ('R', -1)):
        CS.to_arm(A, f'foot_ik.{s}', (sx * 0.12, -0.42, 0.085)); CS.to_arm(A, f'knee_pole.{s}', (sx * 0.14, -1.0, 0.6))
    return hz
A = CS.append('ana'); hz = sit(A, seat['ana'])
CS.to_arm(A, 'hand_ik.L', (0.26, -0.10, hz + 1.02), (0, -10, 170)); CS.to_arm(A, 'hand_ik.R', (-0.26, -0.10, hz + 1.02), (0, 10, -170))
CS.curl(A, 'L', 70, 30); CS.curl(A, 'R', 70, 30); CS.face(A, smile=1.0, mouth_open=0.6, brows=0.6)
G = CS.append('graca'); hz = sit(G, seat['graca'])
CS.to_arm(G, 'hand_ik.L', (0.03, -0.20, hz + 0.62), (5, -100, 90)); CS.to_arm(G, 'hand_ik.R', (-0.03, -0.20, hz + 0.62), (5, 100, -90))
CS.curl(G, 'L', 12, 8); CS.curl(G, 'R', 12, 8); CS.face(G, smile=1.0, mouth_open=0.3, brows=0.4)
for X in (A, G): CS.look_at(X, (root['tiago'].x, root['tiago'].y, 1.6))
R = bpy.data.objects.get('rita_rig.001')
if R:
    CS.look_at(R, (root['tiago'].x, root['tiago'].y, 1.6))
    CS.lighten([o for o in bpy.data.objects if o.get('group') == 'rita' and not o.hide_render])
os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
