#!/usr/bin/env python3
"""Entering the library turns the reading controls off (Slow, Whole book, Listen first). Idempotent."""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/*controls off in library*/'
if MARK in s: print('already applied'); sys.exit(0)
old = "function renderLib(){document.body.classList.remove('blindmode');"
assert s.count(old) == 1
s = s.replace(old, old + MARK + "state.slow=false;state.auto=false;state.blind=false;try{setSlowBtn();setAutoBtn();setBlindBtn()}catch(e){}")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
