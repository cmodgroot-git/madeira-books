#!/usr/bin/env python3
"""Reader: the Words tab also lists the book's words met in earlier books (a second group), so retellings and
books with few new words are never empty; the quiz of a retelling uses those words. Idempotent."""
import sys, os, re
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
MARK = '// words met in earlier books'
if MARK in s: print('already applied'); sys.exit(0)
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old)); s = s.replace(old, new)
SEEN = {'Tap a word to hear it.': 'Words from earlier books',
        'Tippe auf ein Wort': 'Wörter aus früheren Büchern',
        'Dotknij słowa': 'Słowa z wcześniejszych książek',
        'Touche un mot': 'Mots des livres précédents',
        'Tik op een woord': 'Woorden uit eerdere boeken',
        'Toca una palabra': 'Palabras de libros anteriores'}
n = 0
def add(m):
    global n
    for k, v in SEEN.items():
        if m.group(1).startswith(k): n += 1; return m.group(0) + f"wseen:'{v}',"
    return m.group(0)
s = re.sub(r"whint:'([^']*)',", add, s)
assert n >= 6, n
once("const bookWords=s=>", MARK + """: the book's other words, framed on the first page of THIS book that shows them
const seenWords=s=>storyKeys[s].filter(k=>first[k].s!==s).map(k=>{for(let p=0;p<STORIES[s].pages.length;p++){const c=cropOf(s,p,k);if(c)return{s,p,k,crop:c}}return null}).filter(Boolean);
const bookWords=s=>""")
old = """    const ws=bookWords(si);
    $('sbody').innerHTML=`<p class="shint">${t.whint}</p><div class="wgrid">`+ws.map(w=>`<button type="button" class="wcard" data-sk="${w.k}" data-sp="${w.p}" data-say="${w.k}"><span class="crop" style="${w.crop}">${cropSvg(w.s,w.p,w.k)}</span><b lang="pt-PT">${label[w.k]}</b><small>${t.page(w.p+1)}</small></button>`).join('')+'</div>';"""
new = """    const ws=bookWords(si),ss=seenWords(si).sort((a,b)=>a.p-b.p);
    const card=w=>`<button type="button" class="wcard" data-sk="${w.k}" data-sp="${w.p}" data-say="${w.k}"><span class="crop" style="${w.crop}">${cropSvg(w.s,w.p,w.k)}</span><b lang="pt-PT">${label[w.k]}</b><small>${t.page(w.p+1)}</small></button>`;
    $('sbody').innerHTML=`<p class="shint">${t.whint}</p>`+(ws.length?`<div class="wgrid">${ws.map(card).join('')}</div>`:'')
      +(ss.length?(ws.length?`<p class="shint wseen">${t.wseen||''}</p>`:'')+`<div class="wgrid">${ss.map(card).join('')}</div>`:'');"""
once(old, new)
once("const mine=shuffle(bookWords(si)),", "const mine=shuffle(bookWords(si).length>=4?bookWords(si):bookWords(si).concat(seenWords(si))),")
once('.shint{color:var(--muted);font:500 .9rem var(--f-ui);margin:0}', '.shint{color:var(--muted);font:500 .9rem var(--f-ui);margin:0}\n.shint.wseen{margin-top:10px;font-weight:600}')
once("const pool=shuffle(bookWords(w.s).filter(", "const pool=shuffle((bookWords(w.s).length>=4?bookWords(w.s):bookWords(w.s).concat(seenWords(w.s))).filter(")
open(HTML, 'w', encoding='utf8').write(s); print('applied', n)
