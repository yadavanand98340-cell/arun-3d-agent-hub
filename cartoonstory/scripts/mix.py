#!/usr/bin/env python3
"""Voice + a few real sounds + quiet music -> audio/soundtrack.wav (-14 LUFS).
  python mix.py <project> [--music path/to/track.mp3 | none]
Sounds come from the shots: "sfx": [["name", 0..1 position in the shot, volume 0..1], ...] (names: assets/sfx/README.md, plus made-in-code
thud ting clank pop whoosh riser beep boom). Footsteps and "hit" overlays get their sound by themselves.
Music follows story.json "music": [[line, "play"], [line, "tense"], [line, "warm"], [line, "none"]] or one mood name."""
import argparse, json, os, subprocess, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--music'); a = ap.parse_args(); P = a.project
tl = json.load(open(os.path.join(P, 'timeline.json'), encoding='utf-8')); LN = json.load(open(os.path.join(P, 'data', 'lines.json'), encoding='utf-8'))
if not tl.get('audio'): sys.exit('no voice yet')
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).copy()
vox = load(os.path.join(P, tl['audio'])); N = int(sum(s['duration'] for s in tl['shots']) * SR) + SR // 10; vox = np.pad(vox, (0, max(0, N - len(vox))))[:N]
vox = signal.sosfilt(signal.butter(2, 75, 'high', fs=SR, output='sos'), vox); ref = np.percentile(np.abs(vox[np.abs(vox) > .01]), 97) if np.any(np.abs(vox) > .01) else .3; vox = np.tanh(vox / ref * .9) * .75
rng = np.random.default_rng(4); T = lambda d: np.arange(int(d * SR)) / SR; lp = lambda x, f: signal.sosfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x); bp = lambda x, f, g: signal.sosfilt(signal.butter(2, [f, g], 'band', fs=SR, output='sos'), x)
def made(n):
    if n == 'thud': t = T(.5); return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 8) + 40) / SR) * np.exp(-t * 9) + lp(rng.standard_normal(len(t)), 700) * np.exp(-t * 28) * .5
    if n == 'boom': t = T(1.4); return np.sin(2 * np.pi * np.cumsum(60 * np.exp(-t * 3) + 32) / SR) * np.exp(-t * 2.6)
    if n == 'ting': t = T(1.3); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * g for f, d, g in ((2093, 4, .5), (3140, 5, .3), (4710, 8, .15)))
    if n == 'clank': t = T(.6); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * g for f, d, g in ((410, 9, .5), (977, 11, .4), (1530, 14, .3), (2380, 18, .2))) + bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 60) * .6
    if n == 'pop': t = T(.12); return np.sin(2 * np.pi * np.cumsum(420 + 500 * t / .12) / SR) * np.exp(-t * 30)
    if n == 'whoosh': t = T(.45); return bp(rng.standard_normal(len(t)), 300, 2600) * np.sin(np.pi * t / .45) ** 2
    if n == 'riser': t = T(1.4); return lp(np.sin(2 * np.pi * np.cumsum(180 + 500 * (t / 1.4) ** 2) / SR), 1800) * (t / 1.4) ** 2 * .5
    if n == 'beep': t = T(.16); return np.sin(2 * np.pi * 990 * t) * np.minimum(1, (.16 - t) * 60)
cache = {}
def snd(n):
    if n not in cache:
        f = os.path.join(SK, 'assets', 'sfx', n + '.ogg'); x = load(f) if os.path.exists(f) else made(n)
        if x is None: print('unknown sound', n); x = np.zeros(10)
        k = np.abs(x).max() or 1; h = int(np.argmax(np.abs(x) > .25 * k)); h = h if h < SR * .5 else 0; cache[n] = (x[max(0, h - 200):] / k)
    return cache[n]
fx = np.zeros(N); cnt = 0
def put(n, t, g=.7, L=4.0):
    global cnt
    x = snd(n)[: int(L * SR)].copy(); f = min(len(x), int(.25 * SR)); 
    if len(x) >= int(L * SR) - 5: x[-f:] *= np.linspace(1, 0, f)
    i = int(max(0, t) * SR); j = min(N, i + len(x))
    if i < N: fx[i:j] += x[: j - i] * g * .34; cnt += 1
SOFT = {'park', 'forest', 'farm', 'playground', 'suburb', 'beach', 'desert', 'snow', 'mountain', 'graveyard'}; WOOD = {'livingroom', 'bedroom', 'classroom', 'gym', 'restaurant', 'bossoffice'}
t0 = 0.0
for i, s in enumerate(tl['shots']):
    d = s['duration']
    for q in s.get('sfx') or []: put(q[0], t0 + (q[1] if len(q) > 1 else 0) * d, q[2] if len(q) > 2 else .7, q[3] if len(q) > 3 else max(1.2, d + .3))
    for o in s.get('over') or []:
        if o['k'] == 'hit' and not s.get('sfx'): put('thud', t0 + o.get('at', 0) * d, .9)
    cam = s.get('cam') or {}; cam = cam if isinstance(cam, str) else cam.get('p', 'medium')
    for w in (s.get('who') or [])[:2]:
        if isinstance(w, dict) and w.get('to') and cam in ('wide', 'full', 'low', 'follow', 'two') and not s.get('nosteps'):
            L = float(np.hypot(w['to'][0] - w['at'][0], w['to'][1] - w['at'][1])); do = w.get('do'); do = do if isinstance(do, str) else (do[0][0] if do else ''); run = do == 'run' or L / d > 1.35
            if do in ('', 'walk', 'run', 'march') and L > .2:
                k = 'grass' if s.get('set') in SOFT else 'wood' if s.get('set') in WOOD else 'concrete'; st = .23 if run else .36; m = 3 if k == 'grass' else 5; g0, g1 = w.get('go', [0, 1]); q = 0; t = g0 * d
                while t < min(d, g1 * d): put(f'footstep_{k}_{q % m:03d}', t0 + t, .3); q += 1; t += st
    t0 += d
# ---- music: soft plucks + pad, one mood per section ----
mus = np.zeros(N); arg = a.music or (tl['music'] if isinstance(tl.get('music'), str) and '.' in tl['music'] else None); mood = tl.get('music', 'story')
if arg and arg != 'none':
    f = arg if os.path.isabs(arg) else os.path.join(P, arg); x = load(f); 
    if len(x) < 10: sys.exit(f'cannot read music {f}')
    x = np.tile(x, N // len(x) + 1)[:N]; mus = x / (np.sqrt((x ** 2).mean()) + 1e-9) * .1
elif arg != 'none':
    MO = {'play': (112, [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)], .9, 0), 'warm': (84, [(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)], .7, 0), 'tense': (96, [(-3, 0, 4), (-3, 0, 5), (-4, 0, 3), (-5, -1, 2)], .8, -12), 'sad': (70, [(-3, 0, 4), (5, 9, 12), (0, 4, 7), (-5, -1, 2)], .7, 0), 'epic': (120, [(-3, 0, 4), (5, 9, 12), (0, 4, 7), (7, 11, 14)], 1.0, -12)}
    sec = [[1, 'play']] if mood == 'story' else [[1, mood]] if isinstance(mood, str) else mood; hz = lambda n: 261.63 * 2 ** (n / 12)
    def pluck(f, d, br): t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + .15 * np.sin(8 * np.pi * f * t) * np.exp(-t * 16)) * np.exp(-t * br) * np.minimum(1, t * 400)
    for q, (ln, m) in enumerate(sec):
        s0 = LN[min(len(LN), int(ln)) - 1]['start'] if ln > 1 else 0.0; s1 = LN[min(len(LN), int(sec[q + 1][0])) - 1]['start'] if q + 1 < len(sec) else N / SR
        if m not in MO or s1 <= s0: continue
        bpm, ch, g, oc = MO[m]; b = 60 / bpm; buf = np.zeros(int((s1 - s0) * SR) + SR); bar = 0; t = 0.0
        while t < s1 - s0:
            c = ch[bar % 4]; var = bar // 4 % 4
            pt = {'play': [(0, 0, 0), (.5, 1, 12), (1, 2, 12), (1.5, 1, 12), (2.5, 2, 12), (3, 1, 12), (3.5, 0, 24)], 'warm': [(0, 0, 12), (1, 1, 12), (2, 2, 12), (3, 1, 24)], 'tense': [(k * .5, k % 3, 12) for k in range(8)], 'sad': [(0, 0, 12), (1.5, 1, 12), (2.5, 2, 12)], 'epic': [(k * .5, (k * 2) % 3, 12) for k in range(8)]}[m]
            for u, n, o in pt:
                if var == 1 and u in (.5, 2.5) or var == 3 and u == 3.5: continue
                x = pluck(hz(c[n] + o + oc), 1.1, 5 if m in ('play', 'tense', 'epic') else 2.6) * (.5 if u else .7); i = int((t + u * b) * SR); j = min(len(buf), i + len(x)); 
                if i < len(buf): buf[i:j] += x[: j - i]
            L = int(4 * b * SR * 1.15); tt = np.arange(L) / SR; pad = sum(np.sin(2 * np.pi * hz(k - 12 + oc) * tt * (1 + e)) for k in c for e in (-.0015, .0015)) * .1 * np.minimum(1, tt / .7) * np.minimum(1, (L / SR - tt) / .7); i = int(t * SR); j = min(len(buf), i + L); buf[i:j] += pad[: j - i]
            bs = pluck(hz(c[0] - 24 + (0 if oc else 0)), 1.0, 3) * .8
            for u in ((0, 2) if m != 'sad' else (0,)): i = int((t + u * b) * SR); j = min(len(buf), i + len(bs)); buf[i:j] += bs[: max(0, j - i)]
            if m == 'epic' or m == 'tense':
                for u in range(4 if m == 'epic' else 2): x = made('thud')[: SR // 4] * .5; i = int((t + u * b * (1 if m == 'epic' else 2)) * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[: max(0, j - i)]
            t += 4 * b; bar += 1
        n = int((s1 - s0) * SR); buf = buf[:n]; ir = rng.standard_normal(int(1.2 * SR)) * np.exp(-T(1.2) * 4.5); ir = lp(ir, 3800); ir /= np.sqrt((ir ** 2).sum()); buf = lp(buf, 4200) + signal.fftconvolve(buf, ir)[:n] * .35; f = min(n // 2, int(.6 * SR)); buf[:f] *= np.linspace(0, 1, f); buf[-f:] *= np.linspace(1, 0, f); buf = buf / (np.sqrt((buf ** 2).mean()) + 1e-9) * .085 * g; i = int(s0 * SR); j = min(N, i + n); mus[i:j] += buf[: j - i]
hop = SR // 50; e = np.abs(vox[: N // hop * hop]).reshape(-1, hop).mean(1); e = np.clip(e / (np.percentile(e, 92) + 1e-9), 0, 1); v = 0.0; D = np.zeros(len(e))
for i, q in enumerate(e): v = q if q > v else v * .955; D[i] = v
duck = np.interp(np.arange(N), np.arange(len(D)) * hop, 1 - .45 * D); fade = np.minimum(1, np.minimum(np.arange(N) / (SR * 1.2), (N - np.arange(N)) / (SR * 1.6)))
out = np.tanh(vox + fx * .9 + mus * duck * fade); tmp = os.path.join(P, 'audio', '_m.wav'); fin = os.path.join(P, 'audio', 'soundtrack.wav'); wavfile.write(tmp, SR, (out / np.abs(out).max() * .9 * 32767).astype(np.int16))
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f"loudnorm=I=-14:TP=-1.5:LRA=8:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", '-ar', str(SR), fin], check=True); os.remove(tmp)
tl['soundtrack'] = 'audio/soundtrack.wav'; json.dump(tl, open(os.path.join(P, 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False); print(f'soundtrack.wav {N / SR:.1f} s, {cnt} sounds ({cnt / (N / SR) * 60:.0f} a minute, steps included)')
