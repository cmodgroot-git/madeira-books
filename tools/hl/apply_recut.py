#!/usr/bin/env python3
"""Replace chosen published tap regions with their rotoscope-cutter (MobileSAM) re-cuts.
  apply_recut.py <audit_dir>   uses audit.json/flags.json/decisions.json + masks/*.npz from audit.py
decisions.json: {"new":[flag indices: use the re-cut as is], "check":[...], "fixed":[flag indices: re-cut after hole filling]}
Every photos/*.js that holds the old mask (retellings copy their old book's regions) gets the new one; changed files
are renamed by content hash and PHF in index.html is updated. Writes <audit_dir>/plan.json {publish:[...], retire:[...]}."""
import os, re, sys, json, glob, base64, io, hashlib, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); DOC = f'{ROOT}/docs'
sys.path.insert(0, HERE); import audit as A
AD = sys.argv[1]; W, H = 1600, 898; U = 465.8 / W
flags = json.load(open(f'{AD}/flags.json')); dec = json.load(open(f'{AD}/decisions.json'))
def clean(m):
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = st[1:, 4].max(); m = np.isin(lb, [j for j in range(1, n) if st[j, 4] >= 0.04 * big]).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); f = np.zeros_like(m); cv2.drawContours(f, cs, -1, 1, -1); return f
def mask_png(m, soft=False):   # same format as the book builders (tools/b22/hlmask.py); soft: m is 0..1 alpha already feathered
    ys, xs = np.nonzero(m > (0.02 if soft else 0)); x0, y0, x1, y1 = max(0, xs.min() - 3), max(0, ys.min() - 3), min(W, xs.max() + 4), min(H, ys.max() + 4)
    fl = m[y0:y1, x0:x1].astype(np.float32) if soft else cv2.GaussianBlur(m[y0:y1, x0:x1].astype(np.float32), (0, 0), 0.9)
    im = Image.fromarray((np.clip(fl, 0, 1) * 255).astype(np.uint8)).resize((max(1, (x1 - x0) // 2), max(1, (y1 - y0) // 2)), Image.LANCZOS).quantize(16).convert('L')
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return base64.b64encode(b.getvalue()).decode(), (x0, y0, x1, y1), (xs.min(), ys.min(), xs.max(), ys.max())
f2 = lambda v: f'{v:.1f}'
# old mask data per (sid,page,i) from the current files
old = {}
for f in glob.glob(f'{DOC}/photos/*.js'):
    txt = open(f, encoding='utf8').read()
    for pm in A.RX_PAGE.finditer(txt):
        svg = pm.group(3); masks = {m.group(1): m.group(6) for m in A.RX_MASK.finditer(svg)}
        for i, (keys, mid) in enumerate((g.group(1), g.group(2)) for g in A.RX_GRP.finditer(svg)):
            if mid in masks: old[(pm.group(1), int(pm.group(2)), i)] = masks[mid]
repl = {}   # old b64 -> (new b64, mask box units, bb units)
P2 = os.path.join(AD, 'p2')   # second pass: {"recut2":[...], "soft":[...]} in decisions.json, masks p2/<k>.npz
for k in dec.get('recut2', []) + dec.get('soft', []):
    r = flags[k]; d = np.load(f"{P2}/{k}.npz"); soft = k in dec.get('soft', [])
    if soft:
        m = cv2.resize(d['soft'].astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LINEAR)
    else:
        m = (cv2.resize(d['recut'].astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) > 0.5).astype(np.uint8)
    b64, (x0, y0, x1, y1), (bx0, by0, bx1, by1) = mask_png(m, soft)
    repl[old[(r['sid'], r['page'], r['i'])]] = (b64, [x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U], [bx0 * U, by0 * U, (bx1 - bx0) * U, (by1 - by0) * U])
for k in ([] if dec.get('pass2_only') else dec['new'] + dec.get('fixed', [])):
    r = flags[k]; d = np.load(f"{AD}/masks/{r['sid']}_{r['page']}__{r['i']}.npz"); m = d['new']
    if k in dec.get('fixed', []): m = clean(m)
    m = (cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) > 0.5).astype(np.uint8)
    b64, (x0, y0, x1, y1), (bx0, by0, bx1, by1) = mask_png(m)
    repl[old[(r['sid'], r['page'], r['i'])]] = (b64, [x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U], [bx0 * U, by0 * U, (bx1 - bx0) * U, (by1 - by0) * U])
RXM = re.compile(r'<mask id="([^"]+)" maskUnits="userSpaceOnUse" x="[\d.\-]+" y="[\d.\-]+" width="[\d.]+" height="[\d.]+"><image href="data:image/png;base64,([^"]+)" x="[\d.\-]+" y="[\d.\-]+" width="[\d.]+" height="[\d.]+"')
html = open(f'{DOC}/index.html', encoding='utf8').read(); publish, retire, count = [], [], 0
for f in sorted(glob.glob(f'{DOC}/photos/*.js')):
    txt = open(f, encoding='utf8').read(); ids = {}
    def sub(m):
        global count
        if m.group(2) not in repl: return m.group(0)
        b64, mb, bb = repl[m.group(2)]; ids[m.group(1)] = bb; count += 1
        a = f'x="{f2(mb[0])}" y="{f2(mb[1])}" width="{f2(mb[2])}" height="{f2(mb[3])}"'
        return f'<mask id="{m.group(1)}" maskUnits="userSpaceOnUse" {a}><image href="data:image/png;base64,{b64}" {a}'
    new = RXM.sub(sub, txt)
    for mid, bb in ids.items():
        new = re.sub(r'(mask="url\(#' + re.escape(mid) + r'\)"/><rect class="bb") x="[\d.\-]+" y="[\d.\-]+" width="[\d.]+" height="[\d.]+"',
                     lambda m: f'{m.group(1)} x="{f2(bb[0])}" y="{f2(bb[1])}" width="{f2(bb[2])}" height="{f2(bb[3])}"', new)
    if new == txt: continue
    sid = os.path.basename(f).split('.')[0]; h = hashlib.sha1(new.encode('utf8')).hexdigest()[:10]
    nf = f'{DOC}/photos/{sid}.{h}.js'; open(nf, 'w', encoding='utf8').write(new); os.remove(f)
    oldrel, newrel = 'photos/' + os.path.basename(f), 'photos/' + os.path.basename(nf)
    assert html.count(f'"{oldrel}"') == 1, oldrel; html = html.replace(f'"{oldrel}"', f'"{newrel}"')
    publish.append(newrel); retire.append(oldrel)
open(f'{DOC}/index.html', 'w', encoding='utf8').write(html)
json.dump(dict(publish=publish, retire=retire), open(f'{AD}/plan.json', 'w'), indent=1)
print('regions replaced (incl. copies):', count, 'files:', len(publish))
