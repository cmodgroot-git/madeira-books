#!/usr/bin/env python3
"""Re-voice a published retelling (Dec 2026): women narrators -> Beatriz, men -> Carlos (the other-voice lines swap too).
Titles keep their existing clip. Uses old.py's segment, cut and align logic; WORK defaults to /home/claude/work/rv/b<N>b.
  revoice.py <cfg> takes     # WORK/segs.json + takes.json (n01, n02, [o01]); record each, cut with tools/rerecord/cuttake.py
  revoice.py <cfg> audio     # page mp3s + NARR timings
  revoice.py <cfg> apply     # new narration pack + NARR into docs/index.html"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
cfg, step = sys.argv[1], sys.argv[2]
N = str(json.load(open(cfg))['n']); os.environ.setdefault('WORK', f'/home/claude/work/rv/b{N}b')
src = open(os.path.join(HERE, 'old.py'), encoding='utf8').read().rsplit('globals()[sys.argv[2]]()', 1)[0]
sys.argv = [os.path.join(HERE, 'old.py'), cfg, step]
g = {'__file__': os.path.join(HERE, 'old.py'), '__name__': 'old'}; exec(compile(src, 'old.py', 'exec'), g)
g['VOICE'].update({'M': 'IOntNi3WhlrGbqLWGi61', 'P': 'yLNlwWeETM7NDHPI4qEL'})   # Beatriz, Carlos
def takes():
    g['takes'](); W = g['WORK']; T = json.load(open(f'{W}/takes.json')); T.pop('t01', None)
    json.dump(T, open(f'{W}/takes.json', 'w'), ensure_ascii=False, indent=1)
def audio():
    import numpy as np, soundfile as sf, subprocess
    sys.path.insert(0, HERE); import align; from narr import groups
    W, A, P, NP, SID, N_ = g['WORK'], g['A'], g['P'], g['NP'], g['SID'], g['N']
    S = json.load(open(f'{W}/segs.json')); NARR = {}; SR = 44100
    for n in range(1, NP + 1):
        parts = []
        for j, k in enumerate(sorted(s[2] for s in S if s[1] == n)):
            a, sr = sf.read(f'{W}/seg/seg_{N_}b.{n}.{k}.wav'); assert sr == SR
            if j: parts.append(np.zeros(int(.3 * SR)))
            parts.append(a)
        a = np.concatenate([np.zeros(int(.05 * SR))] + parts + [np.zeros(int(.15 * SR))])
        w44 = f'{A}/out/p{n}.wav'; sf.write(w44, a, SR); g['enc'](w44, f'{A}/out/p{n}.mp3')
        w16 = f'{A}/wav/p{n}.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w44, '-ar', '16000', w16], check=True)
        gr = groups(P[n - 1]); t = align.align(w16, gr); NARR[f'{SID}:{n-1}'] = t
        gaps = [(gr[x], t[x][0] - t[x-1][1]) for x in range(1, len(t)) if t[x][0] - t[x-1][1] > 1600]
        print(n, len(gr), 'start', t[0][0], 'tail', round(len(a) / SR * 1000 - t[-1][1]), 'gaps', gaps, flush=True)
    json.dump({'NARR': NARR}, open(f'{A}/data.json', 'w'))
def apply():
    import subprocess
    W, A, NP, SID, HTML = g['WORK'], g['A'], g['NP'], g['SID'], g['HTML']; dur, jc, setj = g['dur'], g['jc'], g['setj']
    s = open(HTML, encoding='utf8').read(); T = f'{W}/build'
    sil = f'{T}/_sil3.mp3'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '0.3', '-b:a', '48k', sil], check=True)
    L = []; off = []; en = []; t = 0.0
    for n in range(1, NP + 1):
        f = f'{A}/out/p{n}.mp3'
        if n > 1: L.append(f"file '{sil}'"); t += dur(sil)
        L.append(f"file '{f}'"); off.append(round(t, 2)); t += dur(f); en.append(round(t, 2))
    open(f'{T}/narr.txt', 'w').write('\n'.join(L))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{T}/narr.txt', '-c', 'copy', f'{T}/narr.mp3'], check=True)
    narr = g['hashed'](f'{T}/narr.mp3', 'audio/book', 'mp3')
    PK, _, _ = jc(s, 'const PACK'); PK['narr'][SID] = {'src': narr, 'off': off, 'end': en}; s = setj(s, 'const PACK', PK, separators=(',', ':'))
    D = json.load(open(f'{A}/data.json')); v, _, _ = jc(s, 'const NARR'); v.update(D['NARR']); s = setj(s, 'const NARR', v)
    open(HTML, 'w', encoding='utf8').write(s); print(SID, 'narr', narr)
{'takes': takes, 'audio': audio, 'apply': apply}[step]()
