# Book 22 page 4 with the rebuilt cast, in the approved page 4 layout (camera "final" in p4_layout.blend):
# Tiago (navy kit) heads the ball past the goalkeeper (yellow), who dives the wrong way; at the stand beside the goal
# Dona Graça and Ana sit on the front seats, Rita stands clapping.
#   python3 -I page_b22p4_cast.py [out.blend]     (renders nothing; passes.py / lock tools render from the saved blend)
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast_scene as CS
out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/p4cast/p4_cast.blend'
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/p4lay/p4_layout.blend')
sc = bpy.context.scene; sc.frame_set(36); bpy.context.view_layer.update()
S = {n: bpy.data.objects[f'{n}_rig'] for n in ('tiago', 'keeper', 'ana', 'graca')}
snap = {n: CS.snapshot(S[n]) for n in ('tiago', 'keeper')}
seat = {n: S[n].matrix_world @ S[n].pose.bones['hips'].head for n in ('ana', 'graca')}
ball = bpy.data.objects['ball'].matrix_world.translation.copy()
# stand-ins out (by name and group), then the new cast in
for n, o in S.items():
    if o.animation_data: o.animation_data.action = None
CS.hide_group(['tiago', 'keeper', 'ana', 'graca'])
for o in sc.objects:
    if o.get('group') == 'rita' and o.type == 'MESH' and o.parent and o.parent.name == 'rita_rig': o.hide_render = True
# ---- the published page 4 has the stand and the three women close to the camera, large on the left:
# bring the stand (and the women's seats) toward the camera along its view
FWD = Vector((1.98, -2.11, 0))
bpy.data.objects['side_stand'].location += FWD
seat = {n: p + FWD for n, p in seat.items()}
# ---- Tiago: the stand-in's header, retargeted
T = CS.append('tiago'); r = S['tiago'].matrix_world @ S['tiago'].pose.bones['root'].head
CS.place(T, (r.x, r.y, 0), 52); CS.retarget(T, snap['tiago'])
CS.curl(T, 'L', 35, 15); CS.curl(T, 'R', 35, 15)
CS.face(T, smile=0.9, mouth_open=0.25, brows=0.5); CS.look_at(T, ball)
# ---- goalkeeper: the stand-in's dive, retargeted
K = CS.append('keeper'); r = S['keeper'].matrix_world @ S['keeper'].pose.bones['root'].head
CS.place(K, (r.x, r.y, 0), -90); CS.retarget(K, snap['keeper'])
CS.face(K, smile=0.0, mouth_open=0.45, brows=0.8); CS.look_at(K, ball)
for s in 'LR':
    for f in ('index', 'middle', 'ring', 'pinky'):
        CS.rot(K, f'{f}.01.{s}', x=-8)          # gloves spread, reaching
# ---- Ana and Dona Graça seated on the front row, facing the pitch (+X)
def sit(A, hips_world, hands='knees'):
    CS.reset(A); k = A['scale_k']
    CS.place(A, (hips_world.x + 0.06 * k, hips_world.y, 0), 0)
    hz = (hips_world.z) / k                      # seat height in the character's own base space
    CS.to_arm(A, 'hips', (0, 0.06, hz)); CS.rot(A, 'spine', x=6)
    for s, sx in (('L', 1), ('R', -1)):
        CS.to_arm(A, f'foot_ik.{s}', (sx * 0.12, -0.42, 0.085))
        CS.to_arm(A, f'knee_pole.{s}', (sx * 0.14, -1.0, 0.6))
        if hands == 'knees':
            CS.to_arm(A, f'hand_ik.{s}', (sx * 0.12, -0.33, hz + 0.05), (90, 0, 0)); CS.curl(A, s, 25, 10)
    if hands == 'lap':
        CS.to_arm(A, 'hand_ik.L', (0.04, -0.26, hz + 0.10), (80, 0, 60)); CS.to_arm(A, 'hand_ik.R', (-0.04, -0.27, hz + 0.11), (80, 0, -60))
        CS.curl(A, 'L', 40, 20); CS.curl(A, 'R', 40, 20)
A = CS.append('ana'); sit(A, seat['ana'], 'knees'); CS.face(A, smile=1.0, mouth_open=0.2, brows=0.3); CS.look_at(A, ball)
G = CS.append('graca'); sit(G, seat['graca'], 'lap'); CS.face(G, smile=0.8, brows=0.2); CS.look_at(G, ball)
CS.rot(A, 'head', x=-4, z=-14); CS.rot(G, 'head', x=-6, z=-10)
# Rita (rita_rig.001, already standing and clapping at the front of the stand) looks at the ball too
R = bpy.data.objects.get('rita_rig.001')
if R:
    R.location += FWD; bpy.context.view_layer.update()
    CS.look_at(R, ball); CS.lighten([o for o in bpy.data.objects if o.get('group') == 'rita' and not o.hide_render])
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
