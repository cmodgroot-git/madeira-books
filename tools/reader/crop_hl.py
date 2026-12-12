#!/usr/bin/env python3
"""Reader: the word cards, the quiz and the review show the tap-region highlight (the reader's look: rest of the
picture 20% darker, the thing x1.3 brighter with a 1.5 px grey outline) inside their cropped picture, instead of a
plain crop. Each crop is a small SVG copy of the page with its own ids and its own outline filter, fitted to the
crop's drawn size. Idempotent:  python3 tools/reader/crop_hl.py [docs/index.html]"""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
MARK = '/* highlighted crops */'
if MARK in s: print('already applied'); sys.exit(0)
def once(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:80], s.count(old)); s = s.replace(old, new)
CSS = MARK + """
.crop{position:relative;overflow:hidden}
.crop svg.cropsvg{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none}
.crop svg.cropsvg .o{opacity:0}.crop svg.cropsvg .o.hl{opacity:1}
.crop svg.cropsvg .dimmer{opacity:.2}.crop svg.cropsvg:has(.gaze) .dimmer{opacity:.08}
.crop svg.cropsvg .life,.crop svg.cropsvg .scn,.crop svg.cropsvg .sc2,.crop svg.cropsvg.scB .sc1{display:none}
.crop svg.cropsvg.scB .sc2{display:inline}.crop svg.cropsvg image.ph2{opacity:0}.crop svg.cropsvg.scB image.ph2{opacity:1}
"""
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + CSS)
JS = r"""
// highlighted crops: a small copy of the page SVG, framed on the crop box, with this word's regions lit
let CROPN=0;
function cropSvg(s,p,k){try{
  const sid=STORIES[s].id,ph=PHOTOS[sid+':'+p],b=CBOX[s+':'+p+':'+k];if(!ph||!b)return'';
  const n='cr'+(++CROPN)+'_',pid=sid+p;let svg=ph.svg().replace(new RegExp('(id="|#)('+pid+')','g'),'$1'+n+'$2');
  let lit=0,inB=false;
  svg=svg.replace(/<g class="o ([^"]*)"><use href="#([^"]*)"/g,(m,c,h)=>{if(!c.split(' ').includes('k-'+k))return m;lit++;if(/ph2$/.test(h))inB=true;
    return `<g class="o ${c} hl" style="filter:url(#${n}F)"><use href="#${h}"`});
  svg=svg.replace(/<g class="o ([^"]*)"><g class="gaze/g,(m,c)=>c.split(' ').includes('k-'+k)?(lit++,`<g class="o ${c} hl" style="filter:none"><g class="gaze`):m);
  if(!lit)return'';
  const f=document.getElementById('hlLine'),flt=f?f.outerHTML.replace('id="hlLine"',`id="${n}F"`).replace('id="hlLineR"',`id="${n}R"`):'';
  return `<svg class="photo cropsvg${inB?' scB':''}" viewBox="${b.map(v=>v.toFixed(2)).join(' ')}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" data-r="${n}R"><defs>${flt}</defs>${svg}</svg>`
}catch(e){return''}}
function fitCrops(){document.querySelectorAll('svg.cropsvg').forEach(v=>{try{const r=document.getElementById(v.dataset.r),w=v.getBoundingClientRect().width;
  if(r&&w)r.setAttribute('radius',(1.5*v.viewBox.baseVal.width/w).toFixed(3))}catch(e){}})}
addEventListener('resize',()=>fitCrops());
"""
once('let stab=\'w\',quiz=null;', JS + "let stab='w',quiz=null;")
# the three places that draw a crop
once('<span class="crop" style="${w.crop}"></span><b lang="pt-PT">', '<span class="crop" style="${w.crop}">${cropSvg(w.s,w.p,w.k)}</span><b lang="pt-PT">')
once('<span class="crop" style="${w.crop}"></span><p class="shint">${t.qwhich}</p>', '<span class="crop" style="${w.crop}">${cropSvg(w.s,w.p,w.k)}</span><p class="shint">${t.qwhich}</p>')
once('${r.shown?`<span class="crop" style="${crop}"></span>', '${r.shown?`<span class="crop" style="${crop}">${cropSvg(f.s,f.p,k)}</span>')
# fit the outlines after each study render
for fn in ('function renderStudy(', 'function drawQuiz(', 'function renderReview('):
    once(fn, fn.replace('(', '_0('))
s = s.replace('function renderStudy_0(', 'function renderStudy(){const r=renderStudy_0.apply(this,arguments);requestAnimationFrame(fitCrops);return r}\nfunction renderStudy_0(', 1)
s = s.replace('function drawQuiz_0(', 'function drawQuiz(){const r=drawQuiz_0.apply(this,arguments);requestAnimationFrame(fitCrops);return r}\nfunction drawQuiz_0(', 1)
s = s.replace('function renderReview_0(', 'function renderReview(){const r=renderReview_0.apply(this,arguments);requestAnimationFrame(fitCrops);return r}\nfunction renderReview_0(', 1)
open(HTML, 'w', encoding='utf8').write(s); print('applied')
