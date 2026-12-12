#!/usr/bin/env python3
"""Story questions (Dec 2026): a third Study tab «História» with questions about each page, in Portuguese, answered by
tapping one of four picture crops. Data: tools/storyq/questions.json  {sid: [[page, question, ["p:key" answer, "p:key" x3 distractors]]]}.
The question is read aloud (speech synthesis, pt-PT); after the answer the page's recorded sentence plays.
A miss marks the answer word hard (personal review). Re-run after editing the questions:  python3 tools/reader/storyq.py"""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
Q = json.load(open(os.path.join(HERE, '..', 'storyq', 'questions.json'), encoding='utf8'))
data = 'const STORYQ=' + json.dumps(Q, ensure_ascii=False, separators=(',', ':')) + ';'
MARK = '/* story questions */'
if MARK in s:   # data refresh only
    s = re.sub(r'const STORYQ=.*?;\n', lambda m: data + '\n', s, count=1, flags=re.S)
    open(HTML, 'w', encoding='utf8').write(s); print('questions refreshed'); sys.exit(0)
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:80], s.count(old)); s = s.replace(old, new)

once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
.sqq{margin:0}
.sqq .linkbtn{font-size:1.3rem;line-height:1.35;text-transform:none;letter-spacing:0;font-weight:600;text-align:left}
.sqopts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;max-width:640px}
.sqopts button{padding:0;border:2px solid transparent;border-radius:12px;background:none;cursor:pointer;overflow:hidden;display:block}
.sqopts button .crop{display:block;width:100%;border-radius:10px}
.sqopts button.ok{border-color:#2E7D32;box-shadow:0 0 0 3px rgba(46,125,50,.25)}
.sqopts button.no{border-color:#C62828;opacity:.75}
.sqopts button:disabled{cursor:default}
""")
once('<button class="btn" id="tabq" role="tab" type="button">Quiz</button>',
     '<button class="btn" id="tabq" role="tab" type="button">Quiz</button><button class="btn" id="tabh" role="tab" type="button">História</button>')
STR = {'en': ("Story", "Listen to the question and tap the picture that answers it."),
       'de': ("Geschichte", "Hör dir die Frage an und tippe auf das Bild, das sie beantwortet."),
       'fr': ("Histoire", "Écoute la question et touche l’image qui y répond."),
       'es': ("Historia", "Escucha la pregunta y toca la imagen que la responde."),
       'nl': ("Verhaal", "Luister naar de vraag en tik op de tekening die het antwoord geeft."),
       'pl': ("Historia", "Posłuchaj pytania i dotknij obrazka, który na nie odpowiada.")}
for l, (a, b) in STR.items():
    once(f'\n {l}:{{', f'\n {l}:{{shist:{a!r},hhint:{b!r},')
once("$('tabq').textContent=t.squiz;", "$('tabq').textContent=t.squiz;$('tabh').textContent=t.shist;$('tabh').hidden=!STORYQ[STORIES[si].id];")
once("$('tabq').setAttribute('aria-selected',String(stab==='q'));", "$('tabq').setAttribute('aria-selected',String(stab==='q'));$('tabh').setAttribute('aria-selected',String(stab==='h'));")
once("  } else { if(!quiz||quiz.s!==si)newQuiz(); drawQuiz() }", "  } else if(stab==='h'&&STORYQ[STORIES[si].id]){if(!sq||sq.s!==si)newStoryQ();drawStoryQ()} else { if(!quiz||quiz.s!==si)newQuiz(); drawQuiz() }")
once("$('tabq').onclick=()=>renderStudy('q');", "$('tabq').onclick=()=>renderStudy('q');$('tabh').onclick=()=>{sq=null;renderStudy('h')};")
once("function answer(k){", data + """
let sq=null;
function sayPT(t){try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang='pt-PT';if(typeof voice!=='undefined'&&voice)u.voice=voice;u.rate=.85;speechSynthesis.speak(u)}catch(e){}}
function newStoryQ(){const L=STORYQ[STORIES[si].id]||[];sq={s:si,i:0,right:0,ans:null,
  qs:L.map(([p,q,o])=>({p,q,a:o[0],o:shuffle(o.filter(x=>{const [pp,k]=x.split(':');return cropOf(si,+pp,k)}))})).filter(x=>x.o.includes(x.a)&&x.o.length>=2)}}
function drawStoryQ(){const r=drawStoryQ_0();requestAnimationFrame(fitCrops);return r}
function drawStoryQ_0(){const t=T(),q=sq;
  if(q.i>=q.qs.length){$('sbody').innerHTML=`<div class="quiz"><p class="qdone">${t.qscore(q.right,q.qs.length)}</p><div><button class="btn primary" type="button" id="sqagain">${t.again}</button></div></div>`;return}
  const w=q.qs[q.i],spk=`<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/></svg>`;
  $('sbody').innerHTML=`<div class="quiz"><div class="qbar"><span>${q.i+1} / ${q.qs.length}</span><span>${t.page(w.p+1)}</span></div>
   <p class="sqq" lang="pt-PT"><button type="button" class="linkbtn" id="sqsay">${w.q} ${spk}</button></p><p class="shint">${t.hhint}</p>
   <div class="sqopts">${w.o.map(x=>{const [pp,k]=x.split(':');return `<button type="button" data-sqa="${x}" class="${q.ans?(x===w.a?'ok':x===q.ans?'no':''):''}"${q.ans?' disabled':''} aria-label="${q.ans?label[k]:''}"><span class="crop" style="${cropOf(si,+pp,k)}">${cropSvg(si,+pp,k)}</span></button>`}).join('')}</div>
   ${q.ans?`<div><button class="btn primary" type="button" id="sqnext">${t.next}</button></div>`:''}</div>`;
  if(!q.ans&&!q.said){q.said=1;sayPT(w.q)}}
function sqAnswer(x){const q=sq,w=q.qs[q.i];if(q.ans)return;q.ans=x;const [pa,ka]=w.a.split(':');
  if(x===w.a)q.right++;else markHard(ka);drawStoryQ();try{speechSynthesis.cancel()}catch(e){}rvSentPlay(si,+pa,ka)}
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('[data-sqa]');if(a){sqAnswer(a.dataset.sqa);return}
  if(e.target.closest&&e.target.closest('#sqsay')){sayPT(sq.qs[sq.i].q);return}
  if(e.target.closest&&e.target.closest('#sqnext')){sq.i++;sq.ans=null;sq.said=0;drawStoryQ();return}
  if(e.target.closest&&e.target.closest('#sqagain')){newStoryQ();drawStoryQ()}});
function answer(k){""")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
