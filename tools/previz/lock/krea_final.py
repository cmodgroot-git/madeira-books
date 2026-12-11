"""Krea final pass for a page whose framing was approved in Flow: one krea-3 request that keeps the approved picture's
composition exactly and only brings the faces, hair and clothes in line with the character sheet and the book's style.
Prints the request JSON (give it to Krea generate_image, model krea/krea-3, about 130 units).
  python3 krea_final.py <book N> <approved_flow_image_url> "<names on the page, from the sheet: Rita,Ana,João,...>" \
          "<what happens on the page, one or two sentences>" [extra refs: landlady,mum,...]
Uses the book's own prompts module (tools/b<N>/prompts<N>.py: S style text, faces(), the people's descriptions, mk()).
After it comes back: run drift.py against the page's id map; at most two paid attempts, then stop and ask."""
import sys, os, json, unicodedata
def _f(s): return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()   # João -> joao
N, url, names, action = sys.argv[1], sys.argv[2], [n.strip() for n in sys.argv[3].split(',') if n.strip()], sys.argv[4]
extra = sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else []
here = os.path.dirname(os.path.abspath(__file__)); tb = os.path.join(here, '..', '..', f'b{N}')
src = open(os.path.join(tb, f'prompts{N}.py')).read().split("P['p1']")[0]
g = {'__file__': os.path.join(tb, f'prompts{N}.py')}; exec(src, g)
g['R']['approved'] = url
refs = ['b1p7', 'sheet'] + extra + ['approved']
k = len(refs)
ordinal = {3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth'}[k]
scene = (f"Repaint the {ordinal} image as the finished page. Keep its exact composition, camera, every person's position, size, pose "
         f"and gesture, every object and the whole background (buildings, hill, cliff, sea, fence) exactly where they are; do not "
         f"move, add, remove or re-pose anything. Only bring the faces, hair and clothes in line with the descriptions and the "
         f"character sheet, and the drawing in line with the first image's style. {action}")
people = [g[v] for v in ('RITA22', 'ANA', 'JOAO', 'TIAGO', 'BRUNO', 'LADY') if v in g and any(
          _f(n).startswith(_f(v)[:3]) or (v == 'LADY' and _f(n).startswith('dona')) for n in names)]
sheet_names = [n for n in names if n in g.get('ROWS', {})]
extra_txt = g.get('LADYX', '') if 'landlady' in extra else ''
d = g['mk'](scene, refs, people, sheet_names, extra=extra_txt, old=True, neg=", dog, corgi" if 'dog' not in sheet_names else "")
print(json.dumps(d, ensure_ascii=False, indent=1))
