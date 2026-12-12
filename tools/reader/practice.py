#!/usr/bin/env python3
"""Reader practice features (Dec 2026). Idempotent:  python3 tools/reader/practice.py [docs/index.html]
1. «Listen first»: a button beside Listen / Whole book hides the page text (words blurred, the picture stays) so the
   page is understood by ear; tapping a word reveals its sentence; turning the mode off shows everything. Saved with progress.
2. Personal review: asking for a word's meaning (long-press / Ctrl-click) or missing it in the quiz marks it «hard»:
   a word already in the daily Review comes back today from step 0; hard words go first among the due and the new words.
   A «I knew it» in Review clears the mark. Kept in state.look, synced with the rest of the progress."""
import sys, os
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
MARK = '/* practice: listen first */'
if MARK in s: print('already applied'); sys.exit(0)
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:80], s.count(old)); s = s.replace(old, new)

# ---- CSS
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
#text.blind [data-s]:not(.rv){filter:blur(5px);transition:filter .35s}
#text.blind [data-s].say-on:not(.rv){filter:blur(3px)}
#text.blind [data-s]{cursor:pointer}
body.blindmode #chips{filter:blur(5px);pointer-events:none;user-select:none}
""")

# ---- button after «Whole book»
once('<span id="autolbl">Continue</span></button>',
     '<span id="autolbl">Continue</span></button><button class="btn" id="blind" type="button" aria-pressed="false">'
     '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
     '<path d="M3 12a9 3 0 0 0 18 0"/><path d="M3 12a9 3 0 0 1 18 0" stroke-dasharray="2 3"/><circle cx="12" cy="12" r="2.2"/></svg><span id="blindlbl">Ouvir primeiro</span></button>')

# ---- strings
STR = {'en': ("Listen first", "Hide the text: listen with the picture, tap a sentence to see it"),
       'de': ("Erst hören", "Text verbergen: mit dem Bild zuhören, einen Satz antippen, um ihn zu sehen"),
       'fr': ("Écouter d’abord", "Masquer le texte : écoute avec l’image, touche une phrase pour la voir"),
       'es': ("Escuchar primero", "Ocultar el texto: escucha con la imagen, toca una frase para verla"),
       'nl': ("Eerst luisteren", "Tekst verbergen: luister bij de tekening, tik op een zin om hem te zien"),
       'pl': ("Najpierw słuchaj", "Ukryj tekst: słuchaj z obrazkiem, dotknij zdania, aby je zobaczyć")}
for l, (a, b) in STR.items():
    once(f'\n {l}:{{', f'\n {l}:{{blind:{a!r},blindt:{b!r},')
once("$('autolbl').textContent=t.auto;$('auto').title=t.autot;",
     "$('autolbl').textContent=t.auto;$('auto').title=t.autot;$('blindlbl').textContent=t.blind;$('blind').title=t.blindt;")

# ---- progress: keep the new fields when merging device + account
once("rev:revMerge(a.rev,b.rev)}}", "rev:revMerge(a.rev,b.rev),blind:(b.blind!==undefined?b.blind:a.blind),look:lookMerge(a.look,b.look)}}")
once("function revMerge(a,b){", "function lookMerge(a,b){const r={...(a||{})};for(const [k,v] of Object.entries(b||{}))r[k]=Math.max(r[k]||0,v);for(const k in r)if(!r[k])delete r[k];return r}\nfunction revMerge(a,b){")

# ---- listen-first mode
once("function setAutoBtn(){", """function setBlindBtn(){const b=$('blind');if(!b)return;b.setAttribute('aria-pressed',String(!!state.blind));b.classList.toggle('primary',!!state.blind);
  const t=$('text');if(t)t.classList.toggle('blind',!!state.blind&&view==='read');document.body.classList.toggle('blindmode',!!state.blind&&view==='read')}
function toggleBlind(){state.blind=!state.blind;save();setBlindBtn()}
// a sentence of the page text: [start,end) in plain-text offsets around offset i
function sentAt(i){const t=STORIES[si].pages[cur].replace(RX,'$1'),B=[...t.matchAll(/[.!?…]+[»”"]?(?=\\s|$)/g)].map(m=>m.index+m[0].length);
  return [Math.max(0,...B.filter(b=>b<=i)),Math.min(t.length,...B.filter(b=>b>i))]}
document.addEventListener('click',e=>{if(!state.blind||view!=='read')return;const el=e.target.closest&&e.target.closest('#text [data-s]');if(!el||el.classList.contains('rv'))return;
  e.preventDefault();e.stopImmediatePropagation();const [a,b]=sentAt(+el.dataset.s);$('text').querySelectorAll('[data-s]').forEach(w=>{const x=+w.dataset.s;if(x>=a&&x<b)w.classList.add('rv')})},true);
function setAutoBtn(){""")
once("$('auto').onclick=toggleAuto;setAutoBtn();", "$('auto').onclick=toggleAuto;setAutoBtn();$('blind').onclick=toggleBlind;")
# re-apply after every page render and when leaving the reader
once("function renderPage(){echoHide();", "function renderPage(){const r=renderPage_0.apply(this,arguments);setBlindBtn();return r}\nfunction renderPage_0(){echoHide();")
once("function renderLib(){echoHide();", "function renderLib(){document.body.classList.remove('blindmode');echoHide();")
once("function renderStudy_0(tab){echoHide();", "function renderStudy_0(tab){document.body.classList.remove('blindmode');echoHide();")

# ---- personal review: meanings asked and quiz misses mark a word hard
once("function showGloss(el,k){", """function markHard(k){if(!k||!first[k])return;state.look=state.look||{};state.look[k]=(state.look[k]||0)+1;
  const R=state.rev=state.rev||{},d=rvDay();if(R[k]&&R[k][1]>=0)R[k]=[d,0,R[k][2],R[k][3]];rv=null;save();try{updRevBtn()}catch(e){}}
function showGloss(el,k){if(k&&k!=='_fg'&&view!=='review')markHard(k);""")
once("const m=new Set(state.miss||[]);if(k===w.k){q.right++;m.delete(w.k)}else m.add(w.k);",
     "const m=new Set(state.miss||[]);if(k===w.k){q.right++;m.delete(w.k)}else{m.add(w.k);markHard(w.k)}")
once("due.sort((a,b)=>R[a][0]-R[b][0]||", "const H=state.look||{};due.sort((a,b)=>(H[b]?1:0)-(H[a]?1:0)||R[a][0]-R[b][0]||")
once("fresh.sort((a,b)=>first[a].s-first[b].s||", "fresh.sort((a,b)=>(H[b]?1:0)-(H[a]?1:0)||first[a].s-first[b].s||")
once("if(ok){R[k]=[d+RV_I[Math.min(o[1],RV_I.length-1)],o[1]+1,Date.now(),o[3]];rv.done++}",
     "if(ok){R[k]=[d+RV_I[Math.min(o[1],RV_I.length-1)],o[1]+1,Date.now(),o[3]];rv.done++;if(state.look)delete state.look[k]}")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
