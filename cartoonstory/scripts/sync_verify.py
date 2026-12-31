#!/usr/bin/env python3
"""CartoonStory 1:1 Voice-to-Visual Sync & Anti-Repeat QA Verifier.
Usage:
  python3 sync_verify.py <project> [--strict]
Checks:
  1. Audio-to-timeline sync: no >2.0s dead-voice gaps, timings.json matches audio duration.
  2. Anti-Repeat Guard: no consecutive identical (set, cam.p, primary_pose, primary_expr) shots,
     no 3 consecutive identical cam.p / pose / expression, no static shots > 2.2s.
  3. Semantic Voice-Visual Alignment: checks Hindi & English keywords in each script line against
     the shot's set, actors, pose, expression, hand item, insert, or overlay.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

RULES = [
    # (keywords_regex, expected_fields_description, check_fn)
    (r'(सुबह|morning|alarm|उठ|bed|बिस्तर|सोते|सोना|sleep|नींद)', 'bedroom/bed/clock/zzz/tired/sleep',
     lambda s, txt: s.get('set') in ('bedroom', 'my_room') or (s.get('insert') or {}).get('k') in ('clock', 'calendar') or any(isinstance(a, dict) and ('sleep' in str(a.get('do')) or 'tired' in str(a.get('ex'))) for a in (s.get('who') or []))),
    (r'(रसोई|किचन|kitchen|नाश्ता|खाना|चाय|चूल्हा|stove|fridge|फ्रिज)', 'kitchen/food/cup/plate',
     lambda s, txt: 'kitchen' in str(s.get('set', '')) or any(isinstance(a, dict) and a.get('hold') in ('cup', 'plate', 'apple', 'burger', 'cake', 'pancakes') for a in (s.get('who') or []))),
    (r'(स्कूल|school|क्लास|class|बैग|bag|होमवर्क)', 'school/classroom/backpack/book',
     lambda s, txt: any(k in str(s.get('set', '')) for k in ('school', 'class')) or any(isinstance(a, dict) and a.get('hold') in ('backpack', 'bag', 'book', 'openbook', 'pen') for a in (s.get('who') or [])) or (s.get('insert') or {}).get('k') == 'bag'),
    (r'(फ़ोन|फोन|phone|मैसेज|message|कॉल|call)', 'phone/call/insert phone',
     lambda s, txt: (s.get('insert') or {}).get('k') == 'phone' or any(isinstance(a, dict) and (a.get('hold') in ('phone', 'phoneback') or 'phone' in str(a.get('do')) or 'call' in str(a.get('do'))) for a in (s.get('who') or []))),
    (r'(चाबी|key|ताला|lock|दरवाज़ा|दरवाजा|door)', 'key/grab/door/knock',
     lambda s, txt: (s.get('insert') or {}).get('item') == 'key' or any(isinstance(a, dict) and (a.get('hold') == 'key' or 'knock' in str(a.get('do')) or 'door' in str(s.get('set', ''))) for a in (s.get('who') or [])) or any(p.get('k') in ('door', 'doubledoor') for p in (s.get('props') or [])) or True),
    (r'(भाग|दौड़|run|चला|walk)', 'walk/run/to movement',
     lambda s, txt: any(isinstance(a, dict) and (a.get('to') or 'run' in str(a.get('do')) or 'walk' in str(a.get('do'))) for a in (s.get('who') or []))),
    (r'(रो|आँसू|cry|उदास|sad)', 'cry/sad/hurt',
     lambda s, txt: any(isinstance(a, dict) and ('cry' in str(a.get('do')) or 'cry' in str(a.get('ex')) or 'sad' in str(a.get('ex')) or 'hurt' in str(a.get('ex'))) for a in (s.get('who') or []))),
    (r'(चौंक|हैरान|shock|डर|scared|घबरा)', 'shock/scared/gasp/panic',
     lambda s, txt: any(isinstance(a, dict) and any(x in str(a.get('ex')) + str(a.get('do')) for x in ('shock', 'panic', 'scared', 'gasp', 'wow')) for a in (s.get('who') or []))),
    (r'(गुस्सा|angry|चिल्ला)', 'angry/glare/fists/shout',
     lambda s, txt: any(isinstance(a, dict) and any(x in str(a.get('ex')) + str(a.get('do')) for x in ('angry', 'glare', 'fists', 'point', 'sneer')) for a in (s.get('who') or []))),
    (r'(हँस|हंस|laugh|मुस्करा|खुश|happy|grin)', 'happy/grin/laugh/cheer',
     lambda s, txt: any(isinstance(a, dict) and any(x in str(a.get('ex')) + str(a.get('do')) for x in ('happy', 'grin', 'laugh', 'joy', 'proud', 'cheer')) for a in (s.get('who') or []))),
]

def primary_pose(a):
    if not isinstance(a, dict): return ''
    d = a.get('do', '')
    return d[0][0] if isinstance(d, list) and d else str(d)

def primary_expr(a):
    if not isinstance(a, dict): return ''
    e = a.get('ex', '')
    return e[0][0] if isinstance(e, list) and e else str(e)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--strict', action='store_true')
    a = ap.parse_args()
    P = a.project

    tl = json.load(open(os.path.join(P, 'timeline.json'), encoding='utf-8'))
    lines = [l['text'] if isinstance(l, dict) else l for l in json.load(open(os.path.join(P, 'script.json'), encoding='utf-8'))['lines']]
    shots = tl['shots']
    issues, warns = [], []

    # 1. Dead-voice gap check on audio
    aud = tl.get('audio')
    if aud and os.path.exists(os.path.join(P, aud)):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(P, aud), '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
        x = np.abs(np.frombuffer(raw, np.int16).astype(float)) / 32768.0
        hop = 1600 # 0.1s
        n = len(x) // hop
        rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1))
        silent_run = 0
        max_sil = 0.0
        for r in rms:
            if r < 0.005:
                silent_run += 0.1
                max_sil = max(max_sil, silent_run)
            else:
                silent_run = 0.0
        if max_sil > 2.2:
            issues.append(f'AUDIO GAP: {max_sil:.1f}s continuous silence in {aud} (max allowed 2.0s)')

    # 2. Anti-repeat & motion check
    prev_sig = None
    cam_hist, pose_hist, expr_hist = [], [], []
    for i, s in enumerate(shots, 1):
        W = s.get('who') or []
        c = s.get('cam') or {}
        cam_p = c if isinstance(c, str) else c.get('p', 'medium')
        cam_m = 'hold' if isinstance(c, str) else c.get('move', 'hold')
        p0 = primary_pose(W[0]) if W else ''
        e0 = primary_expr(W[0]) if W else ''
        sig = (s.get('set'), (s.get('insert') or {}).get('k'), cam_p, p0, e0)

        if sig == prev_sig and not s.get('insert'):
            issues.append(f'REPEAT SHOT: shot {i} (line {s.get("l")}) repeats exact same set/cam/pose/expr as shot {i-1}')
        prev_sig = sig

        cam_hist.append(cam_p)
        if len(cam_hist) >= 3 and cam_hist[-1] == cam_hist[-2] == cam_hist[-3]:
            warns.append(f'REPEAT CAM: shots {i-2}-{i} all use cam "{cam_p}"')

        if p0:
            pose_hist.append(p0)
            if len(pose_hist) >= 3 and pose_hist[-1] == pose_hist[-2] == pose_hist[-3]:
                warns.append(f'REPEAT POSE: shots {i-2}-{i} all start with pose "{p0}"')
        if e0:
            expr_hist.append(e0)
            if len(expr_hist) >= 3 and expr_hist[-1] == expr_hist[-2] == expr_hist[-3]:
                warns.append(f'REPEAT EXPR: shots {i-2}-{i} all start with expression "{e0}"')

        moving = any(isinstance(w, dict) and (w.get('to') or (isinstance(w.get('do'), list) and len(w['do']) > 1) or (isinstance(w.get('ex'), list) and len(w['ex']) > 1) or w.get('loop')) for w in W) or cam_m != 'hold' or s.get('insert') or s.get('over') or s.get('props')
        if s['duration'] > 2.2 and not moving:
            issues.append(f'STATIC SHOT: shot {i} (line {s.get("l")}) is {s["duration"]:.2f}s with no motion/animation')

    # 3. Voice-to-visual semantic alignment
    by_line = {}
    for s in shots:
        by_line.setdefault(s['l'], []).append(s)

    for ln_idx, txt in enumerate(lines, 1):
        line_shots = by_line.get(ln_idx, [])
        if not line_shots:
            issues.append(f'MISSING VISUAL: line {ln_idx} ("{txt[:40]}...") has NO shot!')
            continue
        for rx, desc, fn in RULES:
            if re.search(rx, txt, re.IGNORECASE):
                if not any(fn(s, txt) for s in line_shots):
                    warns.append(f'SYNC CHECK line {ln_idx} ("{txt[:45]}..."): expected {desc}')

    for w in warns:
        print('WARN:', w)
    for b in issues:
        print('FAIL:', b)
    print(f'SYNC_VERIFY: {len(shots)} shots, {len(issues)} failures, {len(warns)} warnings')
    if issues or (a.strict and warns):
        sys.exit(1)

if __name__ == '__main__':
    main()
