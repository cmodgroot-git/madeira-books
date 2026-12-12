#!/usr/bin/env python3
"""Replace one word's tap region on a published page with a new mask (e.g. a fresh MobileSAM cut).
  replace_region.py <sid> <page 0-based> <key> <regions.pkl> [<sid2> ...]
regions.pkl = [(key, uint8 mask 898x1600)] (tools/twopic/cut.py). Extra sids get the same replacement on the same page
(retellings copy the old book's regions). Renames each photos file by hash and updates PHF; prints the publish plan."""
import sys, os, re, json, glob, hashlib, pickle
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); DOC = os.path.join(ROOT, 'docs')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'b22')); os.environ.setdefault('WORK', '/home/claude/work/b22'); import hlmask
sid0, page, key, pkl, *more = sys.argv[1:]; page = int(page)
mask = dict(pickle.load(open(pkl, 'rb')))[key]
b64, (x0, y0, x1, y1), (bx0, by0, bx1, by1) = hlmask.mask_png(mask); sx, sy = 465.8 / 1600, 260 / 898
X, Y, Wd, Ht = x0 * sx, y0 * sy, (x1 - x0) * sx, (y1 - y0) * sy
H = open(f'{DOC}/index.html', encoding='utf8').read(); i = H.index('PHF=') + 4; PHF, e = json.JSONDecoder().raw_decode(H, i)
pub, ret = ['index.html'], []
for sid in [sid0] + more:
    rel = PHF[sid]; s = open(f'{DOC}/{rel}', encoding='utf8').read()
    a = s.index(f"'{sid}:{page}':"); b = s.find(f"'{sid}:{page+1}':", a); b = len(s) if b < 0 else b; P = s[a:b]
    g = re.search(r"\$\{o\('(?:[^']* )?%s(?: [^']*)?',`<use href=\"#([^\"]+)\" mask=\"url\(#([^)]+)\)\"/><rect class=\"bb\" x=\"[\d.]+\" y=\"[\d.]+\" width=\"[\d.]+\" height=\"[\d.]+\"" % re.escape(key), P)
    assert g, (sid, page, key); mid = g.group(2)
    P = P.replace(g.group(0), g.group(0).split('<rect')[0] + f'<rect class="bb" x="{bx0*sx:.1f}" y="{by0*sy:.1f}" width="{(bx1-bx0)*sx:.1f}" height="{(by1-by0)*sy:.1f}"')
    P, n = re.subn(r'<mask id="%s" maskUnits="userSpaceOnUse" x="[\d.\-]+" y="[\d.\-]+" width="[\d.]+" height="[\d.]+"><image href="data:image/png;base64,[^"]+" x="[\d.\-]+" y="[\d.\-]+" width="[\d.]+" height="[\d.]+"' % re.escape(mid),
                   lambda _: f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}"><image href="data:image/png;base64,{b64}" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}"', P, count=1)
    assert n == 1, (sid, mid)
    s = s[:a] + P + s[b:]; new = f'photos/{sid}.{hashlib.sha1(s.encode()).hexdigest()[:10]}.js'
    open(f'{DOC}/{new}', 'w', encoding='utf8').write(s); os.remove(f'{DOC}/{rel}'); PHF[sid] = new; pub.append(new); ret.append(rel)
H = H[:i] + json.dumps(PHF, ensure_ascii=False) + H[e:]; open(f'{DOC}/index.html', 'w', encoding='utf8').write(H)
print(json.dumps(dict(publish=pub, retire=ret)))
