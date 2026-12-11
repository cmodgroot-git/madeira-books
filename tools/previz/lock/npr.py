"""Route 1: turn Blender Workbench passes (flat, shade, id) into an ink-and-watercolour page. No AI."""
import numpy as np, cv2, json, sys
from PIL import Image
D = (sys.argv[1].rstrip('/') + '/') if len(sys.argv) > 1 else '/home/claude/work/p7test/'
flat = np.asarray(Image.open(D + 'flat.png').convert('RGB')).astype(np.float32) / 255
shade = np.asarray(Image.open(D + 'shade.png').convert('RGB')).astype(np.float32) / 255
idr = np.asarray(Image.open(D + 'id.png').convert('L')).astype(np.float32)
keys = json.load(open(D + 'id_keys.json'))
def srgb(x):
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055) * 255
STEP = min(17, 254 // len(keys))                 # same rule as passes.py (keys here include 'stand')
exp = np.array([srgb(i * STEP / 255) for i in range(len(keys))] + [255.0])
ids = np.abs(idr[..., None] - exp[None, None]).argmin(-1)          # len(keys) == sky
np.save(D + 'ids.npy', ids.astype(np.uint8))
H, W = ids.shape
rng = np.random.default_rng(7)
fg = np.isin(ids, [keys.index(k) for k in keys if k not in ('set', 'stand')])

# 1. colour: flat material colour, softened and muted toward cream paper
col = cv2.bilateralFilter(flat, 9, 0.08, 5)
grey = col.mean(-1, keepdims=True)
col = col * 0.82 + grey * 0.18
paper = np.array([0.985, 0.965, 0.925], np.float32)
col = col * 0.88 + paper * 0.12

# 2. shading: studio light / flat colour ratio, blurred into soft washes, then posterised slightly
lum = lambda a: a @ np.array([0.3, 0.59, 0.11], np.float32)
ratio = np.clip(lum(shade) / np.maximum(lum(flat), 0.04), 0.35, 1.25)
ratio = cv2.GaussianBlur(cv2.medianBlur((ratio*200).astype(np.uint8),9).astype(np.float32)/200, (0, 0), 3.0)
ratio = 1 - (1 - ratio) * 0.55
ratio = np.round(ratio * 10) / 10 * 0.6 + ratio * 0.4
wash = col * ratio[..., None]

# 3. watercolour pooling: darker rim just inside every colour region
qcol = (cv2.medianBlur((flat*255).astype(np.uint8),7).astype(np.float32)/255 * 12).astype(np.int32); key = qcol[..., 0] * 1000000 + qcol[..., 1] * 1000 + qcol[..., 2]
regedge = np.zeros((H, W), bool)
regedge[:, 1:] |= key[:, 1:] != key[:, :-1]; regedge[1:] |= key[1:] != key[:-1]
regedge[:, 1:] |= ids[:, 1:] != ids[:, :-1]; regedge[1:] |= ids[1:] != ids[:-1]
dist = cv2.distanceTransform((~regedge).astype(np.uint8), cv2.DIST_L2, 3)
pool = np.exp(-dist / 3.0) * 0.10
wash = wash * (1 - pool[..., None])

# 4. paper texture: low-frequency blotches + fine grain, white paper highlights
lowf = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 18); lowf /= np.abs(lowf).max()
grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8); grain /= np.abs(grain).max()
wash = wash * (1 + 0.035 * lowf[..., None] + 0.02 * grain[..., None])
wash = np.where((lum(shade) > 0.93)[..., None] & fg[..., None], wash * 0.4 + paper * 0.6, wash)

# 5. ink: object silhouettes (ids), colour boundaries, and creases from the cavity-shaded pass
def edges_of(a):
    e = np.zeros(a.shape[:2], bool)
    e[:, 1:] |= a[:, 1:] != a[:, :-1]; e[1:] |= a[1:] != a[:-1]
    return e
sil = edges_of(ids)
colb = edges_of(key)
g = cv2.GaussianBlur(lum(shade), (0, 0), 1.0)
crease = cv2.Canny((g * 255).astype(np.uint8), 40, 90) > 0
ink = np.zeros((H, W), np.float32)
ink[sil] = 1.0; ink[colb] = np.maximum(ink[colb], 0.8); pass
# lines on the far background (houses, cliff) lighter and thinner, as in the book
far = (ids == keys.index('set'))
yy = np.arange(H)[:, None] / H
farw = np.where(far & (yy < 0.42), 0.45, 1.0)
# slight hand wobble: displace the line map with smooth noise
dx = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 6) * 9
dy = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 6) * 9
mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
ink = cv2.remap(ink, mx + dx, my + dy, cv2.INTER_LINEAR)
ink = cv2.dilate(ink, np.ones((2, 2), np.uint8))
ink = cv2.GaussianBlur(ink, (0, 0), 0.6)
net = cv2.dilate((ids == keys.index('golo')).astype(np.uint8), np.ones((3,3),np.uint8)) > 0
ink = np.clip(ink * 1.4, 0, 1) * farw * np.where(net & (lum(flat) > 0.6) , 1.0, 1.0) * 0.9
ink = np.where(net, ink * 0.0, ink)
inkc = np.array([0.16, 0.11, 0.08], np.float32)
out = wash * (1 - ink[..., None]) + inkc * ink[..., None]
out = np.clip(out, 0, 1)
Image.fromarray((out * 255).astype(np.uint8)).save(D + 'route1_blender_ink.jpg', quality=93)
print('ok', H, W)
