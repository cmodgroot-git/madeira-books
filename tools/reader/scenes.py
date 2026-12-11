#!/usr/bin/env python3
"""Reader support for pages with two pictures (a scene change partway through the text), e.g. book 22 page 4a -> 4b.
A page's SVG opts in with  <g class="scn" data-at="CHAR"> ... dots ... </g>, a second picture
<image class="ph2" id="...ph2">, and its regions split into <g class="sc1"> (first picture) / <g class="sc2"> (second).
The second picture takes over when the read-along (or a tap on the text) reaches character CHAR of the page text;
tapping a highlight word that only exists in the other picture switches to it; the dots flip by hand.
Idempotent:  python3 tools/reader/scenes.py [docs/index.html]"""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
MARK = '/* two-picture pages */'
if MARK in s: print('already applied'); sys.exit(0)
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old)); s = s.replace(old, new)
CSS = MARK + """
.pic svg image.ph2{opacity:0;transition:opacity .7s ease}
.pic svg.scB image.ph2{opacity:1}
.pic svg .sc2,.pic svg.scB .sc1{display:none}
.pic svg.scB .sc2{display:inline}
.pic svg .scn circle{fill:#FFFDF8;stroke:#1B1512;stroke-width:.6;opacity:.75;cursor:pointer}
.pic svg:not(.scB) .scn .d1,.pic svg.scB .scn .d2{fill:#1B1512;opacity:.9}
@media (prefers-reduced-motion:reduce){.pic svg image.ph2{transition:none}}
"""
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + CSS)
JS = """
// two-picture pages: the second picture takes over at a set point in the text
function picSvg(){return $('pic').querySelector('svg:last-of-type')}
function sceneSet(b,svg){svg=svg||picSvg();if(!svg||!svg.querySelector('.scn'))return;svg.classList.toggle('scB',!!b)}
function sceneAt(i){const svg=picSvg();const m=svg&&svg.querySelector('.scn');if(!m)return;sceneSet(i>=+m.dataset.at,svg)}
document.addEventListener('click',e=>{
  const d=e.target.closest&&e.target.closest('.scn circle');if(d){sceneSet(d.classList.contains('d2'));return}
  const w=e.target.closest&&e.target.closest('#text [data-s]');if(w)sceneAt(+w.dataset.s)},true);
"""
once('function readMark(tok,i){', JS + 'function readMark(tok,i){')
# narration: follow the read-along
once("el.classList.add('say-on');readLast=el;", "el.classList.add('say-on');readLast=el;sceneAt(+el.dataset.s);")
# a highlight word that is only in the other picture switches to it
once("  const els=svg.querySelectorAll('.k-'+k);\n  actClear(svg);",
     "  let els=svg.querySelectorAll('.k-'+k);\n  if(svg.querySelector('.scn')&&els.length){const inB=[...els].some(e=>e.closest('.sc2')),inA=[...els].some(e=>e.closest('.sc1')||!e.closest('.sc2'));"
     "const b=svg.classList.contains('scB');if(b&&!inB&&inA)sceneSet(false,svg);else if(!b&&inB&&!inA)sceneSet(true,svg);"
     "els=[...els].filter(e=>svg.classList.contains('scB')?!e.closest('.sc1'):!e.closest('.sc2'))}\n  actClear(svg);")
# study crops: a region drawn on the second picture is cut from the second picture
once("""  for(const m of svg.matchAll(/<g class="o ([^"]*)"><use[^>]*\\/><rect class="bb" x="([\\d.]+)" y="([\\d.]+)" width="([\\d.]+)" height="([\\d.]+)"/g)){
    if(!m[1].split(' ').includes('k-'+k))continue;""",
"""  const im2=(svg.match(/class="ph2" id="[^"]*" href="([^"]+)"/)||[])[1];
  for(const m of svg.matchAll(/<g class="o ([^"]*)"><use href="#[^"]*?(ph2)?"[^>]*\\/><rect class="bb" x="([\\d.]+)" y="([\\d.]+)" width="([\\d.]+)" height="([\\d.]+)"/g)){
    if(!m[1].split(' ').includes('k-'+k))continue;if(m[2]&&im2){if(x1<x0)im=im2;else if(im!==im2)continue}m.splice(2,1);""")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
