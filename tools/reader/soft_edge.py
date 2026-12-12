#!/usr/bin/env python3
"""Highlight cut-out edge: replace the hard grey 1px ring with a feathered edge (about 1.5 screen px)
and a faint warm halo, so the lit cut-out melts into the painting instead of looking pasted on. Idempotent."""
import sys, os, re
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
if 'id="hlSoftA"' in s: print('already applied'); sys.exit(0)
m = re.search(r'<filter id="hlLine".*?</filter>', s, re.S); assert m
NEW = ('<filter id="hlLine" x="-8%" y="-8%" width="116%" height="116%" color-interpolation-filters="sRGB">'
 '<feComponentTransfer in="SourceGraphic" result="lit"><feFuncR type="linear" slope="1.22" intercept=".01"/>'
 '<feFuncG type="linear" slope="1.22" intercept=".01"/><feFuncB type="linear" slope="1.22" intercept=".01"/></feComponentTransfer>'
 '<feGaussianBlur id="hlSoftA" in="SourceAlpha" stdDeviation="1" result="a0"/>'
 '<feComponentTransfer in="a0" result="a"><feFuncA type="linear" slope="2" intercept="-.5"/></feComponentTransfer>'
 '<feComposite in="lit" in2="a" operator="in" result="litS"/>'
 '<feGaussianBlur id="hlGlowB" in="SourceAlpha" stdDeviation="3" result="g0"/>'
 '<feFlood flood-color="#FFF1D6" flood-opacity=".5"/><feComposite in2="g0" operator="in" result="g1"/>'
 '<feComposite in="g1" in2="a" operator="out" result="glow"/>'
 '<feMerge><feMergeNode in="glow"/><feMergeNode in="litS"/></feMerge></filter>')
s = s[:m.start()] + NEW + s[m.end():]
old = "r=document.getElementById('hlLineR');if(r)r.setAttribute('radius',(1.5*u).toFixed(3))"
assert s.count(old) == 1
s = s.replace(old, "a=document.getElementById('hlSoftA'),g=document.getElementById('hlGlowB');if(a)a.setAttribute('stdDeviation',(1.1*u).toFixed(3));if(g)g.setAttribute('stdDeviation',(3.5*u).toFixed(3))")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
