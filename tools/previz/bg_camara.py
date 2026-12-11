# Câmara de Lobos background for the book 22 pitch, laid out around a page camera so the picture reads like the
# published pages: the town of pastel houses with terracotta roofs climbing the low hill on the left, green terraced
# slopes above it, the dark Cabo Girão cliff rising from the sea in the middle-right, and the sea on the right.
# Replaces the old 'terrain' and 'town' (bg_madeira.py); keeps the near buildings, trees, wall, sea and sky.
#   import bg_camara; bg_camara.build(cam_xy=(x, y), az_left=..., az_right=...)
import bpy, bmesh, math, random
from mathutils import Vector, noise, Matrix

def mat(name, rgb, rough=0.8):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b: b.inputs["Base Color"].default_value = (*rgb, 1.0); b.inputs["Roughness"].default_value = rough
    return m

def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

class Geo:
    """heights in polar coordinates around the camera: a = azimuth in degrees (counter-clockwise from +X), r = metres"""
    def __init__(self, cam, az_left, az_right):
        self.cx, self.cy = cam; self.al, self.ar = az_left, az_right
        span = az_left - az_right

    def polar(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        return math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy)
    def h(self, x, y):
        a, r = self.polar(x, y)
        if y < 9: return -0.4
        n1 = noise.noise(Vector((x / 90, y / 90, 0.3))); n2 = noise.noise(Vector((x / 25, y / 25, 1.7)))
        n3 = noise.noise(Vector((x / 400, y / 400, 5.5)))
        span = self.al - self.ar
        u = (a - self.ar) / span                                   # 0 at the picture's right edge, 1 at its left edge
        # the town's hill: climbs from behind the pitch; its shoreline curves away to the right
        shore = 0.24 + 0.34 * sstep(250, 1600, r)                    # the bay: sea right of this
        land = sstep(shore - 0.02, shore + 0.02, u)
        town = -0.3 + max(0, r - 70) * 0.24 + (5 * n1 + 1.5 * n2 + 2.3) * sstep(70, 160, r)
        town = min(town, 120 + 30 * n3)
        # Cabo Girão: a sheer dark cliff standing out of the sea at the right-middle, ~2.4 km away, ~480 m high,
        # its top sloping down to a headland on the right
        k = (u - 0.08) / 0.40                                       # 0 = headland, 1 = where it meets the hills
        front = 1950 + 300 * (1 - k)
        top = 600 * sstep(-0.02, 0.30, k) * (1 + 0.04 * n1)
        cliff = top * sstep(front - 30, front + 60, r) if -0.05 < k < 1.6 else 0.0
        cliff_land = (-0.05 < k < 1.6) and r > front - 30
        if cliff_land and r > front + 500: cliff *= 1 - 0.15 * sstep(front + 500, front + 1500, r)
        # mountains far behind everything on the left
        ridge = (520 + 120 * n3) * sstep(2600, 3300, r) * sstep(0.3, 0.6, u)
        h = max(town * land, cliff, ridge)
        if land < 0.5 and not cliff_land and ridge <= 0: return -3.0             # open sea
        return h

def build(cam_xy, az_left, az_right, seed=22, n_houses=1800, cover=None):
    """cover: (az_min, az_max) for the terrain grid when another page's camera must see more of the same world"""
    sc = bpy.context.scene
    for n in ('terrain', 'town', 'cliff', 'hill', 'houses'):
        o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o, do_unlink=True)
    G = Geo(cam_xy, az_left, az_right)
    grass = mat('bg_grass', (0.30, 0.43, 0.20)); grass2 = mat('bg_grass_terrace', (0.38, 0.47, 0.22))
    rock = mat('bg_rock', (0.30, 0.25, 0.19)); rock2 = mat('bg_rock_light', (0.45, 0.38, 0.28))
    # ---- terrain on a polar grid around the camera (fine near the town, coarse far away)
    a0, a1 = az_right - 25, az_left + 25; NA = 260
    if cover: a0, a1 = min(a0, cover[0]), max(a1, cover[1]); NA = int(260 * (a1 - a0) / (az_left - az_right + 50))
    rs = [12 * (1.028 ** i) for i in range(int(math.log(4200 / 12) / math.log(1.028)) + 1)]
    me = bpy.data.meshes.new('terrain'); bm = bmesh.new(); grid = []
    for r in rs:
        row = []
        for i in range(NA + 1):
            a = math.radians(a0 + (a1 - a0) * i / NA)
            x, y = G.cx + r * math.cos(a), G.cy + r * math.sin(a)
            row.append(bm.verts.new((x, y, G.h(x, y))))
        grid.append(row)
    for j in range(len(rs) - 1):
        for i in range(NA):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        ca, cr = G.polar(c.x, c.y); cu = (ca - G.ar) / (G.al - G.ar)
        steep = f.normal.z < 0.5 and cr > 2000 and cu < 0.55          # only Cabo Girão is bare rock
        terr = noise.noise(Vector((c.x / 18, c.y / 7, 4.2))) > 0.25
        f.material_index = (2 if noise.noise(Vector((c.x / 40, c.y / 40, c.z / 40))) > 0 else 3) if steep else (1 if terr else 0)
    bm.to_mesh(me); bm.free()
    t = bpy.data.objects.new('terrain', me); sc.collection.objects.link(t)
    for m in (grass, grass2, rock, rock2): me.materials.append(m)
    t['group'] = 'set'
    # ---- the town: pastel houses with terracotta hip roofs, windows and green shutters, facing the camera
    walls = [mat('bg_white', (0.94, 0.92, 0.87)), mat('bg_cream', (0.93, 0.86, 0.68)), mat('bg_ochre', (0.90, 0.76, 0.45)),
             mat('bg_pink', (0.93, 0.78, 0.72)), mat('bg_peach', (0.95, 0.80, 0.62)), mat('bg_paleblue', (0.80, 0.86, 0.90)),
             mat('bg_palegreen', (0.80, 0.87, 0.74))]
    roof = mat('bg_roof', (0.72, 0.33, 0.20)); win = mat('bg_window', (0.22, 0.24, 0.27)); shut = mat('bg_shutter', (0.18, 0.36, 0.26))
    W, ROOF, WIN, SHUT = 0, len(walls), len(walls) + 1, len(walls) + 2
    random.seed(seed); bm = bmesh.new(); me = bpy.data.meshes.new('town')
    def house(cx, cy, z, w, d, storeys, wi, ang):
        h = 3.0 * storeys + 0.6
        ca, sa = math.cos(ang), math.sin(ang)
        P = lambda x, y, zz: Vector((cx + x * ca - y * sa, cy + x * sa + y * ca, zz))
        b = [bm.verts.new(P(sx * w / 2, sy * d / 2, zz)) for zz in (z - 3, z + h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
            f = bm.faces.new([b[i] for i in q]); f.material_index = W + wi
        rh = 0.32 * min(w, d) + 0.6
        top = [bm.verts.new(P(sx * max(w / 2 - d / 2, 0.01), 0, z + h + rh)) for sx in (-1, 1)]
        e = [bm.verts.new(P(sx * (w / 2 + 0.45), sy * (d / 2 + 0.45), z + h - 0.15)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((e[0], e[1], top[1], top[0]), (e[2], e[3], top[0], top[1]), (e[1], e[2], top[1]), (e[3], e[0], top[0])):
            f = bm.faces.new(q); f.material_index = ROOF
        # windows with shutters on the front (-y local, toward the camera), one row per storey
        nw = max(1, int(w / 2.8))
        for s in range(storeys):
            zc = z + 1.6 + 3.0 * s
            for k in range(nw):
                xc = -w / 2 + w * (k + 0.5) / nw
                if s == 0 and k == nw // 2 and random.random() < 0.6:       # a door
                    q = [bm.verts.new(P(xc + dx, -d / 2 - 0.06, zz)) for dx, zz in ((-0.5, z), (0.5, z), (0.5, z + 2.2), (-0.5, z + 2.2))]
                    f = bm.faces.new(q); f.material_index = SHUT; continue
                q = [bm.verts.new(P(xc + dx, -d / 2 - 0.06, zc + dz)) for dx, dz in ((-0.45, -0.7), (0.45, -0.7), (0.45, 0.7), (-0.45, 0.7))]
                f = bm.faces.new(q); f.material_index = WIN
                for sx in (-1, 1):
                    q = [bm.verts.new(P(xc + sx * dx, -d / 2 - 0.08, zc + dz)) for dx, dz in ((0.48, -0.7), (0.95, -0.7), (0.95, 0.7), (0.48, 0.7))]
                    if sx < 0: q = q[::-1]
                    f = bm.faces.new(q); f.material_index = SHUT
            if s >= 1 and random.random() < 0.35:                            # a little balcony
                q = [bm.verts.new(P(dx, -d / 2 - dy, z + 3.0 * s + 0.1)) for dx, dy in ((-1.3, 0), (1.3, 0), (1.3, 0.8), (-1.3, 0.8))]
                f = bm.faces.new(q); f.material_index = SHUT
    placed = []; n = 0; tries = 0
    span = az_left - az_right
    while n < n_houses and tries < 60000:
        tries += 1
        a = random.uniform(az_right + 0.27 * span, az_left + 8)
        r = 75 + (650 - 75) * random.random() ** 1.3
        x, y = G.cx + r * math.cos(math.radians(a)), G.cy + r * math.sin(math.radians(a))
        if y < 22: continue
        z = G.h(x, y)
        if z < 0.5: continue
        sl = abs(G.h(x + 4, y) - G.h(x - 4, y)) + abs(G.h(x, y + 4) - G.h(x, y - 4))
        if sl > 9: continue
        if noise.noise(Vector((x / 35, y / 35, 9.1))) < -0.35: continue          # green gaps between neighbourhoods
        w = random.uniform(6, 12); d = random.uniform(6, 9)
        if any((x - px) ** 2 + (y - py) ** 2 < ((w + pw) * 0.55) ** 2 for px, py, pw in placed[-400:]): continue
        storeys = random.choices([1, 2, 3, 4], [3, 6, 4, 1])[0] if r > 160 else random.choice([1, 2, 2])
        if r < 160: w *= 0.8; d *= 0.8
        ang = math.atan2(G.cy - y, G.cx - x) + math.pi / 2 + math.radians(random.uniform(-10, 10))   # front faces the camera
        house(x, y, z, w, d, storeys, random.choice([0, 0, 1, 1, 2, 3, 4, 5, 6]), ang)
        placed.append((x, y, w)); n += 1
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('town', me); sc.collection.objects.link(o)
    for m in walls + [roof, win, shut]: me.materials.append(m)
    o['group'] = 'set'
    # ---- sea: make sure it is there and blue; sky
    s = bpy.data.objects.get('sea')
    if s:
        s.location.z = 0.0; s.scale = (4, 4, 1)          # a far horizon for the cliff to stand in
    sc.camera.data.clip_end = max(sc.camera.data.clip_end, 8000)
    w = sc.world; w.color = (0.66, 0.79, 0.92)
    if w.use_nodes and w.node_tree.nodes.get('Background'): w.node_tree.nodes['Background'].inputs[0].default_value = (0.66, 0.79, 0.92, 1)
    return n

def frame_of(scene):
    """camera xy and the azimuths of the picture's left and right edges"""
    cam = scene.camera; fr = cam.data.view_frame(scene=scene); M = cam.matrix_world.to_3x3()
    az = [math.degrees(math.atan2((M @ c).y, (M @ c).x)) for c in fr]
    return (cam.location.x, cam.location.y), max(az), min(az)
