# Ana's corgi — red-and-white Pembroke Welsh corgi (character sheet row 2, last two tiles): white blaze, muzzle,
# chest and legs; large upright ears; black collar; fluffy tail. Same build method as Rita (SDF -> marching cubes).
#   python3 -I corgi.py [out.blend]
# Rig "corgi_rig": root, hips, spine, chest, neck, head, jaw, ear.L/R, tail.01-03, front/back legs
# (upper/lower/paw .L/.R) with IK controls paw_ik.FL/FR/BL/BR; "face" bone props blink, mouth_open (tongue out).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rita_geo as R
from rita_geo import smin, sd_roundcone, sd_ellipsoid, chain, mc, sstep
import rita as RB

NAME = 'corgi'
# joints (dog faces -Y; +X its left). metres.
J = dict(hip=np.array([0, 0.24, 0.30]), chest=np.array([0, -0.12, 0.31]), neck=np.array([0, -0.24, 0.37]),
         head=np.array([0, -0.29, 0.44]), snout=np.array([0, -0.42, 0.405]), tail0=np.array([0, 0.33, 0.33]))
LEG = {'F': (np.array([0.075, -0.15, 0.25]), np.array([0.07, -0.16, 0.13]), np.array([0.07, -0.165, 0.025])),
       'B': (np.array([0.075, 0.24, 0.25]), np.array([0.075, 0.28, 0.13]), np.array([0.07, 0.25, 0.025]))}

def body_sdf(P):
    E = sd_ellipsoid
    t = E(P, (0, 0.06, 0.30), (0.115, 0.27, 0.105))                       # long barrel
    t = smin(t, E(P, (0, -0.15, 0.30), (0.12, 0.10, 0.11)), 0.06)          # deep chest
    t = smin(t, E(P, (0, -0.18, 0.24), (0.10, 0.07, 0.07)), 0.05)          # chest ruff
    t = smin(t, E(P, (0, 0.22, 0.30), (0.11, 0.10, 0.10)), 0.05)           # rump
    t = smin(t, sd_roundcone(P, J['chest'] + [0, -0.05, 0.03], J['head'] + [0, 0.03, -0.02], 0.085, 0.06), 0.05)   # neck
    # head: skull + cheeks + snout
    h = E(P, J['head'], (0.075, 0.075, 0.068))
    for sx in (1, -1):
        h = smin(h, E(P, J['head'] + [0.035 * sx, -0.03, -0.025], (0.04, 0.04, 0.035)), 0.03)
    h = smin(h, sd_roundcone(P, J['head'] + [0, -0.05, -0.01], J['snout'], 0.045, 0.026), 0.035)
    h = smin(h, E(P, J['snout'] + [0, 0.015, -0.025], (0.03, 0.04, 0.018)), 0.02)   # lower jaw
    t = smin(t, h, 0.03)
    legs = None
    for k, (a, b, c) in LEG.items():
        for sx in (1, -1):
            m = np.array([sx, 1, 1])
            l = chain(P, [a * m, b * m, c * m + [0, 0, 0.005]], [0.045 if k == 'B' else 0.038, 0.03, 0.026])
            l = smin(l, E(P, c * m + [0, -0.018, -0.005], (0.03, 0.04, 0.02)), 0.015)    # paw
            legs = l if legs is None else np.minimum(legs, l)
    t = smin(t, legs, 0.035)
    return t

def ear_mesh(sx):
    """a big upright triangular ear: a thick curved shell"""
    base = J['head'] + [0.045 * sx, 0.01, 0.045]; tip = base + [0.03 * sx, 0.01, 0.105]
    V = []; F = []; nr, nc = 12, 10
    for i in range(nr):
        s = i / (nr - 1); w = 0.042 * (1 - s) ** 0.9 + 0.002
        cen = base + (tip - base) * s
        for j in range(nc):
            u = j / (nc - 1) * 2 - 1
            cup = 0.012 * (1 - u * u) * (1 - s)
            V.append(cen + np.array([u * w * 0.55, -cup - u * u * 0.004, 0]) + np.array([u * w * 0.83 * 0, 0, 0]) + np.array([0, 0, 0]))
            V[-1][0] = cen[0] + sx * 0.2 * u * w + u * w * 0.8
            V[-1][1] = cen[1] - 0.012 * (1 - u * u) * (1 - s) + 0.0 * u
    for i in range(nr - 1):
        for j in range(nc - 1):
            a = i * nc + j; F.append([a, a + 1, a + 1 + nc, a + nc])
    return np.array(V), F

def tail_mesh():
    pts = [J['tail0'], J['tail0'] + [0, 0.07, 0.06], J['tail0'] + [0, 0.12, 0.13], J['tail0'] + [0, 0.12, 0.2]]
    rad = [0.035, 0.045, 0.04, 0.012]
    sdf = lambda P: chain(P, pts, rad)
    lo = np.min(pts, 0) - 0.06; hi = np.max(pts, 0) + 0.06
    return mc(sdf, tuple(lo), tuple(hi), 0.004), pts

def coat_region(c, part='body'):
    """0 red coat, 1 white"""
    x, y, z = c.T
    white = np.zeros(len(c), bool)
    white |= z < 0.20                                                   # legs and belly
    white |= (y < -0.13) & (z < 0.34) & (np.abs(x) < 0.08)              # chest / bib
    white |= (y < -0.20) & (z < 0.38) & (np.abs(x) < 0.06)              # throat
    hd = J['head']
    white |= (y < hd[1] - 0.045) & (z < hd[2] - 0.005)                   # muzzle
    white |= (np.abs(x) < 0.012 + 0.02 * np.clip((hd[2] + 0.06 - z) / 0.06, 0, 1)) & (y < hd[1] - 0.02) & (z > hd[2] - 0.03)   # blaze
    white |= (y < hd[1] - 0.06) & (z < hd[2] + 0.02)                     # snout top
    return white.astype(int)

def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    RB.NAME = NAME; RB.GROUP = NAME
    sc = bpy.context.scene; coll = bpy.data.collections.new(NAME); sc.collection.children.link(coll)
    P = RB.principled
    M = dict(red=P('corgi_red', (0.55, 0.22, 0.06), rough=0.8, spec=0.3), white=P('corgi_white', (0.85, 0.83, 0.78), rough=0.85, spec=0.3),
             nose=P('corgi_nose', (0.01, 0.01, 0.01), rough=0.3), eye=P('corgi_eye', (0.02, 0.012, 0.008), rough=0.05, coat=1.0),
             collar=P('corgi_collar', (0.02, 0.02, 0.02), rough=0.5), inner=P('corgi_inner_ear', (0.6, 0.35, 0.3), rough=0.8),
             tongue=P('corgi_tongue', (0.6, 0.15, 0.15), rough=0.4))
    v, f = mc(body_sdf, (-0.17, -0.50, 0.0), (0.17, 0.42, 0.55), 0.005)
    body = RB.new_mesh('corgi_body', v, f, coll); RB.fix_normals(body); RB.remesh(body)
    body.data.materials.append(M['red']); body.data.materials.append(M['white'])
    RB.set_face_mats(body, coat_region(RB.face_centers(body)))
    ears = []
    for sx, s in ((1, 'L'), (-1, 'R')):
        V, F = ear_mesh(sx)
        e = RB.new_mesh(f'corgi_ear.{s}', V, F, coll); e.data.materials.append(M['red'])
        so = e.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.008; ss = e.modifiers.new('sm', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
        ears.append(e)
    (tv, tf), tpts = tail_mesh()
    tail = RB.new_mesh('corgi_tail', tv, tf, coll); RB.fix_normals(tail); RB.remesh(tail)
    tail.data.materials.append(M['red']); tail.data.materials.append(M['white'])
    tc = RB.face_centers(tail); RB.set_face_mats(tail, ((tc[:, 2] > 0.47) | (tc[:, 1] > 0.44)).astype(int))
    hd = J['head']; eyes = []
    for sx, s in ((1, 'L'), (-1, 'R')):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.011, location=tuple(hd + [0.034 * sx, -0.07, 0.012]))
        o = bpy.context.active_object; o.name = f'corgi_eye.{s}'; RB.relink(o, coll); o.data.materials.append(M['eye']); o.data.shade_smooth(); o['group'] = NAME
        eyes.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.016, location=tuple(J['snout'] + [0, -0.022, 0.012]))
    nose = bpy.context.active_object; nose.name = 'corgi_nose'; nose.scale = (1.2, 0.8, 0.8); RB.relink(nose, coll); RB.bake_scale(nose)
    nose.data.materials.append(M['nose']); nose.data.shade_smooth(); nose['group'] = NAME
    bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.008, location=tuple(J['neck'] + [0, 0.0, -0.01]), rotation=(math.radians(62), 0, 0))
    collar = bpy.context.active_object; collar.name = 'corgi_collar'; RB.relink(collar, coll); RB.bake_scale(collar)
    collar.data.materials.append(M['collar']); collar['group'] = NAME
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.02, location=tuple(J['snout'] + [0, 0.01, -0.04]))
    tongue = bpy.context.active_object; tongue.name = 'corgi_tongue'; tongue.scale = (0.9, 1.3, 0.35); RB.relink(tongue, coll); RB.bake_scale(tongue)
    tongue.data.materials.append(M['tongue']); tongue['group'] = NAME; tongue.hide_render = False
    # ---------------- armature
    ad = bpy.data.armatures.new('corgi_rig'); arm = bpy.data.objects.new('corgi_rig', ad); coll.objects.link(arm)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    E = ad.edit_bones; T = lambda p: Vector(tuple(map(float, p)))
    def bone(n, h, t, par=None, deform=True, connect=False):
        b = E.new(n); b.head = T(h); b.tail = T(t); b.use_deform = deform
        if par: b.parent = E[par]; b.use_connect = connect
        return b
    bone('root', (0, 0, 0), (0, 0.3, 0), deform=False)
    bone('hips', J['hip'], J['hip'] + [0, -0.12, 0], 'root')
    bone('spine', J['hip'] + [0, -0.12, 0], J['chest'] + [0, 0.05, 0], 'hips', connect=True)
    bone('chest', J['chest'] + [0, 0.05, 0], J['chest'] + [0, -0.06, 0.03], 'spine', connect=True)
    bone('neck', J['chest'] + [0, -0.06, 0.03], hd + [0, 0.03, -0.02], 'chest', connect=True)
    bone('head', hd + [0, 0.03, -0.02], J['snout'], 'neck', connect=True)
    bone('jaw', hd + [0, -0.03, -0.04], J['snout'] + [0, 0.0, -0.035], 'head')
    for sx, s in ((1, 'L'), (-1, 'R')):
        bone(f'ear.{s}', hd + [0.045 * sx, 0.01, 0.045], hd + [0.075 * sx, 0.02, 0.15], 'head')
    for i in range(3):
        bone(f'tail.{i + 1:02d}', tpts[i], tpts[i + 1], 'hips' if i == 0 else f'tail.{i:02d}', connect=i > 0)
    for k, (a, b, c) in LEG.items():
        for sx, s in ((1, 'L'), (-1, 'R')):
            m = np.array([sx, 1, 1]); tag = f'{k}{s}'
            bone(f'upper.{tag}', a * m, b * m, 'chest' if k == 'F' else 'hips')
            bone(f'lower.{tag}', b * m, c * m, f'upper.{tag}', connect=True)
            bone(f'paw.{tag}', c * m, c * m + [0, -0.04, 0], f'lower.{tag}', connect=True)
            bone(f'paw_ik.{tag}', c * m, c * m + [0, -0.04, 0], 'root', deform=False)
    bone('face', hd + [0, -0.1, 0.12], hd + [0, -0.1, 0.15], 'head', deform=False)
    bpy.ops.object.mode_set(mode='POSE'); PB = arm.pose.bones
    for k in 'FB':
        for s in 'LR':
            c = PB[f'lower.{k}{s}'].constraints.new('IK'); c.name = 'ik'; c.target = arm; c.subtarget = f'paw_ik.{k}{s}'; c.chain_count = 2
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in [body, tail]: o.select_set(True)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    def bone_parent(o, b):
        bpy.context.view_layer.update(); mw = o.matrix_world.copy()
        o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = b; bpy.context.view_layer.update(); o.matrix_world = mw
    for o in eyes + [nose]: bone_parent(o, 'head')
    for o, s in zip(ears, 'LR'): bone_parent(o, f'ear.{s}')
    bone_parent(collar, 'neck'); bone_parent(tongue, 'jaw')
    fb = PB['face']; fb['mouth_open'] = 0.0; fb['blink'] = 0.0
    fcu = PB['jaw'].driver_add('rotation_euler', 0); PB['jaw'].rotation_mode = 'XYZ'
    d = fcu.driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'v'; v.targets[0].id = arm
    v.targets[0].data_path = 'pose.bones["face"]["mouth_open"]'; d.expression = 'v*0.35'
    for o in (body, tail):
        ss = o.modifiers.new('sm', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
    for o in coll.all_objects:
        if o.type == 'MESH': o['group'] = NAME
    arm['character'] = "Ana's corgi"; arm['scale_k'] = 1.0
    bpy.ops.wm.save_as_mainfile(filepath=out)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'corgi.blend')
    build(out); print('saved', out)
