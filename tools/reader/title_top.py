#!/usr/bin/env python3
"""The book title stays in the top bar on every page (page 1 no longer repeats it above the text). On page 1 the title
is still read aloud first, its words lighting up in the top bar, then a longer pause (1.2 s) before the story. Idempotent."""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/* title stays on top */'
if MARK in s: print('already applied'); sys.exit(0)
def once(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
once("$('text').innerHTML=(cur===0?`<span class=\"ptitle\">${st.title.split(' ').map((w,i)=>`<span class=\"ttw\" data-ti=\"${i}\">${w}</span>`).join(' ')}</span>`:'')+textHTML(",
     "$('text').innerHTML=textHTML(")
once("$('title').hidden=cur===0", "$('title').hidden=false")
once("$('title').textContent=st.title;", "$('title').innerHTML=st.title.split(' ').map((w,i)=>`<span class=\"ttw\" data-ti=\"${i}\">${w}</span>`).join(' ');")
once("const els=[...$('text').querySelectorAll('.ttw')],chk=", "const els=[...$('title').querySelectorAll('.ttw')],chk=")
once("setTimeout(()=>{if(tok===readTok)done()},350);return}", "setTimeout(()=>{if(tok===readTok)done()},1200);return}")
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + '\n#title{font-size:clamp(1.2rem,2.4vw,1.5rem)}#title .ttw{transition:background-color .15s, box-shadow .15s;border-radius:4px}#title .ttw.say-on{background:var(--hl);box-shadow:0 0 0 2px var(--hl)}\n')
open(HTML, 'w', encoding='utf8').write(s); print('applied')
