# Helpers to put the rebuilt cast (characters/char.py, rita.py, corgi.py) into a page layout:
# append a character, place it, pose it in its own (base-space) coordinates, or retarget a stand-in rig's pose onto it.
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion
CAST_DIR = '/home/claude/work/cast/blend'
RITA = '/home/claude/madeira-books/tools/previz/characters/rita.blend'

def append(name, coll_name=None):
    path = RITA if name == 'rita' else f'{CAST_DIR}/{name}.blend'
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [coll_name or name]
    c = dst.collections[0]; bpy.context.scene.collection.children.link(c)
    arm = [o for o in c.objects if o.type == 'ARMATURE'][0]
    lighten(c.all_objects)
    for o in c.all_objects:            # skirts follow the hips and legs only
        if o is not None and o.type == 'MESH' and 'skirt' in o.name:
            for vg in list(o.vertex_groups):
                if vg.name.split('.')[0] not in ('hips', 'spine', 'thigh', 'shin'): o.vertex_groups.remove(vg)
    return arm

def lighten(objs, max_faces=120000):
    """page scenes render on software GL: no subdivision on dense meshes, and cap them at max_faces"""
    for o in objs:
        if o.type != 'MESH': continue
        n = len(o.data.polygons)
        for m in o.modifiers:
            if m.type == 'SUBSURF': m.levels = 0; m.render_levels = 0 if n > 8000 else min(m.render_levels, 1)
        if n > max_faces and not any(m.type == 'DECIMATE' for m in o.modifiers):
            d = o.modifiers.new('scene_lod', 'DECIMATE'); d.ratio = max_faces / n

def place(arm, loc, face_deg):
    """root at world loc (x, y, z), facing direction face_deg (0 = +X, 90 = +Y); the rig's own front is -Y"""
    k = arm.get('scale_k', 1.0)
    arm.location = Vector(loc); arm.rotation_mode = 'XYZ'; arm.rotation_euler = (0, 0, math.radians(face_deg + 90)); arm.scale = (k, k, k)
    bpy.context.view_layer.update()

def fk(arm):
    """switch the limbs to FK (pose every bone directly)"""
    for pb in arm.pose.bones:
        for c in pb.constraints:
            if c.name in ('ik', 'follow_ik'): c.influence = 0.0

def reset(arm):
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()

def to_arm(arm, name, loc=None, rotdeg=None):
    """IK/root-level control to an armature-space location (base metres), optional rotation (rita_shots convention)"""
    pb = arm.pose.bones[name]; bpy.context.view_layer.update(); M = pb.matrix.copy()
    if rotdeg is not None:
        R = Euler([math.radians(a) for a in rotdeg], 'XYZ').to_matrix().to_4x4(); rest = arm.data.bones[name].matrix_local
        M = R @ Matrix.Translation(-rest.translation) @ rest; M.translation = rest.translation
    if loc is not None: M.translation = Vector(loc)
    pb.matrix = M; bpy.context.view_layer.update()

def rot(arm, name, x=0, y=0, z=0):
    pb = arm.pose.bones[name]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
    bpy.context.view_layer.update()

def curl(arm, side, amount=60, thumb=30):
    for f in ('index', 'middle', 'ring', 'pinky'):
        for i in (1, 2, 3): rot(arm, f'{f}.{i:02d}.{side}', x=amount * (0.8 if i == 1 else 1.0))
    for i in (2, 3): rot(arm, f'thumb.{i:02d}.{side}', x=thumb)

def face(arm, **kw):
    for k, v in kw.items(): arm.pose.bones['face'][k] = v
    bpy.context.view_layer.update()

def look_at(arm, world_pt):
    to_arm(arm, 'eye_target', arm.matrix_world.inverted() @ Vector(world_pt))

# ---------------------------------------------------------------- retarget a stand-in (rig.py) pose
MAP = [('hips', 'hips'), ('spine', 'spine'), ('chest', 'spine'), ('neck', 'neck'), ('head', 'head')]
for s in 'LR':
    MAP += [(f'upperarm.{s}', f'upperarm.{s}'), (f'forearm.{s}', f'forearm.{s}'), (f'hand.{s}', f'hand.{s}'),
            (f'thigh.{s}', f'thigh.{s}'), (f'shin.{s}', f'shin.{s}'), (f'foot.{s}', f'foot.{s}')]

def _swap(n): return n[:-2] + ('.R' if n.endswith('.L') else '.L') if n[-2:] in ('.L', '.R') else n

def snapshot(src):
    """world-space direction of each mapped stand-in bone (keyed by the bone it drives), its hips. A mirrored stand-in
    (negative scale) has its left and right swapped in the world, so its .L bones drive the new rig's .R bones."""
    bpy.context.view_layer.update(); W = src.matrix_world; d = {}
    mirrored = W.to_3x3().determinant() < 0
    for nb, sb in MAP:
        pb = src.pose.bones[_swap(sb) if mirrored else sb]; h = W @ pb.head; t = W @ pb.tail; d[nb] = (h, (t - h).normalized())
    hip_rest = (W.to_3x3() @ src.data.bones['hips'].head_local).z
    return dict(dirs=d, hips=W @ src.pose.bones['hips'].head, hips_rest_z=src.matrix_world.translation.z * 0 + abs(hip_rest))

def retarget(dst, snap, keep_height=True):
    """swing each bone of dst so it points where the stand-in's bone pointed; hips go where the stand-in's hips were,
    lifted or lowered by the ratio of the two characters' hip heights"""
    fk(dst); reset(dst); W = dst.matrix_world
    k = dst.get('scale_k', 1.0)
    n_hip = dst.data.bones['hips'].head_local.z * k
    hp = snap['hips'].copy()
    ground = dst.matrix_world.translation.z
    if keep_height and snap['hips_rest_z'] > 0:
        hp.z = ground + (hp.z - ground) * n_hip / snap['hips_rest_z']
    pb = dst.pose.bones['hips']; M = pb.matrix.copy(); M.translation = W.inverted() @ hp; pb.matrix = M
    bpy.context.view_layer.update()
    for nb, sb in MAP:
        pb = dst.pose.bones[nb]; bpy.context.view_layer.update()
        cur = W @ pb.matrix
        y = (cur.to_3x3() @ Vector((0, 1, 0))).normalized()
        q = y.rotation_difference(snap['dirs'][nb][1])
        R = q.to_matrix().to_4x4() @ Matrix.Translation(-cur.translation)
        new = Matrix.Translation(cur.translation) @ R @ cur
        pb.matrix = W.inverted() @ new
        bpy.context.view_layer.update()

def hide_group(names):
    for o in bpy.context.scene.objects:
        if o.get('group') in names or o.name in [f'{n}_rig' for n in names] or (o.parent and o.parent.name in [f'{n}_rig' for n in names]):
            o.hide_render = True; o.hide_viewport = True

# ---------------------------------------------------------------- common poses (armature space, base metres)
def W2A(arm, p):
    return arm.matrix_world.inverted() @ Vector(p)

def orient_hand(arm, side, toward, dorsal):
    """Turn a hand in world terms: fingers along `toward`, the bone's +z along `dorsal`. On this cast +z is the PALM
    side (checked on renders), so pass the palm direction; relax_hand takes the back-of-hand direction.
    Works on IK hands (turns hand_ik) and on FK hands whose follow_ik is off (turns the hand bone itself)."""
    from mathutils import Matrix
    hb = arm.pose.bones['hand.' + side]
    fk = any(c.name == 'follow_ik' and c.influence < 0.5 for c in hb.constraints)
    pb = hb if fk else arm.pose.bones['hand_ik.' + side]; bpy.context.view_layer.update(); W = arm.matrix_world
    y = Vector(toward).normalized(); z = Vector(dorsal); z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
    Ra = W.to_3x3().normalized().inverted() @ Matrix((x, y, z)).transposed()
    M = Ra.to_4x4(); M.translation = pb.matrix.translation; pb.matrix = M; bpy.context.view_layer.update()

def relax_hand(arm, side, dorsal, bend=12, fingers=38, thumb=22):
    """A natural hand: in line with the forearm (no broken wrist), bent `bend` degrees toward the palm, the back of
    the hand along `dorsal` (world), fingers softly curled. Call after the arm's IK is set."""
    bpy.context.view_layer.update()
    fa = (arm.matrix_world @ arm.pose.bones['forearm.' + side].matrix).to_3x3() @ Vector((0, 1, 0))
    d = Vector(dorsal); d = (d - fa * d.dot(fa)).normalized()
    orient_hand(arm, side, fa.normalized() - d * math.tan(math.radians(bend)), -d)    # the hand bones' +z is the palm side
    for f in ('index', 'middle', 'ring', 'pinky'):
        k = {'index': 0.75, 'middle': 0.9, 'ring': 1.0, 'pinky': 1.1}[f]          # a relaxed cascade, pinky most
        for i in (1, 2, 3): rot(arm, f'{f}.{i:02d}.{side}', x=fingers * k * (0.7 if i == 1 else 1.0))
    for i in (2, 3): rot(arm, f'thumb.{i:02d}.{side}', x=thumb)

def body_dirs(arm):
    """world (left, forward, up) of a placed character"""
    R = arm.matrix_world.to_3x3().normalized()
    return (R @ Vector((1, 0, 0))).normalized(), (R @ Vector((0, -1, 0))).normalized(), Vector((0, 0, 1))

def stand(arm, arms='down'):
    """relaxed standing: arms down by the sides, palms to the thighs, the backs of the hands turned a little forward"""
    if arms == 'down':
        to_arm(arm, 'hand_ik.L', (0.21, 0.02, 0.86)); to_arm(arm, 'hand_ik.R', (-0.21, 0.02, 0.86))
        left, fwd, up = body_dirs(arm)
        relax_hand(arm, 'L', left + fwd * 0.35); relax_hand(arm, 'R', -left + fwd * 0.35)

def sit(arm, seat_world_xy, face_deg, seat_h=0.45, hands='knees'):
    """seated on a seat whose front edge centre is at seat_world_xy, facing face_deg"""
    k = arm.get('scale_k', 1.0); place(arm, (seat_world_xy[0], seat_world_xy[1], 0), face_deg)
    hz = (seat_h + 0.09) / k
    to_arm(arm, 'hips', (0, 0.06, hz)); rot(arm, 'spine', x=6)
    for s, sx in (('L', 1), ('R', -1)):
        to_arm(arm, f'foot_ik.{s}', (sx * 0.12, -0.42, 0.085)); to_arm(arm, f'knee_pole.{s}', (sx * 0.14, -1.0, 0.6))
        if hands == 'knees':
            to_arm(arm, f'hand_ik.{s}', (sx * 0.12, -0.33, hz + 0.05))
    if hands == 'lap':
        to_arm(arm, 'hand_ik.L', (0.04, -0.26, hz + 0.10)); to_arm(arm, 'hand_ik.R', (-0.04, -0.27, hz + 0.11))
    if hands in ('knees', 'lap'):
        left, fwd, up = body_dirs(arm)
        for s, sx in (('L', 1), ('R', -1)):           # resting on the knee or lap: back of the hand up, a little outward
            relax_hand(arm, s, up + left * sx * 0.3, bend=25 if hands == 'knees' else 10, fingers=45)
    return hz

def jog(arm, phase=0):
    """a warm-up jog (rita_shots 'run', lighter); phase 0/1 swaps the legs"""
    s1, s2 = ('L', 'R') if phase == 0 else ('R', 'L'); x1 = 0.10 if s1 == 'L' else -0.10
    to_arm(arm, 'hips', (0, -0.02, 0.90)); rot(arm, 'spine', x=8)
    to_arm(arm, f'foot_ik.{s1}', (x1, -0.30, 0.12), (-20, 0, 0)); to_arm(arm, f'foot_ik.{s2}', (-x1, 0.28, 0.24), (55, 0, 0))
    to_arm(arm, f'hand_ik.{s2}', (-x1 * 2, -0.25, 1.05)); to_arm(arm, f'hand_ik.{s1}', (x1 * 2, 0.18, 0.98))
    left, fwd, up = body_dirs(arm)                      # loose runner's fists, thumbs up, palms in
    relax_hand(arm, 'L', left, bend=5, fingers=70, thumb=40); relax_hand(arm, 'R', -left, bend=5, fingers=70, thumb=40)

def hide_collection(name_prefix):
    for c in bpy.data.collections:
        if c.name.startswith(name_prefix):
            for o in c.all_objects: o.hide_render = True; o.hide_viewport = True

def prop_box(name, size, rgb, parent_arm, bone, offset=(0, 0, 0), rot=(0, 0, 0)):
    """a small prop (card, whistle) held by a bone"""
    me = bpy.data.meshes.new(name); import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.scale = size; m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); me.materials.append(m); o['group'] = 'set'
    o.parent = parent_arm; o.parent_type = 'BONE'; o.parent_bone = bone
    o.location = offset; o.rotation_euler = [math.radians(a) for a in rot]
    return o
