# Book 22 page 4: "Ela fica vermelha, mas bate palmas mais alto do que todos" - Rita turns toward Tiago and claps
# hard, hands together in front of her chest; Ana and Dona Graça get relaxed hands (no handbag: hands in her lap).
#   python3 -I p4_rita_clap.py <p4.blend> <out.blend>
import bpy, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cast_scene as CS
src, out = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src)
def rig(n): return [a for a in bpy.data.objects if a.type == 'ARMATURE' and a.name.startswith(n) and any(not c.hide_render for c in a.children)][0]
R, A, G, T = rig('rita'), rig('ana'), rig('graca'), rig('tiago')
bpy.context.view_layer.update()
def wp(a, b, tail=False): bpy.context.view_layer.update(); pb = a.pose.bones[b]; return a.matrix_world @ (pb.tail if tail else pb.head)
# turn Rita about her hips to face Tiago (keeping 25 degrees back toward the camera so her face shows)
l, f, u = CS.body_dirs(R); hips = wp(R, 'hips'); hips.z = 0
to_t = wp(T, 'head', True) - hips; to_t.z = 0; to_t.normalize()
cam = bpy.context.scene.camera.matrix_world.translation - hips; cam.z = 0; cam.normalize()
want = (to_t * 0.75 + cam * 0.25).normalized()
ang = math.atan2(f.x * want.y - f.y * want.x, f.dot(want))
R.matrix_world = Matrix.Translation(hips) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation(-hips) @ R.matrix_world
bpy.context.view_layer.update()
# clapping: both hands meet in front of her chest, palms together, fingers up and forward
for b in ('forearm', 'hand'):
    for s in 'LR':
        for c in R.pose.bones[f'{b}.{s}'].constraints: c.influence = 1.0
l, f, u = CS.body_dirs(R)
neck = wp(R, 'neck'); mid = neck - u * 0.16 + f * 0.30
for s, sx in (('L', 1), ('R', -1)):
    CS.to_arm(R, f'hand_ik.{s}', CS.W2A(R, mid + l * sx * 0.03))
    CS.orient_hand(R, s, u + f * 0.5, -l * sx); CS.curl(R, s, 10, 5)
CS.face(R, smile=0.8, mouth_open=0.35, brows=0.3)
CS.look_at(R, wp(T, 'head', True))
# Dona Graça's skirt followed her arms and bunched on her lap like a black handbag: skirt follows hips and legs only
for o in G.children:
    if 'skirt' in o.name:
        for vg in list(o.vertex_groups):
            if vg.name.split('.')[0] not in ('hips', 'spine', 'thigh', 'shin'): o.vertex_groups.remove(vg)
# the seated women: relaxed hands resting on knee / lap
for a in (A, G):
    l, f, u = CS.body_dirs(a)
    for s, sx in (('L', 1), ('R', -1)): CS.relax_hand(a, s, u + l * sx * 0.3, bend=15, fingers=45)
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
