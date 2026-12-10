#!/usr/bin/env python3
"""Audit every published tap region against the rotoscope cutter (MobileSAM).
For each region: re-cut each part with MobileSAM (box + interior points), keep the candidate closest to the old
region, and record the IoU. Low IoU = the old region is a hand-drawn shape (ellipse, polygon) or a poor cut,
which the new highlight look (bright fill + grey outline) shows plainly.
  audit.py [book_ids...]   -> WORK/audit.json, WORK/masks/<page>__<i>.npz (old + new masks, page box)
"""
import os, re, sys, json, glob, base64, io, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); DOC = f'{ROOT}/docs'
WORK = os.environ.get('WORK', '/home/claude/work/audit'); os.makedirs(f'{WORK}/masks', exist_ok=True)
sys.path.insert(0, HERE); from sam_backend import predictor
VW, VH = 465.8, 260.0; PW, PH = 1200, 674; S = PW / VW
RX_PAGE = re.compile(r"'([a-z0-9]+):(\d+)':\{w:465\.8,svg:\(\)=>`(.*?)`\}", re.S)
RX_MASK = re.compile(r'<mask id="([^"]+)" maskUnits="userSpaceOnUse" x="([\d.\-]+)" y="([\d.\-]+)" width="([\d.]+)" height="([\d.]+)"><image href="data:image/png;base64,([^"]+)"')
RX_GRP = re.compile(r"\$\{o\('([^']+)',`<use href=\"#[^\"]+\" mask=\"url\(#([^)]+)\)\"")
RX_IMG = re.compile(r'<svg id="[^"]+ph"[^>]*viewBox="0 ([\d.]+) 1200 674"[^>]*><image href="([^"]+)"')
RX_IMG1 = re.compile(r'<image id="[^"]+ph" href="([^"]+)"')
_img = {}
def page_image(svg):
    m = RX_IMG.search(svg)
    if m: y0, href = int(float(m.group(1))), m.group(2)
    else:
        m = RX_IMG1.search(svg)
        if not m: return None
        y0, href = 0, m.group(1)
    if href not in _img: _img[href] = np.array(Image.open(f'{DOC}/{href}').convert('RGB'))
    return np.ascontiguousarray(_img[href][y0:y0 + PH, :PW])
def old_mask(x, y, w, h, b64):
    a = np.array(Image.open(io.BytesIO(base64.b64decode(b64))).convert('L'))
    m = np.zeros((PH, PW), np.uint8)
    X0, Y0, X1, Y1 = [int(round(v * S)) for v in (x, y, x + w, y + h)]
    X0c, Y0c, X1c, Y1c = max(X0, 0), max(Y0, 0), min(X1, PW), min(Y1, PH)
    if X1c - X0c < 2 or Y1c - Y0c < 2: return m
    r = cv2.resize(a, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR)
    m[Y0c:Y1c, X0c:X1c] = (r[Y0c - Y0:Y1c - Y0, X0c - X0:X1c - X0] > 127)
    return m
def interior_points(m, k=4):
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5); pts = []
    for _ in range(k):
        y, x = np.unravel_index(np.argmax(d), d.shape)
        if d[y, x] < 2: break
        pts.append((x, y)); cv2.circle(d, (int(x), int(y)), int(max(6, d[y, x] * 1.5)), 0, -1)
    return pts
def recut(P, m):
    n, lb, st, _ = cv2.connectedComponentsWithStats(m); out = np.zeros_like(m)
    if n < 2: return out
    big = st[1:, 4].max()
    for j in range(1, n):
        if st[j, 4] < 0.03 * big or st[j, 4] < 30: continue
        part = (lb == j).astype(np.uint8); x, y, w, h = st[j, :4]
        pts = interior_points(part)
        ms, sc, _ = P.predict(point_coords=np.array(pts, float) if pts else None, point_labels=np.ones(len(pts)) if pts else None,
                              box=np.array([x, y, x + w, y + h], float), multimask_output=True)
        ious = [((c & part).sum() / max((c | part).sum(), 1)) for c in ms.astype(np.uint8)]
        out |= ms[int(np.argmax(ious))].astype(np.uint8)
    return out
def main(ids):
    files = sorted(glob.glob(f'{DOC}/photos/*.js')); res = []; seen = set(); P = predictor()
    for f in files:
        sid = os.path.basename(f).split('.')[0]
        if ids and sid not in ids: continue
        txt = open(f, encoding='utf8').read()
        for pm in RX_PAGE.finditer(txt):
            pid, idx, svg = pm.group(1), int(pm.group(2)), pm.group(3)
            masks = {m.group(1): m.groups()[1:] for m in RX_MASK.finditer(svg)}
            grps = [(g.group(1), g.group(2)) for g in RX_GRP.finditer(svg)]
            if not grps: continue
            key0 = hash(tuple(masks[g[1]][4][:200] for g in grps if g[1] in masks))
            if key0 in seen: continue          # retellings reuse the old book's regions
            seen.add(key0)
            img = page_image(svg)
            if img is None: continue
            P.set_image(img)
            for i, (keys, mid) in enumerate(grps):
                if mid not in masks: continue
                x, y, w, h, b64 = masks[mid]; om = old_mask(float(x), float(y), float(w), float(h), b64)
                if om.sum() < 150: continue
                nm = recut(P, om); iou = float((om & nm).sum() / max((om | nm).sum(), 1))
                res.append(dict(sid=sid, page=idx, keys=keys, i=i, iou=round(iou, 3), area=int(om.sum())))
                np.savez_compressed(f'{WORK}/masks/{sid}_{idx}__{i}.npz', old=om, new=nm)
            print(sid, idx, len(grps), flush=True)
    json.dump(res, open(f'{WORK}/audit.json', 'w'), indent=0)
    print('regions', len(res))
if __name__ == '__main__': main(sys.argv[1:])
