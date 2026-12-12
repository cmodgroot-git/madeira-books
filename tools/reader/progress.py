#!/usr/bin/env python3
"""Progress dashboard on the library page (Dec 2026). Idempotent:  python3 tools/reader/progress.py
Five tiles above the shelf: words met · in memory (Review step ≥ 3, or ticked known) · % of the next book's words already met ·
hours listened (recorded narration playing; state.lt seconds) · days in a row with a Review (state.rd, review days)."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
MARK = '/* progress dashboard */'
if MARK in s: print('already applied'); sys.exit(0)
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:80], s.count(old)); s = s.replace(old, new)
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
.dash{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.dash div{background:var(--surface);color:var(--fg);border:1px solid var(--line);border-radius:12px;padding:10px 12px;display:grid;gap:2px}
.dash b{font:600 1.5rem var(--f-read,Georgia,serif);line-height:1.1}
.dash small{font-size:.74rem;color:var(--muted);line-height:1.25}
@media (max-width:720px){.dash{grid-template-columns:repeat(3,minmax(0,1fr))}.dash div:nth-child(n+4){grid-column:span 1}}
""")
once('<div class="shelf" id="shelf"></div>', '<div class="dash" id="dash"></div><div class="shelf" id="shelf"></div>')
STR = {'en': ("words met", "in memory", "of the words in {t} already met", "hours listened", "days in a row"),
       'de': ("Wörter gesehen", "im Gedächtnis", "der Wörter in {t} schon gesehen", "Stunden gehört", "Tage in Folge"),
       'fr': ("mots rencontrés", "en mémoire", "des mots de {t} déjà vus", "heures d’écoute", "jours d’affilée"),
       'es': ("palabras vistas", "en la memoria", "de las palabras de {t} ya vistas", "horas escuchando", "días seguidos"),
       'nl': ("woorden gezien", "in je geheugen", "van de woorden in {t} al gezien", "uur geluisterd", "dagen op rij"),
       'pl': ("poznane słowa", "w pamięci", "słów z {t} już znasz", "godzin słuchania", "dni z rzędu")}
for l, v in STR.items():
    once(f'\n {l}:{{', f'\n {l}:{{dash:{json.dumps(list(v), ensure_ascii=False)},')
# keep the new fields when merging device + account progress
once("look:lookMerge(a.look,b.look)}}", "look:lookMerge(a.look,b.look),lt:Math.max(a.lt||0,b.lt||0),rd:[...new Set([...(a.rd||[]),...(b.rd||[])])].sort((x,y)=>x-y).slice(-120)}}")
# review days
once("rv.shown=false;save();drawReview()}", "rv.shown=false;state.rd=state.rd||[];if(!state.rd.includes(d))state.rd.push(d);save();drawReview()}")
# listening time: count seconds while the recorded narration plays (saved every 30 s)
once("function renderLib(){", """setInterval(()=>{try{if(typeof narrA!=='undefined'&&narrA&&!narrA.paused&&!document.hidden){state.lt=(state.lt||0)+5;if(state.lt%30===0)save()}}catch(e){}},5000);
function dashHTML(){const t=T(),D=t.dash||STR_DASH_EN,d=rvDay();
  const met=ALL.filter(k=>{const f=first[k];return (state.seen[STORIES[f.s].id]||[]).includes(f.p)});
  const R=state.rev||{},mem=met.filter(k=>known.has(k)||(R[k]&&R[k][1]>=3)).length;
  const nx=STORIES.findIndex(st=>!st.again&&(state.seen[st.id]||[]).length<st.pages.length);let pct='',nt='';
  if(nx>=0){const ks=storyKeys[nx],ms=new Set(met);pct=Math.round(ks.filter(k=>ms.has(k)).length/ks.length*100)+'%';nt=STORIES[nx].title}
  const days=new Set(state.rd||[]);let st=0;for(let x=days.has(d)?d:d-1;days.has(x);x--)st++;
  const h=(state.lt||0)/3600,hs=h<10?h.toFixed(1):String(Math.round(h));
  return [[met.length,D[0]],[mem,D[1]],...(nx>=0?[[pct,D[2].replace('{t}',`<i lang="pt-PT">${nt}</i>`)]]:[]),[hs,D[3]],[st,D[4]]].map(([v,l])=>`<div><b>${v}</b><small>${l}</small></div>`).join('')}
const STR_DASH_EN=@@EN@@;
function renderLib(){""".replace('@@EN@@', json.dumps(list(STR['en']))))
once("$('libmeter').innerHTML=T().libm(", "$('dash').innerHTML=dashHTML();$('libmeter').innerHTML=T().libm(")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
