# Turnaround check sheet for a built cast member: full body front + three-quarter, face front + three-quarter + side.
#   python3 -I cast_sheet.py char.blend out.png [--engine WORKBENCH|CYCLES]
import bpy, sys, math
from mathutils import Vector
blend, out = sys.argv[1], sys.argv[2]
import os; TAG = os.path.basename(blend).split('.')[0]
ENGINE = sys.argv[sys.argv.index('--engine') + 1] if '--engine' in sys.argv else 'WORKBENCH'
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
bpy.context.view_layer.update()
head = arm.matrix_world @ arm.pose.bones['head'].head
top = arm.matrix_world @ arm.pose.bones['head'].tail
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.80, 0.78, 0.74)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
if ENGINE == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.82, 0.80, 0.76, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
    for n, loc, e in (('key', (-2.2, -3.0, 3.0), 300), ('fill', (2.8, -2.2, 1.6), 90), ('rim', (0.8, 3.0, 2.8), 200)):
        ld = bpy.data.lights.new(n, 'AREA'); ld.energy = e; ld.size = 2.0
        o = bpy.data.objects.new(n, ld); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 1.1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.view_settings.view_transform = 'AgX'
else:
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
    sh.show_shadows = False; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.curvature_ridge_factor = 0.6
    sc.view_settings.view_transform = 'Standard'; sc.display.render_aa = 'FXAA'
def shot(name, loc, tgt, lens, res):
    sc.render.resolution_x, sc.render.resolution_y = res
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'/tmp/_cs_{TAG}_{name}.png'; bpy.ops.render.render(write_still=True)
H = top.z; hc = head + (top - head) * 0.45
SHOTS = {'full': ((0, -5.2, H * 0.55), (0, 0, H * 0.52), 50, (420, 900)),
         'three': ((2.6, -4.4, H * 0.6), (0, 0, H * 0.52), 50, (420, 900)),
         'ff': ((0, hc.y - 1.05, hc.z + 0.01), hc, 85, (420, 450)),
         'f3': (( 0.72, hc.y - 0.8, hc.z + 0.03), hc, 85, (420, 450)),
         'fs': (( 1.05, hc.y - 0.02, hc.z + 0.01), hc, 85, (420, 450))}
if '--shot' in sys.argv:      # one render per process: the software GL driver leaks memory between renders
    k = sys.argv[sys.argv.index('--shot') + 1]; shot(k, *SHOTS[k]); sys.exit(0)
import subprocess
for k in SHOTS:
    subprocess.run([sys.executable, '-I', __file__, blend, out, '--engine', ENGINE, '--shot', k], cwd='/tmp', capture_output=True)
from PIL import Image
ims = {k: Image.open(f'/tmp/_cs_{TAG}_{k}.png').convert('RGB') for k in SHOTS}
S = Image.new('RGB', (420 * 5, 900), (230, 226, 218))
S.paste(ims['full'], (0, 0)); S.paste(ims['three'], (420, 0))
S.paste(ims['ff'], (840, 0)); S.paste(ims['f3'], (1260, 0)); S.paste(ims['fs'], (1680, 0))
S.save(out); print('sheet', out)
