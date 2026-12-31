#!/usr/bin/env python3
"""Voice-over-only mode: turn the user's audio into numbered lines with exact times (local speech recognition, no upload).

  python transcribe.py <project> <voice file> [--asr ~/.cartoonstory/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8] [--max-words 16]

Long pauses are shortened first (over 0.7 s -> 0.45 s, silence at both ends -> 0.15 s) and clipping is not touched; --keep-pauses leaves the
recording as it is. The user's own file is never changed.

Writes: audio/voiceover.wav (48 kHz mono copy, full quality: this is the voice of the final video), script.json {"lines":[{"text"}]}, audio/timings.json [{id,start,end}] (feed it to
align.py --timings), data/transcript.txt. Long audio is cut at pauses into ~20 s pieces; sentences come from the model's punctuation,
long sentences are split at commas so one line = one shot. CHECK the text: names and numbers may be misheard; fix them in script.json
(keep the same number of lines, or re-run align.py without --timings).
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('voice')
ap.add_argument('--asr', default=os.path.join(os.path.expanduser('~'), '.cartoonstory', 'models', 'sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8'))
ap.add_argument('--max-words', type=int, default=16); ap.add_argument('--keep-pauses', action='store_true'); a = ap.parse_args()
P = a.project; SR = 16000
try: import sherpa_onnx
except ImportError: sys.exit('speech recognition missing: run  python scripts/setup.py --voice')
if not os.path.isdir(a.asr): sys.exit(f'ASR model not found at {a.asr}: run  python scripts/setup.py --voice')
os.makedirs(os.path.join(P, 'audio'), exist_ok=True); os.makedirs(os.path.join(P, 'data'), exist_ok=True)
wav = os.path.join(P, 'audio', 'voiceover.wav')
HQ = 48000; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.voice, '-ac', '1', '-ar', str(HQ), '-f', 'f32le', '-'], capture_output=True).stdout
v = np.frombuffer(pcm, dtype=np.float32).copy()
if len(v) < HQ: sys.exit('this file has no usable sound')
if not a.keep_pauses:   # find quiet runs (10 ms steps, threshold between room noise and speech), shorten the long ones, 15 ms fades at the cuts
    h = HQ // 100; k = len(v) // h; db = 20 * np.log10(np.sqrt((v[:k * h].reshape(k, h) ** 2).mean(1)) + 1e-9); sp = np.percentile(db, 90); fl = np.percentile(db, 5)
    q = db < max(sp - 32, min(fl + 8, sp - 18)); i = 0; pos = 0; parts = []; n = 0
    while i < k:
        if not q[i]: i += 1; continue
        j = i
        while j < k and q[j]: j += 1
        e0, e1 = i == 0, j == k; d = (j - i) / 100; keep = .15 if e0 or e1 else .45
        if d > keep and (e0 or e1 or d > .7):
            c0 = 0 if e0 else i * h + int(HQ * (keep if e1 else keep / 2)); c1 = len(v) if e1 else j * h - int(HQ * (keep if e0 else keep / 2)); parts.append((pos, c0)); pos = c1; n += 1
        i = j
    parts.append((pos, len(v))); f = int(HQ * .015); seg = []
    for s0, s1 in parts:
        if s1 - s0 < 2 * f: continue
        g = v[s0:s1].copy()
        if s0: g[:f] *= np.linspace(0, 1, f)
        if s1 < len(v): g[-f:] *= np.linspace(1, 0, f)
        seg.append(g)
    b4 = len(v) / HQ; v = np.concatenate(seg); print(f'pauses: {n} shortened, {b4:.1f} s -> {len(v) / HQ:.1f} s')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(HQ), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', wav], input=v.tobytes(), check=True)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0; dur = len(x) / SR
hop = SR // 100; n = len(x) // hop; rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)); thr = max(0.006, 0.04 * rms.max())
quiet = rms < thr
# cut points: middle of pauses >= 0.25 s, aiming at ~20 s pieces (hard max 28 s)
cuts = [0]; f = 0; last = 0
while f < n:
    if f - last > 1500:
        best = None
        for g in range(last + 1200, min(n, last + 2800)):
            if quiet[g]:
                e = g
                while e < n and quiet[e]: e += 1
                if e - g >= 25: best = (g + e) // 2; break
        cut = best or min(n, last + 2800); cuts.append(cut); last = cut; f = cut
    f += 1
cuts.append(n)
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{a.asr}/encoder.int8.onnx", decoder=f"{a.asr}/decoder.int8.onnx", joiner=f"{a.asr}/joiner.int8.onnx",
                                                    tokens=f"{a.asr}/tokens.txt", model_type="nemo_transducer", num_threads=max(1, min(4, os.cpu_count() or 2)))
words = []   # (word, start)
for i in range(len(cuts) - 1):
    s0, s1 = cuts[i] * hop, cuts[i + 1] * hop
    if s1 - s0 < SR * 0.2: continue
    st = rec.create_stream(); st.accept_waveform(SR, x[s0:s1]); rec.decode_stream(st); r = st.result
    toks, ts = list(r.tokens), list(r.timestamps)
    cur, cst = '', None
    for tk, tt in zip(toks, ts):
        if tk.startswith('▁') or tk.startswith(' '):
            if cur: words.append((cur, cst))
            cur, cst = tk.lstrip('▁ '), s0 / SR + tt
        else:
            if cst is None: cst = s0 / SR + tt
            cur += tk
    if cur: words.append((cur, cst))
    print(f'  piece {i + 1}/{len(cuts) - 1}: {(s1 - s0) / SR:.1f}s', flush=True)
if not words: sys.exit('no speech recognised: is this a voice recording?')
# sentences, then split long ones at commas / midpoints
lines, cur = [], []
for w, t in words:
    cur.append((w, t))
    if re.search(r'[.?!…]["\')]?$', w): lines.append(cur); cur = []
if cur: lines.append(cur)
out = []
for L in lines:
    while len(L) > a.max_words:
        cut = None
        for k in range(min(len(L) - 3, a.max_words), 3, -1):
            if L[k - 1][0].endswith((',', ';', ':', '—')): cut = k; break
        cut = cut or len(L) // 2
        out.append(L[:cut]); L = L[cut:]
    out.append(L)
timings = []
for i, L in enumerate(out):
    start = L[0][1]; end = out[i + 1][0][1] if i + 1 < len(out) else dur
    timings.append({'id': f's{i + 1:03d}', 'start': round(start, 3), 'end': round(end, 3), 'text': ' '.join(w for w, _ in L)})
json.dump({'title': '', 'source': 'voice-over', 'lines': [{'text': t['text']} for t in timings]}, open(os.path.join(P, 'script.json'), 'w', encoding='utf-8'), indent=1)
json.dump(timings, open(os.path.join(P, 'audio', 'timings.json'), 'w', encoding='utf-8'), indent=1)
open(os.path.join(P, 'data', 'transcript.txt'), 'w', encoding='utf-8').write('\n'.join(f"{i + 1:3d} [{t['start']:7.2f}] {t['text']}" for i, t in enumerate(timings)))
print(f'{dur:.1f} s of audio -> {len(timings)} lines ({len(words)} words). Read data/transcript.txt and fix misheard names/numbers in script.json.')
