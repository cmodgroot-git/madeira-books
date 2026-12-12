#!/usr/bin/env python3
"""Give an existing library page a second picture, working on the published files (no book rebuild).

  python3 tools/reader/add_scene.py before <sid> <page 1-based> <master.jpg> "<start text>"
      The NEW picture is shown first; the page's current picture (with its regions and life layer)
      takes over when the read-along reaches <start text>. The new picture is laid over the old one
      as <image class="ph1"> and fades out (good for reveals: fog lifting, a door opening).
  python3 tools/reader/add_scene.py after <sid> <page> <master.jpg> "<start text>" [regions.pkl]
      The current picture comes first; the NEW picture (<image class="ph2">) takes over at <start text>.
      Optional regions.pkl = [(keys, uint8 mask 898x1600)] for words in the second part (cut with hlmask).

Writes docs/img/<name>.jpg (1200x674), rewrites the book's photos file (new hash name, index.html updated)
and prints the files to publish / retire. Needs tools/reader/scenes.py applied (the 'ph1' CSS is added here).
"""
import sys, os, re, json, glob, hashlib, pickle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'b22'))
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); DOC = f'{ROOT}/docs'
mode, sid, page, master, start = sys.argv[1:6]; page = int(page); i = page - 1
pkl = sys.argv[6] if len(sys.argv) > 6 else None
html = open(f'{DOC}/index.html', encoding='utf8').read()

# reader CSS for the overlay variant (idempotent)
MARK = '/* two-picture pages: first picture overlaid */'
if MARK not in html:
    css = MARK + '\n.pic svg image.ph1{opacity:1;transition:opacity 1.6s ease}\n.pic svg.scB image.ph1{opacity:0}\n'
    assert html.count('.pic svg.scB .sc2{display:inline}') == 1
    html = html.replace('.pic svg.scB .sc2{display:inline}', '.pic svg.scB .sc2{display:inline}\n' + css)
    # study crops: on an overlay page every region belongs to the second (revealed) picture
    o1 = '.crop svg.cropsvg.scB image.ph2{opacity:1}'; assert html.count(o1) == 1
    html = html.replace(o1, o1 + '\n.crop svg.cropsvg.scB image.ph1{opacity:0}')
    o2 = "  if(!lit)return'';\n  const f=document.getElementById('hlLine')"; assert html.count(o2) == 1
    html = html.replace(o2, "  if(!lit)return'';if(/class=\"ph1\"/.test(svg)&&!inA1)inB=true;\n  const f=document.getElementById('hlLine')")
    o3 = "let lit=0,inB=false;"; assert html.count(o3) == 1; html = html.replace(o3, "let lit=0,inB=false,inA1=false;")
    o4 = "if(/ph2$/.test(h))inB=true;"; assert html.count(o4) == 1; html = html.replace(o4, o4 + "if(/ph1$/.test(h))inA1=true;")

# character index of <start text> in the page's plain text (tags [word|key] -> word)
STORY = re.search(r"\{id:'%s',[^\n]*?pages:(pages\w+)" % re.escape(sid), html).group(1)
k = html.index(f'const {STORY}=['); arr = json.loads(html[k + len(f'const {STORY}='):html.index('\n];', k) + 2])
plain = re.sub(r'\[([^|\]]+)\|[^\]]+\]', r'\1', arr[i]); at = plain.index(start)

name = os.path.splitext(os.path.basename(master))[0]
Image.open(master).convert('RGB').resize((1200, 674), Image.LANCZOS).save(f'{DOC}/img/{name}.jpg', quality=86, optimize=True)

f = glob.glob(f'{DOC}/photos/{sid}.*.js'); assert len(f) == 1; f = f[0]; s = open(f, encoding='utf8').read()
a = s.index(f"'{sid}:{i}':"); b = s.find(f"'{sid}:{i+1}':", a); b = len(s) if b < 0 else b
P = s[a:b]; assert 'class="scn"' not in P, 'page already has two pictures'
p = f'{sid}{i}'
dots = (f'<g class="scn" data-at="{at}"><circle class="d1" cx="227.4" cy="252.5" r="3.2"/>'
        f'<circle class="d2" cx="238.4" cy="252.5" r="3.2"/></g>')
end = P.rindex('`}')
di = P.index('<rect class="dimmer"'); dj = P.index('/>', di) + 2
def cut_regions(ph, tag):
    import hlmask
    sx, sy = 465.8 / 1600, 260 / 898; defs, g = [], []
    for j, (keys, mk) in enumerate(pickle.load(open(pkl, 'rb'))):
        b64, (x0, y0, x1, y1), (bx0, by0, bx1, by1) = hlmask.mask_png(mk)
        X, Y, Wd, Ht = x0 * sx, y0 * sy, (x1 - x0) * sx, (y1 - y0) * sy; mid = f'{p}m{tag}{j}'
        defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}"><image href="data:image/png;base64,{b64}" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" preserveAspectRatio="none"/></mask>')
        g.append("${o('" + keys + "',`<use href=\"#" + ph + "\" mask=\"url(#" + mid + f")\"/><rect class=\"bb\" x=\"{bx0*sx:.1f}\" y=\"{by0*sy:.1f}\" width=\"{(bx1-bx0)*sx:.1f}\" height=\"{(by1-by0)*sy:.1f}\" fill=\"none\"/>`)}}")
    return defs, g
if mode == 'before':
    g1 = []
    if pkl:
        defs, g1 = cut_regions(f'{p}ph1', 'a'); P = P.replace('</defs>', ''.join(defs) + '</defs>', 1)
        di = P.index('<rect class="dimmer"'); dj = P.index('/>', di) + 2; end = P.rindex('`}')
    # overlay after the base picture (nested <svg id=ph> or <image id=ph>)
    m = re.search(r'<svg id="%sph"[^>]*>.*?</svg>|<image id="%sph"[^>]*/>' % (p, p), P, re.S)
    ov = f'<image class="ph1" id="{p}ph1" href="img/{name}.jpg" x="0" y="0" width="465.8" height="260" preserveAspectRatio="none"/>'
    life_a, life_b = m.end(), di
    P = (P[:m.end()] + ov + '<g class="sc2">' + P[life_a:life_b] + '</g>' + P[di:dj]
         + '<g class="sc1">' + ''.join(g1) + '</g><g class="sc2">' + P[dj:end] + '</g>' + dots + P[end:])
else:
    g2 = []
    if pkl:
        import hlmask
        sx, sy = 465.8 / 1600, 260 / 898; defs = []
        for j, (keys, mk) in enumerate(pickle.load(open(pkl, 'rb'))):
            b64, (x0, y0, x1, y1), (bx0, by0, bx1, by1) = hlmask.mask_png(mk)
            X, Y, Wd, Ht = x0 * sx, y0 * sy, (x1 - x0) * sx, (y1 - y0) * sy; mid = f'{p}mb{j}'
            defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}"><image href="data:image/png;base64,{b64}" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" preserveAspectRatio="none"/></mask>')
            g2.append("${o('" + keys + "',`<use href=\"#" + p + "ph2\" mask=\"url(#" + mid + f")\"/><rect class=\"bb\" x=\"{bx0*sx:.1f}\" y=\"{by0*sy:.1f}\" width=\"{(bx1-bx0)*sx:.1f}\" height=\"{(by1-by0)*sy:.1f}\" fill=\"none\"/>`)}}")
        P = P.replace('</defs>', ''.join(defs) + '</defs>', 1)
        di = P.index('<rect class="dimmer"'); dj = P.index('/>', di) + 2; end = P.rindex('`}')
    m = re.search(r'<svg id="%sph"[^>]*>.*?</svg>|<image id="%sph"[^>]*/>' % (p, p), P, re.S)
    im2 = f'<image class="ph2" id="{p}ph2" href="img/{name}.jpg" x="0" y="0" width="465.8" height="260" preserveAspectRatio="none"/>'
    P = (P[:m.end()] + im2 + '<g class="sc1">' + P[m.end():di] + '</g>' + P[di:dj]
         + '<g class="sc1">' + P[dj:end] + '</g><g class="sc2">' + ''.join(g2) + '</g>' + dots + P[end:])
s = s[:a] + P + s[b:]
h = hashlib.sha1(s.encode('utf8')).hexdigest()[:10]; nf = f'{DOC}/photos/{sid}.{h}.js'
open(nf, 'w', encoding='utf8').write(s); os.remove(f)
old, new = 'photos/' + os.path.basename(f), 'photos/' + os.path.basename(nf)
assert html.count(f'"{old}"') == 1; html = html.replace(f'"{old}"', f'"{new}"')
open(f'{DOC}/index.html', 'w', encoding='utf8').write(html)
print(json.dumps(dict(publish=['index.html', new, f'img/{name}.jpg'], retire=[old], at=at)))
