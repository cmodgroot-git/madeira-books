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
    if g and g not in ('set','golo','bola') and not g.startswith('extra') and any(f in o.name.lower() for f in FACE): return g+'_face'
    return g or 'set'
# keys come from the groups in this scene, so any page and cast works (page 4's order is kept when it fits)
_g=[]
for o in sc.objects:
    if o.type=='MESH' and not o.hide_render:
        k=key(o); k=k[:-5] if k.endswith('_face') else k
        if k not in _g and k not in ('set','golo','bola'): _g.append(k)
KEYS=['set','golo','bola']
for g in _g: KEYS+= [g] if g.startswith('extra') else [g,g+'_face']
STEP=min(17,254//(len(KEYS)+1))
if mode=='id':
    sh.light='FLAT'; sh.color_type='OBJECT'; sh.show_shadows=False; sh.show_cavity=False; sh.show_object_outline=False
    sc.display.render_aa='OFF'
    for o in sc.objects:
        if o.type=='MESH':
            k=key(o); i=KEYS.index(k) if k in KEYS else 0
            if o.name in ('pitch','lines','terrain','sea','rail'): i=0
            if o.name.startswith('side_stand'): i=len(KEYS)
            o.color=((i*STEP)/255,(i*STEP)/255,(i*STEP)/255,1)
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
