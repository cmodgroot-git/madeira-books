#!/usr/bin/env python3
"""Two-picture pages load and switch cleanly (Dec 2026). Idempotent.
1. The extra picture (img/bNpMa.jpg / bNpMb.jpg) is fetched when its book opens; while the picture shown first is not
   decoded yet, the page holds on the paper colour instead of flashing the other picture.
2. Switching pictures is a quick soft dip to the paper colour (0.7 s, swap at the middle) instead of a slow cross-dissolve
   that showed both moments ghosted together."""
import sys, os, glob, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', '..', 'docs')
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DOCS, 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/* scene switch */'
imgs = {}
for f in sorted(glob.glob(os.path.join(DOCS, 'img', 'b*p*[ab].jpg'))):
    n = os.path.basename(f); m = re.match(r'b(\d+)p\d+[ab]\.jpg$', n)
    if m: imgs.setdefault(m.group(1), []).append('img/' + n)
data = 'const SCENEIMG=' + json.dumps(imgs, separators=(',', ':')) + ';'
if MARK in s:
    s = re.sub(r'const SCENEIMG=.*?;', lambda m: data, s, count=1)
    open(HTML, 'w', encoding='utf8').write(s); print('scene images refreshed'); sys.exit(0)
def once(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
html .pic svg image.ph1,html .pic svg image.ph2{transition:opacity 0s linear .3s}
html .pic svg .scdip{fill:var(--bg);opacity:0;pointer-events:none}
html .pic svg .scdip.go{animation:scdip .7s ease-in-out}
@keyframes scdip{0%{opacity:0}40%,55%{opacity:1}100%{opacity:0}}
html .pic svg.phwait>svg,html .pic svg.phwait>image,html .pic svg.phwait .life{visibility:hidden}
@media (prefers-reduced-motion:reduce){html .pic svg image.ph1,html .pic svg image.ph2{transition:none}html .pic svg .scdip.go{animation:none}}
""")
once("function sceneSet(b,svg){svg=svg||picSvg();if(!svg||!svg.querySelector('.scn'))return;svg.classList.toggle('scB',!!b)}",
     data + """
const SCLOADED={};function scenePre(src){if(!SCLOADED[src]){const im=new Image();im.src=src;SCLOADED[src]=(im.decode?im.decode():Promise.resolve()).catch(()=>{})}return SCLOADED[src]}
function scenePreBook(s){(SCENEIMG[String(s+1)]||[]).forEach(scenePre)}
function sceneWait(svg){const im=svg&&svg.querySelector(':scope>image.ph1');if(!im||svg.classList.contains('scB'))return;const src=im.getAttribute('href');
  if(!src||/^data:/.test(src))return;let done=false;const p=scenePre(src);const t=setTimeout(()=>{if(!done)svg.classList.add('phwait')},30);
  p.then(()=>{done=true;clearTimeout(t);svg.classList.remove('phwait')})}
function sceneSet(b,svg){svg=svg||picSvg();if(!svg||!svg.querySelector('.scn'))return;if(svg.classList.contains('scB')===!!b)return;
  let d=svg.querySelector(':scope>rect.scdip');if(!d){d=document.createElementNS('http://www.w3.org/2000/svg','rect');d.setAttribute('class','scdip');
    const vb=svg.viewBox.baseVal;d.setAttribute('x',vb.x);d.setAttribute('y',vb.y);d.setAttribute('width',vb.width);d.setAttribute('height',vb.height);svg.appendChild(d)}
  else svg.appendChild(d);d.classList.remove('go');void d.getBBox();d.classList.add('go');svg.classList.toggle('scB',!!b)}
(function(){const pic=document.getElementById('pic');if(!pic||!window.MutationObserver)return;
  new MutationObserver(()=>{const svg=picSvg();if(svg&&!svg.dataset.scw){svg.dataset.scw=1;sceneWait(svg);if(typeof si==='number')scenePreBook(si)}}).observe(pic,{childList:true})})();""")
open(HTML, 'w', encoding='utf8').write(s); print('applied', imgs)
