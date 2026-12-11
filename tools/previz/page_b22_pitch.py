# Book 22, the pitch pages 3, 5 and 6 in the same world as pages 4 and 7 (set, stand, fans' seats, background),
# with the rebuilt cast posed for each page's text:
#   p3  Rita, Ana and Dona Graça sit on the stand in the sun, the corgi at their feet; Bruno the referee, whistle in
#       hand, very serious; players in navy and white warm up on the pitch.
#   p5  João, pushed by Tiago, has fallen on the turf and protests, arms up; Tiago protests too; Bruno whistles and
#       shows Tiago a yellow card. The goal behind them.
#   p6  half-time: Dona Graça on the pitch scolds the two, finger raised; João and Tiago look down and shake hands;
#       teammates watch, grinning.
#   python3 -I page_b22_pitch.py <p4_world.blend> <page: 3|5|6> <out.blend>
import bpy, sys, os, math
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast_scene as CS
src, page, out = sys.argv[-3], int(sys.argv[-2]), sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=src); sc = bpy.context.scene
OB = bpy.data.objects
def rig(prefix): return [o for o in sc.objects if o.type == 'ARMATURE' and o.name.startswith(prefix + '_rig') and o.name.endswith('.001')][0]
def ik_on(arm):
    for pb in arm.pose.bones:
        for c in pb.constraints:
            if c.name in ('ik', 'follow_ik'): c.influence = 1.0
def fresh(arm):
    ik_on(arm); CS.reset(arm)
    for k, v in (('blink', 0.0), ('smile', 0.35), ('mouth_open', 0.0), ('brows', 0.0)): arm.pose.bones['face'][k] = v
def head_of(arm): bpy.context.view_layer.update(); return arm.matrix_world @ arm.pose.bones['head'].tail
def to_world(arm, ctrl, p, rotdeg=None): CS.to_arm(arm, ctrl, CS.W2A(arm, p), rotdeg)
def show(prefix, on):
    for o in sc.objects:
        if o.type == 'MESH' and o.get('group') in (prefix, 'cabeca' if prefix == 'tiago' else None):
            o.hide_render = not on; o.hide_viewport = not on
TIAGO, KEEPER, ANA, GRACA, RITA = rig('tiago'), rig('keeper'), rig('ana'), rig('graca'), rig('rita')
for a in (TIAGO, KEEPER, ANA, GRACA, RITA): fresh(a)
ball = OB['ball']
# the front-row seats of the stand, as on page 4 (seat front edge, seated hip height 0.74 m)
SEAT = {'graca': (-5.17, -2.12), 'ana': (-5.17, -1.51), 'rita': (-5.17, -0.91)}
def seat(arm, who, hands='knees'):
    k = arm.get('scale_k', 1.0); x, y = SEAT[who]
    return CS.sit(arm, (x + 0.06 * k, y), 0, seat_h=0.65, hands=hands)
people = []        # (arm, points to keep in frame)
def keep(arm): people.append(arm)

if page == 3:
    show('keeper', False); show('tiago', False)
    seat(GRACA, 'graca', 'lap'); seat(ANA, 'ana', 'knees'); seat(RITA, 'rita', 'knees')
    for a in (GRACA, ANA, RITA): CS.face(a, smile=0.7)
    CS.rot(RITA, 'head', z=-10); CS.rot(ANA, 'head', z=-6)
    C = CS.append('corgi'); C.location = (-4.45, -1.85, 0); C.rotation_euler = (0, 0, math.radians(-60)); C.scale = (1, 1, 1)
    C.pose.bones['face']['mouth_open'] = 0.6
    B = CS.append('bruno'); CS.place(B, (-2.75, -3.6, 0), -70)          # facing the camera, near the stand
    CS.stand(B); CS.to_arm(B, 'hand_ik.R', (-0.16, -0.26, 1.24), (80, 0, -20)); CS.curl(B, 'R', 70, 30)
    CS.face(B, smile=0.0, brows=-0.5)
    CS.prop_box('whistle', (0.012, 0.035, 0.012), (0.75, 0.75, 0.78), B, 'hand.R', (0, 0.05, 0.02))
    # warm-up on the pitch, near the goal
    EXTRAS = [('extra_n1', (0.78, 0.60), 14, 120, 0), ('extra_w1', (0.86, 0.58), 16, 200, 1),
              ('extra_n2', (0.93, 0.62), 13, 150, 1), ('extra_w2', (0.70, 0.57), 18, 60, 0)]
    BALL_AT = ((0.82, 0.64), 14)
    keep(GRACA); keep(ANA); keep(RITA); keep(B)
    cam_from, look = Vector((-0.6, -8.6, 1.45)), Vector((-2.6, -1.6, 0.95))

if page == 5:
    show('keeper', False); show('ana', False); show('graca', False); show('rita', False)
    J = CS.append('joao')
    # João sits on the turf where he fell, leaning back on one hand, the other arm up: "foul!"
    CS.place(J, (-1.3, -6.0, 0), 5); k = J['scale_k']
    CS.to_arm(J, 'hips', (0, 0.10, 0.13 / k)); CS.rot(J, 'spine', x=-22); CS.rot(J, 'chest', x=-6)
    CS.to_arm(J, 'foot_ik.L', (0.16, -0.78, 0.30), (-60, 0, 0)); CS.to_arm(J, 'knee_pole.L', (0.2, -1.2, 0.9))
    CS.to_arm(J, 'foot_ik.R', (-0.12, -0.95, 0.08), (-10, 0, 0)); CS.to_arm(J, 'knee_pole.R', (-0.2, -1.2, 0.7))
    CS.to_arm(J, 'hand_ik.L', (0.32, 0.30, 0.02), (90, 0, 0)); CS.to_arm(J, 'hand_ik.R', (-0.42, -0.10, 1.30), (0, 0, -150))
    CS.curl(J, 'L', 10, 5); CS.face(J, smile=0.0, mouth_open=0.8, brows=0.9); CS.rot(J, 'head', x=-15, z=-10)
    # Tiago stands over him, arms out, palms up: "it was nothing!"
    CS.place(TIAGO, (0.2, -6.4, 0), 232)
    CS.to_arm(TIAGO, 'hand_ik.L', (0.62, -0.28, 1.10), (0, -80, 180)); CS.to_arm(TIAGO, 'hand_ik.R', (-0.62, -0.28, 1.10), (0, 80, -180))
    CS.face(TIAGO, smile=0.4, mouth_open=0.5, brows=0.7)
    # Bruno whistles and shows Tiago the yellow card
    B = CS.append('bruno'); CS.place(B, (1.75, -6.3, 0), 178); CS.stand(B)       # side-on to the camera, facing Tiago
    CS.to_arm(B, 'elbow_pole.L', (0.75, 0.25, 1.35)); CS.to_arm(B, 'hand_ik.L', (0.30, -0.28, 1.78), (0, -15, 175)); CS.curl(B, 'L', 55, 25)
    CS.prop_box('yellow_card', (0.075, 0.004, 0.105), (0.95, 0.80, 0.05), B, 'hand.L', (0, 0.09, 0.0))
    CS.prop_box('whistle', (0.012, 0.035, 0.012), (0.75, 0.75, 0.78), B, 'head', (0, 0.05, -0.12))
    CS.face(B, smile=0.0, mouth_open=0.2, brows=-0.6)
    CS.look_at(J, head_of(TIAGO)); CS.look_at(TIAGO, head_of(J)); CS.look_at(B, head_of(TIAGO))
    ball.location = (-3.0, -4.6, 0.11)
    keep(J); keep(TIAGO); keep(B)
    cam_from, look = Vector((2.2, -13.0, 1.45)), Vector((-0.2, -5.0, 0.95))

if page == 6:
    show('keeper', False); show('rita', False)
    seat(ANA, 'ana', 'knees'); CS.face(ANA, smile=0.8)
    # Dona Graça has come down onto the pitch: one finger raised, scolding
    CS.place(GRACA, (-4.0, -3.9, 0), -10); CS.stand(GRACA)
    CS.to_arm(GRACA, 'hand_ik.R', (-0.20, -0.22, 1.18), (0, 0, -175)); CS.curl(GRACA, 'R', 85, 40)
    for i in (1, 2, 3): CS.rot(GRACA, f'index.{i:02d}.R', x=0)
    CS.to_arm(GRACA, 'hand_ik.L', (0.17, -0.05, 0.92), (0, -20, 100))
    CS.face(GRACA, smile=0.1, mouth_open=0.4, brows=0.6)
    # João and Tiago shake hands, eyes down
    J = CS.append('joao'); CS.place(J, (-2.78, -3.9, 0), 0); CS.stand(J)
    CS.place(TIAGO, (-2.12, -3.78, 0), 180); CS.stand(TIAGO)
    mid = Vector((-2.45, -3.85, 1.02))
    to_world(J, 'hand_ik.R', mid + Vector((-0.04, 0, 0)), None); to_world(TIAGO, 'hand_ik.R', mid + Vector((0.04, 0, 0)), None)
    def grip(a, toward, dorsal):          # right hand in a handshake: fingers toward the other man, back of hand outward
        pb = a.pose.bones['hand_ik.R']; bpy.context.view_layer.update(); W = a.matrix_world
        y = Vector(toward).normalized(); z = Vector(dorsal); z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
        Rw = Matrix((x, y, z)).transposed(); Ra = W.to_3x3().normalized().inverted() @ Rw
        M = Ra.to_4x4(); M.translation = pb.matrix.translation; pb.matrix = M; bpy.context.view_layer.update()
    to_world(J, 'hand_ik.R', mid, None); to_world(TIAGO, 'hand_ik.R', mid, None)
    grip(J, (1, 0.1, -0.15), (0, -1, 0.2)); grip(TIAGO, (-1, -0.1, -0.15), (0, 1, 0.2))
    CS.curl(J, 'R', 45, 25); CS.curl(TIAGO, 'R', 45, 25)
    for a in (J, TIAGO): CS.rot(a, 'head', x=18); CS.face(a, smile=0.15, brows=0.4)
    CS.look_at(GRACA, head_of(J))
    EXTRAS = [('extra_w1', (0.72, 0.62), 8.6, None, 'stand'), ('extra_n1', (0.79, 0.61), 9.0, None, 'stand'),
              ('extra_w2', (0.86, 0.62), 8.8, None, 'stand'), ('extra_n2', (0.93, 0.60), 9.4, None, 'stand')]
    BALL_AT = ((0.82, 0.70), 8.0)
    LOOK_MID = mid
    keep(GRACA); keep(J); keep(TIAGO)
    cam_from, look = Vector((-0.9, -10.0, 1.5)), Vector((-2.6, -3.4, 1.05))

# ---- camera: from cam_from looking near `look`, framing the page's people (heads to feet) with margins
cam = sc.camera; bpy.context.view_layer.update()
def frame_pts():
    P = []
    for a in people:
        pb = a.pose.bones; W = a.matrix_world
        P += [W @ pb['head'].tail, W @ pb['foot.L'].head, W @ pb['foot.R'].head, W @ pb['hand.L'].tail, W @ pb['hand.R'].tail]
    return P
best = None
for lens in (24, 26, 28, 30, 32, 35, 40):
    for dx in (-0.6, -0.3, 0, 0.3, 0.6):
        for dz in (-0.2, 0, 0.2):
            cam.location = cam_from; cam.data.lens = lens
            fwd = (look - cam_from); fwd.z = 0; fwd.normalize(); side = Vector((fwd.y, -fwd.x, 0))
            tgt = look + side * dx * (look - cam_from).length * 0.25 + Vector((0, 0, dz))
            cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
            vs = [w2c(sc, cam, p) for p in frame_pts()]
            if all(0.05 < v.x < 0.95 and 0.06 < v.y < 0.94 and v.z > 0 for v in vs):
                fill = (max(v.x for v in vs) - min(v.x for v in vs)) * (max(v.y for v in vs) - min(v.y for v in vs))
                if best is None or fill > best[0]: best = (fill, lens, dx, dz)
_, lens, dx, dz = best
cam.location = cam_from; cam.data.lens = lens
fwd = (look - cam_from); fwd.z = 0; fwd.normalize(); side = Vector((fwd.y, -fwd.x, 0))
cam.rotation_euler = ((look + side * dx * (look - cam_from).length * 0.25 + Vector((0, 0, dz))) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.clip_end = 8000
print('page', page, 'lens', lens, 'pan', dx, 'tilt', dz)
# background players and the ball: put where the picture needs them (screen position, distance from the camera)
bpy.context.view_layer.update()
def ground_at(sx, sy, dist):
    fr = cam.data.view_frame(scene=sc); M = cam.matrix_world
    tl, tr, br, bl = [M @ v for v in (fr[3], fr[0], fr[1], fr[2])]       # corners in world
    top = tl + (tr - tl) * sx; bot = bl + (br - bl) * sx; p = bot + (top - bot) * sy
    d = (p - cam.location).normalized(); hz = Vector((d.x, d.y, 0)).normalized()
    g = cam.location + hz * dist; return Vector((g.x, g.y, 0))
for name, (sx, sy), dist, face_deg, pose in (EXTRAS if 'EXTRAS' in dir() else []):
    a = CS.append(name); g = ground_at(sx, sy, dist)
    f = face_deg if face_deg is not None else math.degrees(math.atan2(cam.location.y - g.y, cam.location.x - g.x)) + 30
    CS.place(a, (g.x, g.y, 0), f)
    if pose == 'stand': CS.stand(a); CS.face(a, smile=1.0, mouth_open=0.3); CS.look_at(a, LOOK_MID)
    else: CS.jog(a, pose); CS.face(a, smile=0.6)
if 'BALL_AT' in dir() and BALL_AT:
    g = ground_at(*BALL_AT[0], BALL_AT[1]); ball.location = (g.x, g.y, 0.11)
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
