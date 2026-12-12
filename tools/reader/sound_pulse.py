#!/usr/bin/env python3
"""Sound words (grita, buzina, ladrava…): with the drawn sound marks gone, the cut-out gives two soft beats instead,
like a voice. Idempotent."""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/* sound pulse */'
if MARK in s: print('already applied'); sys.exit(0)
def once(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
once("  }else if(a.t==='sound'){\n", "  }else if(a.t==='sound'){\n    els.forEach(e=>e.classList.add('act-sound'));\n")
once("svg.querySelectorAll('.act-move,.act-hold,.act-rest,.act-spin').forEach(e=>e.classList.remove('act-move','act-hold','act-rest','act-spin'))",
     "svg.querySelectorAll('.act-move,.act-hold,.act-rest,.act-spin,.act-sound').forEach(e=>e.classList.remove('act-move','act-hold','act-rest','act-spin','act-sound'))")
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
html .pic svg .o.hl.act-sound{animation:actsound 1.5s ease-in-out 1}
@keyframes actsound{0%,100%{transform:scale(1)}20%{transform:scale(1.03)}40%{transform:scale(1)}60%{transform:scale(1.02)}80%{transform:scale(1)}}
html .pic svg.actq .o.hl.act-sound{animation-duration:1s}
@media (prefers-reduced-motion:reduce){html .pic svg .o.hl.act-sound{animation:none}}
""")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
