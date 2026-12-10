import bpy, math, sys, json
from mathutils import Vector, Matrix, Euler
CAMS = json.loads(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else {}
bpy.ops.wm.open_mainfile(filepath='/home/claude/madeira-books/tools/previz/b22p4.blend')
sc = bpy.context.scene; sc.frame_set(36); bpy.context.view_layer.update()
# --- Tiago: near post on the stand side, heading across into the goal
T = bpy.data.objects['tiago_rig']; root = T.matrix_world @ T.pose.bones['root'].head
target_pos = Vector((-2.4, -2.2, 0)); face_to = Vector((-0.5, 0.2, 0))
cur = 21.7; want = math.degrees(math.atan2(face_to.y - target_pos.y, face_to.x - target_pos.x))
R = Matrix.Rotation(math.radians(want - cur), 4, 'Z')
T.matrix_world = Matrix.Translation(Vector((target_pos.x, target_pos.y, 0))) @ R @ Matrix.Translation(-Vector((root.x, root.y, 0))) @ T.matrix_world
bpy.context.view_layer.update()
nose = [o for o in sc.objects if o.name == 'tiago_nose'][0].matrix_world.translation
head = T.matrix_world @ T.pose.bones['head'].head
f = Vector((math.cos(math.radians(want)), math.sin(math.radians(want)), 0))
ball = bpy.data.objects['ball']
if ball.animation_data: ball.animation_data_clear()
ball.location = nose + f * 0.13 + Vector((0, 0, 0.10))
# --- keeper inside the goal, near the far post, diving the wrong way
K = bpy.data.objects['keeper_rig']
if K.animation_data and K.animation_data.action: pass
K.matrix_world = Matrix.Translation(Vector((-1.0, 0.15, 0))) @ K.matrix_world
G = bpy.data.objects['graca_rig']; G.matrix_world = Matrix.Translation(Vector((0, -1.85, 0))) @ G.matrix_world
SH = Vector((2.8, 2.6, 0))   # bring the side stand closer, beside the goal (seen by the page's original camera)
for o in sc.objects:
    if o.name.startswith('side_stand') or o.name in ('ana_rig', 'graca_rig') or (o.get('group') in ('ana', 'graca') and o.parent is None):
        o.matrix_world = Matrix.Translation(SH) @ o.matrix_world
for o in sc.objects:
    if o.name == 'graca_nose': pass
# --- the rigged Rita replaces her stand-in, standing at the front of the stand, clapping
for o in sc.objects:
    if o.get('group') == 'rita' and o.type == 'MESH': o.hide_render = True; o.hide_viewport = True
with bpy.data.libraries.load('/home/claude/madeira-books/tools/previz/characters/rita.blend', link=False) as (src, dst):
    dst.collections = ['rita']
rc = dst.collections[0]; sc.collection.children.link(rc)
for o in rc.all_objects:
    for m in o.modifiers:
        if m.type == 'SUBSURF': m.render_levels = 1; m.levels = 0
RR = [o for o in rc.objects if o.type == 'ARMATURE'][0]
RR.location = (-9.55 + 2.8, -1.4 + 2.6, 0.0); RR.rotation_euler = (0, 0, math.radians(90))
bpy.context.view_layer.update(); P = RR.pose.bones
def to_arm(name, loc, rotdeg):
    pb = P[name]; rest = RR.data.bones[name].matrix_local
    Rm = Euler([math.radians(a) for a in rotdeg], 'XYZ').to_matrix().to_4x4()
    M = Rm @ Matrix.Translation(-rest.translation) @ rest; M.translation = Vector(loc); pb.matrix = M; bpy.context.view_layer.update()
to_arm('hand_ik.L', (0.035, -0.20, 1.22), (5, -100, 90)); to_arm('hand_ik.R', (-0.035, -0.20, 1.22), (5, 100, -90))
P['face']['smile'] = 1.0; P['face']['brows'] = 0.5
P['head'].rotation_mode = 'XYZ'; P['head'].rotation_euler = (math.radians(-6), 0, math.radians(-12))
# rendering
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.color_type = 'MATERIAL'; sh.light = 'STUDIO'; sh.show_shadows = True
sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if CAMS.get('hi') else (960, 540)
cam = sc.camera
for n, (loc, tgt, lens) in [(k, v) for k, v in CAMS.items() if k not in ('save', 'hi')]:
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'/home/claude/work/p4lay/lay_{n}.png'; bpy.ops.render.render(write_still=True)
if CAMS.get('save'): bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/p4lay/p4_layout.blend')
print('ball', ball.location[:], 'face', want)
