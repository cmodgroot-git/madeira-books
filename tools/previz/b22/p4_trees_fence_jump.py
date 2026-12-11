import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/p4bg/p4_bg2.blend'); sc=bpy.context.scene
def mat(name, rgb, rough=0.8):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*rgb,1); return m
# ---------------- trees: trunk + clustered lumpy canopy (replace the faceted balls)
old=bpy.data.objects['trees']; spots=[]
bm0=bmesh.new(); bm0.from_mesh(old.data)
# recover the old tree centres/radii from the ico spheres (connected parts)
import collections
bm0.verts.ensure_lookup_table()
seen=set()
for v in bm0.verts:
    if v.index in seen: continue
    stack=[v]; part=[]
    while stack:
        u=stack.pop()
        if u.index in seen: continue
        seen.add(u.index); part.append(u.co.copy()); stack+= [e.other_vert(u) for e in u.link_edges]
    c=sum(part,Vector())/len(part); r=max((p-c).length for p in part); spots.append((old.matrix_world@c, r))
bm0.free(); print('trees', [(tuple(round(x,1) for x in c), round(r,1)) for c,r in spots])
bpy.data.objects.remove(old, do_unlink=True)
bm=bmesh.new(); random.seed(5)
leaf_i, trunk_i = 0, 1
for c, r in spots:
    base=Vector((c.x, c.y, 0)); top=c.z
    # trunk with two branches
    def limb(p, q, r0, r1):
        ret=bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r0, radius2=r1, depth=(q-p).length,
            matrix=Matrix.Translation((p+q)/2) @ (q-p).to_track_quat('Z','Y').to_matrix().to_4x4())
        for f in {f for v in ret['verts'] for f in v.link_faces}: f.material_index=trunk_i
    trunk_top=base+Vector((0,0,top-r*0.55))
    limb(base, trunk_top, 0.28*r/2.4, 0.18*r/2.4)
    for ang in (40, 160, 280):
        a=math.radians(ang+random.uniform(-20,20)); q=trunk_top+Vector((math.cos(a)*r*0.45, math.sin(a)*r*0.45, r*0.45))
        limb(trunk_top, q, 0.12*r/2.4, 0.06*r/2.4)
    # canopy: overlapping lumpy blobs
    for k in range(9):
        a=random.uniform(0, 2*math.pi); d=random.uniform(0.15,0.6)*r
        cc=Vector((c.x+math.cos(a)*d, c.y+math.sin(a)*d, top+random.uniform(-0.35,0.35)*r))
        rr=r*random.uniform(0.42,0.62)
        ret=bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rr, matrix=Matrix.Translation(cc))
        for v in ret['verts']:
            n=(v.co-cc).normalized(); v.co+= n*rr*0.18*noise.noise(v.co*1.6)
            v.co.z = cc.z + (v.co.z-cc.z)*0.85
        for f in {f for v in ret['verts'] for f in v.link_faces}: f.material_index=leaf_i; f.smooth=True
me=bpy.data.meshes.new('trees'); bm.to_mesh(me); bm.free()
o=bpy.data.objects.new('trees', me); sc.collection.objects.link(o); o['group']='set'
me.materials.append(mat('bg_tree',(0.20,0.34,0.15))); me.materials.append(mat('bg_trunk',(0.28,0.20,0.13)))
# ---------------- ball-stop fence on top of the low wall
w=bpy.data.objects['back_wall']; bb=[w.matrix_world@Vector(c) for c in w.bound_box]
x0,x1=min(v.x for v in bb),max(v.x for v in bb); y=(min(v.y for v in bb)+max(v.y for v in bb))/2; z0=max(v.z for v in bb); H=3.6
bm=bmesh.new(); post_i, net_i = 0, 1
def box(cx, cy, cz, sx, sy, sz, mi):
    ret=bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx,cy,cz))@Matrix.Diagonal((sx,sy,sz,1)))
    for f in {f for v in ret['verts'] for f in v.link_faces}: f.material_index=mi
n=int((x1-x0)/3.0)
for i in range(n+1):
    x=x0+(x1-x0)*i/n; box(x, y, z0+H/2, 0.07, 0.07, H, post_i)
box((x0+x1)/2, y, z0+H, x1-x0, 0.05, 0.05, post_i)          # top bar
box((x0+x1)/2, y, z0+0.05, x1-x0, 0.05, 0.05, post_i)        # bottom bar
s=0.25                                                        # net: 25 cm squares
for i in range(int((x1-x0)/s)+1): box(x0+i*s, y+0.05, z0+H/2, 0.012, 0.012, H, net_i)
for j in range(int(H/s)+1): box((x0+x1)/2, y+0.05, z0+j*s, x1-x0, 0.012, 0.012, net_i)
me=bpy.data.meshes.new('ball_fence'); bm.to_mesh(me); bm.free()
o=bpy.data.objects.new('ball_fence', me); sc.collection.objects.link(o); o['group']='set'
me.materials.append(mat('fence_post',(0.10,0.22,0.14))); me.materials.append(mat('fence_net',(0.16,0.30,0.20)))
# ---------------- Tiago: a real jump for the header (and the ball goes up with his head)
T=bpy.data.objects['tiago_rig.001']; P=T.pose.bones; W=T.matrix_world
bpy.context.view_layer.update()
head0=W@P['head'].head
lift=0.50
hb=P['hips']; M=hb.matrix.copy(); M.translation += W.inverted().to_3x3()@Vector((0,0,lift)); hb.matrix=M
bpy.context.view_layer.update()
for s in 'LR':                                  # tuck the lower legs back a little more, as in a jump
    pb=P[f'shin.{s}']; pb.rotation_mode='XYZ'; pb.rotation_euler.x += math.radians(25)
    pb=P[f'thigh.{s}']; pb.rotation_mode='XYZ'; pb.rotation_euler.x -= math.radians(10)
bpy.context.view_layer.update()
head1=W@P['head'].head; ball=bpy.data.objects['ball']
ball.location += (head1-head0)
print('head moved', [round(v,2) for v in (head1-head0)], 'feet z', [round((W@P[f'foot.{s}'].head).z,2) for s in 'LR'])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/p4bg/p4_bg3.blend')
