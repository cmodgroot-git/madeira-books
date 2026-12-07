# Showcase / test renders of the rigged Rita.
#   python3 rita_shots.py rita.blend outdir shot[,shot...] [--engine CYCLES|WORKBENCH] [--samples N] [--res WxH]
# Shots: front, three, side, back, face, face_smile, face_blink, face_open, clap, wave, sit, run
import bpy, sys, os, math
from mathutils import Vector, Matrix, Euler

argv = sys.argv[1:]
blend, outdir, shots = argv[0], argv[1], argv[2].split(',')
opt = {argv[i][2:]: argv[i + 1] for i in range(3, len(argv) - 1) if argv[i].startswith('--')}
ENGINE = opt.get('engine', 'CYCLES'); SAMPLES = int(opt.get('samples', 48))
RES = tuple(map(int, opt.get('res', '800x1000').split('x')))
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene; arm = bpy.data.objects['rita_rig']; P = arm.pose.bones

def stage():
    w = bpy.data.worlds.new('studio'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.82, 0.80, 0.76, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.30
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 1.2, 0)); fl = bpy.context.active_object; fl.name = 'floor'
    m = bpy.data.materials.new('floor'); m.use_nodes = True; m.diffuse_color = (0.75, 0.72, 0.68, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.70, 0.67, 0.62, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9; fl.data.materials.append(m)
    def light(name, loc, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
        o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
        d = Vector((0, 0, 1.1)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    light('key', (-2.2, -3.0, 3.0), 260, 2.0, (1.0, 0.96, 0.9))
    light('fill', (2.8, -2.2, 1.6), 70, 3.0, (0.85, 0.9, 1.0))
    light('rim', (0.8, 3.0, 2.8), 200, 1.5, (1.0, 0.95, 0.9))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = RES; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -0.6
    if ENGINE == 'CYCLES':
        sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
        sc.cycles.max_bounces = 6
    else:
        sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
        sh.show_shadows = True; sh.show_cavity = True; sc.view_settings.view_transform = 'Standard'
    return cam

def aim(cam, loc, target, lens):
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def reset():
    for pb in P:
        pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
        for c in pb.constraints:
            if c.name == 'ik': c.influence = 1.0
    P['face']['blink'] = 0.0; P['face']['smile'] = 0.35; P['face']['mouth_open'] = 0.0; P['face']['brows'] = 0.0
    for s in 'LR': P[f'lid.{s}'].rotation_mode = 'XYZ'
    P['jaw'].rotation_mode = 'XYZ'

def rot(name, x=0, y=0, z=0):
    pb = P[name]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))

def to_world(name, loc=None, rotdeg=None):
    """move an IK/root-level control so its head sits at world loc (armature at origin), optional world rotation"""
    pb = P[name]; bpy.context.view_layer.update()
    M = pb.matrix.copy()
    if rotdeg is not None:
        R = Euler([math.radians(a) for a in rotdeg], 'XYZ').to_matrix().to_4x4()
        rest = arm.data.bones[name].matrix_local
        M = R @ Matrix.Translation(-rest.translation) @ rest
        M.translation = rest.translation
    if loc is not None: M.translation = Vector(loc)
    pb.matrix = M; bpy.context.view_layer.update()

def curl(side, amount=60, thumb=30, fingers=('index', 'middle', 'ring', 'pinky')):
    for f in fingers:
        for i in (1, 2, 3):
            rot(f'{f}.{i:02d}.{side}', x=amount * (0.8 if i == 1 else 1.0))
    for i in (2, 3): rot(f'thumb.{i:02d}.{side}', x=thumb)

POSES = {}
def pose(fn): POSES[fn.__name__] = fn; return fn

@pose
def rest(): pass

@pose
def clap():
    # page 4: standing, hands together at the chest, happy
    to_world('hand_ik.L', (0.03, -0.17, 1.19), (5, -100, 90))
    to_world('hand_ik.R', (-0.03, -0.17, 1.19), (5, 100, -90))
    rot('head', x=-4, z=4); rot('chest', x=3); curl('L', 12, 8); curl('R', 12, 8)
    P['face']['smile'] = 0.9; P['face']['brows'] = 0.5

@pose
def wave():
    to_world('hand_ik.L', (0.32, -0.08, 1.62), (0, -15, 175))
    to_world('elbow_pole.L', (0.6, 0.4, 1.2))
    to_world('hand_ik.R', (-0.22, -0.02, 0.86))
    rot('head', z=-8, y=4); rot('hips', y=3)
    curl('R', 25, 15); P['face']['smile'] = 1.0; P['face']['mouth_open'] = 0.35; P['face']['brows'] = 0.4

@pose
def sit():
    # on a 0.45 m seat, hands on knees
    P['root'].location = (0, 0, 0); bpy.context.view_layer.update()
    to_world('hips', (0, 0.06, 0.55)); rot('spine', x=6); rot('head', x=-6)
    for s, sx in (('L', 1), ('R', -1)):
        to_world(f'foot_ik.{s}', (sx * 0.12, -0.40, 0.085))
        to_world(f'knee_pole.{s}', (sx * 0.14, -1.0, 0.6))
        to_world(f'hand_ik.{s}', (sx * 0.13, -0.33, 0.58), (90, 0, 0))
        curl(s, 25, 10)

@pose
def run():
    to_world('hips', (0, -0.02, 0.9)); rot('hips', z=8); rot('spine', x=12, z=-10); rot('chest', z=-6)
    to_world('foot_ik.L', (0.10, -0.38, 0.18), (-25, 0, 0)); to_world('foot_ik.R', (-0.10, 0.32, 0.30), (60, 0, 0))
    to_world('knee_pole.R', (-0.1, -0.8, 0.5))
    to_world('hand_ik.L', (0.22, 0.20, 1.02)); to_world('hand_ik.R', (-0.20, -0.30, 1.12), (70, 0, 0))
    curl('L', 50, 20); curl('R', 50, 20); P['face']['smile'] = 0.8; P['face']['mouth_open'] = 0.3

def face(blink=0.0, smile=0.35, mouth=0.0, brows=0.0):
    P['face']['blink'] = blink; P['face']['smile'] = smile; P['face']['mouth_open'] = mouth; P['face']['brows'] = brows

def floor(on=True): bpy.data.objects['floor'].hide_render = not on

cam = stage()
seat = None
for shot in shots:
    reset(); floor(True)
    if seat: seat.hide_render = True
    lens, tgt = 50, (0, 0, 0.88)
    if shot == 'front': aim(cam, (0, -3.3, 1.0), (0, 0, 0.84), 50)
    elif shot == 'three': aim(cam, (-2.15, -2.5, 1.1), (0, 0, 0.84), 50)
    elif shot == 'side': aim(cam, (-3.3, 0, 1.0), (0, 0, 0.84), 50)
    elif shot == 'back': aim(cam, (0.95, 3.2, 1.1), (0, 0, 0.84), 50)
    elif shot.startswith('face'):
        kind = shot[5:] or 'neutral'
        face(**{'neutral': {}, 'smile': dict(smile=1.0, brows=0.3), 'blink': dict(blink=1.0, smile=0.6),
                'open': dict(mouth=0.7, brows=0.8, smile=0.2), 'look': {}}[kind])
        if kind == 'look': to_world('eye_target', (0.25, -0.5, 1.6))
        aim(cam, (-0.22, -0.72, 1.55), (0, 0, 1.50), 85)
    elif shot == 'eyes':
        aim(cam, (0, -1.2, 1.53), (0, 0, 1.52), 260)
    elif shot == 'profile':
        aim(cam, (-1.2, -0.05, 1.52), (0, 0, 1.51), 200)
    elif shot == 'hands':
        aim(cam, (0.55, -0.9, 0.95), (0.5, 0, 0.9), 70)
    elif shot in POSES:
        POSES[shot]()
        if shot == 'sit':
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.12, 0.225)); seat = bpy.context.active_object
            seat.scale = (0.6, 0.45, 0.45); seat.data.materials.append(bpy.data.materials['floor'])
        aim(cam, (-1.75, -2.8, 1.2), (0, 0, 0.80), 50)
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(outdir, f'{shot}.png'); bpy.ops.render.render(write_still=True)
    print('rendered', shot)
