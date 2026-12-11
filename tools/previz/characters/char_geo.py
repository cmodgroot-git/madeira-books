# Cast builder geometry — Rita's method (rita_geo.py) made parametric, so every recurring character is built to her
# standard from a spec (cast.py). Everything is built in Rita's base space (1.64 m); the character's real height is an
# object scale on the rig (rig['scale_k']). Body, hands and shoes: signed distance fields -> marching cubes. Head:
# sculpted lat-long sphere with face params. Hair: generic shells (cap + optional hang, bun, braid, curls, part, fringe).
import numpy as np
import rita_geo as R
from rita_geo import smin, sd_roundcone, sd_ellipsoid, sd_roundbox, chain, mc, g2, sstep, _surface, head_radius_fn

HEAD_C = R.HEAD_C
AX, AY, AZ = R.AX, R.AY, R.AZ
X_EYE, Z_MOUTH = R.X_EYE, R.Z_MOUTH
S40, C40 = R.S40, R.C40
ARM_D = R.ARM_D
HW, HV, HU = R.HW, R.HV, R.HU
SP = {}           # current spec (body + face params)
J = {}

def configure(spec):
    """set the module's joints and params from a character spec (see cast.py)"""
    SP.clear(); SP.update(spec.get('body', {})); SP['face'] = spec.get('face', {})
    sw, hw = SP.get('sw', 1.0), SP.get('hw', 1.0)
    J.clear(); J.update({k: v.copy() for k, v in R.J.items()})
    J['clav'] = J['clav'] * [sw, 1, 1]; J['shoulder'] = J['shoulder'] * [sw, 1, 1]
    J['elbow'] = J['shoulder'] + 0.285 * ARM_D + np.array([0, 0.022, 0])
    J['wrist'] = J['shoulder'] + 0.535 * ARM_D
    for k in ('hip', 'knee', 'ankle', 'ball', 'toe'):
        J[k] = J[k] + np.array([(hw - 1) * 0.095, 0, 0])
    R.J.update({k: v for k, v in J.items()})            # rita_geo's helpers (finger joints etc.) read these

def mirror(p): return R.mirror(p)

# ---------------------------------------------------------------- body
def body_sdf(P):
    s = SP; E = sd_ellipsoid
    sw, hw, ww, lt, nt = s.get('sw', 1), s.get('hw', 1), s.get('ww', 1), s.get('lt', 1), s.get('nt', 1)
    bust, chest, belly, cd = s.get('bust', 1), s.get('chest', 1), s.get('belly', 0), s.get('cd', 1)
    t = E(P, (0, 0.008, 0.905), (0.165 * hw, 0.105 * max(cd, 0.95), 0.10))
    for sx in (1, -1):
        t = smin(t, E(P, (0.07 * sx * hw, 0.05, 0.865), (0.078 * hw ** 0.5 * (0.85 + 0.15 * min(bust, 1)), 0.07 * (0.8 + 0.2 * min(bust, 1)), 0.085)), 0.03)   # seat
    t = smin(t, E(P, (0, 0.0, 1.03), (0.122 * ww, 0.083 * cd, 0.10)), 0.06)
    if belly:
        t = smin(t, E(P, (0, -0.02, 1.0), (0.13 * ww, 0.095 + 0.03 * belly, 0.10)), 0.06)
    t = smin(t, E(P, (0, 0.012, 1.185), (0.132 * chest * (0.6 + 0.4 * sw), 0.093 * cd, 0.12)), 0.06)
    if bust > 0:
        for sx in (1, -1):
            t = smin(t, E(P, (0.056 * sx, -0.045, 1.19), (0.056 * bust ** 0.3, 0.043 * bust, 0.05 * bust ** 0.3)), 0.04)
    else:   # pectorals: a flat, wide front, and a straight torso from chest to hips
        t = smin(t, E(P, (0, -0.012, 1.22), (0.13 * chest, 0.075 * cd, 0.085)), 0.06)
        t = smin(t, E(P, (0, 0.012, 1.13), (0.125 * ww, 0.078 * cd, 0.13)), 0.06)
    t = smin(t, E(P, (0, 0.018, 1.31), (0.15 * sw, 0.078 * cd, 0.062)), 0.05)
    for sx in (1, -1):
        t = smin(t, E(P, (0.168 * sx * sw, 0.012, 1.34), (0.052 * lt, 0.05 * lt, 0.055 * lt)), 0.04)        # deltoid
        t = smin(t, sd_roundcone(P, (0, 0.035, 1.43), (0.15 * sx * sw, 0.025, 1.365), 0.03 * nt, 0.028 * nt), 0.035)   # trapezius
    t = smin(t, sd_roundcone(P, (0, 0.018, 1.30), (0, 0.022, 1.50), 0.05 * nt, 0.044 * nt), 0.04)
    legs = None
    for sx in (1, -1):
        hp, kn, an = J['hip'] * [sx, 1, 1], J['knee'] * [sx, 1, 1], J['ankle'] * [sx, 1, 1]
        calf = kn + 0.3 * (an - kn) + np.array([0, 0.012, 0])
        l = chain(P, [hp + [0.005 * sx, 0, 0.02], kn, calf, an + [0, 0, -0.03]], [0.083 * lt ** 0.5 * hw ** 0.5, 0.05 * lt, 0.053 * lt, 0.032 * lt ** 0.7])
        legs = l if legs is None else np.minimum(legs, l)
    t = smin(t, legs, 0.04)
    for sx in (1, -1):
        sh, el, wr = J['shoulder'] * [sx, 1, 1], J['elbow'] * [sx, 1, 1], J['wrist'] * [sx, 1, 1]
        fore = el + 0.25 * (wr - el)
        a = chain(P, [sh, el, fore, wr], [0.044 * lt, 0.035 * lt, 0.037 * lt, 0.028 * lt ** 0.8])
        t = smin(t, a, 0.03)
    return t

def build_body():
    sw = SP.get('sw', 1)
    return mc(body_sdf, (-0.62 * sw, -0.19, 0.0), (0.62 * sw, 0.19, 1.53), 0.0055)

# ---------------------------------------------------------------- hands and shoes (Rita's, placed at this body's joints)
def build_hand():
    hs = SP.get('hand', 1.0)
    v, f = mc(R.hand_sdf_local, (-0.065, -0.075, -0.035), (0.205, 0.062, 0.06), 0.0017)
    return hand_to_world(v * hs), f
def hand_to_world(uvw): return J['wrist'] + uvw[..., 0:1] * HU + uvw[..., 1:2] * HV + uvw[..., 2:3] * HW
def finger_joints():
    hs = SP.get('hand', 1.0)
    return {n: ([np.asarray(p) * hs for p in pts], r) for n, (pts, r) in R.finger_joints().items()}

def build_shoe():
    v, f = R.build_shoe()
    fs = SP.get('foot', 1.0)
    c = np.array([0.13, -0.06, 0.0]); v = c + (v - c) * [fs, fs, 1.0]
    return v + np.array([J['ankle'][0] - 0.125, 0, 0]), f
sole_mask = R.sole_mask

# ---------------------------------------------------------------- head
def shape_head(V, smile=0.0):
    """Rita's head sculpt with face params: jaw (lower-face narrowing), lowface (shortening), chin, nose, brow, cheek,
    lips, heart (wide cheekbones, pointed chin), sag (age)"""
    f = SP['face']
    jaw, lowf, chin = f.get('jaw', 0.22), f.get('lowface', 0.10), f.get('chin', 1.0)
    nose, brow, cheek, lips = f.get('nose', 1.0), f.get('brow', 1.0), f.get('cheek', 1.0), f.get('lips', 1.0)
    heart, sag, noselen = f.get('heart', 0.0), f.get('sag', 0.0), f.get('noselen', 1.0)
    x, y, z = V[:, 0].copy(), V[:, 1].copy(), V[:, 2].copy()
    zn = z / AZ
    y = np.where(y > 0, y * (1 + 0.07 * np.clip(zn + 0.3, 0, 1)), y)
    lower = sstep(0.05, -0.95, zn)
    z = np.where(z < 0, z * (1 - lowf * sstep(0.0, -0.6, zn)), z)
    x *= (1 - jaw * lower) * (1 + (0.04 + 0.05 * heart) * np.exp(-((zn + 0.25) / 0.35) ** 2))
    x *= 1 - 0.10 * heart * sstep(-0.45, -0.95, zn)                                     # heart: narrower chin
    x *= 1 + 0.03 * sag * sstep(-0.2, -0.8, zn)                                          # age: jowls
    x *= 1 + f.get('jawx', 0.0) * np.exp(-((zn + 0.62) / 0.22) ** 2) * sstep(-0.6, 0.2, y / AY)   # wider jaw angle (men), at the back of the jaw
    x *= f.get('narrow', 1.0)
    sk = f.get('skull', 1.0)
    if sk != 1.0:   # fuller, rounder crown (shows on a shaved head)
        up = sstep(-0.1, 0.6, zn)
        x *= 1 + (sk - 1) * up; y *= 1 + (sk - 1) * 0.6 * up; z *= 1 - (sk - 1) * 0.5 * sstep(0.2, 1.0, zn)
    y = np.where(y > 0, y * (1 - 0.42 * lower), y * (1 - 0.02 * lower))
    z = z - 0.006 * lower
    front = sstep(0.25, 0.75, -y / AY)
    y += 0.006 * front * (x / AX) ** 2
    y -= 0.013 * front * g2(x, z, 0, -0.068, 0.034, 0.028)
    d = np.zeros_like(x)
    for sx in (1, -1):
        d -= 0.0052 * (1 + 0.3 * sag) * g2(x, z, sx * X_EYE, 0.002, 0.0118, 0.0088)
        d += 0.0045 * cheek * g2(x, z, sx * 0.046, -0.025 - 0.006 * sag, 0.017, 0.016)
    d += 0.0016 * brow * g2(np.abs(x), z, 0.03, 0.021, 0.022, 0.0065)
    if brow > 1.2:   # brow ridge across
        d += 0.0012 * (brow - 1) * g2(x, z, 0, 0.022, 0.05, 0.007)
    zs = np.array([-0.045, -0.040, -0.033, -0.018, -0.004, 0.010]) * [noselen, noselen, noselen, 1, 1, 1]
    hz = np.interp(z, zs, np.array([0.0, 0.0082, 0.0116, 0.0064, 0.0014, 0.0]) * nose)
    sz = np.interp(z, [-0.045 * noselen, -0.036, -0.018, 0.008], np.array([0.0115, 0.0098, 0.0058, 0.0052]) * (0.6 + 0.4 * nose))
    d += hz * np.exp(-x * x / (2 * sz * sz))
    for sx in (1, -1):
        d += 0.0030 * nose * g2(x, z, sx * 0.0098 * (0.7 + 0.3 * nose), -0.039 * noselen, 0.0044, 0.0038)
    d += 0.0038 * lips * g2(x, z, 0, -0.0545, 0.0150, 0.0042)
    d += 0.0050 * lips * g2(x, z, 0, -0.0665, 0.0130, 0.0048)
    d -= 0.0010 * g2(x, z, 0, -0.047, 0.0038, 0.0035)
    d -= 0.0012 * g2(x, z, 0, -0.074, 0.015, 0.0032)
    d += 0.0040 * chin * g2(x, z, 0, -0.088, 0.018 * (0.8 + 0.2 * chin), 0.012)
    if jaw < 0.16:   # square jaw corners
        for sx in (1, -1):
            d += 0.004 * (0.16 - jaw) / 0.06 * g2(x, z, sx * 0.05, -0.085, 0.015, 0.012)
    y -= d * front
    if smile:
        for sx in (1, -1):
            w = g2(x, z, sx * 0.023, Z_MOUTH, 0.009, 0.008) * front
            z += smile * 0.0045 * w; x += smile * sx * 0.002 * w; y += smile * 0.0015 * w
            c = g2(x, z, sx * 0.043, -0.035, 0.016, 0.014) * front
            z += smile * 0.0025 * c; y -= smile * 0.0012 * c
    return np.stack([x, y, z], -1)

def head_colors(V):
    f = SP['face']; x, y, z = V[:, 0], V[:, 1], V[:, 2]
    front = sstep(0.25, 0.75, -y / AY)
    base = np.array(f.get('skin', (0.60, 0.385, 0.27)))
    lip = np.array(f.get('lipcol', (0.46, 0.15, 0.13))); blush = base * np.array([1.1, 0.8, 0.88])
    wl = np.clip(2.2 * (g2(x, z, 0, -0.0548, 0.0150, 0.0026) + g2(x, z, 0, -0.0655, 0.0128, 0.0032)) - 0.35, 0, 1) * front * f.get('lipw', 1.0)
    wb = f.get('blush', 0.55) * (g2(x, z, 0.045, -0.022, 0.017, 0.013) + g2(x, z, -0.045, -0.022, 0.017, 0.013)) * front
    c = base[None] * (1 - wb[:, None]) + blush[None] * wb[:, None]
    c = c * (1 - wl[:, None]) + lip[None] * wl[:, None]
    st = f.get('stubble')
    if st:    # stubble / beard shadow on the lower face (and moustache area), not on the lips
        col, amt = np.array(st[0]), st[1]
        m = beard_mask(V, soft=True) * amt
        c = c * (1 - m[:, None]) + col[None] * m[:, None]
    sc = f.get('scalp')
    if sc:    # shaved head: hair shadow over the scalp
        col, amt = np.array(sc[0]), sc[1]
        m = scalp_mask(V) * amt
        c = c * (1 - m[:, None]) + col[None] * m[:, None]
    return c

def beard_mask(V, soft=False, full=False):
    """beard area: below a line from the sideburns down across the cheeks to the mouth corners, plus a moustache"""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]; ax = np.abs(x)
    zl = -0.050 + 0.62 * np.clip(ax - 0.022, 0, None)                 # cheek line, rising toward the ears
    zl = np.where(y > -0.03, np.maximum(zl, 0.004 * sstep(-0.03, 0.0, y)), zl)   # sideburns up to the ear top
    m = sstep(zl + 0.003, zl - 0.004, z)
    m = np.maximum(m, g2(x, z, 0, -0.047, 0.020, 0.0045) * 1.6)          # moustache over the upper lip
    m *= sstep(0.045, 0.015, y)                                       # stops in front of the ears
    m *= sstep(-0.135, -0.10, z)                                       # not down the neck
    lips = g2(x, z, 0, -0.0615, 0.018, 0.0072)
    m *= np.clip(1 - 2.0 * lips, 0, 1)
    m = np.clip(m, 0, 1)
    if not soft: m = (m > 0.25).astype(float)
    return m

def scalp_mask(V):
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    e = np.degrees(np.arcsin(np.clip(z / np.linalg.norm(V, axis=1), -1, 1)))
    th = np.degrees(np.arctan2(x, -y))
    ebot = np.interp(np.abs(th), [0, 40, 70, 110, 180], [32, 30, 2, -20, -40])
    return sstep(ebot - 2, ebot + 4, e)

def build_head():
    """Rita's build_head with this spec's shape_head"""
    old = R.shape_head; R.shape_head = shape_head
    try: return R.build_head()
    finally: R.shape_head = old
eye_center = R.eye_center
jaw_weights = R.jaw_weights

def brow_curve(V_head, sx):
    f = SP['face']; hr = head_radius_fn(V_head)
    arch, low = f.get('brow_arch', 1.0), f.get('brow_low', 0.0)
    xs = np.linspace(0.012, 0.052, 16); pts = []
    for xx in xs:
        z = 0.0195 - low + 0.0045 * arch * np.sin(np.pi * (xx - 0.012) / 0.042) - 0.0035 * ((xx - 0.012) / 0.04) ** 2
        D = np.array([sx * xx, -0.09, z]); r = hr(D[None])[0]
        pts.append(D / np.linalg.norm(D) * (r + 0.0006))
    return np.array(pts)

# ---------------------------------------------------------------- facial hair shell
def build_beard(Vh, Fh, spec):
    """a shell over the beard area: the head's own faces there, pushed out along the radial direction"""
    m = beard_mask(Vh)
    keep = [f for f in Fh if len(f) == 4 and all(m[i] > 0.5 for i in f)]
    used = sorted({i for f in keep for i in f}); remap = {o: n for n, o in enumerate(used)}
    V = Vh[used].copy(); n = V / np.linalg.norm(V, axis=1, keepdims=True)
    th = spec.get('thick', 0.004); rng = np.random.default_rng(3)
    ms = beard_mask(V, soft=True)
    out = th * ms ** 1.3 + spec.get('noise', 0.0015) * rng.random(len(V)) * ms
    V = V + n * out[:, None]
    F = [[remap[i] for i in f] for f in keep]
    return V, F, used

# ---------------------------------------------------------------- hair (generic)
def _noise2(a, b, freq, seed):
    rng = np.random.default_rng(seed); s = 0
    for _ in range(6):
        fa, fb = rng.uniform(0.5, 1.5, 2) * freq; ph = rng.uniform(0, 6.3, 2)
        s = s + np.sin(a * fa + ph[0]) * np.sin(b * fb + ph[1])
    return s / 3

def build_hair_generic(Vh, H):
    """H: hair spec. cap from the crown down to a hairline e_bot(theta) (front/side/back elevations, degrees), with
    thickness t0 + t_top on top, curls (curl amp/freq), part (theta deg) and fringe; optional hang (z_end relative to
    the head centre at the sides and back, flare, wave), bun, braid. Returns a list of (V, F) shells."""
    hr = head_radius_fn(Vh); C = HEAD_C
    def P_at(t, e, extra):
        h = np.array([np.sin(t), -np.cos(t), 0.0]); D = np.cos(e) * h + np.array([0, 0, np.sin(e)])
        return C + D * (hr(D[None])[0] + extra), h
    ef, es, eb = H.get('e_front', 30), H.get('e_side', 0), H.get('e_back', -35)
    tw = H.get('temple', 48); sweep = H.get('sweep', 0.0); part = H.get('part')
    def e_bot(tdeg):
        a = abs(tdeg)
        e = np.interp(a, [0, tw - 8, tw + 12, 110, 180], [ef, ef - 3, es, (es + eb) / 2, eb])
        if sweep and part is not None:      # a swept fringe: the hairline drops across the forehead away from the part
            side = -np.sign(part) if part else -1
            k = np.clip((tdeg * side) / tw, -0.2, 1.0)
            e -= sweep * np.clip(k + 0.2, 0, 1.2) * (1 - sstep(tw - 4, tw + 10, a))
        return e
    t0, ttop, tback, tside = H.get('t0', 0.006), H.get('t_top', 0.006), H.get('t_back', 0.0), H.get('t_side', 0.0)
    ca, cf = H.get('curl', 0.0), H.get('curl_f', 10)
    quiff = H.get('quiff', 0.0); spiky = H.get('spiky', 0.0)
    hang = H.get('hang'); hf = H.get('hang_from', 60)
    nth, nrow = 181, 40
    ths = np.radians(np.linspace(-180, 180, nth))
    Pc = np.zeros((nrow, nth, 3))
    def thickness(t, e, k):
        td = np.degrees(t); up = np.sin(e)
        thick = t0 + ttop * max(up, 0) ** 1.5 + tback * max(0, -np.cos(t)) * np.cos(e)
        thick += tside * sstep(tw - 10, tw + 20, abs(td)) * np.cos(e) ** 2
        if sweep and part is not None:
            thick += 0.006 * sstep(np.radians(e_bot(td) + 12), np.radians(e_bot(td)), e) * (1 - sstep(tw - 4, tw + 10, abs(td)))
        if quiff:
            thick += quiff * np.exp(-(td / 40) ** 2) * sstep(np.radians(ef - 5), np.radians(ef + 25), e) * (1 - sstep(np.radians(55), np.radians(80), e))
        if part is not None:
            dp = (td - part + 180) % 360 - 180
            thick *= 1 - 0.35 * np.exp(-(dp / 4) ** 2) * sstep(np.radians(35), np.radians(60), e) * (1 - sstep(np.radians(78), np.radians(88), e))
        if ca:      # curls: rounded lumps
            thick += ca * np.clip(_noise2(t, e, cf, 11) + 0.3, 0, None) ** 0.7 * (0.5 + 0.5 * np.cos(e) ** 0.5)
        if spiky:
            thick += spiky * np.clip(_noise2(t, e, 22, 5), 0, None)
        if H.get('ridges'):   # combed strands: ridges running from the hairline back over the crown
            a, n = H['ridges']
            thick += a * (0.5 + 0.5 * np.sin(t * n + 1.7 * np.sin(e * 3))) * np.cos(e) ** 0.3
        if not (hang and abs(td) >= hf):
            thick *= 1 - 0.7 * sstep(0.86, 1.0, k)          # thin edge at the hairline
        return thick
    ridges = H.get('ridges')
    for j, t in enumerate(ths):
        eb_ = np.radians(e_bot(np.degrees(t)))
        for i, e in enumerate(np.linspace(np.radians(87.0), eb_, nrow)):
            Pc[i, j] = P_at(t, e, thickness(t, e, i / (nrow - 1)))[0]
    if hang:   # hair falls from the widest point: below it, never tuck back in toward the skull
        for j, t in enumerate(ths):
            w = sstep(hf - 25, hf - 5, abs(np.degrees(t)))
            if w <= 0: continue
            rxy = np.hypot(Pc[:, j, 0] - C[0], Pc[:, j, 1] - C[1]); imax = int(np.argmax(rxy))
            for i in range(imax + 1, nrow):
                if rxy[i] < rxy[imax]:
                    d = Pc[i, j, :2] - C[:2]; d = d / (np.linalg.norm(d) + 1e-9)
                    Pc[i, j, :2] = Pc[i, j, :2] + d * (rxy[imax] - rxy[i]) * w
    Vc, Fc = _surface(Pc)                       # close the crown with a fan round one pole vertex
    pole = len(Vc); Vc = np.vstack([Vc, Pc[0].mean(0)[None] + np.array([0, 0, 0.001])])
    Fc = Fc + [[pole, c + 1, c] for c in range(nth - 1)]
    shells = [(Vc, Fc)]
    # ---- hang (bob, long hair): carries on from the cap's bottom edge straight down to z_end, opening out gently
    if hang:
        cols = [j for j, t in enumerate(ths) if abs(np.degrees(t)) >= hf]
        cols = [j for j in cols if np.degrees(ths[j]) > 0] + [j for j in cols if np.degrees(ths[j]) < 0][1:]
        nh = 26; Ph = np.zeros((nh, len(cols), 3))
        for jj, j in enumerate(cols):
            t = ths[j]; td = np.degrees(t); h = np.array([np.sin(t), -np.cos(t), 0.0])
            top = Pc[-1, j]
            zend = C[2] + np.interp(abs(td), [hf, 110, 180], [hang['side'], (hang['side'] + hang['back']) / 2, hang['back']])
            zend += 0.004 * np.sin(td * 0.4) * hang.get('ragged', 1)
            for k in range(nh):
                s_ = k / (nh - 1)
                z = top[2] + (zend - top[2]) * s_
                flare = hang.get('flare', 0.01) * s_ ** 1.2 + hang.get('flare_end', 0.0) * s_ ** 3
                wave = hang.get('wave', 0.0) * np.sin(s_ * np.pi * hang.get('waves', 2.5) + td * 0.06) * s_ ** 0.8
                inward = hang.get('tuck', 0.0) * sstep(0.8, 1.0, s_)
                Ph[k, jj] = np.array([top[0], top[1], z]) + h * (flare + wave - inward)
        Ph = drape(Ph, H.get('drape_margin', 0.009))
        Ph[0] = Pc[-1, cols]                    # exactly on the cap's edge, so the two weld into one shell
        Vh_, Fh_ = _surface(Ph)
        V0, F0 = shells[0]; off = len(V0)
        shells[0] = (np.vstack([V0, Vh_]), F0 + [[i + off for i in f] for f in Fh_])
    # ---- bun
    bun = H.get('bun')
    if bun:
        t, e = np.radians(180), np.radians(bun.get('elev', -5))
        c, h = P_at(t, e, t0 + bun['r'][1] * 0.75)
        shells.append(_ellipsoid_mesh(c, bun['r'], seed=4, lumpy=bun.get('lumpy', 0.12)))
    # ---- braid: chain of lobes down the back (or over a shoulder)
    br = H.get('braid')
    if br:
        start, _ = P_at(np.radians(180), np.radians(-30), t0 + 0.006)
        pts = br_path(start, br)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; c = (a + b) / 2
            side = 0.006 * (1 if i % 2 else -1)
            shells.append(_ellipsoid_mesh(c + np.array([side, 0, 0]), (br.get('w', 0.017), br.get('w', 0.017) * 0.8, np.linalg.norm(b - a) * 0.75), seed=i, lumpy=0.05, axis=b - a))
    return shells

def br_path(start, br):
    pts = [start]; p = start.copy(); n = br.get('n', 9); L = br.get('len', 0.36)
    for i in range(n):
        p = p + np.array([0, 0.004, -L / n]); pts.append(p.copy())
    P = np.array(pts)[None]
    return drape(P, 0.012)[0]

def drape(P, margin):
    """push each hanging strand out of the body (and head) along the surface normal, carrying the push downward"""
    def sdf(p):
        return np.minimum(body_sdf(p), sd_ellipsoid(p, HEAD_C + [0, 0.0, -0.015], (AX * 0.9, AY * 0.9, AZ * 0.9)))
    e = 1e-3; disp = np.zeros_like(P)
    for j in range(P.shape[1]):
        carry = np.zeros(3)
        for i in range(P.shape[0]):
            p = P[i, j] + carry
            for _ in range(8):
                d0 = sdf(p[None])[0]
                if d0 >= margin: break
                g = np.array([sdf((p + dv)[None])[0] - d0 for dv in np.eye(3) * e]) / e
                p = p + g / (np.linalg.norm(g) + 1e-9) * (margin - d0 + 0.0005)
            carry = p - P[i, j]; disp[i, j] = carry
    from scipy.ndimage import gaussian_filter
    if P.shape[1] > 2:
        for c in range(3): disp[..., c] = gaussian_filter(disp[..., c], (1.2, 1.8), mode='nearest')
    return P + disp

def _ellipsoid_mesh(c, r, seed=0, lumpy=0.1, axis=None, nu=24, nv=16):
    th = np.linspace(0, 2 * np.pi, nu, endpoint=False); ph = np.linspace(0, np.pi, nv + 1)[1:-1]
    TH, PH = np.meshgrid(th, ph)
    rng = np.random.default_rng(seed); bump = 1 + lumpy * _noise2(TH, PH, 4, seed)
    x = np.sin(PH) * np.cos(TH) * bump; y = np.sin(PH) * np.sin(TH) * bump; z = np.cos(PH) * bump
    V = np.stack([x * r[0], y * r[1], z * r[2]], -1).reshape(-1, 3)
    if axis is not None:
        a = np.asarray(axis, float); a = a / np.linalg.norm(a); zt = np.array([0, 0, 1.0])
        v = np.cross(zt, a); s = np.linalg.norm(v); cth = zt @ a
        if s > 1e-6:
            K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
            Rm = np.eye(3) + K + K @ K * ((1 - cth) / s ** 2); V = V @ Rm.T
    V = V + c
    V = np.vstack([V, c + np.array([0, 0, r[2]]), c - np.array([0, 0, r[2]])]) if axis is None else np.vstack([V, c + np.asarray(axis) / np.linalg.norm(axis) * r[2], c - np.asarray(axis) / np.linalg.norm(axis) * r[2]])
    F = []
    for rr in range(nv - 2):
        for cc in range(nu):
            a = rr * nu + cc; b = rr * nu + (cc + 1) % nu; F.append([a, b, b + nu, a + nu])
    top, bot = len(V) - 2, len(V) - 1
    F += [[top, (cc + 1) % nu, cc] for cc in range(nu)] + [[bot, (nv - 2) * nu + cc, (nv - 2) * nu + (cc + 1) % nu] for cc in range(nu)]
    return V, F

# ---------------------------------------------------------------- skirt / coat tail (a flared tube from the waist down)
def build_skirt(z_top, z_hem, flare=1.0, n=48, rows=20):
    V = []; F = []
    hw = SP.get('hw', 1)
    for i in range(rows):
        s = i / (rows - 1); z = z_top + (z_hem - z_top) * s
        rx = (0.17 * hw + 0.004) + (0.075 * flare) * s ** 1.2; ry = 0.12 + 0.05 * flare * s ** 1.2
        for k in range(n):
            a = 2 * np.pi * k / n
            fold = 1 + 0.025 * s * np.sin(a * 9)
            V.append([rx * fold * np.sin(a), 0.01 - ry * fold * np.cos(a), z])
    for i in range(rows - 1):
        for k in range(n):
            a = i * n + k; b = i * n + (k + 1) % n; F.append([a, b, b + n, a + n])
    V = np.array(V)
    # make sure the tube clears the body: push each ring out where the body would poke through
    for idx in range(len(V)):
        p = V[idx]
        for _ in range(6):
            d0 = body_sdf(p[None])[0]
            if d0 > 0.012: break
            r2 = np.array([p[0], p[1] - 0.01, 0]); r2 /= np.linalg.norm(r2) + 1e-9
            p = p + r2 * (0.013 - d0)
        V[idx] = p
    return V, F

def build_scarf(z_neck=1.37, ends=0.30, side=0.045, r=0.062):
    """a knitted scarf: a loop round the neck and two ends hanging down the chest"""
    shells = []
    n = 40; tube = []
    loop = np.array([[r * 1.05 * np.sin(a), 0.016 - r * 0.92 * np.cos(a), z_neck - 0.012 * np.cos(a)] for a in np.linspace(0, 2 * np.pi, n, endpoint=False)])
    shells.append(_tube(loop, 0.016, 0.009, closed=True))
    for sx in (1, -1):
        pts = [np.array([sx * side, -0.06, z_neck - 0.03])]
        for i in range(10):
            pts.append(pts[-1] + np.array([sx * 0.002, 0, -ends / 10]))
        P = drape(np.array(pts)[:, None, :], 0.014)[:, 0, :]
        shells.append(_tube(P, 0.026, 0.006, closed=False, flat=True))
    return shells

def _tube(pts, w, th, closed=False, flat=False, ring=10):
    pts = np.asarray(pts, float); n = len(pts); V = []; F = []
    for i, p in enumerate(pts):
        a = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]; b = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
        t = a - b; t /= np.linalg.norm(t) + 1e-9
        out = np.array([p[0], p[1] - 0.01, 0.0]); out -= t * (out @ t); out /= np.linalg.norm(out) + 1e-9
        side = np.cross(t, out)
        for k in range(ring):
            q = 2 * np.pi * k / ring
            V.append(p + out * np.cos(q) * (th if flat else w * 0.6) + side * np.sin(q) * (w if flat else w * 0.6))
    segs = n if closed else n - 1
    for i in range(segs):
        for k in range(ring):
            a = i * ring + k; b = i * ring + (k + 1) % ring; c = ((i + 1) % n) * ring
            F.append([a, b, c + (k + 1) % ring, c + k])
    if not closed:
        F.append(list(range(ring))[::-1]); F.append([(n - 1) * ring + k for k in range(ring)])
    return np.array(V), F
