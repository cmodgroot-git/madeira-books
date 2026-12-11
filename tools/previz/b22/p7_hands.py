# Book 22 page 7: natural hands. João: the raised hand a tight fist, the other open toward the fans; Ana and Rita
# cheering with open hands, palms forward; Dona Graça claps, hands together in front of her chest.
#   python3 -I p7_hands.py <p7.blend> <out.blend>
import bpy, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cast_scene as CS
src, out = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src)
R = {n: bpy.data.objects[n] for n in ('joao_rig', 'ana_rig.001', 'rita_rig.001', 'graca_rig.001')}
def hand_pt(a, s): bpy.context.view_layer.update(); return a.matrix_world @ a.pose.bones['hand.' + s].head
def bone_pt(a, b): bpy.context.view_layer.update(); return a.matrix_world @ a.pose.bones[b].head
J = R['joao_rig']; lJ, fJ, up = CS.body_dirs(J)
hi, lo = sorted('LR', key=lambda s: -hand_pt(J, s).z)
CS.relax_hand(J, hi, -fJ, bend=0, fingers=100, thumb=70)              # the fist punched up
CS.relax_hand(J, lo, up, bend=-8, fingers=12, thumb=5)                # reaching out to the fans, open, palm down
for n in ('ana_rig.001', 'rita_rig.001'):
    a = R[n]; l, f, u = CS.body_dirs(a); sh = bone_pt(a, 'neck').z
    for s, sx in (('L', 1), ('R', -1)):
        if hand_pt(a, s).z > sh: CS.relax_hand(a, s, -f, bend=-5, fingers=18, thumb=8)    # arm up, open hand
        else: CS.relax_hand(a, s, l * sx + f * 0.35)
G = R['graca_rig.001']; l, f, u = CS.body_dirs(G)
for o in G.children:                       # her skirt follows hips and legs only (else it rides up with her arms)
    if 'skirt' in o.name:
        for vg in list(o.vertex_groups):
            if vg.name.split('.')[0] not in ('hips', 'spine', 'thigh', 'shin'): o.vertex_groups.remove(vg)
for b in ('forearm', 'hand'):
    for s in 'LR':
        for c in G.pose.bones[f'{b}.{s}'].constraints: c.influence = 1.0
c = bone_pt(G, 'chest') if 'chest' in G.pose.bones else bone_pt(G, 'neck') - Vector((0, 0, 0.15))
mid = c + f * 0.30 + Vector((0, 0, 0.12))
for s, sx in (('L', 1), ('R', -1)):
    CS.to_arm(G, f'hand_ik.{s}', CS.W2A(G, mid + l * sx * 0.028))
    CS.orient_hand(G, s, (u + f * 0.6), -l * sx)                       # palms together, fingers up and forward
    CS.curl(G, s, 12, 5)
CS.face(G, smile=0.9, mouth_open=0.3)
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
