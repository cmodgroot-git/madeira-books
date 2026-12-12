#!/usr/bin/env python3
"""Recorded narration for «Na Vida Real» V1 (Marta, elevenlabs/tts eleven_v4 via Krea), WORK=/home/claude/work/vida/rec.
  audio.py takes                 -> takes.json: n01 (the six pages, one paragraph each), w01/w02 (new word sounds), t01 (title)
  [record each take's prompt with Krea, then]  WORK=... python3 tools/rerecord/cuttake.py <take> <url>
  audio.py pages                 -> page mp3s, NARR aligned
  audio.py write                 -> narration pack + PACK/NARR; word clips appended to words.mp3 (WCLIP); title to titles.mp3 (TCLIP/TWORDS)
Run alignment steps through tools/rerecord/novision.py if transformers refuses torchvision."""
import os, sys, re, json, subprocess, hashlib, shutil, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); DOC = f'{ROOT}/docs'; HTML = f'{DOC}/index.html'
sys.path.insert(0, os.path.join(ROOT, 'tools', 'rerecord'))
WORK = os.environ.get('WORK', '/home/claude/work/vida/rec'); os.makedirs(WORK, exist_ok=True)
SID, TITLE, MARTA, SR = 'vida', 'Na Vida Real', 'bBNhdwrIjl4fcVYiRbT2', 44100
P = json.load(open(f'{HERE}/pages.json', encoding='utf8')); G = json.load(open(f'{HERE}/gloss.json', encoding='utf8'))
RX = re.compile(r'\[([^|\]]+)\|([^\]]+)\]')
def plain(p): return RX.sub(r'\1', p)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
def enc(wav, mp3): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-ac', '1', '-ar', '24000', '-b:a', '48k', mp3], check=True)
def jc(s, name):
    i = s.index(name + '=') + len(name) + 1; v, e = json.JSONDecoder().raw_decode(s, i); return v, i, e
def setj(s, name, v, **kw):
    _, i, e = jc(s, name); return s[:i] + json.dumps(v, ensure_ascii=False, **kw) + s[e:]

# ---- numbers: spoken in words (prices, times); the same words go into the alignment groups
U = 'zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezasseis dezassete dezoito dezanove'.split()
D10 = {20: 'vinte', 30: 'trinta', 40: 'quarenta', 50: 'cinquenta', 60: 'sessenta', 70: 'setenta', 80: 'oitenta', 90: 'noventa'}
def num(n):
    if n < 20: return U[n]
    t, u = n // 10 * 10, n % 10; return D10[t] + ('' if not u else ' e ' + U[u])
WRX = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*")
NUMRX = re.compile(r'(\d+),(\d{2}) €|(\d+) €|(\d+)h(\d{2})?|(\d+)')
def spoken_map(t):
    """plain text -> {token start: spoken words} and the prompt text with numbers in words"""
    M = {}; out = []; last = 0
    for m in NUMRX.finditer(t):
        if m.group(1):
            e, c = int(m.group(1)), int(m.group(2)); a = m.start(1); b = m.start(2)
            if e == 0: M[a], M[b] = num(c), 'cêntimos'
            elif c == 0: M[a], M[b] = num(e), ('euro' if e == 1 else 'euros')
            else: M[a], M[b] = num(e) + (' euro e' if e == 1 else ' euros e'), num(c)
            sp = M[a] + ' ' + M[b]
        elif m.group(3): M[m.start(3)] = sp = num(int(m.group(3))) + (' euro' if m.group(3) == '1' else ' euros')
        elif m.group(4):
            h, mi = int(m.group(4)), int(m.group(5) or 0)
            sp = (num(h) if h != 1 else 'uma') + ({0: '', 15: ' e um quarto', 30: ' e meia', 45: ' e quarenta e cinco'}[mi]); M[m.start(4)] = sp
        else: M[m.start(6)] = sp = num(int(m.group(6)))
        out.append(t[last:m.start()]); out.append(sp); last = m.end()
    out.append(t[last:]); return M, ''.join(out)
def groups(p):
    out = []; last = 0
    for m in RX.finditer(p): out += WRX.findall(p[last:m.start()]); out.append(m.group(1)); last = m.end()
    out += WRX.findall(p[last:]); return out
def agroups(p):
    """alignment groups = narr.groups(p), with number tokens replaced by their spoken words"""
    t = plain(p); M, _ = spoken_map(t); out = []; last = 0; pos = 0
    for m in RX.finditer(p):
        seg = p[last:m.start()]; base = pos
        out += [M.get(base + w.start(), w.group()) for w in WRX.finditer(seg)]
        pos += len(seg); out.append(m.group(1)); pos += len(m.group(1)); last = m.end()
    seg = p[last:]; out += [M.get(pos + w.start(), w.group()) for w in WRX.finditer(seg)]; return out
def newwords():   # surfaces of the new keys, as spoken (lower case), once each
    out = []
    for p in P:
        for w, k in RX.findall(p):
            if k in G and w.lower() not in out: out.append(w.lower())
    return out
def takes():
    from segments import clean
    T = {}
    items = [['seg', f'v.{i+1}.0', clean(spoken_map(plain(p))[1].replace('«', '').replace('»', ''))] for i, p in enumerate(P)]
    T['n01'] = {'voice': MARTA, 'items': items, 'prompt': '\n\n'.join(x[2] for x in items)}
    W = newwords(); half = (len(W) + 1) // 2
    for n, chunk in (('w01', W[:half]), ('w02', W[half:])):
        it = [['word', w, w[0].upper() + w[1:]] for w in chunk]
        T[n] = {'voice': MARTA, 'items': it, 'prompt': '\n\n'.join(x[2] + '.' for x in it)}
    T['t01'] = {'voice': MARTA, 'items': [['title', SID, TITLE]], 'prompt': TITLE + '.'}
    json.dump(T, open(f'{WORK}/takes.json', 'w'), ensure_ascii=False, indent=1)
    for k, v in T.items(): print(k, len(v['items']), len(v['prompt']))
def pages():
    import align
    NARR = {}; os.makedirs(f'{WORK}/out', exist_ok=True)
    for i in range(len(P)):
        a, sr = sf.read(f'{WORK}/seg/seg_v.{i+1}.0.wav'); assert sr == SR
        a = np.concatenate([np.zeros(int(.05 * SR)), a, np.zeros(int(.15 * SR))])
        w44 = f'{WORK}/out/p{i+1}.wav'; sf.write(w44, a, SR); enc(w44, f'{WORK}/out/p{i+1}.mp3')
        w16 = f'{WORK}/out/p{i+1}.16k.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w44, '-ar', '16000', w16], check=True)
        g = agroups(P[i]); assert len(g) == len(groups(P[i])); t = align.align(w16, g); NARR[f'{SID}:{i}'] = t
        gaps = [(g[x], t[x][0] - t[x - 1][1]) for x in range(1, len(t)) if t[x][0] - t[x - 1][1] > 1600]
        print(i + 1, len(g), 'start', t[0][0], 'tail', round(len(a) / SR * 1000 - t[-1][1]), 'gaps', gaps, flush=True)
    # title alignment for the ticking title words
    w16 = f'{WORK}/out/title.16k.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{WORK}/seg/title_{SID}.wav', '-ar', '16000', '-ac', '1', w16], check=True)
    tw = align.align(w16, TITLE.split())
    json.dump({'NARR': NARR, 'tw': tw}, open(f'{WORK}/narr.json', 'w'))
def write():
    s = open(HTML, encoding='utf8').read(); D = json.load(open(f'{WORK}/narr.json')); B = f'{WORK}/build'; os.makedirs(B, exist_ok=True)
    def silence(t, f):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', str(t), '-b:a', '48k', f], check=True); return f
    def h10(p): return hashlib.sha1(open(p, 'rb').read()).hexdigest()[:10]
    # narration pack
    sil = silence(.3, f'{B}/_s3.mp3'); L = []; off = []; en = []; t = 0.0
    for n in range(1, len(P) + 1):
        f = f'{WORK}/out/p{n}.mp3'
        if n > 1: L.append(f"file '{sil}'"); t += dur(sil)
        L.append(f"file '{f}'"); off.append(round(t, 2)); t += dur(f); en.append(round(t, 2))
    open(f'{B}/narr.txt', 'w').write('\n'.join(L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{B}/narr.txt', '-c', 'copy', f'{B}/narr.mp3'], check=True)
    for f in os.listdir(f'{DOC}/audio/book'):
        if f.startswith(SID + '.'): os.remove(f'{DOC}/audio/book/{f}')
    narr = f'audio/book/{SID}.{h10(f"{B}/narr.mp3")}.mp3'; shutil.copy(f'{B}/narr.mp3', f'{DOC}/{narr}')
    PK, _, _ = jc(s, 'const PACK'); PK['narr'][SID] = {'src': narr, 'off': off, 'end': en}; s = setj(s, 'const PACK', PK, separators=(',', ':'))
    v, _, _ = jc(s, 'const NARR'); v.update(D['NARR']); s = setj(s, 'const NARR', v)
    # words: append to the committed words.mp3 (from git, so a rerun does not append twice)
    def append(name, clips, gap):
        base = f'{B}/_orig_{name}'; open(base, 'wb').write(subprocess.run(['git', '-C', ROOT, 'show', f'HEAD:docs/audio/{name}'], capture_output=True, check=True).stdout)
        g = silence(gap, f'{B}/_gap{gap}.mp3'); L = [f"file '{base}'"]; t = dur(base); out = {}
        for key, wav in clips:
            mp3 = B + '/c_' + re.sub(r'[^\w]', '_', key) + '.mp3'; enc(wav, mp3)
            L += [f"file '{g}'", f"file '{mp3}'"]; t += dur(g); d = dur(mp3); out[key] = [round(t, 3), round(t + d, 3)]; t += d
        open(f'{B}/{name}.txt', 'w').write('\n'.join(L))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{B}/{name}.txt', '-c', 'copy', f'{DOC}/audio/{name}'], check=True)
        return out
    W = newwords(); safe = lambda w: re.sub(r'[^\w.-]', '_', w)[:80]; wc = append('words.mp3', [(w, WORK + '/seg/word_' + safe(w) + '.wav') for w in W], .35)
    v, _, _ = jc(s, 'const WCLIP'); v.update(wc); s = setj(s, 'const WCLIP', v)
    tc = append('titles.mp3', [(SID, f'{WORK}/seg/title_{SID}.wav')], .4)
    v, _, _ = jc(s, 'const TCLIP'); v.update(tc); s = setj(s, 'const TCLIP', v)
    s0 = tc[SID][0] * 1000; v, _, _ = jc(s, 'const TWORDS'); v[SID] = [[int(s0 + max(0, x)), int(s0 + y)] for x, y in D['tw']]; s = setj(s, 'const TWORDS', v)
    open(HTML, 'w', encoding='utf8').write(s); print('narr', narr, 'words', len(wc), 'title', tc)
globals()[sys.argv[1]]()
