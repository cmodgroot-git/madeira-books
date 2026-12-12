#!/usr/bin/env python3
"""Reader layout: Previous/Next sit right under the control buttons; the word key (legend) and the page's word list
follow below them. Idempotent."""
import sys, os, re
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/* nav under controls */'
if MARK in s: print('already applied'); sys.exit(0)
leg = re.search(r'\n\s*<div class="legend">.*?</div>\n', s, re.S).group(0)
s = s.replace(leg, '\n', 1)
nav = re.search(r'\n\s*<div class="nav">\s*<button class="btn" id="prev".*?</div>\n', s, re.S).group(0)
s = s.replace(nav, '\n', 1)
anchor = '\n          <div class="bank">'
assert s.count(anchor) == 1
s = s.replace(anchor, nav.rstrip('\n') + '\n          <div class="legendrow">' + leg.strip() + '</div>' + anchor, 1)
css = MARK + """
@media (min-width:880px){.page>.nav{grid-column:1;grid-row:4}.page>.legendrow{grid-column:1;grid-row:5}}
.page>.nav{justify-content:space-between;align-items:center;border-top:1px solid var(--line);padding-top:12px;margin-top:2px}.page>.nav .btn{border-radius:999px;font-weight:600;min-height:40px;padding:8px 18px;box-shadow:none}.page>.nav .btn{border-width:1px}.page>.nav #prev{background:var(--surface);border-color:var(--line);color:var(--fg)}.page>.nav #prev:hover:not(:disabled){border-color:var(--accent);color:var(--accent)}.page>.nav #prev:disabled{background:transparent;border-color:transparent;color:var(--muted);opacity:.5}.page>.nav #next{background:var(--accent-soft);border-color:var(--accent-soft);color:var(--accent)}.page>.nav #next:hover{border-color:var(--accent)}.page>.nav .btn:focus-visible{outline:1px solid var(--accent);outline-offset:1px}
"""
s = s.replace('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + css, 1)
open(HTML, 'w', encoding='utf8').write(s); print('applied')
