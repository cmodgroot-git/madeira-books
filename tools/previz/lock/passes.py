import bpy,sys,json
# usage: passes.py <layout.blend> <outdir> <id|flat|shade>
blend, OUT, mode = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
sc=bpy.context.scene; sh=sc.display.shading
sc.render.resolution_x,sc.render.resolution_y=1920,1080
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
FACE=('head','hair','nose','neck','eye','lid','brow','mouth','lip','iris','teeth','beard','ear','bangs')
def key(o):
    g=o.get('group')
    if g is None and o.users_collection[0].name.startswith('rita'): g='rita'
    if g=='cabeca': g='tiago'
    if g in ('tiago','ana','graca','keeper','rita') and any(f in o.name.lower() for f in FACE): return g+'_face'
    return g or 'set'
KEYS=['set','golo','bola','tiago','tiago_face','keeper','keeper_face','rita','rita_face','ana','ana_face','graca','graca_face']
if mode=='id':
    sh.light='FLAT'; sh.color_type='OBJECT'; sh.show_shadows=False; sh.show_cavity=False; sh.show_object_outline=False
    sc.display.render_aa='OFF'
    for o in sc.objects:
        if o.type=='MESH':
            k=key(o); i=KEYS.index(k) if k in KEYS else 0
            if o.name in ('pitch','lines','terrain','sea','rail'): i=0
            if o.name.startswith('side_stand'): i=len(KEYS)
            o.color=((i*17)/255,(i*17)/255,(i*17)/255,1)
    sc.world.color=(1,1,1)
    json.dump(KEYS+['stand'],open(OUT+'/id_keys.json','w'))
elif mode=='flat':
    sc.display.render_aa='FXAA'
    sh.light='FLAT'; sh.color_type='MATERIAL'; sh.show_shadows=False; sh.show_cavity=False
elif mode=='shade':
    sc.display.render_aa='FXAA'
    sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_shadows=True; sh.shadow_intensity=0.35
    sh.show_cavity=True; sh.cavity_type='BOTH'
sc.render.filepath=f'{OUT}/{mode}.png'
bpy.ops.render.render(write_still=True); print('done',mode)
