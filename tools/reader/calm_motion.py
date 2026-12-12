#!/usr/bin/env python3
"""Calmer cut-out motion for action words (Dec 2026): a moving cut-out slides 60 % as far, more slowly and with a soft
ease; the 'hold' pulse is smaller and plays once; the clean plate behind a moved cut-out fades in more gently. Idempotent."""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/* calmer cut-out motion */'
if MARK in s: print('already applied'); sys.exit(0)
css = MARK + """
html .pic svg .o.hl.act-move{animation:actmove2 2.4s ease-in-out forwards}
@keyframes actmove2{0%,100%{transform:translate(0,0)}40%,70%{transform:translate(calc(var(--dx) * .6),calc(var(--dy) * .6))}}
html .pic svg .o.hl.act-hold{animation:acthold2 1.4s ease-in-out 1}
@keyframes acthold2{0%,100%{transform:scale(1)}40%{transform:scale(1.018)}75%{transform:scale(.992)}}
html .pic svg .actplate{animation:actplate .6s ease-out both}
html .pic svg .actfx{display:none}/* no drawn arrows, speed lines or sound marks: the cut-out's own motion carries the action */
html .pic svg.actq .o.hl.act-move{animation-duration:1.6s}html .pic svg.actq .o.hl.act-hold{animation-duration:.9s}
@media (prefers-reduced-motion:reduce){.pic svg .o.hl.act-move,.pic svg .o.hl.act-hold{animation:none}}
"""
a = '.pic svg .gaze{pointer-events:none}'; assert s.count(a) == 1
s = s.replace(a, a + '\n' + css, 1)
a = "const len=a.len||22,sx=cx+ux*(hw+4)+a.dx,sy=cy+uy*(hw+4)+a.dy,"
if a in s: s = s.replace(a, "const len=a.len||22,sx=cx+ux*(hw+4)+a.dx*.6,sy=cy+uy*(hw+4)+a.dy*.6,")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
