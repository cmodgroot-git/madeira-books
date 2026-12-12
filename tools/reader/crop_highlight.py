#!/usr/bin/env python3
"""Words / Quiz / Story crops show the cut-out highlight clearly: stronger dim around it, the soft edge and warm halo
sized for the crop (own filter ids per crop), and a small swell of the cut-out when a word card is tapped. Idempotent."""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/* crop highlight */'
if MARK in s: print('already applied'); sys.exit(0)
def once(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
once(""".replace('id="hlLine"',`id="${n}F"`).replace('id="hlLineR"',`id="${n}R"`):'';""",
     """.replace('id="hlLine"',`id="${n}F"`).replace('id="hlSoftA"',`id="${n}A"`).replace('id="hlGlowB"',`id="${n}G"`):'';""")
once("""data-r="${n}R"><defs>""", """data-r="${n}"><defs>""")
once("""const r=document.getElementById(v.dataset.r),w=v.getBoundingClientRect().width;
  if(r&&w)r.setAttribute('radius',(1.5*v.viewBox.baseVal.width/w).toFixed(3))""",
     """const n=v.dataset.r,a=document.getElementById(n+'A'),g=document.getElementById(n+'G'),w=v.getBoundingClientRect().width;
  if(w){const u=v.viewBox.baseVal.width/w;if(a)a.setAttribute('stdDeviation',(1.1*u).toFixed(3));if(g)g.setAttribute('stdDeviation',(3.5*u).toFixed(3))}""")
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
html .crop svg.cropsvg .dimmer{opacity:.55}
html .crop svg.cropsvg:has(.gaze) .dimmer{opacity:.15}
.crop svg.cropsvg .o.hl{transform-box:fill-box;transform-origin:center}
.wcard.playing svg.cropsvg .o.hl{animation:cropswell 1.1s ease-in-out 1}
@keyframes cropswell{0%,100%{transform:scale(1)}40%{transform:scale(1.035)}75%{transform:scale(.995)}}
@media (prefers-reduced-motion:reduce){.wcard.playing svg.cropsvg .o.hl{animation:none}}
""")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
