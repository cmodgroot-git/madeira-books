#!/usr/bin/env python3
"""Build the «Na Vida Real» shelf (book id 'vida', real:1) into docs/ from the rendered documents.
  python3 tools/vida/render.py      # docs.html -> /home/claude/work/vida/bvp*.png + boxes.json
  python3 tools/vida/build.py       # images, regions, photos js, STORIES/GLOSS/cover/shelf/questions in index.html
Idempotent for the reader patches; re-running replaces the book's photos file, pages and glosses."""
import os, sys, json, re, hashlib, io
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); DOC = os.path.join(ROOT, 'docs')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'b22')); os.environ.setdefault('WORK', '/home/claude/work/b22'); import hlmask
W = '/home/claude/work/vida'
P = json.load(open(f'{HERE}/pages.json', encoding='utf8')); G = json.load(open(f'{HERE}/gloss.json', encoding='utf8'))
B = json.load(open(f'{W}/boxes.json')); h10 = lambda b: hashlib.sha1(b).hexdigest()[:10]
RX = re.compile(r'\[([^|\]]+)\|([^\]]+)\]')
s = open(f'{DOC}/index.html', encoding='utf8').read()
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:80], s.count(old)); s = s.replace(old, new)

# images + regions -> photos js
os.makedirs(f'{ROOT}/books/vida/art', exist_ok=True)
sx, sy = 465.8 / 1600, 260 / 898; entries = []
for i in range(len(P)):
    im = Image.open(f'{W}/bvp{i+1}.png').convert('RGB'); im.save(f'{ROOT}/books/vida/art/bvp{i+1}.jpg', quality=92)
    im.resize((1200, 674), Image.LANCZOS).save(f'{DOC}/img/bvp{i+1}.jpg', quality=86, optimize=True)
    keys = [k for _, k in RX.findall(P[i])]; seen = []; defs = []; groups = []; p = f'vida{i}'
    for k in keys:
        if k in seen: continue
        seen.append(k); rects = B[str(i)].get(k)
        if not rects: print('no box', i, k); continue
        m = np.zeros((898, 1600), np.uint8)
        for x, y, w, h in rects:
            cv2.rectangle(m, (int(x - 8), int(y - 4)), (int(x + w + 8), int(y + h + 4)), 1, -1)
        b64, (x0, y0, x1, y1), (bx0, by0, bx1, by1) = hlmask.mask_png(m)
        X, Y, Wd, Ht = x0 * sx, y0 * sy, (x1 - x0) * sx, (y1 - y0) * sy; mid = f'{p}m{len(defs)}'
        defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}"><image href="data:image/png;base64,{b64}" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" preserveAspectRatio="none"/></mask>')
        groups.append("${o('" + k + "',`<use href=\"#" + p + "ph\" mask=\"url(#" + mid + f")\"/><rect class=\"bb\" x=\"{bx0*sx:.1f}\" y=\"{by0*sy:.1f}\" width=\"{(bx1-bx0)*sx:.1f}\" height=\"{(by1-by0)*sy:.1f}\" fill=\"none\"/>`)}}")
    svg = (f'<defs>{"".join(defs)}</defs><image id="{p}ph" href="img/bvp{i+1}.jpg" x="0" y="0" width="465.8" height="260" preserveAspectRatio="none"/>'
           f'<rect class="dimmer" x="0" y="0" width="465.8" height="260" fill="#1B1512"/>' + ''.join(groups))
    entries.append(f"'vida:{i}':{{w:465.8,svg:()=>`{svg}`}}")
js = ('__PHB(function(){return {' + ','.join(entries) + '}});').encode('utf8')
for f in os.listdir(f'{DOC}/photos'):
    if f.startswith('vida.'): os.remove(f'{DOC}/photos/{f}')
pjs = f'photos/vida.{h10(js)}.js'; open(f'{DOC}/{pjs}', 'wb').write(js)
# cover
b = io.BytesIO(); Image.open(f'{W}/bvp1.png').convert('RGB').resize((720, 404), Image.LANCZOS).save(b, 'WEBP', quality=80, method=6)
for f in os.listdir(f'{DOC}/img/c'):
    if f.startswith('vida.'): os.remove(f'{DOC}/img/c/{f}')
cov = f'img/c/vida.{h10(b.getvalue())}.webp'; open(f'{DOC}/{cov}', 'wb').write(b.getvalue())

# page thumbnails strip (192x108 each)
st = Image.new('RGB', (192 * len(P), 108))
for i in range(len(P)): st.paste(Image.open(f'{W}/bvp{i+1}.png').convert('RGB').resize((192, 108), Image.LANCZOS), (192 * i, 0))
b = io.BytesIO(); st.save(b, 'WEBP', quality=80, method=6)
for f in os.listdir(f'{DOC}/img/t/book'):
    if f.startswith('vida.'): os.remove(f'{DOC}/img/t/book/{f}')
thb = f'img/t/book/vida.{h10(b.getvalue())}.webp'; open(f'{DOC}/{thb}', 'wb').write(b.getvalue())
s = re.sub(r'"vida":"img/t/book/vida\.[0-9a-f]+\.webp",', '', s)
once('"thumbs":{', '"thumbs":{"vida":"' + thb + '",')

# ---- index.html: data (replaced on every run)
pages = 'const pagesV=[\n' + ',\n'.join(json.dumps(p, ensure_ascii=False) for p in P) + '\n];'
if 'const pagesV=[' in s: s = re.sub(r'const pagesV=\[\n.*?\n\];', lambda m: pages, s, count=1, flags=re.S)
else: once('const pages1=[', pages + '\n\nconst pages1=[')
if "{id:'vida'," not in s:
    i = s.index('const STORIES=['); j = s.index('\n];', i)
    s = s[:j] + ("" if s[:j].rstrip().endswith(',') else ",") + "\n  {id:'vida',title:'Na Vida Real',real:1,cams:[],scenes:pagesV.map(()=>()=>''),pages:pagesV,cover:0}" + s[j:]
s = re.sub(r'"vida": "photos/vida\.[0-9a-f]+\.js", ', '', s)
once('const PHOTOS={},PHF={', 'const PHOTOS={},PHF={"vida": "' + pjs + '", ')
s = re.sub(r",vida:'img/c/vida\.[0-9a-f]+\.webp'", '', s)
once('const COVER_IMG={', "const COVER_IMG={vida:'" + cov + "',")
gl = ','.join(json.dumps(k, ensure_ascii=False) + ':' + json.dumps(v, ensure_ascii=False) for k, v in G.items())
for k in G: s = re.sub(r'(const GLOSS=\{)' + re.escape(json.dumps(k, ensure_ascii=False)) + r':\[[^\]]*\],', r'\1', s)
once('const GLOSS={', 'const GLOSS={' + gl + ',')

# ---- reader patches (once)
MARK = '/* real-life shelf */'
if MARK not in s:
    once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + '\n.shelfh.real h2{color:var(--accent)}\n')
    once("const NUM=i=>STORIES[i].again?STORIES[i].again+'b':STORIES.slice(0,i+1).filter(s=>!s.again).length;",
         "const NUM=i=>STORIES[i].real?'V'+STORIES[i].real:STORIES[i].again?STORIES[i].again+'b':STORIES.slice(0,i+1).filter(s=>!s.again&&!s.real).length;")
    REAL = {'en': 'Real Portuguese from daily life in Funchal: a menu, a timetable, messages, a notice, a receipt, the news.',
            'de': 'Echtes Portugiesisch aus dem Alltag in Funchal: Speisekarte, Fahrplan, Nachrichten, ein Aushang, ein Kassenbon, die Zeitung.',
            'fr': 'Du vrai portugais de la vie quotidienne à Funchal : une carte, un horaire, des messages, un avis, un ticket, les nouvelles.',
            'es': 'Portugués real de la vida diaria en Funchal: una carta, un horario, mensajes, un aviso, un tique, las noticias.',
            'nl': 'Echt Portugees uit het dagelijks leven in Funchal: een menukaart, een dienstregeling, berichten, een mededeling, een kassabon, het nieuws.',
            'pl': 'Prawdziwy portugalski z codziennego życia w Funchal: menu, rozkład jazdy, wiadomości, ogłoszenie, paragon, wiadomości dnia.'}
    once("const AGAIN={", "const REALT=" + json.dumps(REAL, ensure_ascii=False) + ";\nconst AGAIN={")
    once("$('shelf').innerHTML=ix.filter(i=>!STORIES[i].again).map(i=>card(STORIES[i],i)).join('')+`<div class=\"cover soon\">${T().soon}</div>`",
         "const real=ix.filter(i=>STORIES[i].real);\n  $('shelf').innerHTML=ix.filter(i=>!STORIES[i].again&&!STORIES[i].real).map(i=>card(STORIES[i],i)).join('')+`<div class=\"cover soon\">${T().soon}</div>`"
         "\n    +(real.length?`<div class=\"shelfh real\"><h2 lang=\"pt-PT\">Na Vida Real</h2><p>${REALT[pickLang()]||REALT.en}</p></div>`+real.map(i=>card(STORIES[i],i)).join(''):'')")
    # no recorded narration or word clip: the device voice says the word
    once("function narrWord(el){\n  if(wordClip(el.textContent))return true;\n  const T=NARR[narrKey()];if(!T)return false;",
         "function narrWord(el){\n  if(wordClip(el.textContent))return true;\n  const T=NARR[narrKey()];if(!T){if(typeof sayPT==='function')sayPT(el.textContent);return false}")
    once("function clipPlay(s,p,k){\n  if(wordClip(label[k]))return;\n  const T=NARR[STORIES[s].id+':'+p],idx=pageEls(STORIES[s].pages[p]).indexOf(k);\n  if(!T||idx<0||!T[idx])return;",
         "function clipPlay(s,p,k){\n  if(wordClip(label[k]))return;\n  const T=NARR[STORIES[s].id+':'+p],idx=pageEls(STORIES[s].pages[p]).indexOf(k);\n  if(!T||idx<0||!T[idx]){if(typeof sayPT==='function')sayPT(label[k]);return}")
open(f'{DOC}/index.html', 'w', encoding='utf8').write(s)
print(json.dumps(dict(publish=['index.html', pjs, cov, thb] + [f'img/bvp{i+1}.jpg' for i in range(len(P))])))
