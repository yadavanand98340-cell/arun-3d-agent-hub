#!/usr/bin/env python3
"""Join the story files, fit every shot to the voice, and place the sound cues.

  python build.py <project>            needs script.json, story.json (cast, sets), shots/*.json (lists of shots, in name order),
                                       audio/voice.wav|voiceover.* and audio/timings.json (from tts.py or transcribe.py)
Writes timeline.json. Every shot has "l": the script line number it starts on (1-based), and optionally "at": 0..1 = how far into that
line it starts (for two or three shots inside one line). Shots run until the next shot starts.
Without a voice yet it uses 165 words a minute, so you can preview early."""
import argparse, glob, json, os, re, subprocess, sys
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('project'); a = ap.parse_args(); P = a.project
J = lambda *p: json.load(open(os.path.join(P, *p), encoding='utf-8'))
lines = [l['text'] if isinstance(l, dict) else l for l in J('script.json')['lines']]; story = J('story.json')
shots = []
for f in sorted(glob.glob(os.path.join(P, 'shots', '*.json'))):
    try: part = json.load(open(f, encoding='utf-8'))
    except Exception as e: sys.exit(f'{os.path.basename(f)} is not valid JSON: {e}')
    for s in part: s.setdefault('_f', os.path.basename(f)); shots.append(s)
if not shots: sys.exit('no shots in shots/*.json')
MY = story.get('items') or {}   # own items: story.json "items": {"mop": {"parts": [...]}}; use the name like any other item
def own(v):
    if isinstance(v, list): return [own(q) for q in v]
    if not isinstance(v, dict): return v
    v = {k: own(q) for k, q in v.items()}
    if isinstance(v.get('hold'), str) and v['hold'] in MY: v['hold'] = {'k': 'make', **MY[v['hold']]}
    if isinstance(v.get('hold'), dict) and isinstance(v['hold'].get('k'), str) and v['hold']['k'] in MY: v['hold'] = {**MY[v['hold']['k']], **v['hold'], 'k': 'make'}
    if isinstance(v.get('item'), str) and v['item'] in MY: v = {**MY[v['item']], **v, 'item': 'make'}
    if isinstance(v.get('k'), str) and v['k'] in MY and 'at' in v and isinstance(v['at'], list): v = {**MY[v['k']], **v, 'k': 'build'}
    return v
shots = own(shots); story['sets'] = own(story.get('sets') or {})
aud = next((os.path.join('audio', n) for n in ('voiceover.wav', 'voiceover.mp3', 'voice.wav') if os.path.exists(os.path.join(P, 'audio', n))), None)
tp = os.path.join(P, 'audio', 'timings.json'); env = None
if aud and os.path.exists(tp):
    T = json.load(open(tp, encoding='utf-8')); 
    if len(T) != len(lines): sys.exit(f'timings.json has {len(T)} lines, script.json has {len(lines)}: make the voice again (tts.py) or transcribe again')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(P, aud), '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
    x = np.abs(np.frombuffer(raw, np.int16).astype(float)); dur = len(x) / 16000; n = len(x) // 640; e = np.sqrt((x[:n * 640].reshape(n, 640) ** 2).mean(1)); e = e / (np.percentile(e, 95) + 1); env = [round(float(min(1, v)), 2) for v in e]
    st = [0.0 if i == 0 else float(q['start']) for i, q in enumerate(T)]; en = st[1:] + [dur]
else:
    print('no voice yet: estimated timing (165 words a minute)'); st = []; t = 0.0
    for l in lines: st.append(t); t += max(.6, len(l.split()) * 60 / 165 + .2)
    en = st[1:] + [t]; dur = t; aud = None
S = []
for i, s in enumerate(shots):
    k = s.get('l')
    if not isinstance(k, int) or not 1 <= k <= len(lines): sys.exit(f"{s['_f']} shot {i + 1}: \"l\" must be a script line number 1..{len(lines)}")
    S.append(st[k - 1] + float(s.get('at', 0)) * (en[k - 1] - st[k - 1]) - (.06 if i and not s.get('at') else 0))
for i in range(1, len(S)):
    if S[i] <= S[i - 1]: sys.exit(f"shot {i + 1} ({shots[i]['_f']}, line {shots[i]['l']}) starts before the shot in front of it: check \"l\" and \"at\"")
S[0] = 0.0; tail = float(story.get('tail', 1.2))
for i, s in enumerate(shots): s['duration'] = round((S[i + 1] if i + 1 < len(S) else dur + tail) - S[i], 3); s['t0'] = round(S[i], 3); s['id'] = s.get('id') or f's{i + 1:03d}'
hit = {l for s in shots for l in [s['l']]}; miss = [i + 1 for i in range(len(lines)) if i + 1 not in hit and en[i] - st[i] > 2.6]
if miss: print('lines longer than 2.6 s without their own shot:', miss[:30])
tl = {'fps': story.get('fps', 25), 'title': story.get('title', ''), 'cast': story['cast'], 'sets': story.get('sets', {}), 'shots': shots, 'music': story.get('music', 'story')}
if aud: tl['audio'] = aud.replace('\\', '/')
if env: tl['env'] = env
if os.path.exists(os.path.join(P, 'audio', 'soundtrack.wav')): tl['soundtrack'] = 'audio/soundtrack.wav'
json.dump(tl, open(os.path.join(P, 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump([{'n': i + 1, 'start': round(st[i], 2), 'end': round(en[i], 2), 'text': l} for i, l in enumerate(lines)], open(os.path.join(P, 'data', 'lines.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
d = sorted(s['duration'] for s in shots); print(f'timeline.json: {len(shots)} shots, {dur + tail:.1f} s, median shot {d[len(d) // 2]:.2f} s, {len(shots) / (dur + tail) * 60:.0f} shots a minute')
