# Build one cast member to Rita's standard from a spec in cast.py.
#   python3 -I char.py <name> [out.blend]
# Same rig, control names and face controls as Rita (rita.py): root, hips, spine, chest, neck, head, foot_ik/hand_ik,
# knee/elbow poles, eye_target, jaw, fingers; "face" bone props blink, smile, mouth_open, brows. The character's
# height is the rig object's scale (rig['scale_k']); everything inside is built in Rita's 1.64 m base space.
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import char_geo as G
import rita as RB
from cast import CAST

def decimate(o, ratio):
    d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = ratio; RB.bake_modifiers(o)

def mats(o, keys, M):
    for k in keys: o.data.materials.append(M[k])

def outfit_materials(name, O, F, Hs):
    P = RB.principled
    skin = F.get('skin', (0.60, 0.385, 0.27))
    M = dict(skin=P(f'{name}_skin', skin, rough=0.5, sss=0.18), face=RB.mat_skin_attr(f'{name}_face', skin))
    top = O['top']
    M['top'] = RB.mat_dots(f'{name}_top', top['col'], top['dots'], scale=34, thr=0.2) if top.get('dots') else P(f'{name}_top', top['col'], rough=0.8, spec=0.3)
    if O.get('outer'): M['outer'] = P(f'{name}_outer', O['outer']['col'], rough=0.85, spec=0.25)
    b = O['bottom']
    M['bottom'] = RB.mat_denim(f'{name}_bottom', b['col']) if b.get('kind') == 'jeans' else P(f'{name}_bottom', b['col'], rough=0.8, spec=0.3)
    if O.get('socks'): M['socks'] = P(f'{name}_socks', O['socks']['col'], rough=0.85)
    sh = O.get('shoes', {})
    M['shoe'] = P(f'{name}_shoe', sh.get('col', (0.85, 0.85, 0.83)), rough=0.5)
    M['sole'] = P(f'{name}_sole', sh.get('sole', (0.72, 0.70, 0.66)), rough=0.8)
    M['lace'] = P(f'{name}_lace', sh.get('lace', sh.get('col', (0.95, 0.95, 0.95))), rough=0.7)
    M['hand'] = P(f'{name}_glove', O['gloves'], rough=0.7) if O.get('gloves') else M['skin']
    if O.get('skirt'): M['skirt'] = P(f'{name}_skirt', O['skirt']['col'], rough=0.85, spec=0.25)
    if O.get('scarf'): M['scarf'] = mat_stripes(f'{name}_scarf', O['scarf']['cols'], O['scarf'].get('period', 0.05))
    M['hair'] = RB.mat_hair(f'{name}_hair', Hs.get('col', (0.05, 0.03, 0.02)))
    M['brow'] = P(f'{name}_brow', F.get('browcol', Hs.get('col', (0.07, 0.04, 0.025))), rough=0.7)
    M['beard'] = RB.mat_hair(f'{name}_beard', F.get('beardcol', Hs.get('col', (0.05, 0.03, 0.02))))
    M['sclera'] = P(f'{name}_sclera', (0.88, 0.86, 0.83), rough=0.15, coat=1.0)
    M['iris'] = P(f'{name}_iris', F.get('iris', (0.22, 0.11, 0.045)), rough=0.15, coat=1.0)
    M['pupil'] = P(f'{name}_pupil', (0.005, 0.004, 0.004), rough=0.1, coat=1.0)
    M['lash'] = P(f'{name}_lash', (0.025, 0.016, 0.012), rough=0.6)
    M['mouth'] = P(f'{name}_mouth', (0.22, 0.05, 0.05), rough=0.6)
    M['teeth'] = P(f'{name}_teeth', (0.9, 0.88, 0.82), rough=0.3)
    return M

def mat_stripes(name, cols, period):
    m = RB.principled(name, cols[0], rough=0.9, spec=0.2); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'restpos'
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(at.outputs['Vector'], sep.inputs[0])
    mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 1.0 / period
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements; els[0].color = (*cols[0], 1); els[1].position = 1.0 / len(cols); els[1].color = (*cols[1 % len(cols)], 1)
    for i in range(2, len(cols)):
        e = els.new(i / len(cols)); e.color = (*cols[i], 1)
    nt.links.new(sep.outputs['Z'], mt.inputs[0]); nt.links.new(mt.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    m.diffuse_color = (*cols[0], 1)
    return m

def body_regions(fc, O):
    """material slot per body face: 0 skin, 1 top, 2 bottom, 3 outer, 4 socks"""
    J = G.J; x, y, z = fc.T; ax = np.abs(x); sx = np.where(x >= 0, 1, -1)
    q = fc * np.stack([sx, np.ones_like(x), np.ones_like(x)], 1) - J['shoulder']
    t = q @ G.ARM_D; perp = np.linalg.norm(q - t[:, None] * G.ARM_D, axis=1)
    arm = (t > 0.02) & (perp < 0.075) & (ax > J['shoulder'][0] - 0.01)
    armlen = 0.535
    mi = np.full(len(fc), 1)
    top, b, outer = O['top'], O['bottom'], O.get('outer')
    waist = b.get('waist', 0.985)
    # bottoms
    kind = b.get('kind', 'jeans')
    hem = {'jeans': 0.135, 'trousers': 0.10, 'shorts': b.get('hem', 0.64), 'skirt': 0.135, 'dress': 0.135}.get(kind, 0.135)
    legs = (z < waist) & ~arm
    mi[legs] = 2
    if kind in ('skirt', 'dress'): mi[legs] = 0 if kind == 'skirt' else 0
    mi[legs & (z < hem)] = 0
    if O.get('socks'): mi[legs & (z < O['socks'].get('top', 0.40))] = 4
    # sleeves
    sl = top.get('sleeve', 0.18) * armlen
    mi[arm] = np.where(t[arm] < sl, 1, 0)
    if outer:
        osl = outer.get('sleeve', 1.0) * armlen
        mi[arm & (t < osl)] = 3
    # neck and neckline
    nk = top.get('neck', 'crew'); rn = np.hypot(x, y - 0.018)
    ncol = 1.36 + 0.10 * np.clip((rn - 0.05) / 0.06, 0, 1) ** 0.6       # the collar line rises over the shoulders
    neck = (z > ncol) & (rn < 0.11)
    if nk in ('v', 'collar'): pass
    if nk == 'v':
        neck |= (y < 0) & (z > 1.27 + 1.1 * ax) & (ax < 0.07)
    elif nk == 'collar':
        neck |= (y < 0) & (z > 1.33 + 1.2 * ax) & (ax < 0.03)
    else:
        neck = (z > 1.395) & (rn < 0.075 + 0.02 * (top.get('nt', 1)))
        neck |= (rn < 0.062) & (z > 1.33)
    mi[neck & ~arm] = 0
    if outer:   # open front: the top shows in a strip down the middle
        body = (z >= outer.get('hem', 0.86)) & ~arm & ~(neck)
        strip = (y < 0.0) & (ax < outer.get('gap', 0.045) + 0.02 * np.clip((z - 1.1) / 0.25, 0, 1))
        mi[body & ~strip] = 3
        if outer.get('closed'): mi[body] = 3
    return mi

def build(name, out):
    S = CAST[name]; G.configure(S)
    NAME = name; RB.NAME = NAME; RB.GROUP = name; RB.G = G
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    coll = bpy.data.collections.new(NAME); sc.collection.children.link(coll)
    C = G.HEAD_C; F = S.get('face', {}); O = S['outfit']; Hs = S.get('hair', {})
    M = outfit_materials(NAME, O, F, Hs)

    # ---------------- body
    V, Fb = G.build_body()
    body = RB.new_mesh(f'{NAME}_body', V, Fb, coll); RB.fix_normals(body); RB.remesh(body, 0.0062)
    bm = bmesh.new(); bm.from_mesh(body.data)
    cuts = [((0, 0, O['bottom'].get('waist', 0.985)), (0, 0, 1)), ((0, 0, 0.135), (0, 0, 1)), ((0, 0, 1.372), (0, 0, 1)), ((0, 0.0, 0), (0, 1, 0))]
    if O['bottom'].get('kind') == 'shorts': cuts.append(((0, 0, O['bottom'].get('hem', 0.64)), (0, 0, 1)))
    if O.get('socks'): cuts.append(((0, 0, O['socks'].get('top', 0.40)), (0, 0, 1)))
    if O.get('outer'): cuts.append(((0, 0, O['outer'].get('hem', 0.86)), (0, 0, 1)))
    for co, no in cuts:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-5)
    bm.to_mesh(body.data); bm.free(); body.data.update()
    mats(body, ['skin', 'top', 'bottom', 'outer' if 'outer' in M else 'top', 'socks' if 'socks' in M else 'skin'], M)
    RB.set_face_mats(body, body_regions(RB.face_centers(body), O)); RB.add_restpos(body)

    # ---------------- hands, shoes
    hv, hf = G.build_hand()
    handL = RB.new_mesh(f'{NAME}_hand.L', hv, hf, coll); RB.fix_normals(handL); RB.remesh(handL, 0.0021)
    handR = RB.new_mesh(f'{NAME}_hand.R', G.mirror(hv), [f[::-1] for f in hf], coll); RB.fix_normals(handR); RB.remesh(handR, 0.0021)
    for h in (handL, handR, ): h.data.materials.append(M['hand']); decimate(h, 0.35)
    sv, sf = G.build_shoe(); shoes = []
    for s, vv, ff in (('L', sv, sf), ('R', G.mirror(sv), [f[::-1] for f in sf])):
        o = RB.new_mesh(f'{NAME}_shoe.{s}', vv, ff, coll); RB.fix_normals(o); RB.remesh(o, 0.0026); decimate(o, 0.3)
        mats(o, ['shoe', 'sole', 'lace'], M)
        c = RB.face_centers(o); xc = np.abs(c[:, 0]) - abs(G.J['ankle'][0]) - 0.005
        idx = np.where(c[:, 2] < 0.022, 1, 0)
        lace = (c[:, 2] > 0.07) & (c[:, 1] < -0.0) & (c[:, 1] > -0.09) & (np.abs(xc) < 0.012)
        idx[lace] = 2; RB.set_face_mats(o, idx); shoes.append(o)
    extras = []
    # ---------------- skirt / dress / coat tail
    if O.get('skirt'):
        sk = O['skirt']; v, f = G.build_skirt(sk['z_top'], sk['z_hem'], sk.get('flare', 1.0))
        o = RB.new_mesh(f'{NAME}_skirt', v, f, coll); o.data.materials.append(M['skirt']); RB.add_restpos(o)
        so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.004; so.offset = 1
        extras.append(o)
    # ---------------- scarf
    head_parts = []
    if O.get('scarf'):
        for i, (v, f) in enumerate(G.build_scarf(**O['scarf'].get('geo', {}))):
            o = RB.new_mesh(f'{NAME}_scarf{i}', v, f, coll); o.data.materials.append(M['scarf']); RB.add_restpos(o)
            ss = o.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
            extras.append(o)

    # ---------------- head
    Vh, Vs, Fh, info = G.build_head()
    head = RB.new_mesh(f'{NAME}_head', Vh + C, Fh, coll); head.data.materials.append(M['face'])
    ca = head.data.color_attributes.new('skin_col', 'FLOAT_COLOR', 'POINT')
    cols = G.head_colors(Vh); ca.data.foreach_set('color', np.hstack([cols, np.ones((len(cols), 1))]).ravel())
    head.shape_key_add(name='Basis'); sk = head.shape_key_add(name='smile'); sk.data.foreach_set('co', (Vs + C).ravel())
    zm = info['mouth_z']
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.021, location=tuple(C + [0, -0.048, zm - 0.004]))
    mb = bpy.context.active_object; mb.name = f'{NAME}_mouth'; mb.scale = (1.15, 0.9, 0.85)
    RB.relink(mb, coll); RB.bake_scale(mb); mb.data.materials.append(M['mouth']); mb.data.shade_smooth(); mb['group'] = NAME
    teeth = RB.arc_strip(C + [0, 0.0015, zm + 0.0042], 0.0125, 0.0055, front_y=lambda xx: RB.front_y(Vh, xx, zm + 0.004) + 0.0042)
    tth = RB.new_mesh(f'{NAME}_teeth', teeth[0], teeth[1], coll); tth.data.materials.append(M['teeth'])
    ears = []
    for sx, s in ((1, 'L'), (-1, 'R')):
        side = Vh[(np.abs(Vh[:, 1] - 0.006) < 0.004) & (np.abs(Vh[:, 2] + 0.012) < 0.004)][:, 0]
        ex = (side.max() if sx > 0 else side.min()) - sx * 0.002
        es = F.get('ears', 1.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=1.0, location=tuple(C + [ex, 0.008, -0.012]))
        e = bpy.context.active_object; e.name = f'{NAME}_ear.{s}'; e.scale = (0.006 * es, 0.014 * es, 0.027 * es)
        e.rotation_euler = (math.radians(-8), 0, math.radians(sx * 18)); RB.relink(e, coll); RB.bake_scale(e)
        e.data.materials.append(M['skin']); e.data.shade_smooth(); e['group'] = NAME; ears.append(e)
    eyes, lids, brows, eyec = [], [], [], {}
    bw = F.get('brow_w', 1.0)
    for sx, s in ((1, 'L'), (-1, 'R')):
        ec = G.eye_center(Vh, sx) + C; eyec[s] = ec
        eyes.append(RB.make_eye(f'{NAME}_eye.{s}', ec, 0.0122, coll, M))
        lids.append(RB.make_lid(f'{NAME}_lid.{s}', ec, 0.0130, 27, 165, coll, M, lash=True))
        lids.append(RB.make_lid(f'{NAME}_lowerlid.{s}', ec, 0.0127, -100, -29, coll, M, lash=False))
        bc = G.brow_curve(Vh, sx) + C
        brows.append(RB.tube(f'{NAME}_brow.{s}', bc, coll, M['brow'], w0=0.0019 * bw, w1=0.0010 * bw, th=0.0006 * bw))
    beard = None
    if F.get('beard'):
        bv, bf, used = G.build_beard(Vh, Fh, F['beard'])
        beard = RB.new_mesh(f'{NAME}_beard', bv + C, bf, coll); beard.data.materials.append(M['beard']); RB.add_restpos(beard)
        so = beard.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.002; so.offset = -1

    # ---------------- hair
    hair_objs = []
    if Hs.get('style', 'cap') != 'none':
        for i, (hv_, hf_) in enumerate(G.build_hair_generic(Vh, Hs)):
            o = RB.new_mesh(f'{NAME}_hair{i}', hv_, hf_, coll); o.data.materials.append(M['hair'])
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.update(); RB.add_restpos(o)
            so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = Hs.get('solid', 0.004); so.offset = 0.0; so.use_even_offset = False
            ss = o.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
            hair_objs.append(o)

    # ---------------- armature + weights (Rita's)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'group' not in o: o['group'] = NAME
    arm_obj = RB.build_armature(coll, eyec, C); ad = arm_obj.data
    face_bones = ['jaw', 'eye.L', 'eye.R', 'lid.L', 'lid.R', 'brow.L', 'brow.R']
    for b in face_bones: ad.bones[b].use_deform = False
    skinned = [body, handL, handR] + shoes + extras
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in skinned: o.select_set(True)
    arm_obj.select_set(True); bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for b in face_bones: ad.bones[b].use_deform = True
    for h, s in ((handL, 'L'), (handR, 'R')):
        allowed = {f'forearm.{s}', f'hand.{s}'} | {b.name for b in ad.bones if b.name.endswith(f'.{s}') and b.name.split('.')[0] in ('thumb', 'index', 'middle', 'ring', 'pinky')}
        for vg in list(h.vertex_groups):
            if vg.name not in allowed: h.vertex_groups.remove(vg)
    # skirt / coat tail: hips and legs only (auto weights otherwise catch the arms hanging beside it)
    for o in extras:
        if 'skirt' in o.name:
            for vg in list(o.vertex_groups):
                if vg.name.split('.')[0] not in ('hips', 'spine', 'thigh', 'shin'): o.vertex_groups.remove(vg)
    # scarf: neck/chest only
    for o in extras:
        if 'scarf' in o.name:
            for vg in list(o.vertex_groups):
                if vg.name not in ('chest', 'neck', 'spine'): o.vertex_groups.remove(vg)
    jw = G.jaw_weights(Vh)
    def head_groups(o, w):
        gh = o.vertex_groups.new(name='head'); gj = o.vertex_groups.new(name='jaw')
        for i, ww in enumerate(w):
            if ww < 1: gh.add([i], float(1 - ww), 'REPLACE')
            if ww > 0: gj.add([i], float(ww), 'REPLACE')
        o.parent = arm_obj; md = o.modifiers.new('rig', 'ARMATURE'); md.object = arm_obj
        o.modifiers.move(len(o.modifiers) - 1, 0)
    head_groups(head, jw)
    ss = head.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
    if beard is not None:
        head_groups(beard, jw[used])
        ss = beard.modifiers.new('smooth', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
    for o in skinned:            # dense enough as built: no subdivision (keeps page scenes with many people in memory)
        if 'Armature' in o.modifiers: o.modifiers.move(o.modifiers.find('Armature'), 0)
    def bone_parent(o, b):
        bpy.context.view_layer.update(); mw = o.matrix_world.copy()
        o.parent = arm_obj; o.parent_type = 'BONE'; o.parent_bone = b
        bpy.context.view_layer.update(); o.matrix_world = mw
    ad.pose_position = 'REST'; bpy.context.view_layer.update()
    for o in hair_objs + [mb, tth] + ears + [l for l in lids if 'lowerlid' in l.name]: bone_parent(o, 'head')
    for o, s in zip(eyes, 'LR'): bone_parent(o, f'eye.{s}')
    for o in lids:
        if 'lowerlid' not in o.name: bone_parent(o, f'lid.{o.name[-1]}')
    for o, s in zip(brows, 'LR'): bone_parent(o, f'brow.{s}')
    ad.pose_position = 'POSE'

    P = arm_obj.pose.bones; fb = P['face']
    for k, d, lo, hi in (('blink', 0.0, 0, 1), ('smile', F.get('smile', 0.35), 0, 1), ('mouth_open', 0.0, 0, 1), ('brows', 0.0, -1, 1)):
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
        if o.type == 'MESH': o['group'] = NAME
    k = S['height'] / 1.64
    arm_obj.scale = (k, k, k); arm_obj['scale_k'] = k
    arm_obj['character'] = S.get('display', name); arm_obj['outfit'] = O.get('label', '')
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=out)
    return arm_obj

if __name__ == '__main__':
    name = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f'{name}.blend')
    build(name, out); print('saved', out)
