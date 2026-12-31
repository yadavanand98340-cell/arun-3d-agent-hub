#!/usr/bin/env python3
"""Free voice-over on this computer (Kokoro), checked by speech recognition.

  python voice.py <project> --samples              all 14 voices read the first lines -> audio/samples/*.wav
  python voice.py <project> --voice puck [--speed 1.0]     the whole script -> audio/voice.wav + audio/timings.json
Voices: puck michael fenrir adam liam onyx (US men) george fable (UK men) heart bella nova sarah (US women) emma lily (UK women).
Optional audio/lexicon.json {"word": "how to say it"} fixes words the voice reads badly. A line in script.json may have "gap": seconds of silence after it."""
import argparse, json, os, subprocess, sys
import tts
err = os.open(os.devnull, os.O_WRONLY)   # hide the model's own log lines
if not os.environ.get('CARTOON_DEBUG'): os.dup2(err, 2); sys.stderr = open(1, 'w', closefd=False)
MD = os.path.join(os.path.expanduser('~'), '.cartoonstory', 'models'); K = os.path.join(MD, 'kokoro-multi-lang-v1_0'); A = os.path.join(MD, 'sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8')
ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--voice', default='puck'); ap.add_argument('--speed', type=float, default=1.0); ap.add_argument('--samples', action='store_true'); ap.add_argument('--nocheck', action='store_true'); a = ap.parse_args(); P = a.project
if not os.path.isdir(K): sys.exit('voice model missing: run  python scripts/setup.py --voice')
if a.voice not in tts.VOICES: sys.exit('unknown voice, use one of: ' + ' '.join(tts.VOICES))
L = json.load(open(os.path.join(P, 'script.json'), encoding='utf-8'))['lines']; lp = os.path.join(P, 'audio', 'lexicon.json'); lex = json.load(open(lp, encoding='utf-8')) if os.path.exists(lp) else {}
def fix_words(rows, K, P, lex):
    """The voice silently skips words it does not know. Build the missing ones (plurals, -ed, -ing, 's, contractions) from known words."""
    import re
    know = {}
    for l in open(os.path.join(K, 'lexicon-us-en.txt'), encoding='utf-8'):
        w, _, p = l.strip().partition(' '); know.setdefault(w.lower(), p.split())
    know = {k: v for k, v in know.items() if v}; extra = {}; lost = set(); VL = set('ptkfθ'); SB = set('szʃʒ') | {'ʧ', 'ʤ', 'tʃ', 'dʒ'}
    CON = {"'s": None, "'re": ' are', "'ve": ' have', "'ll": ' will', "'d": ' would', "n't": ' not'}
    def s_end(p): return p + (['ᵻ', 'z'] if p[-1] in SB else ['s'] if p[-1] in VL else ['z'])
    def make(w):
        if w in know: return know[w]
        for a_, b_ in ((w[:-1], 's'), (w[:-2], 's'), (w[:-3] + 'y' if w.endswith('ies') else '', 's'), (w[:-2], "'s")):
            if b_ == 's' and w.endswith('s') and a_ in know: return s_end(know[a_])
            if b_ == "'s" and w.endswith("'s") and a_ in know: return s_end(know[a_])
        if w.endswith('ed'):
            for b in (w[:-2], w[:-1], w[:-3], w[:-3] + 'y'):
                if b in know: p = know[b]; return p + (['ᵻ', 'd'] if p[-1] in 'td' else ['t'] if p[-1] in VL | SB - set('zʒ') else ['d'])
        if w.endswith('ing'):
            for b in (w[:-3], w[:-3] + 'e', w[:-4]):
                if b in know: return know[b] + ['ɪ', 'ŋ']
        for i in range(3, len(w) - 2):
            if w[:i] in know and w[i:] in know: return know[w[:i]] + know[w[i:]]
    for r in rows:
        t = re.sub(r'["()\[\]*_]', '', r['text']); t = re.sub(r'(\d),(\d)', r'\1\2', t)
        for w in re.findall(r"[A-Za-z][A-Za-z']*", t):
            q = w.lower().strip("'")
            if q in know or q in extra or q in {k.lower() for k in lex}: continue
            p = make(q)
            if p: extra[q] = p; continue
            for c, rep in CON.items():
                if q.endswith(c):
                    b = q[: -len(c)]; full = {"won't": 'will not', "can't": 'can not', "let's": 'let us'}.get(q) or (b + (rep or ' is')); t = re.sub(r'\b' + re.escape(w) + r'\b', full if w[0].islower() else full.capitalize(), t); break
            else: lost.add(q)
        r['text'] = t
    os.makedirs(os.path.join(P, 'audio'), exist_ok=True); f = os.path.join(P, 'audio', 'extra_words.txt'); open(f, 'w', encoding='utf-8').write(''.join(f"{v} {' '.join(p)}\n" for w, p in extra.items() for v in {w, w.capitalize()}))
    if extra: print('built the sound of', len(extra), 'words the voice did not know:', ' '.join(sorted(extra)))
    if lost: print('UNKNOWN WORDS (add them to audio/lexicon.json as {"word": "easy spelling with common words"}):', ' '.join(sorted(lost)))
    return f if extra else None
clean = lambda t: t.replace('…', '...').replace('—', ', ').replace('–', ', ').replace('“', '"').replace('”', '"').replace('’', "'")
rows = [{'id': f'l{i + 1:03d}', 'text': clean(l['text'] if isinstance(l, dict) else l), **({'gap': l['gap']} if isinstance(l, dict) and 'gap' in l else {})} for i, l in enumerate(L)]
EX = fix_words(rows, K, P, lex)
if a.samples:
    for v in tts.VOICES:
        d = os.path.join(P, 'audio', 'samples', v); tts.say(rows[:3], d, K, a.speed, lex, v, EX); os.replace(os.path.join(d, 'voice.wav'), os.path.join(P, 'audio', 'samples', f'{v}.wav'))
    print('listen to audio/samples/*.wav and pick one'); sys.exit()
d = os.path.join(P, 'audio', 'lines'); tts.say(rows, d, K, a.speed, lex, a.voice, EX)
for f in ('voiceover.wav', 'voiceover.mp3'):   # an older recording must not win over the voice just chosen
    if os.path.exists(os.path.join(P, 'audio', f)): os.replace(os.path.join(P, 'audio', f), os.path.join(P, 'audio', 'old_' + f))
for f in ('voice.wav', 'timings.json'): os.replace(os.path.join(d, f), os.path.join(P, 'audio', f))
L = json.load(open(os.path.join(P, 'audio', 'timings.json'), encoding='utf-8'))[-1]['end'] / 60; print(f'LENGTH {L:.1f} min' + ('' if L >= 17 else ' : under 17, add scenes to the script before building' if L > 6 else ''))
if not a.nocheck:
    import shutil; shutil.copy(os.path.join(P, 'audio', 'timings.json'), d); tts.check(d, rows, A)
