import bpy
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/p4edit/p4_edit.blend')
K=bpy.data.objects['keeper_rig.001']; P=K.pose.bones
before={b.name:(K.matrix_world@b.tail).copy() for b in P if b.name.startswith(('hand.','forearm.'))}
for s in 'LR':
    for c in list(P[f'forearm.{s}'].constraints):
        if c.name=='ik': P[f'forearm.{s}'].constraints.remove(c)
    for c in list(P[f'hand.{s}'].constraints):
        if c.name=='follow_ik': P[f'hand.{s}'].constraints.remove(c)
bpy.context.view_layer.objects.active=K
for o in bpy.context.view_layer.objects: o.select_set(o==K)
bpy.ops.object.mode_set(mode='EDIT')
for s in 'LR':
    for n in (f'hand_ik.{s}', f'elbow_pole.{s}'):
        if n in K.data.edit_bones: K.data.edit_bones.remove(K.data.edit_bones[n])
bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.view_layer.update()
moved=max((K.matrix_world@P[n].tail-v).length for n,v in before.items())
print('max hand/forearm move (m):', round(moved,5), [c.name for s in 'LR' for b in (f'forearm.{s}',f'hand.{s}') for c in P[b].constraints])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/deliver/b22_page4_edit_fixed.blend')
