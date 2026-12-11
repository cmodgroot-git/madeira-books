# Book 22 page 7: put the stand and the three women exactly where they are on page 4, turn João to them (a few
# steps toward them, one arm reaching out, the other fist up), and frame the camera closer on João, goal and fans.
#   python3 -I page_b22p7_fans.py <p7_set.blend> <p4.blend> <out.blend>
import bpy, sys, math
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
p7, p4, out = sys.argv[-3:]
def stand_state(path):
    bpy.ops.wm.open_mainfile(filepath=path); sc = bpy.context.scene; d = {'side_stand': bpy.data.objects['side_stand'].matrix_world.copy()}
    for a in sc.objects:
        if a.type == 'ARMATURE' and a.name.endswith('.001') and a.name.split('_')[0] in ('ana', 'graca', 'rita'):
            d[a.name] = a.matrix_world.copy()
    return d
P4 = stand_state(p4)
bpy.ops.wm.open_mainfile(filepath=p7); sc = bpy.context.scene
for n, M in P4.items():
    bpy.data.objects[n].matrix_world = M                     # same stand, same seats, same people as page 4
bpy.context.view_layer.update()
G = bpy.data.objects['graca_rig.001']; A = bpy.data.objects['ana_rig.001']; R = bpy.data.objects['rita_rig.001']
fans = sum((o.matrix_world @ o.pose.bones['head'].head for o in (G, A, R)), Vector()) / 3
J = [o for o in sc.objects if o.type == 'ARMATURE' and o.name.startswith('joao_rig')][0]; P = J.pose.bones
r = J.matrix_world @ P['root'].head
f = J.matrix_world.to_3x3() @ P['root'].matrix.to_3x3() @ Vector((0, -1, 0))
cur = math.degrees(math.atan2(f.y, f.x)); want = math.degrees(math.atan2(fans.y - r.y, fans.x - r.x))
step = (Vector((fans.x, fans.y, 0)) - Vector((r.x, r.y, 0))).normalized() * 1.5
J.matrix_world = Matrix.Translation(step) @ Matrix.Translation((r.x, r.y, 0)) @ Matrix.Rotation(math.radians(want - cur), 4, 'Z') @ Matrix.Translation((-r.x, -r.y, 0)) @ J.matrix_world
bpy.context.view_layer.update(); W = J.matrix_world
def aim(bone, d):
    bpy.context.view_layer.update(); pb = P[bone]; c = W @ pb.matrix
    y = (c.to_3x3() @ Vector((0, 1, 0))).normalized(); q = y.rotation_difference(d.normalized())
    pb.matrix = W.inverted() @ (Matrix.Translation(c.translation) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c.translation) @ c)
sh = W @ P['upperarm.R'].head; d = ((fans - sh).normalized() + Vector((0, 0, 0.55))).normalized()
aim('upperarm.R', d); aim('forearm.R', d + Vector((0, 0, 0.15))); aim('hand.R', d + Vector((0, 0, 0.25)))
for fn in ('index', 'middle', 'ring', 'pinky'):
    for i in (1, 2, 3): pb = P[f'{fn}.{i:02d}.R']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(-5), 0, 0)
for i in (1, 2, 3): pb = P[f'thumb.{i:02d}.R']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0)
P['face']['smile'] = 1.0; P['face']['mouth_open'] = 0.8
pb = P['eye_target']; bpy.context.view_layer.update(); M = pb.matrix.copy(); M.translation = W.inverted() @ fans; pb.matrix = M
for o in (G, A, R):                                         # the fans look at João
    pb = o.pose.bones['eye_target']; bpy.context.view_layer.update(); M = pb.matrix.copy()
    M.translation = o.matrix_world.inverted() @ (W @ P['head'].tail); pb.matrix = M
# camera: as close as it can come and still hold João (hands and feet), the goal and all three women
cam = sc.camera; bpy.context.view_layer.update()
def pts():
    p = [W @ P[b].tail for b in ('head', 'hand.L', 'hand.R')] + [W @ P['foot.L'].head, W @ P['foot.R'].head]
    p += [Vector((-1.85, 0, 2.3)), Vector((1.85, 0, 0)), bpy.data.objects['ball'].matrix_world.translation]
    for o in (G, A, R): p += [o.matrix_world @ o.pose.bones['head'].tail, o.matrix_world @ o.pose.bones['foot.L'].head]
    return p
base = Vector((-5.0, -9.5, 1.6)); best = None
for d in [x * 0.5 for x in range(0, 10)]:
    for ang in range(-20, 21, 5):
        for lens in (20, 22, 24, 26, 28):
            for tz in (0.9, 1.2):
                a = math.radians(ang); c = Vector((-2.4, -1.4, tz))
                fwd = (c - base); fwd.z = 0; fwd.normalize()
                side = Vector((fwd.y, -fwd.x, 0))
                cam.location = base + fwd * d; cam.data.lens = lens
                tgt = c + side * math.tan(a) * (c - cam.location).length
                cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
                vs = [w2c(sc, cam, p) for p in pts()]
                if all(0.04 < v.x < 0.96 and 0.04 < v.y < 0.96 and v.z > 0 for v in vs):
                    s = max(v.x for v in vs) - min(v.x for v in vs)
                    if best is None or s > best[0]: best = (s, d, ang, lens, tz)
s, d, ang, lens, tz = best; a = math.radians(ang); c = Vector((-2.4, -1.4, tz)); fwd = (c - base); fwd.z = 0; fwd.normalize()
side = Vector((fwd.y, -fwd.x, 0)); cam.location = base + fwd * d; cam.data.lens = lens
cam.rotation_euler = ((c + side * math.tan(a) * (c - cam.location).length) - cam.location).to_track_quat('-Z', 'Y').to_euler()
print('camera', round(d, 1), 'm in, pan', ang, 'lens', lens, 'fill', round(s, 2))
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved', out)
