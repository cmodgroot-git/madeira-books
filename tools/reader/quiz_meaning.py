#!/usr/bin/env python3
"""Quiz: after a wrong answer, the right answer is marked and also shows its meaning in the reader's language
(word quiz: the word's gloss; reported-speech quiz: a translation of the right sentence; Story questions: the word and its
gloss under the right picture). Idempotent."""
import sys, os, json
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read(); MARK = '/* quiz meaning */'
if MARK in s: print('already applied'); sys.exit(0)
# en, de, fr, es, nl, pl (GI order)
ECHOT = {
 'eco_golfe_1_0': ['asked if you wanted something with your feet on the ground', 'fragte, ob du etwas mit den Füßen auf dem Boden wolltest', 'a demandé si tu voulais quelque chose les pieds sur terre', 'preguntó si querías algo con los pies en el suelo', 'vroeg of je iets met je voeten op de grond wilde', 'zapytał, czy chcesz czegoś z nogami na ziemi'],
 'eco_golfe_1_1': ['said that his friend was going to teach us', 'sagte, dass seine Freundin es uns beibringen würde', 'a dit que son amie allait nous apprendre', 'dijo que su amiga nos iba a enseñar', 'zei dat zijn vriendin het ons zou leren', 'powiedział, że jego przyjaciółka nas nauczy'],
 'eco_golfe_4_0': ['said that she had already played golf many times', 'sagte, dass sie schon oft Golf gespielt hatte', 'a dit qu’elle avait déjà joué au golf plusieurs fois', 'dijo que ya había jugado al golf muchas veces', 'zei dat ze al vaak golf had gespeeld', 'powiedziała, że już wiele razy grała w golfa'],
 'eco_golfe_7_0': ['told me that she had never brought anyone here', 'sagte mir, dass sie nie jemanden hierher gebracht hatte', 'm’a dit qu’elle n’avait jamais amené personne ici', 'me dijo que nunca había traído a nadie aquí', 'zei me dat ze nog nooit iemand hierheen had gebracht', 'powiedziała mi, że nigdy nikogo tu nie przyprowadziła'],
 'eco_festa_2_0': ['said that he would bring the wine', 'sagte, dass er den Wein mitbringt', 'a dit qu’il apportait le vin', 'dijo que traía el vino', 'zei dat hij de wijn meebracht', 'powiedział, że przyniesie wino'],
}
def once(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
.qopts .btn:has(.qtr){flex-direction:column;gap:1px}.qopts .btn .qtr{display:block;font-size:.8em;font-weight:400;font-style:italic;opacity:.85;margin-top:3px;line-height:1.25}
.sqopts .qtr{display:block;padding:5px 8px 6px;font-family:var(--f-ui);font-size:.92rem;line-height:1.3;color:var(--fg);text-align:center}
.sqopts .qtr b{font-weight:700}
""")
once('function drawQuiz_0(){', 'const ECHOT=' + json.dumps(ECHOT, ensure_ascii=False) + ';\n'
     "const qtr=x=>x?`<span class=\"qtr\" lang=\"${pickLang()}\">${x}</span>`:'';\nfunction drawQuiz_0(){")
once("data-qa=\"${id}\" lang=\"pt-PT\"${q.ans?' disabled':''}>${echoOf(id).ph}</button>",
     "data-qa=\"${id}\" lang=\"pt-PT\"${q.ans?' disabled':''}>${echoOf(id).ph}${q.ans&&q.ans!==w.echo&&id===w.echo?qtr((ECHOT[id]||[])[GI[pickLang()]]):''}</button>")
once("data-qa=\"${k}\" lang=\"pt-PT\"${q.ans?' disabled':''}>${label[k]}</button>",
     "data-qa=\"${k}\" lang=\"pt-PT\"${q.ans?' disabled':''}>${label[k]}${q.ans&&q.ans!==w.k&&k===w.k?qtr(gloss(k)):''}</button>")
once("<span class=\"crop\" style=\"${cropOf(si,+pp,k)}\">${cropSvg(si,+pp,k)}</span></button>",
     "<span class=\"crop\" style=\"${cropOf(si,+pp,k)}\">${cropSvg(si,+pp,k)}</span>${q.ans&&q.ans!==w.a&&x===w.a?`<span class=\"qtr\"><b lang=\"pt-PT\">${label[k]}</b>${gloss(k)?' · '+gloss(k):''}</span>`:''}</button>")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
