#!/usr/bin/env python3
"""Word families in the reader (Dec 2026). The meaning popup of a verb form shows its infinitive, its tense and the other
forms met in the library (abriu -> abrir · past · abre · abriu); Words cards show the infinitive under a verb.
Data: tools/wfam/wfam.json (python3 tools/wfam/build.py). Re-run to refresh:  python3 tools/reader/wfam.py"""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'docs', 'index.html')
s = open(HTML, encoding='utf8').read()
D = json.load(open(os.path.join(HERE, '..', 'wfam', 'wfam.json'), encoding='utf8'))
data = 'const WFAM=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';'
MARK = '/* word families */'
if MARK in s:
    s = re.sub(r'const WFAM=.*?;\n', lambda m: data + '\n', s, count=1, flags=re.S)
    open(HTML, 'w', encoding='utf8').write(s); print('families refreshed'); sys.exit(0)
def once(old, new):
    global s
    assert s.count(old) == 1, (old[:80], s.count(old)); s = s.replace(old, new)
once('.pic svg .gaze{pointer-events:none}', '.pic svg .gaze{pointer-events:none}\n' + MARK + """
.gloss:has(.gfam){flex-wrap:wrap}.gloss .gfam{display:block;flex-basis:100%;margin-top:4px;font-size:.82em;opacity:.85;font-style:normal}
.gloss .gfam b{font-weight:700}.gloss .gfam .tn{display:inline-block;padding:0 6px;margin:0 4px;border-radius:8px;background:rgba(255,255,255,.18)}
.wcard .wfl{display:block;font-size:.78rem;opacity:.7;font-style:italic}
""")
TN = {'en': {'pres': 'present', 'past': 'past (it happened)', 'imp': 'past (was …-ing / used to)', 'inf': 'infinitive', 'cont': 'happening now', 'imper': 'command', 'subj': 'subjunctive', 'part': 'participle'},
      'de': {'pres': 'Gegenwart', 'past': 'Vergangenheit (ist passiert)', 'imp': 'Vergangenheit (dauerte an)', 'inf': 'Infinitiv', 'cont': 'gerade jetzt', 'imper': 'Imperativ', 'subj': 'Konjunktiv', 'part': 'Partizip'},
      'fr': {'pres': 'présent', 'past': 'passé (c’est arrivé)', 'imp': 'imparfait (était en train de)', 'inf': 'infinitif', 'cont': 'en train de', 'imper': 'impératif', 'subj': 'subjonctif', 'part': 'participe'},
      'es': {'pres': 'presente', 'past': 'pasado (ocurrió)', 'imp': 'imperfecto (estaba …-ando)', 'inf': 'infinitivo', 'cont': 'ahora mismo', 'imper': 'imperativo', 'subj': 'subjuntivo', 'part': 'participio'},
      'nl': {'pres': 'tegenwoordige tijd', 'past': 'verleden tijd (is gebeurd)', 'imp': 'onvoltooid verleden (was aan het …)', 'inf': 'infinitief', 'cont': 'nu bezig', 'imper': 'gebiedende wijs', 'subj': 'aanvoegende wijs', 'part': 'voltooid deelwoord'},
      'pl': {'pres': 'czas teraźniejszy', 'past': 'czas przeszły (stało się)', 'imp': 'czas przeszły (trwało)', 'inf': 'bezokolicznik', 'cont': 'właśnie teraz', 'imper': 'tryb rozkazujący', 'subj': 'tryb łączący', 'part': 'imiesłów'}}
for l, d in TN.items():
    once(f'\n {l}:{{', f'\n {l}:{{tn:{json.dumps(d, ensure_ascii=False)},')
once("function showGloss(el,k){", data + """
function famOf(w){w=(w||'').toLowerCase().replace(/\\s+/g,' ').trim();return WFAM.forms[w]?[w,...WFAM.forms[w]]:null}
function famHTML(w){const f=famOf(w);if(!f)return'';const [form,lem,tn]=f,others=(WFAM.fams[lem]||[]).filter(x=>x!==form);
  return `<i class="gfam" lang="pt-PT"><b>${lem}</b>${form!==lem?`<span class="tn" lang="${pickLang()}">${(T().tn||{})[tn]||tn}</span>`:''}${others.length?' · '+others.join(' · '):''}</i>`}
function showGloss(el,k){""")
once("b.innerHTML=`<i class=\"fl\">${LG().flag}</i><span lang=\"${pickLang()}\">${gloss(k)}</span>`;",
     "b.innerHTML=`<i class=\"fl\">${LG().flag}</i><span lang=\"${pickLang()}\">${gloss(k)}</span>${famHTML(el.classList&&el.classList.contains('w')?el.textContent:(k&&label[k]))}`;")
once("<b lang=\"pt-PT\">${label[w.k]}</b><small>${t.page(w.p+1)}</small>",
     "<b lang=\"pt-PT\">${label[w.k]}</b>${(f=>f&&f[1]!==f[0]?`<i class=\"wfl\" lang=\"pt-PT\">${f[1]}</i>`:'')(famOf(label[w.k]))}<small>${t.page(w.p+1)}</small>")
open(HTML, 'w', encoding='utf8').write(s); print('applied')
