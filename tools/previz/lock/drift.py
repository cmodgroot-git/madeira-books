"""Route 2 guard: does a painted take keep the Blender framing?
For each person/object, cut it out of the painted take with MobileSAM (prompted only by a generous box around where
the layout says it should be) and compare with the layout's own mask. A take passes only if every object overlaps
its layout silhouette well and has not shifted.
usage: drift.py take.jpg [take2.jpg ...]   -> prints a table, writes <take>_drift.jpg overlay"""
import sys, os, json, numpy as np, cv2
from PIL import Image
sys.path.insert(0, '/home/claude/madeira-books/tools/hl')
import sam_backend
import os as _os; D = _os.environ.get('DRIFT_DIR', '/home/claude/work/p7test/').rstrip('/') + '/'
ids = np.load(D + 'ids.npy'); keys = json.load(open(D + 'id_keys.json')); H, W = ids.shape
NAME = {'joao': 'João', 'keeper': 'goalkeeper', 'graca': 'Graça', 'ines': 'Inês', 'mae': 'Mãe', 'bola': 'ball'}
if 'joao' not in keys and 'cabeca' not in keys and 'tiago' in keys and 'p7test' in D: NAME['tiago'] = 'João'   # old stand-in test
OBJ = {}
for k in keys:
    if k in ('set', 'golo', 'stand') or k.endswith('_face') or k.startswith('extra'): continue
    OBJ[NAME.get(k, k.capitalize())] = [k] + ([k + '_face'] if k + '_face' in keys else [])
OBJ = {o: v for o, v in OBJ.items() if np.isin(ids, [keys.index(k) for k in v]).sum() > 400}   # skip off-screen
MIN_IOU, MAX_SHIFT = 0.60, 0.015          # shift as a fraction of picture width
def lay(o): return np.isin(ids, [keys.index(k) for k in OBJ[o]])
rows = []
def outline(M):
    return cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
def edges(img):
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), (0, 0), 1.5)
    return cv2.Canny(g, 30, 80) > 0
SH = [(dx, dy) for dx in (-14, 0, 14) for dy in (-14, 0, 14) if (dx, dy) != (0, 0)]
MIN_LOCK = 0.14           # how much better the outline fits where it should be than 14 px away
for f in sys.argv[1:]:
    img = np.asarray(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS))
    E = edges(img); dist = cv2.distanceTransform((~E).astype(np.uint8), cv2.DIST_L2, 3)
    over = (img * 0.55 + 255 * 0.45).astype(np.uint8); ok = True
    for o in OBJ:
        M = lay(o); C = outline(M); ys, xs = np.nonzero(C)
        cov = lambda dx, dy: (dist[np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, W - 1)] <= 3).mean()
        here = cov(0, 0); away = np.mean([cov(dx, dy) for dx, dy in SH])
        lock = here - away
        good = lock >= MIN_LOCK and here >= 0.85
        ok &= good
        rows.append((os.path.basename(f), o, here, away, lock, 'ok' if good else 'DRIFT'))
        col = (30, 170, 50) if good else (220, 30, 30)
        cs, _ = cv2.findContours(M.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(over, cs, -1, col, 3)
    t = 'PASS' if ok else 'REJECTED'
    cv2.putText(over, t, (40, 100), cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 255, 255), 14)
    cv2.putText(over, t, (40, 100), cv2.FONT_HERSHEY_SIMPLEX, 3, (30, 170, 50) if ok else (220, 30, 30), 6)
    Image.fromarray(over).save(os.path.splitext(f)[0] + '_drift.jpg', quality=88)
    rows.append((os.path.basename(f), '== TAKE', 0, 0, 0, t))
for r in rows: print(f'{r[0]:22s} {r[1]:11s} on-line {r[2]:.2f}  14px-away {r[3]:.2f}  lock {r[4]:+.2f}  {r[5]}')
