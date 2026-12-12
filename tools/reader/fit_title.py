#!/usr/bin/env python3
"""Page 1 hides the header title (the title is read in the text), which lifted the picture and let the fit-to-screen
code make it larger than on the other pages. Fit now as if the header title were shown, so every page has the same
picture size. Idempotent."""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/*fit as if titled*/'
if MARK in s: print('already applied'); sys.exit(0)
old = "  const picTop=pic.getBoundingClientRect().top+scrollY;"
assert s.count(old) == 1
new = ("  let picTop=pic.getBoundingClientRect().top+scrollY;" + MARK +
       "{const t=$('title'),hd=t&&t.closest('header');if(t&&t.hidden&&hd){const h0=hd.offsetHeight;t.hidden=false;const h1=hd.offsetHeight;t.hidden=true;picTop+=Math.max(0,h1-h0)}}")
s = s.replace(old, new)
open(HTML, 'w', encoding='utf8').write(s); print('applied')
