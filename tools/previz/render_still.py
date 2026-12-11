# one Workbench still of a saved layout from its scene camera:  python3 -I render_still.py in.blend out.png [WxH]
import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc = bpy.context.scene
w, h = map(int, (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x'))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.color_type = 'MATERIAL'; sh.light = 'STUDIO'
sh.show_shadows = '--shadows' in sys.argv; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sc.display.render_aa = 'FXAA'
sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.filepath = sys.argv[2]; bpy.ops.render.render(write_still=True)
