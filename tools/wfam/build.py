"""Word families: every verb form tagged in the library -> (infinitive, tense). Writes tools/wfam/wfam.json.
Tenses: pres (present), past (pretérito perfeito: it happened), imp (imperfeito: was doing / used to), inf (infinitive),
cont (estar a + inf: is doing now), imper (command), subj (subjunctive), part (participle)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
L = {  # lemma: forms
 'abanar':'abana abanou','abanar a cabeça':'abana a cabeça|abanou a cabeça','abraçar':'abraça abraça-a abraçou-a abraçou-me','abrir':'abre abriu',
 'acenar':'acena acenava acenei acenou','acender':'acende acendeu','acordar':'acorda','adormecer':'adormece adormeceu','amarrar':'amarra amarrou',
 'apertar':'aperta apertei apertou-lhe','apontar':'aponta apontei','arrancar':'arrancam arrancaram','arrumar':'arruma arrumam arrumava arrumámos',
 'assinar':'assina assinou','aterrar':'aterram aterrámos','bater':'bate bateu','bater palmas':'bateu palmas|','beber':'bebe bebem beber',
 'brindar':'brindam brindaram brindámos','buzinar':'buzina buzinou','cair':'cai caía','calçar':'calça','caminhar':'caminhar','cantar':'cantam cantámos',
 'carregar':'carregam carregámos','chover':'chover','comer':'come comem','comprar':'compra','conduzir':'conduziu','correr':'corre corria correu',
 'dar':'dá','dar um pião':'dá um pião|','descer':'desce desceu','distribuir':'distribui distribuí','dividir':'dividem dividiram','dormir':'dorme',
 'empurrar':'empurra empurrava empurram empurravam','encher-se':'enche-se encheu-se','encolher os ombros':'encolhe os ombros|encolheu os ombros',
 'encostar':'encosta encostou','entrar':'entram','esconder':'esconde escondeu','escorregar':'escorrega escorregou','espreitar':'espreita espreitou',
 'estacionar':'estaciona estacionado','estender':'estendem','fechar os olhos':'fecha os olhos|','fugir':'fogem fugiram','gostar':'gosta',
 'gritar':'grita gritar gritei gritou','içar':'icei iça','inclinar-se':'inclina-se inclina-te inclinasse inclinou-se','ir abaixo':'vai abaixo|',
 'jurar':'jura jurou','ladrar':'ladrava','lavar a loiça':'lavar a loiça|','levantar-se':'levantou-se','ligar':'liga','montar':'monta montei','morar':'mora',
 'mergulhar':'mergulha mergulhei','nadar':'nada nadar nadava','nascer':'nasceu','olhar':'olha','ouvir':'ouvem','pagar':'paga pagou',
 'parar no ar':'para no ar|parava no ar','partir-se':'parte-se partiu-se','passar':'passa','pedir':'pede','pendurar':'pendura pendurou',
 'piscar o olho':'pisca o olho|pisquei o olho','pôr':'põe','remar':'remar','respirar':'respira fundo|respirou','rir-se':'ri-se|ria-se|riu-se|está a rir',
 'rolar':'rola rolou','sair':'sai','saltar':'salta saltei saltou','secar':'secam secavam','subir':'sobe subiu','soprar':'sopra soprou',
 'sorrir':'sorri sorriem sorrir sorriu sorria','tapar':'tapa tapou','ter':'tem','tirar':'tira tirou','tremer':'tremem tremiam',
 'ultrapassar':'ultrapassa ultrapassou','ver':'vê veem','vibrar':'vibra vibrou','voar':'voar'}
SPECIAL = {'está a rir': 'cont', 'inclina-te': 'imper', 'inclinasse': 'subj', 'estacionado': 'part'}
def tense(f, lemma):
    if f in SPECIAL: return SPECIAL[f]
    w = f.split()[0].split('-')[0]
    if w == lemma.split()[0].split('-')[0]: return 'inf'
    if re.search(r'(ava|avam|ia|iam|ía)$', w) and w not in ('ia',): return 'imp'
    if re.search(r'(ou|eu|iu|ei|aram|eram|iram|ámos|emos|í)$', w) and w not in ('sorriem',): return 'past'
    return 'pres'
F = {}
for lemma, fs in L.items():
    for f in [x for x in (fs.split('|') if '|' in fs else fs.split()) if x]:
        F[f] = [lemma, tense(f, lemma)]
fams = {}
for f, (l, t) in F.items(): fams.setdefault(l, []).append(f)
json.dump({'forms': F, 'fams': fams}, open(os.path.join(HERE, 'wfam.json'), 'w'), ensure_ascii=False, indent=0)
for f, (l, t) in sorted(F.items()): print(f'{f:24} {l:20} {t}')
