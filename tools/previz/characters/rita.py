# Rita — high-quality rigged character for Blender previz (Histórias da Madeira).
#   python3 rita.py [out.blend]        (Blender 5.x as the bpy module; geometry from rita_geo.py)
# Book 22 outfit: blue polka-dot blouse, rolled jeans, white sneakers. Face and hair never change.
#
# Rig (armature "rita_rig"):
#   Controls: root, hips, spine, chest, neck, head, foot_ik.L/R, hand_ik.L/R, knee_pole.L/R, elbow_pole.L/R,
#             eye_target (gaze), jaw, clavicle.L/R, fingers (thumb/index/middle/ring/pinky .01-.03 .L/R, curl = rotate X)
#   "face" bone custom properties: blink, smile, mouth_open (0..1), brows (-1..1); each limb's IK constraint is
#   named "ik" (influence 0 = pose the arm or leg with FK).
#   Same control names as the stand-in rigs (rig.py), so storyboard scripts can pose her the same way.
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rita_geo as G

NAME = 'rita'; GROUP = 'rita'

# ------------------------------------------------------------------ basics
def new_mesh(name, V, F, coll, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [list(map(int, f)) for f in F])
    me.validate(); me.update()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    if smooth:
        me.shade_smooth()
    o['group'] = GROUP
    return o

def fix_normals(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); o.data.update()

def bake_modifiers(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old)
    me.shade_smooth()

def remesh(o, size=None):
    """marching-cubes triangles -> mostly quads, lightly smoothed (this bpy build has no OpenVDB voxel remesh)"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=math.radians(40), angle_shape_threshold=math.radians(40))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 3
    bake_modifiers(o)

def verts(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)

def face_centers(o):
    a = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get('center', a); return a.reshape(-1, 3)

def set_face_mats(o, idx):
    o.data.polygons.foreach_set('material_index', np.asarray(idx, np.int32)); o.data.update()

def add_restpos(o):
    a = o.data.attributes.new('restpos', 'FLOAT_VECTOR', 'POINT')
    a.data.foreach_set('vector', verts(o).ravel())

# ------------------------------------------------------------------ materials (Cycles nodes + Workbench colour)
def principled(name, rgb, rough=0.6, sss=0.0, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (*rgb, 1)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2); b.inputs['Subsurface Scale'].default_value = 0.004
    if coat: b.inputs['Coat Weight'].default_value = coat
    b.inputs['Specular IOR Level'].default_value = spec
    return m

def mat_skin_attr(name, fallback):
    m = principled(name, fallback, rough=0.5, sss=0.18)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'skin_col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    return m

def mat_dots(name, base, dot, scale=38.0, thr=0.17):
    m = principled(name, base, rough=0.75, spec=0.3); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'restpos'
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale
    mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'LESS_THAN'; mt.inputs[1].default_value = thr
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*base, 1); mx.inputs[7].default_value = (*dot, 1)
    nt.links.new(at.outputs['Vector'], vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'], mt.inputs[0])
    nt.links.new(mt.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    return m

def mat_denim(name, base):
    m = principled(name, base, rough=0.85, spec=0.25); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'restpos'
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 6
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (base[0] * 0.8, base[1] * 0.82, base[2] * 0.85, 1)
    ramp.color_ramp.elements[1].color = (min(1, base[0] * 1.25), min(1, base[1] * 1.2), min(1, base[2] * 1.12), 1)
    nt.links.new(at.outputs['Vector'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m

def mat_hair(name, rgb):
    m = principled(name, rgb, rough=0.38, coat=0.0, spec=0.6); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Sheen Weight'].default_value = 0.3; b.inputs['Sheen Tint'].default_value = (0.6, 0.45, 0.35, 1)
    # strand streaks along the hair (restpos z), so the hair reads as hair
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'restpos'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (260, 260, 6)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 4
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (rgb[0] * 0.55, rgb[1] * 0.55, rgb[2] * 0.55, 1)
    ramp.color_ramp.elements[1].color = (rgb[0] * 1.35, rgb[1] * 1.3, rgb[2] * 1.25, 1)
    nt.links.new(at.outputs['Vector'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m

# ------------------------------------------------------------------ build
def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    coll = bpy.data.collections.new(NAME); sc.collection.children.link(coll)
    C = G.HEAD_C

    SKIN = (0.60, 0.385, 0.27)
    M = dict(
        skin=principled('rita_skin', SKIN, rough=0.5, sss=0.18),
        face=mat_skin_attr('rita_face', SKIN),
        blouse=mat_dots('rita_blouse', (0.10, 0.19, 0.50), (0.92, 0.92, 0.95), scale=34, thr=0.2),
        jeans=mat_denim('rita_jeans', (0.11, 0.19, 0.36)),
        cuff=mat_denim('rita_jeans_cuff', (0.22, 0.33, 0.52)),
        shoe=principled('rita_sneaker', (0.88, 0.88, 0.86), rough=0.55),
        sole=principled('rita_sole', (0.72, 0.70, 0.66), rough=0.8),
        lace=principled('rita_lace', (0.95, 0.95, 0.95), rough=0.7),
        hair=mat_hair('rita_hair', (0.050, 0.026, 0.014)),
        brow=principled('rita_brow', (0.07, 0.04, 0.025), rough=0.7),
        sclera=principled('rita_sclera', (0.88, 0.86, 0.83), rough=0.15, coat=1.0),
        iris=principled('rita_iris', (0.22, 0.11, 0.045), rough=0.15, coat=1.0),
        pupil=principled('rita_pupil', (0.005, 0.004, 0.004), rough=0.1, coat=1.0),
        lash=principled('rita_lash', (0.025, 0.016, 0.012), rough=0.6),
        mouth=principled('rita_mouth', (0.22, 0.05, 0.05), rough=0.6),
        teeth=principled('rita_teeth', (0.9, 0.88, 0.82), rough=0.3),
    )

    # ---------------- body (blouse / jeans / skin regions)
    V, F = G.build_body()
    body = new_mesh(f'{NAME}_body', V, F, coll); fix_normals(body); remesh(body, 0.0062)
    # clean edge loops where the clothes end (waist, ankles, neckline) so colour boundaries are straight
    bm = bmesh.new(); bm.from_mesh(body.data)
    cuts = [((0, 0, 0.985), (0, 0, 1)), ((0, 0, 0.135), (0, 0, 1)), ((0, 0, 1.372), (0, 0, 1)),
            ((0.058, 0, 0), (1, 0, 0)), ((-0.058, 0, 0), (1, 0, 0)),
            ((0, 0, 1.318), (-0.9, 0, 1)), ((0, 0, 1.318), (0.9, 0, 1)), ((0, 0.0, 0), (0, 1, 0))]
    for co, no in cuts:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-5)
    bm.to_mesh(body.data); bm.free(); body.data.update()
    for k in ('skin', 'blouse', 'jeans'): body.data.materials.append(M[k])
    fc = face_centers(body); x, y, z = fc.T; ax = np.abs(x)
    arm = ax > 0.215
    mi = np.full(len(fc), 1)                                     # blouse
    jeans = (z < 0.985) & ~arm & (z > 0.135)
    mi[jeans] = 2
    mi[(z <= 0.135) & ~arm] = 0                                  # ankles
    neck = ((z > 1.372) & (ax < 0.058)) | ((y < 0) & (z > 1.318 + 0.9 * ax) & (ax < 0.058))   # neck and a soft V neckline
    mi[neck & ~arm] = 0
    set_face_mats(body, mi); add_restpos(body)

    # ---------------- hands
    hv, hf = G.build_hand()
    handL = new_mesh(f'{NAME}_hand.L', hv, hf, coll); fix_normals(handL); remesh(handL, 0.0021)
    handR = new_mesh(f'{NAME}_hand.R', G.mirror(hv), [f[::-1] for f in hf], coll); fix_normals(handR); remesh(handR, 0.0021)
    for h in (handL, handR): h.data.materials.append(M['skin'])

    # ---------------- shoes
    sv, sf = G.build_shoe()
    shoes = []
    for s, vv, ff in (('L', sv, sf), ('R', G.mirror(sv), [f[::-1] for f in sf])):
        o = new_mesh(f'{NAME}_shoe.{s}', vv, ff, coll); fix_normals(o); remesh(o, 0.0026)
        for k in ('shoe', 'sole', 'lace'): o.data.materials.append(M[k])
        c = face_centers(o); xc = np.abs(c[:, 0]) - 0.13
        idx = np.where(c[:, 2] < 0.022, 1, 0)
        lace = (c[:, 2] > 0.07) & (c[:, 1] < -0.0) & (c[:, 1] > -0.09) & (np.abs(xc) < 0.012)
        idx[lace] = 2
        set_face_mats(o, idx); shoes.append(o)

    # ---------------- rolled jeans cuffs
    cuffs = []
    for sx, s in ((1, 'L'), (-1, 'R')):
        kn, an = G.J['knee'] * [sx, 1, 1], G.J['ankle'] * [sx, 1, 1]
        calf = kn + 0.3 * (an - kn) + np.array([0, 0.012, 0])
        t = (0.152 - an[2]) / (calf[2] - an[2]); cen = an + t * (calf - an)
        r = 0.032 + t * (0.053 - 0.032)
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.004, minor_radius=0.0085, major_segments=40, minor_segments=12, location=tuple(cen))
        o = bpy.context.active_object; o.name = f'{NAME}_cuff.{s}'; o.scale = (1, 1, 0.75)
        for c2 in o.users_collection: c2.objects.unlink(o)
        coll.objects.link(o); bake_scale(o); o.data.materials.append(M['cuff']); o.data.shade_smooth(); o['group'] = GROUP
        add_restpos(o); cuffs.append(o)

    # ---------------- head
    Vh, Vs, Fh, info = G.build_head()
    head = new_mesh(f'{NAME}_head', Vh + C, Fh, coll)
    head.data.materials.append(M['face'])
    ca = head.data.color_attributes.new('skin_col', 'FLOAT_COLOR', 'POINT')
    cols = G.head_colors(Vh); ca.data.foreach_set('color', np.hstack([cols, np.ones((len(cols), 1))]).ravel())
    head.shape_key_add(name='Basis'); sk = head.shape_key_add(name='smile')
    sk.data.foreach_set('co', (Vs + C).ravel())
    # mouth: dark cavity and upper teeth behind the lips
    zm = info['mouth_z']
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.021, location=tuple(C + [0, -0.048, zm - 0.004]))
    mb = bpy.context.active_object; mb.name = f'{NAME}_mouth'; mb.scale = (1.15, 0.9, 0.85)
    relink(mb, coll); bake_scale(mb); mb.data.materials.append(M['mouth']); mb.data.shade_smooth(); mb['group'] = GROUP
    teeth = arc_strip(C + [0, 0.0015, zm + 0.0042], 0.0125, 0.0055, front_y=lambda xx: front_y(Vh, xx, zm + 0.004) + 0.0042)
    tth = new_mesh(f'{NAME}_teeth', teeth[0] , teeth[1], coll); tth.data.materials.append(M['teeth'])
    # ears
    ears = []
    for sx, s in ((1, 'L'), (-1, 'R')):
        side = Vh[(np.abs(Vh[:, 1] - 0.006) < 0.004) & (np.abs(Vh[:, 2] + 0.012) < 0.004)][:, 0]
        ex = (side.max() if sx > 0 else side.min()) - sx * 0.002
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=1.0, location=tuple(C + [ex, 0.008, -0.012]))
        e = bpy.context.active_object; e.name = f'{NAME}_ear.{s}'; e.scale = (0.006, 0.014, 0.027)
        e.rotation_euler = (math.radians(-8), 0, math.radians(sx * 18)); relink(e, coll); bake_scale(e)
        e.data.materials.append(M['skin']); e.data.shade_smooth(); e['group'] = GROUP; ears.append(e)
    # eyes, lids, brows
    eyes, lids, brows, eyec = [], [], [], {}
    for sx, s in ((1, 'L'), (-1, 'R')):
        ec = G.eye_center(Vh, sx) + C; eyec[s] = ec
        eyes.append(make_eye(f'{NAME}_eye.{s}', ec, 0.0122, coll, M))
        lids.append(make_lid(f'{NAME}_lid.{s}', ec, 0.0130, 27, 165, coll, M, lash=True))
        lids.append(make_lid(f'{NAME}_lowerlid.{s}', ec, 0.0127, -100, -29, coll, M, lash=False))
        bc = G.brow_curve(Vh, sx) + C
        brows.append(tube(f'{NAME}_brow.{s}', bc, coll, M['brow'], w0=0.0019, w1=0.0010, th=0.0006))

    # ---------------- hair
    def body_world_sdf(P):
        d = G.body_sdf(P)
        # treat the head as a solid too (offset ellipsoid)
        return np.minimum(d, G.sd_ellipsoid(P, C + [0, 0.0, -0.01], (G.AX + 0.004, G.AY + 0.004, G.AZ + 0.004)))
    (mv, mf), (bv, bfc) = G.build_hair(Vh, G.body_sdf)
    hair = new_mesh(f'{NAME}_hair', mv, mf, coll); bangs = new_mesh(f'{NAME}_bangs', bv, bfc, coll)
    for o in (hair, bangs):
        o.data.materials.append(M['hair']); add_restpos(o)
        so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.0045; so.offset = 0.0; so.use_even_offset = True
        ss = o.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2

    # ---------------- armature
    arm_obj = build_armature(coll, eyec, C)
    ad = arm_obj.data

    # ---------------- weights
    face_bones = ['jaw', 'eye.L', 'eye.R', 'lid.L', 'lid.R', 'brow.L', 'brow.R']
    for b in face_bones: ad.bones[b].use_deform = False
    skinned = [body, handL, handR] + shoes + cuffs
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode != 'OBJECT' else None
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in skinned: o.select_set(True)
    arm_obj.select_set(True); bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for b in face_bones: ad.bones[b].use_deform = True
    # hands only follow arm + hand + finger bones (keeps heat weights from leaking to the hips)
    for h, s in ((handL, 'L'), (handR, 'R')):
        allowed = {f'forearm.{s}', f'hand.{s}'} | {b.name for b in ad.bones if b.name.endswith(f'.{s}') and b.name.split('.')[0] in ('thumb', 'index', 'middle', 'ring', 'pinky')}
        for vg in list(h.vertex_groups):
            if vg.name not in allowed: h.vertex_groups.remove(vg)
    # head: head + jaw groups by hand
    jw = G.jaw_weights(Vh)
    gh = head.vertex_groups.new(name='head'); gj = head.vertex_groups.new(name='jaw')
    for i, w in enumerate(jw):
        if w < 1: gh.add([i], float(1 - w), 'REPLACE')
        if w > 0: gj.add([i], float(w), 'REPLACE')
    for o in (head,):
        o.parent = arm_obj; md = o.modifiers.new('rig', 'ARMATURE'); md.object = arm_obj
        ss = o.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
    for o in skinned:
        o.modifiers.move(o.modifiers.find('Armature'), 0) if 'Armature' in o.modifiers else None
        ss = o.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
    # rigid parts
    def bone_parent(o, b):
        bpy.context.view_layer.update(); mw = o.matrix_world.copy()
        o.parent = arm_obj; o.parent_type = 'BONE'; o.parent_bone = b
        bpy.context.view_layer.update(); o.matrix_world = mw
    ad.pose_position = 'REST'; bpy.context.view_layer.update()
    for o in [hair, bangs, mb, tth] + ears + [l for l in lids if 'lowerlid' in l.name]: bone_parent(o, 'head')
    for o, s in zip(eyes, 'LR'): bone_parent(o, f'eye.{s}')
    for o in lids:
        if 'lowerlid' not in o.name: bone_parent(o, f'lid.{o.name[-1]}')
    for o, s in zip(brows, 'LR'): bone_parent(o, f'brow.{s}')
    ad.pose_position = 'POSE'

    # ---------------- face controls (drivers on the "face" bone's properties)
    P = arm_obj.pose.bones; fb = P['face']
    for k, d, lo, hi in (('blink', 0.0, 0, 1), ('smile', 0.35, 0, 1), ('mouth_open', 0.0, 0, 1), ('brows', 0.0, -1, 1)):
        fb[k] = d; fb.id_properties_ui(k).update(min=lo, max=hi, soft_min=lo, soft_max=hi, default=d)
    def drv(target, path, idx, expr, prop):
        fcu = target.driver_add(path, idx) if idx is not None else target.driver_add(path)
        dr = fcu.driver; dr.type = 'SCRIPTED'
        v = dr.variables.new(); v.name = 'v'; v.type = 'SINGLE_PROP'
        v.targets[0].id = arm_obj; v.targets[0].data_path = f'pose.bones["face"]["{prop}"]'
        dr.expression = expr
    for s in 'LR':
        P[f'lid.{s}'].rotation_mode = 'XYZ'; drv(P[f'lid.{s}'], 'rotation_euler', 0, 'v*-1.0', 'blink')
        drv(P[f'brow.{s}'], 'location', 1, 'v*0.005', 'brows')
    P['jaw'].rotation_mode = 'XYZ'; drv(P['jaw'], 'rotation_euler', 0, 'v*-0.30', 'mouth_open')
    drv(head.data.shape_keys.key_blocks['smile'], 'value', None, 'v', 'smile')

    for o in coll.all_objects:
        if o.type == 'MESH': o['group'] = GROUP
    arm_obj['character'] = 'Rita'; arm_obj['book_outfit'] = 'b22: blue polka-dot blouse, rolled jeans, white sneakers'
    bpy.ops.wm.save_as_mainfile(filepath=out)
    return arm_obj

# ------------------------------------------------------------------ helpers used above
def relink(o, coll):
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o)

def bake_scale(o):
    o.data.transform(Matrix.LocRotScale(None, o.rotation_euler.to_quaternion(), o.scale))
    o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)

def front_y(Vh, xx, zz):
    m = (np.abs(Vh[:, 0] - xx) < 0.003) & (np.abs(Vh[:, 2] - zz) < 0.003) & (Vh[:, 1] < 0)
    return Vh[m, 1].min() if m.any() else -0.07

def arc_strip(c, halfw, h, front_y):
    xs = np.linspace(-halfw, halfw, 13); V = []; F = []
    for i, xx in enumerate(xs):
        yy = front_y(xx)
        V += [(c[0] + xx, c[1] + yy, c[2] + h / 2), (c[0] + xx, c[1] + yy, c[2] - h / 2)]
        if i: a = 2 * (i - 1); F.append([a, a + 2, a + 3, a + 1])
    return np.array(V), F

def make_eye(name, c, r, coll, M):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=28, radius=r, location=tuple(c), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = name; relink(o, coll); bake_scale(o)
    for k in ('sclera', 'iris', 'pupil'): o.data.materials.append(M[k])
    cen = face_centers(o)
    ang = np.degrees(np.arccos(np.clip(-cen[:, 1] / np.linalg.norm(cen, axis=1), -1, 1)))
    set_face_mats(o, np.where(ang < 12, 2, np.where(ang < 37, 1, 0)))
    o.data.shade_smooth(); o['group'] = GROUP
    return o

def make_lid(name, c, r, a0, a1, coll, M, lash):
    al = np.radians(np.linspace(a0, a1, 18 if a1 - a0 < 90 else 30)); be = np.radians(np.linspace(-78, 78, 36))
    V = []
    for a in al:
        for b in be:
            V.append(np.array(c) + r * np.array([np.cos(a) * np.sin(b), -np.cos(a) * np.cos(b), np.sin(a)]))
    nb = len(be); F = []
    for i in range(len(al) - 1):
        for j in range(nb - 1):
            q = i * nb + j; F.append([q, q + 1, q + 1 + nb, q + nb])
    o = new_mesh(name, np.array(V), F, coll)
    o.data.materials.append(M['skin']); o.data.materials.append(M['lash'])
    if lash:
        cen = face_centers(o) - np.array(c); el = np.degrees(np.arcsin(np.clip(cen[:, 2] / r, -1, 1)))
        set_face_mats(o, np.where(el < a0 + 7, 1, 0))
    so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.0015 if lash else 0.0008; so.offset = 1
    ss = o.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
    return o

def tube(name, pts, coll, mat, w0, w1, th):
    n = len(pts); V = []; F = []; ring = 8
    for i, p in enumerate(pts):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t)
        nrm = p - (G.HEAD_C if False else p * 0)  # placeholder
        out = p / 1.0
        up = np.array([0, 0, 1.0]); side = np.cross(t, up); side /= np.linalg.norm(side) + 1e-9
        upv = np.cross(side, t)
        w = w0 + (w1 - w0) * (i / (n - 1)) ** 1.5
        for k in range(ring):
            a = 2 * np.pi * k / ring
            V.append(p + upv * np.cos(a) * w + side * np.sin(a) * th)
    for i in range(n - 1):
        for k in range(ring):
            a = i * ring + k; b = i * ring + (k + 1) % ring
            F.append([a, b, b + ring, a + ring])
    F.append(list(range(ring))[::-1]); F.append([ (n - 1) * ring + k for k in range(ring)])
    o = new_mesh(name, np.array(V), F, coll); o.data.materials.append(mat)
    ss = o.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
    return o

def _widget(kind, wcoll):
    name = f'WGT_rita_{kind}'
    if name in bpy.data.objects: return bpy.data.objects[name]
    if kind == 'circle': bpy.ops.mesh.primitive_circle_add(vertices=24, radius=1.0)
    elif kind == 'square':
        bpy.ops.mesh.primitive_plane_add(size=2.0); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='ONLY_FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='ONLY_FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    w = bpy.context.active_object; w.name = name; w['group'] = 'set'; w.hide_render = True; relink(w, wcoll); return w

def build_armature(coll, eyec, C):
    J = G.J; sc = bpy.context.scene
    wcoll = bpy.data.collections.get('WGT') or bpy.data.collections.new('WGT')
    if wcoll.name not in sc.collection.children: sc.collection.children.link(wcoll)
    ad = bpy.data.armatures.new(f'{NAME}_rig'); arm = bpy.data.objects.new(f'{NAME}_rig', ad); coll.objects.link(arm)
    ad.display_type = 'BBONE'; arm.show_in_front = True
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    E = ad.edit_bones; T = lambda p: Vector(tuple(map(float, p)))
    def bone(n, h, t, parent=None, roll_to=None, deform=True, connect=False):
        b = E.new(n); b.head = T(h); b.tail = T(t); b.use_deform = deform
        if roll_to is not None: b.align_roll(T(roll_to))
        if parent: b.parent = E[parent]; b.use_connect = connect
        b.bbone_x = b.bbone_z = 0.006 if b.length < 0.06 else 0.012
        return b
    FWD = (0, -1, 0)
    bone('root', (0, 0, 0), (0, 0.4, 0), deform=False, roll_to=(0, 0, 1))
    bone('hips', J['pelvis'], J['pelvis'] + [0, 0, -0.11], 'root', roll_to=FWD)
    bone('spine', J['pelvis'], J['chest'], 'hips', roll_to=FWD)
    bone('chest', J['chest'], J['neck'], 'spine', roll_to=FWD, connect=True)
    bone('neck', J['neck'], J['headbase'], 'chest', roll_to=FWD, connect=True)
    bone('head', J['headbase'], J['headtop'], 'neck', roll_to=FWD, connect=True)
    bone('jaw', C + [0, -0.004, -0.028], C + [0, -0.072, -0.10], 'head', roll_to=(0, 0, 1))
    for s, sx in (('L', 1), ('R', -1)):
        m = lambda p: np.asarray(p, float) * [sx, 1, 1]
        e = eyec[s]
        bone(f'eye.{s}', e, e + [0, -0.03, 0], 'head', roll_to=(0, 0, 1))
        bone(f'lid.{s}', e, e + [0, -0.03, 0], 'head', roll_to=(0, 0, 1))
        bcn = C + [sx * 0.032, -0.085, 0.022]
        bone(f'brow.{s}', bcn, bcn + [0, 0, 0.02], 'head', roll_to=FWD)
        bone(f'clavicle.{s}', m(J['clav']), m(J['shoulder']), 'chest', roll_to=FWD)
        bone(f'upperarm.{s}', m(J['shoulder']), m(J['elbow']), f'clavicle.{s}', roll_to=(0, 1, 0), connect=True)
        bone(f'forearm.{s}', m(J['elbow']), m(J['wrist']), f'upperarm.{s}', roll_to=(0, 1, 0), connect=True)
        dorsal = -G.HW * [sx, 1, 1]
        hand_tail = m(J['wrist'] + 0.075 * G.ARM_D)
        bone(f'hand.{s}', m(J['wrist']), hand_tail, f'forearm.{s}', roll_to=dorsal, connect=True)
        for fname, (pts, _r) in G.finger_joints().items():
            W = [m(G.hand_to_world(np.asarray(p)[None])[0]) for p in pts]
            par = f'hand.{s}'
            for i in range(3):
                nm = f'{fname}.{i + 1:02d}.{s}'
                rt = dorsal if fname != 'thumb' else np.cross(W[3] - W[0], dorsal) * (1 if sx > 0 else -1) + dorsal * 0.3
                bone(nm, W[i], W[i + 1], par, roll_to=rt, connect=(i > 0)); par = nm
        bone(f'thigh.{s}', m(J['hip']), m(J['knee']), 'hips', roll_to=FWD)
        bone(f'shin.{s}', m(J['knee']), m(J['ankle']), f'thigh.{s}', roll_to=FWD, connect=True)
        bone(f'foot.{s}', m(J['ankle']), m(J['ball']), f'shin.{s}', roll_to=(0, 0, 1), connect=True)
        bone(f'toe.{s}', m(J['ball']), m(J['toe']), f'foot.{s}', roll_to=(0, 0, 1), connect=True)
        fk = bone(f'foot_ik.{s}', m(J['ankle']), m(J['ball']), 'root', deform=False); fk.roll = E[f'foot.{s}'].roll
        hk = bone(f'hand_ik.{s}', m(J['wrist']), hand_tail, 'root', deform=False); hk.roll = E[f'hand.{s}'].roll
        bone(f'knee_pole.{s}', m(J['knee']) + [0, -0.5, 0], m(J['knee']) + [0, -0.56, 0], 'root', deform=False)
        bone(f'elbow_pole.{s}', m(J['elbow']) + [0, 0.45, 0], m(J['elbow']) + [0, 0.51, 0], 'root', deform=False)
    bone('eye_target', C + [0, -0.55, 0.002], C + [0, -0.55, 0.03], 'head', deform=False)
    bone('face', C + [0, -0.16, 0.16], C + [0, -0.16, 0.19], 'head', deform=False)
    bpy.ops.object.mode_set(mode='POSE'); P = arm.pose.bones
    # collections and shapes
    cols = {k: ad.collections.new(k) for k in ('Controls', 'Fingers', 'Face', 'Deform')}
    ctrl = {'root', 'hips', 'spine', 'chest', 'neck', 'head', 'jaw', 'eye_target', 'face'}
    for b in ad.bones:
        n = b.name
        if n in ctrl or n.startswith(('foot_ik', 'hand_ik', 'knee_pole', 'elbow_pole', 'clavicle')): cols['Controls'].assign(b)
        elif n.split('.')[0] in ('thumb', 'index', 'middle', 'ring', 'pinky', 'toe'): cols['Fingers'].assign(b)
        elif n.split('.')[0] in ('eye', 'lid', 'brow'): cols['Face'].assign(b)
        else: cols['Deform'].assign(b)
    cols['Deform'].is_visible = False; cols['Face'].is_visible = False
    W = {k: _widget(k, wcoll) for k in ('circle', 'square', 'diamond')}
    shapes = {'root': ('circle', 1.2), 'hips': ('circle', 1.6), 'spine': ('circle', 0.9), 'chest': ('circle', 0.6),
              'neck': ('circle', 0.7), 'head': ('circle', 0.6), 'jaw': ('diamond', 0.12), 'eye_target': ('circle', 1.0), 'face': ('square', 0.8)}
    for s in 'LR':
        shapes.update({f'foot_ik.{s}': ('square', 0.6), f'hand_ik.{s}': ('square', 0.8), f'knee_pole.{s}': ('diamond', 0.5),
                       f'elbow_pole.{s}': ('diamond', 0.5), f'clavicle.{s}': ('circle', 0.25)})
    for n, (w, sz) in shapes.items():
        P[n].custom_shape = W[w]; P[n].custom_shape_scale_xyz = (sz, sz, sz)
    # IK limbs
    for s in 'LR':
        for chain, tgt, pole in ((f'shin.{s}', f'foot_ik.{s}', f'knee_pole.{s}'), (f'forearm.{s}', f'hand_ik.{s}', f'elbow_pole.{s}')):
            c = P[chain].constraints.new('IK'); c.name = 'ik'; c.target = arm; c.subtarget = tgt
            c.pole_target = arm; c.pole_subtarget = pole; c.chain_count = 2
        for b, t in ((f'foot.{s}', f'foot_ik.{s}'), (f'hand.{s}', f'hand_ik.{s}')):
            c = P[b].constraints.new('COPY_ROTATION'); c.name = 'follow_ik'; c.target = arm; c.subtarget = t
        c = P[f'eye.{s}'].constraints.new('DAMPED_TRACK'); c.target = arm; c.subtarget = 'eye_target'
        # fingers curl only around X (natural hinges)
        for b in ad.bones:
            if b.name.endswith(f'.{s}') and b.name.split('.')[0] in ('index', 'middle', 'ring', 'pinky') and not b.name.split('.')[1] == '01':
                P[b.name].lock_rotation = (False, True, True)
    bpy.ops.object.mode_set(mode='OBJECT'); ad.pose_position = 'POSE'
    for chain in [f'shin.{s}' for s in 'LR'] + [f'forearm.{s}' for s in 'LR']:
        c = P[chain].constraints['ik']; best = None
        for ang in range(-180, 181, 5):
            c.pole_angle = math.radians(ang); bpy.context.view_layer.update()
            par = P[chain].parent
            err = (par.tail - ad.bones[par.name].tail_local).length + (P[chain].tail - ad.bones[chain].tail_local).length
            err += (P[chain].matrix.to_3x3() @ Vector((1, 0, 0)) - ad.bones[chain].matrix_local.to_3x3() @ Vector((1, 0, 0))).length * 0.01
            if best is None or err < best[0]: best = (err, ang)
        c.pole_angle = math.radians(best[1])
    wcoll.hide_viewport = True; wcoll.hide_render = True
    return arm

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/rita/rita.blend'
    build(out); print('saved', out)
