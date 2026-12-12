#!/usr/bin/env python3
"""Write the «How to use» lists from tools/help/help.json into docs/index.html (all six languages). Re-run after edits."""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); H = json.load(open(os.path.join(HERE, 'help.json'), encoding='utf8'))
ms = list(re.finditer(r"help:\[.*?\]\}", s, re.S)); assert len(ms) == 6, len(ms)
order = []
for m in ms:
    lang = re.findall(r"\n (\w\w):\{", s[:m.start()])[-1]; order.append(lang)
for m, lang in reversed(list(zip(ms, order))):
    s = s[:m.start()] + 'help:' + json.dumps(H[lang], ensure_ascii=False) + '}' + s[m.end():]
open(HTML, 'w', encoding='utf8').write(s); print('help written:', order)
