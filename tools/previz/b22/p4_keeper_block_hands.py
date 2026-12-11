import bpy, math
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/deliver/b22_page4_edit_fixed.blend')
sc=bpy.context.scene; K=bpy.data.objects['keeper_rig.001']; P=K.pose.bones; W=K.matrix_world
ball=bpy.data.objects['ball'].matrix_world.translation.copy()
up=Vector((0,0,1))
for s in 'LR':
    bpy.context.view_layer.update()
    hb=P[f'hand.{s}']; wrist=W@hb.head
    fore=((W@P[f'forearm.{s}'].tail)-(W@P[f'forearm.{s}'].head)).normalized()
    to_ball=(ball-wrist).normalized()
    # palm faces the ball: back of the hand (bone Z) points away from it
    z=(-to_ball).normalized()
    # fingers: carry on along the forearm, tipped upward, kept perpendicular to the palm
    y=(fore*0.7+up*0.5); y=(y-z*y.dot(z)).normalized()
    x=y.cross(z).normalized(); z=x.cross(y).normalized()
    R=Matrix((x,y,z)).transposed().to_4x4()
    cur=W@hb.matrix; k=cur.to_scale()
    M=Matrix.Translation(cur.translation)@R@Matrix.Diagonal((*k,1.0))
    hb.matrix=W.inverted()@M
    bpy.context.view_layer.update()
    # fingers spread and nearly straight, thumb out: a blocking glove
    for f,spread in (('index',8),('middle',0),('ring',-8),('pinky',-16)):
        for i in (1,2,3):
            pb=P[f'{f}.{i:02d}.{s}']; pb.rotation_mode='XYZ'
            pb.rotation_euler=(math.radians(-6 if i==1 else 6), 0, math.radians(spread*(1 if s=='L' else -1) if i==1 else 0))
    for i in (1,2,3):
        pb=P[f'thumb.{i:02d}.{s}']; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(-10),0,math.radians(15*(1 if s=='L' else -1)) if i==1 else 0)
    bpy.context.view_layer.update()
    pn=-(W.to_3x3()@hb.matrix.to_3x3()@Vector((0,0,1))).normalized()
    print(s,'palm·to_ball', round(pn.dot(to_ball),2))
bpy.ops.wm.save_mainfile()
