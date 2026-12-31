#!/usr/bin/env python3
"""Measure a script against the pace of the style:  python script_check.py <project>  (or a .txt file)"""
import json, os, re, statistics as S, sys
slow = '--slow' in sys.argv; p = [x for x in sys.argv[1:] if x != '--slow'][0]
if os.path.isdir(p): L = [x if isinstance(x, str) else x['text'] for x in json.load(open(os.path.join(p, 'script.json'), encoding='utf-8'))['lines']]
else: L = [x for x in open(p, encoding='utf-8').read().split('\n') if x.strip()]
t = re.sub(r'\b(Mr|Mrs|Ms|Dr|St)\.', r'\1', ' '.join(L)); s = [x for x in re.split(r'(?<=[.!?])["\u201d\u2019\']*\s+', t) if x.strip()]; w = [len(x.split()) for x in s]; n = sum(w); m = n / (180 if slow else 235)
nar = [len(x.split()) for x in re.split(r'(?<=[.!?])\s+', re.sub(r'["\u201c][^"\u201d]*["\u201d]', ' ', t)) if x.strip()] or w; short = sum(v <= 5 for v in nar) / len(nar); long = sum(v > 14 for v in w) / len(w); talk = sum(bool(re.search(r'[?!]["\u201d\u2019\']*$', x.strip())) for x in s) / len(s); speech = sum(bool(re.search(r'["\u201c]', x)) for x in L) / len(L)
num = len(re.findall(r'\b(\d[\d,.]*|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million)\b', t, re.I))
bad = []
def row(name, v, ok, want, tip):
    print(f"{'ok ' if ok else 'FIX'} {name}: {v} (target {want})"); ok or bad.append(tip)
row('words', f'{n} = about {m:.1f} min', (3000 if slow else 4100) <= n <= (3960 if slow else 5150), '4,500-4,900 for 19-21 min, free voice; --slow for a slow voice: 3,200-3,900', 'length: 17-22 minutes are needed')
row('middle sentence', f'{S.median(w):.0f} words', 6 <= S.median(w) <= 9, '6-8', 'the middle sentence should have 6-8 words')
row('very short sentences of the narrator', f'{short:.0%}', .18 <= short <= .4, '25-35%, talking not counted', 'too many very short sentences sound chopped: join two or three with commas' if short > .42 else 'more very short sentences')
row('long sentences', f'{long:.0%}', .07 <= long <= .2, '10-18%', 'mix the rhythm')
row('questions and shouts', f'{talk:.0%}', talk >= .13, '15-28%', 'let people talk')
row('lines with speech', f'{speech:.0%}', speech >= .2, '25-45%', 'more short dialogue')
q = sum(bool(re.search(r'\?["\u201d\u2019\']*$', x.strip())) for x in s) / len(s); V = r'(says?|said|asks?|asked|shouts?|shouted|whispers?|whispered|calls|answers|replies)'; tag = len(re.findall(r'["\u201d]\s*(?:\w+\s+){0,4}' + V + r'\b', t))
row('questions', f'{q:.0%}', q >= .08, '9-14%', 'people ask each other more questions')
row('"says / asks"', tag, tag <= 22, '20 or fewer', 'let people talk without "he says"')
row('numbers a minute', f'{num / m:.1f}', num / m >= 2, '3 or more', 'exact numbers')
g = {}
for x in s:
    k = ' '.join(re.findall(r"[a-z']+", x.lower())[:2])
    if k: g[k] = g.get(k, 0) + 1
top = sorted(g.items(), key=lambda q: -q[1])[:5]; print('most common openings: ' + ', '.join(f'"{k}" {v}x' for k, v in top))
if top and top[0][1] > len(s) * .08: bad.append(f'too many sentences start with "{top[0][0]}"')
print('SCRIPT OK' if not bad else 'FIX: ' + ', '.join(bad))
