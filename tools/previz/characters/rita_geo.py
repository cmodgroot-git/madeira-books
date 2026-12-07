# Rita — geometry in plain numpy (no Blender): body, hands and shoes from signed distance fields
# (marching cubes), the head as a sculpted lat-long sphere, hair as shells draped over the body.
# World units are metres. The person faces -Y, +X is her left, feet on z=0, rest pose is an A-pose.
import numpy as np
from skimage.measure import marching_cubes

H_TOTAL = 1.64
HEAD_C = np.array([0.0, 0.005, 1.522])          # head centre
S40, C40 = np.sin(np.radians(40)), np.cos(np.radians(40))
ARM_D = np.array([S40, 0.0, -C40])               # left arm direction (A-pose, 40 deg from vertical)

# ---------------------------------------------------------------- joints (left side; right = mirror x)
J = {}
J['pelvis'] = np.array([0, 0.01, 0.93]); J['chest'] = np.array([0, 0.01, 1.10]); J['neck'] = np.array([0, 0.012, 1.37])
J['headbase'] = np.array([0, 0.015, 1.46]); J['headtop'] = np.array([0, 0.015, 1.64])
J['clav'] = np.array([0.025, -0.005, 1.375])
J['shoulder'] = np.array([0.18, 0.015, 1.345])
J['elbow'] = J['shoulder'] + 0.285 * ARM_D + np.array([0, 0.022, 0])
J['wrist'] = J['shoulder'] + 0.535 * ARM_D
J['hip'] = np.array([0.095, 0.01, 0.87]); J['knee'] = np.array([0.11, -0.012, 0.47]); J['ankle'] = np.array([0.125, 0.012, 0.085])
J['ball'] = np.array([0.13, -0.088, 0.022]); J['toe'] = np.array([0.135, -0.18, 0.022])

def mirror(p): p = np.array(p, float).copy(); p[..., 0] *= -1; return p

# ---------------------------------------------------------------- SDF helpers
def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25

def sd_roundcone(P, a, b, r1, r2):
    """iq's exact round cone between spheres (a,r1) and (b,r2). P: (...,3)"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
    pa = P - a; y = pa @ ba; z = y - l2
    xv = pa * l2 - y[..., None] * ba; x2 = np.einsum('...i,...i', xv, xv)
    y2 = y * y * l2; z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    out = (np.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1
    m1 = np.sign(z) * a2 * z2 > k; m2 = np.sign(y) * a2 * y2 < k
    out = np.where(m1, np.sqrt(x2 + z2) * il2 - r2, out)
    out = np.where(m2 & ~m1, np.sqrt(x2 + y2) * il2 - r1, out)
    return out

def sd_ellipsoid(P, c, r):
    q = (P - c) / r
    k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / r, axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)

def sd_roundbox(P, c, half, rad, R=None):
    q = P - c
    if R is not None: q = q @ R
    q = np.abs(q) - (np.asarray(half) - rad)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - rad

def chain(P, pts, radii):
    d = None
    for i in range(len(pts) - 1):
        e = sd_roundcone(P, pts[i], pts[i + 1], radii[i], radii[i + 1])
        d = e if d is None else np.minimum(d, e)
    return d

# ---------------------------------------------------------------- body
def body_sdf(P):
    E = sd_ellipsoid
    t = E(P, (0, 0.008, 0.905), (0.165, 0.105, 0.10))
    for sx in (1, -1):
        t = smin(t, E(P, (0.07 * sx, 0.05, 0.865), (0.078, 0.07, 0.085)), 0.03)
    t = smin(t, E(P, (0, 0.0, 1.03), (0.122, 0.083, 0.10)), 0.06)
    t = smin(t, E(P, (0, 0.012, 1.185), (0.132, 0.093, 0.12)), 0.06)
    for sx in (1, -1):
        t = smin(t, E(P, (0.056 * sx, -0.045, 1.19), (0.056, 0.043, 0.05)), 0.04)
    t = smin(t, E(P, (0, 0.018, 1.31), (0.15, 0.078, 0.062)), 0.05)
    for sx in (1, -1):
        t = smin(t, E(P, (0.168 * sx, 0.012, 1.34), (0.052, 0.05, 0.055)), 0.04)
        t = smin(t, sd_roundcone(P, (0, 0.035, 1.43), (0.15 * sx, 0.025, 1.365), 0.03, 0.028), 0.035)
    t = smin(t, sd_roundcone(P, (0, 0.018, 1.30), (0, 0.022, 1.50), 0.05, 0.044), 0.04)
    legs = None
    for sx in (1, -1):
        hp, kn, an = J['hip'] * [sx, 1, 1], J['knee'] * [sx, 1, 1], J['ankle'] * [sx, 1, 1]
        calf = kn + 0.3 * (an - kn) + np.array([0, 0.012, 0])
        l = chain(P, [hp + [0.005 * sx, 0, 0.02], kn, calf, an + [0, 0, -0.03]], [0.083, 0.05, 0.053, 0.032])
        legs = l if legs is None else np.minimum(legs, l)
    t = smin(t, legs, 0.04)
    for sx in (1, -1):
        sh, el, wr = J['shoulder'] * [sx, 1, 1], J['elbow'] * [sx, 1, 1], J['wrist'] * [sx, 1, 1]
        fore = el + 0.25 * (wr - el)
        a = chain(P, [sh, el, fore, wr], [0.044, 0.035, 0.037, 0.028])
        t = smin(t, a, 0.03)
    return t

def mc(sdf, lo, hi, h):
    xs = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]
    G = np.stack(np.meshgrid(*xs, indexing='ij'), -1).astype(np.float32)
    V = np.empty(G.shape[:3], np.float32)
    for i in range(G.shape[0]):               # slab by slab keeps memory low
        V[i] = sdf(G[i])
    v, f, _, _ = marching_cubes(V, 0.0, spacing=(h, h, h))
    return v + np.array(lo), f

def build_body():
    return mc(body_sdf, (-0.58, -0.17, 0.0), (0.58, 0.17, 1.53), 0.0055)

# ---------------------------------------------------------------- hands (left hand; frame u=along arm, v=thumb side(-Y), w=palm normal)
HU = ARM_D; HV = np.array([0, -1.0, 0]); HW = np.array([-C40, 0, -S40])
def hand_to_world(uvw): return J['wrist'] + uvw[..., 0:1] * HU + uvw[..., 1:2] * HV + uvw[..., 2:3] * HW

FINGERS = {  # name: base (u,v,w), segment lengths, radius base->tip, spread (deg toward v), curl per joint (deg toward +w)
    'index':  ((0.094, 0.026, 0.002), (0.040, 0.024, 0.021), (0.0092, 0.0074), 6, 9),
    'middle': ((0.097, 0.008, 0.002), (0.044, 0.027, 0.022), (0.0095, 0.0076), 1, 9),
    'ring':   ((0.093, -0.010, 0.002), (0.041, 0.025, 0.021), (0.0090, 0.0072), -4, 10),
    'pinky':  ((0.084, -0.026, 0.003), (0.032, 0.020, 0.018), (0.0078, 0.0064), -10, 11),
}
def finger_joints():
    out = {}
    for n, (base, segs, rad, spread, curl) in FINGERS.items():
        p = np.array(base, float); ang = 0.0; pts = [p.copy()]
        sp = np.radians(spread)
        for L in segs:
            ang += np.radians(curl)
            d = np.array([np.cos(ang) * np.cos(sp), np.sin(sp), np.sin(ang)])
            p = p + L * d; pts.append(p.copy())
        out[n] = (pts, rad)
    # thumb: from the base of the palm, forward and across, slightly toward the palm
    tb = np.array([0.018, 0.030, 0.010])
    pts = [tb, tb + [0.034, 0.024, 0.014], tb + [0.060, 0.038, 0.022], tb + [0.084, 0.046, 0.028]]
    out['thumb'] = ([np.array(q, float) for q in pts], (0.0125, 0.0085))
    return out

def hand_sdf_local(P):
    palm = sd_roundbox(P, (0.052, 0.0, 0.0), (0.046, 0.039, 0.0135), 0.011)
    palm = smin(palm, sd_ellipsoid(P, (0.035, 0.022, 0.012), (0.03, 0.022, 0.012)), 0.01)   # thumb pad
    wrist = sd_roundcone(P, (-0.035, 0, 0), (0.012, 0, 0), 0.023, 0.024)
    wrist = np.maximum(wrist, -1)  # keep
    d = smin(palm, wrist, 0.015)
    fj = finger_joints(); fingers = None
    for n, (pts, (r0, r1)) in fj.items():
        rs = np.linspace(r0, r1, len(pts))
        if n != 'thumb':
            pts = [pts[0] - np.array([0.02, 0, 0])] + pts[1:]
        f = chain(P, pts, rs)
        fingers = f if fingers is None else np.minimum(fingers, f)
    return smin(d, fingers, 0.006)

def build_hand():
    v, f = mc(hand_sdf_local, (-0.065, -0.075, -0.035), (0.205, 0.062, 0.06), 0.0017)
    return hand_to_world(v), f

# ---------------------------------------------------------------- shoes (left)
def shoe_sdf(P):
    x0 = 0.13
    sole = sd_roundbox(P, (x0, -0.06, 0.013), (0.047, 0.128, 0.014), 0.012)
    up = sd_ellipsoid(P, (x0, -0.125, 0.04), (0.043, 0.07, 0.03))
    up = smin(up, sd_ellipsoid(P, (x0, -0.04, 0.055), (0.046, 0.085, 0.048)), 0.03)
    up = smin(up, sd_ellipsoid(P, (x0, 0.035, 0.06), (0.040, 0.04, 0.055)), 0.03)
    up = smin(up, sd_roundcone(P, (x0 - 0.003, 0.012, 0.05), (x0 - 0.003, 0.012, 0.105), 0.044, 0.041), 0.02)
    up = np.maximum(up, -(P[..., 2] - 0.012))
    return smin(sole, up, 0.01)

def build_shoe():
    return mc(shoe_sdf, (0.06, -0.21, -0.005), (0.20, 0.10, 0.16), 0.0028)

def sole_mask(v): return v[:, 2] < 0.024

# ---------------------------------------------------------------- head (local coords, origin HEAD_C)
AX, AY, AZ = 0.0765, 0.0965, 0.1175
Z_EYE, X_EYE, Z_MOUTH = 0.0, 0.0325, -0.060
def g2(x, z, cx, cz, sx, sz): return np.exp(-((x - cx) ** 2 / (2 * sx * sx) + (z - cz) ** 2 / (2 * sz * sz)))
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def head_grid(nu=128, nv=96):
    th = np.linspace(-np.pi, np.pi, nu, endpoint=False)
    ph = np.linspace(0, np.pi, nv + 1)[1:-1]
    TH, PH = np.meshgrid(th, ph)              # rows = rings top->bottom
    x = AX * np.sin(PH) * np.sin(TH); y = -AY * np.sin(PH) * np.cos(TH); z = AZ * np.cos(PH)
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    V = np.vstack([V, [[0, 0, AZ], [0, 0, -AZ]]])
    F = []
    for r in range(nv - 2):
        for c in range(nu):
            a = r * nu + c; b = r * nu + (c + 1) % nu
            F.append([a, b, b + nu, a + nu])
    top, bot = len(V) - 2, len(V) - 1
    tris = [[top, (c + 1) % nu, c] for c in range(nu)] + [[bot, (nv - 2) * nu + c, (nv - 2) * nu + (c + 1) % nu] for c in range(nu)]
    return V, F, tris, nu, nv

def shape_head(V, smile=0.0):
    x, y, z = V[:, 0].copy(), V[:, 1].copy(), V[:, 2].copy()
    zn = z / AZ
    y = np.where(y > 0, y * (1 + 0.07 * np.clip(zn + 0.3, 0, 1)), y)                 # fuller back of skull
    lower = sstep(0.05, -0.95, zn)
    z = np.where(z < 0, z * (1 - 0.10 * sstep(0.0, -0.6, zn)), z)                   # shorter lower face (youthful)
    x *= (1 - 0.22 * lower) * (1 + 0.04 * np.exp(-((zn + 0.25) / 0.35) ** 2))        # soft oval, fuller cheeks
    y = np.where(y > 0, y * (1 - 0.42 * lower), y * (1 - 0.02 * lower))
    z = z - 0.006 * lower
    front = sstep(0.25, 0.75, -y / AY)
    y += 0.006 * front * (x / AX) ** 2                                                # flatter face across the eyes
    y -= 0.013 * front * g2(x, z, 0, -0.068, 0.034, 0.028)                          # lower face forward: no receding chin
    d = np.zeros_like(x)
    for sx in (1, -1):
        d -= 0.0052 * g2(x, z, sx * X_EYE, 0.002, 0.0118, 0.0088)                      # eye sockets
        d += 0.0045 * g2(x, z, sx * 0.046, -0.025, 0.017, 0.016)                      # cheeks
    d += 0.0016 * g2(np.abs(x), z, 0.03, 0.021, 0.022, 0.0065)                         # soft brow
    # small straight nose: low bridge -> rounded tip -> base
    hz = np.interp(z, [-0.045, -0.040, -0.033, -0.018, -0.004, 0.010], [0.0, 0.0082, 0.0116, 0.0064, 0.0014, 0.0])
    sz = np.interp(z, [-0.045, -0.036, -0.018, 0.008], [0.0115, 0.0098, 0.0058, 0.0052])
    d += hz * np.exp(-x * x / (2 * sz * sz))
    for sx in (1, -1):
        d += 0.0030 * g2(x, z, sx * 0.0098, -0.039, 0.0044, 0.0038)                    # nostril wings
    d += 0.0038 * g2(x, z, 0, -0.0545, 0.0150, 0.0042)                                 # upper lip
    d += 0.0050 * g2(x, z, 0, -0.0665, 0.0130, 0.0048)                                 # lower lip
    d -= 0.0010 * g2(x, z, 0, -0.047, 0.0038, 0.0035)                                  # philtrum
    d -= 0.0012 * g2(x, z, 0, -0.074, 0.015, 0.0032)                                   # under-lip groove
    d += 0.0040 * g2(x, z, 0, -0.088, 0.018, 0.012)                                    # soft rounded chin
    y -= d * front
    if smile:
        for sx in (1, -1):
            w = g2(x, z, sx * 0.023, Z_MOUTH, 0.009, 0.008) * front
            z += smile * 0.0045 * w; x += smile * sx * 0.002 * w; y += smile * 0.0015 * w
            c = g2(x, z, sx * 0.043, -0.035, 0.016, 0.014) * front
            z += smile * 0.0025 * c; y -= smile * 0.0012 * c
    return np.stack([x, y, z], -1)

def head_colors(V):
    """per-vertex skin colour: lips, rosy cheeks (linear RGB)"""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    front = sstep(0.25, 0.75, -y / AY)
    base = np.array([0.60, 0.385, 0.27])
    lip = np.array([0.46, 0.15, 0.13]); blush = np.array([0.66, 0.31, 0.24])
    wl = np.clip(2.2 * (g2(x, z, 0, -0.0548, 0.0150, 0.0026) + g2(x, z, 0, -0.0655, 0.0128, 0.0032)) - 0.35, 0, 1) * front
    wb = 0.55 * (g2(x, z, 0.045, -0.022, 0.017, 0.013) + g2(x, z, -0.045, -0.022, 0.017, 0.013)) * front
    c = base[None] * (1 - wb[:, None]) + blush[None] * wb[:, None]
    c = c * (1 - wl[:, None]) + lip[None] * wl[:, None]
    return c

def build_head():
    V0, F, tris, nu, nv = head_grid()
    V = shape_head(V0)
    Vs = shape_head(V0, smile=1.0)
    # mouth slit: delete the quad row whose top ring is closest above Z_MOUTH, for |x|<width on the front
    ring_z = V[:-2].reshape(nv - 1, nu, 3)[:, nu // 2, 2]    # front column (theta ~ 0)
    r = int(np.argmin(np.abs(ring_z - Z_MOUTH)))
    if ring_z[r] < Z_MOUTH: r -= 1
    keep = []; slit_up, slit_lo = set(), set()
    for fi, q in enumerate(F):
        rr, cc = divmod(q[0], nu)
        xc = V[q, 0].mean(); yc = V[q, 1].mean()
        if rr == r and abs(xc) < 0.0205 and yc < 0:
            slit_up.update([q[0], q[1]]); slit_lo.update([q[2], q[3]])
            continue
        keep.append(q)
    shared = slit_up & slit_lo
    up = np.array(sorted(slit_up - shared)); lo = np.array(sorted(slit_lo - shared))
    zm_up = (V[up, 2] + V[lo, 2]).mean() / 2 if len(up) else Z_MOUTH
    delta = Vs - V
    for arr, s in ((up, 1), (lo, -1)):
        V[arr, 2] = zm_up + s * 0.0004
    Vs = V + delta
    # both lips of the slit move together in the smile (closed-mouth smile)
    for arr in (up, lo):
        pass
    if len(up) and len(lo):
        from scipy.spatial import cKDTree
        t = cKDTree(V[up][:, :1]); _, k = t.query(V[lo][:, :1])
        avg_u = delta[up]; avg_l = delta[lo]
        m = (avg_u[k] + avg_l) / 2
        Vs[lo] = V[lo] + m; Vs[up[k]] = V[up[k]] + m
    faces = keep + tris
    return V, Vs, faces, dict(mouth_z=zm_up, slit_up=up, slit_lo=lo)

def eye_center(V, sx):
    m = (np.abs(V[:, 0] - sx * X_EYE) < 0.004) & (np.abs(V[:, 2] - 0.002) < 0.004) & (V[:, 1] < 0)
    ys = V[m, 1].min()
    return np.array([sx * X_EYE, ys + 0.0108, 0.002])

def jaw_weights(V):
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    zm = Z_MOUTH
    w = sstep(zm + 0.0002, zm - 0.006, z)            # below the mouth line
    w *= sstep(0.05, -0.01, y)                        # fades toward the back of the head
    w *= sstep(-0.13, -0.02, z) * 0 + 1
    return np.clip(w, 0, 1)

# ---------------------------------------------------------------- hair
def head_radius_fn(Vh):
    from scipy.spatial import cKDTree
    n = np.linalg.norm(Vh, axis=1); dirs = Vh / n[:, None]; tree = cKDTree(dirs)
    def f(D):
        D = D / np.linalg.norm(D, axis=-1, keepdims=True)
        dd, ii = tree.query(D, k=4)
        w = 1 / (dd + 1e-6); return (n[ii] * w).sum(-1) / w.sum(-1)
    return f

def _surface(P_rows):
    nr, nc, _ = P_rows.shape
    F = []
    for r in range(nr - 1):
        for c in range(nc - 1):
            a = r * nc + c; F.append([a, a + 1, a + 1 + nc, a + nc])
    return P_rows.reshape(-1, 3), F

def build_hair(Vh, body_sdf_fn):
    hr = head_radius_fn(Vh)
    C = HEAD_C
    def ring_point(t, e, extra):
        h = np.array([np.sin(t), -np.cos(t), 0.0]); D = np.cos(e) * h + np.array([0, 0, np.sin(e)])
        return C + D * (hr(D[None])[0] + extra), h
    # ---- main hair: theta from her left temple round the back to her right temple
    th = np.radians(np.linspace(52, 308, 129))
    rows_cap = np.radians(np.linspace(89, 0, 34))
    n_hang = 40
    P = np.zeros((len(rows_cap) + n_hang, len(th), 3))
    for j, t in enumerate(th):
        back = 0.5 - 0.5 * np.cos(t)                      # 0 at the face edge, 1 at the back
        ripple = 0.00022 * np.sin(t * 34) + 0.00015 * np.sin(t * 71 + 1.3) + 0.0009 * np.sin(t * 7 + 0.5) + 0.0006 * np.sin(t * 13 + 2.0)
        for i, e in enumerate(rows_cap):
            p, h = ring_point(t, e, 0.0065 + 0.0045 * np.cos(e) + ripple * np.cos(e))
            P[i, j] = p
        top = P[len(rows_cap) - 1, j]
        zend = 1.328 - 0.03 * back + 0.004 * np.sin(t * 23) + 0.003 * np.sin(t * 9)
        for k in range(1, n_hang + 1):
            s_ = k / n_hang
            z = top[2] + (zend - top[2]) * s_
            flare = 0.010 * s_ ** 1.3 - 0.006 * max(0.0, s_ - 0.85) / 0.15
            P[len(rows_cap) - 1 + k, j] = np.array([top[0], top[1], z]) + h * (flare + ripple)
    # drape over the shoulders and chest: walking down each strand, anything that would enter the body is pushed
    # out along the body's surface normal (on the shoulder that piles the ends up, on chest and back it lies flat),
    # and the push carries on down the strand so the hair rests on what it passed over
    margin = 0.009; n0 = len(rows_cap) - 1; e = 1e-3
    def grad(p):
        d0 = body_sdf_fn(p[None])[0]
        g = np.array([body_sdf_fn((p + dv)[None])[0] - d0 for dv in np.eye(3) * e]) / e
        return d0, g / (np.linalg.norm(g) + 1e-9)
    disp = np.zeros_like(P)
    for j in range(len(th)):
        carry = np.zeros(3)
        for i in range(n0, P.shape[0]):
            p = P[i, j] + carry
            for _ in range(8):
                d, g = grad(p)
                if d >= margin: break
                p = p + g * (margin - d + 0.0005)
            carry = p - P[i, j]
            disp[i, j] = carry
    from scipy.ndimage import gaussian_filter
    for c in range(3):
        disp[..., c] = gaussian_filter(disp[..., c], (1.2, 1.8), mode='nearest')
    P = P + disp
    main = _surface(P)
    # ---- bangs: across the forehead, a straight blunt edge at the eyebrows
    thb = np.radians(np.linspace(-64, 64, 97)); n_rows = 34
    z_edge = C[2] + 0.029
    Pb = np.zeros((n_rows, len(thb), 3))
    for j, t in enumerate(thb):
        side = abs(np.degrees(t)) / 64
        zl = z_edge - 0.040 * sstep(0.62, 1.0, side) + 0.0006 * np.sin(t * 50)
        ripple = 0.0002 * np.sin(t * 46 + 0.4) + 0.0005 * np.sin(t * 11 + 1.0)
        extra = lambda e: 0.0105 + 0.004 * np.cos(e) + ripple
        lo, hi = np.radians(-40), np.radians(85)            # find the elevation where the strand reaches zl
        for _ in range(40):
            mid = (lo + hi) / 2
            if ring_point(t, mid, extra(mid))[0][2] > zl: hi = mid
            else: lo = mid
        es = np.linspace(np.radians(86), hi, n_rows)
        for i, e in enumerate(es):
            p, h = ring_point(t, e, extra(e))
            # bottom few rows stand a little off the forehead (hair has body), edge exactly at zl
            lift = 0.0025 * sstep(n_rows * 0.6, n_rows - 1, i)
            Pb[i, j] = p + h * lift
        Pb[-1, j, 2] = zl
    bangs = _surface(Pb)
    return main, bangs

def brow_curve(V_head, sx):
    hr = head_radius_fn(V_head)
    xs = np.linspace(0.013, 0.05, 14)
    pts = []
    for xx in xs:
        z = 0.0195 + 0.0045 * np.sin(np.pi * (xx - 0.013) / 0.04) - 0.0035 * ((xx - 0.013) / 0.037) ** 2
        D = np.array([sx * xx, -0.09, z]); r = hr(D[None])[0]
        pts.append(D / np.linalg.norm(D) * (r + 0.0006))
    return np.array(pts)
