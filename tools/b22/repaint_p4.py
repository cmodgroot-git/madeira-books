#!/usr/bin/env python3
"""Put a repainted book 22 page 4 (Dec 10, 2026: Blender layout -> Nano Banana -> one Krea-3 pass) into the published book.
  repaint_p4.py <new_master.png>
Cuts bola / golo / cabeca with the rotoscope cutter (MobileSAM), replaces slice 3 of the packed strip, the page
thumbnail and the cover (page 4 is the cover), and the page's masks in photos/jogo and photos/graca22 (22b copies it).
Writes /tmp/p4_plan.json {publish, retire}."""
import os, re, sys, io, glob, json, base64, hashlib, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); DOC = f'{ROOT}/docs'
sys.path.insert(0, os.path.join(HERE, '..', 'hl')); from sam_backend import predictor
W, H = 1600, 898; U = 465.8 / W
src = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB)
M = cv2.resize(src, (W, H), interpolation=cv2.INTER_AREA)
Image.fromarray(M).save(f'{ROOT}/books/22-jogo/art/b22p4v2.jpg', quality=93)
P = predictor(); P.set_image(M)
def sam(box, pos, neg=(), pick='best'):
    pts = list(pos) + list(neg); lab = [1] * len(pos) + [0] * len(neg)
    ms, sc, _ = P.predict(point_coords=np.array(pts, float), point_labels=np.array(lab), box=np.array(box, float), multimask_output=True)
    k = int(np.argmax([m.sum() for m in ms])) if pick == 'big' else int(np.argmax(sc))
    m = ms[k].astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 2: m = np.isin(lb, [j for j in range(1, n) if st[j, 4] > 0.04 * st[1:, 4].max()]).astype(np.uint8)
    return m
SPEC = json.load(open(sys.argv[2]))   # {"bola": {...}, "golo": {...}, "cabeca": {...}} : box, pos, neg, pick, sub
masks = {}
for k, s in SPEC.items():
    m = sam(s['box'], s['pos'], s.get('neg', []), s.get('pick', 'best'))
    for sk in s.get('sub', []): m &= (1 - cv2.dilate(masks[sk], np.ones((5, 5), np.uint8)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); masks[k] = m
np.savez_compressed('/home/claude/work/b22/p4v2_masks.npz', **masks)
def mask_png(m):
    ys, xs = np.nonzero(m); x0, y0, x1, y1 = max(0, xs.min() - 3), max(0, ys.min() - 3), min(W, xs.max() + 4), min(H, ys.max() + 4)
    fl = cv2.GaussianBlur(m[y0:y1, x0:x1].astype(np.float32), (0, 0), 0.9)
    im = Image.fromarray((np.clip(fl, 0, 1) * 255).astype(np.uint8)).resize((max(1, (x1 - x0) // 2), max(1, (y1 - y0) // 2)), Image.LANCZOS).quantize(16).convert('L')
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return base64.b64encode(b.getvalue()).decode(), [x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U], [xs.min() * U, ys.min() * U, (xs.max() - xs.min()) * U, (ys.max() - ys.min()) * U]
if os.environ.get('CHECK'):   # preview only
    print({k: int(v.sum()) for k, v in masks.items()}); sys.exit()
h10 = lambda b: hashlib.sha1(b).hexdigest()[:10]; f1 = lambda v: f'{v:.1f}'
publish, retire = [], []; html = open(f'{DOC}/index.html', encoding='utf8').read()
def save_hashed(rel_old, data, ext):
    global html
    d, base = os.path.dirname(rel_old), os.path.basename(rel_old).split('.')[0]
    rel_new = f'{d}/{base}.{h10(data)}.{ext}'; open(f'{DOC}/{rel_new}', 'wb').write(data); os.remove(f'{DOC}/{rel_old}')
    publish.append(rel_new); retire.append(rel_old); return rel_new
# packed strip
old_strip = 'img/pages/' + os.path.basename(glob.glob(f'{DOC}/img/pages/b22.*.jpg')[0])
st = cv2.imread(f'{DOC}/{old_strip}'); st[3 * 674:4 * 674] = cv2.resize(cv2.cvtColor(M, cv2.COLOR_RGB2BGR), (1200, 674), interpolation=cv2.INTER_AREA)
ok, buf = cv2.imencode('.jpg', st, [cv2.IMWRITE_JPEG_QUALITY, 86]); new_strip = save_hashed(old_strip, buf.tobytes(), 'jpg')
# thumbnail strip (8 x 192x108) and cover (720x404)
old_t = 'img/t/book/' + os.path.basename(glob.glob(f'{DOC}/img/t/book/jogo.*.webp')[0])
t = Image.open(f'{DOC}/{old_t}').convert('RGB'); t.paste(Image.fromarray(M).resize((192, 108), Image.LANCZOS), (3 * 192, 0))
b = io.BytesIO(); t.save(b, 'WEBP', quality=80); new_t = save_hashed(old_t, b.getvalue(), 'webp')
old_c = 'img/c/' + os.path.basename(glob.glob(f'{DOC}/img/c/jogo.*.webp')[0])
b = io.BytesIO(); Image.fromarray(M).resize((720, 404), Image.LANCZOS).save(b, 'WEBP', quality=82); new_c = save_hashed(old_c, b.getvalue(), 'webp')
for o, n in ((old_t, new_t), (old_c, new_c)): html = html.replace(o, n)
# photos files: page masks + strip name
newm = {k: mask_png(v) for k, v in masks.items()}
for sid in ('jogo', 'graca22'):
    f = glob.glob(f'{DOC}/photos/{sid}.*.js')[0]; txt = open(f, encoding='utf8').read().replace(old_strip, new_strip)
    m = re.search(r"'" + sid + r":3':\{w:465\.8,svg:\(\)=>`(.*?)`\}", txt, re.S); svg = m.group(1); new = svg
    for key, (b64, mb, bb) in newm.items():
        g = re.search(r"\$\{o\('" + key + r"',`<use href=\"#[^\"]+\" mask=\"url\(#([^)]+)\)\"/><rect class=\"bb\" x=\"[\d.]+\" y=\"[\d.]+\" width=\"[\d.]+\" height=\"[\d.]+\"", new)
        mid = g.group(1); a = f'x="{f1(mb[0])}" y="{f1(mb[1])}" width="{f1(mb[2])}" height="{f1(mb[3])}"'
        new = re.sub(r'<mask id="' + re.escape(mid) + r'" maskUnits="userSpaceOnUse" [^>]*><image href="data:image/png;base64,[^"]+" [^/]*/>',
                     f'<mask id="{mid}" maskUnits="userSpaceOnUse" {a}><image href="data:image/png;base64,{b64}" {a} preserveAspectRatio="none"/>', new)
        new = re.sub(r'(mask="url\(#' + re.escape(mid) + r'\)"/><rect class="bb") x="[\d.]+" y="[\d.]+" width="[\d.]+" height="[\d.]+"',
                     lambda q: f'{q.group(1)} x="{f1(bb[0])}" y="{f1(bb[1])}" width="{f1(bb[2])}" height="{f1(bb[3])}"', new)
    txt = txt.replace(svg, new); data = txt.encode('utf8'); rel_old = 'photos/' + os.path.basename(f)
    rel_new = save_hashed(rel_old, data, 'js'); html = html.replace(f'"{rel_old}"', f'"{rel_new}"')
open(f'{DOC}/index.html', 'w', encoding='utf8').write(html)
json.dump(dict(publish=publish, retire=retire), open('/tmp/p4_plan.json', 'w'), indent=1); print(publish)
