#!/usr/bin/env python3
"""Check timeline.json before rendering.  python check.py <project>  -> PROBLEMs, warnings, pacing, then CHECK OK / CHECK FAILED"""
import json, os, re, sys, collections
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = os.path.join(SK, 'engine', 'src', 'stage'); rd = lambda f: open(os.path.join(E, f), encoding='utf-8').read()
POSES = set(re.findall(r"def\('(\w+)'", rd('poses.js'))); LOOPS = set(re.findall(r"[ ,{](\w+):\(p,t\)", rd('poses.js')))
EXS = set(re.findall(r"[,{ ](\w+):\{(?:lid|shut|joy)", rd('puppet.js'))); H2 = set(re.findall(r"^ (\w+)(?::|,$)", rd('items2d.js'), re.M)) | {'sack'}
I3 = set(re.findall(r"^ (\w+):o=>", rd('items3d.js'), re.M)); SETS = set(re.findall(r"^ (\w+):\{(?:room|outdoor)", rd('sets.js'), re.M))
ov = rd('overlay.js'); OV = set(re.findall(r"^ (\w+):\(g", ov[ov.index('const O='):ov.index('overlayNames')], re.M)); IN = set(re.findall(r"^ (\w+):\(g", ov[ov.index('const I='):ov.index('insertNames')], re.M))
CAM = {'wide', 'full', 'medium', 'close', 'face', 'low', 'high', 'top', 'side', 'two', 'ots'}; MV = {'hold', 'push', 'creep', 'pull', 'punch', 'pan', 'tilt', 'orbit', 'follow', 'drift'}; FACE = {'r', 'l', 'c', 'rc', 'lc', 'b', 'br', 'bl'}
HAIR = {'spike', 'bob', 'bun', 'crop', 'side', 'long', 'curly', 'afro', 'buzz', 'bald', 'mohawk', 'pigtails', 'pony', 'none'}
if '--names' in sys.argv:
    for n, v in (('poses', POSES), ('loops', LOOPS), ('expressions', EXS), ('hand items', H2), ('3D items', I3), ('sets', SETS), ('overlays', OV), ('inserts', IN), ('camera', CAM), ('moves', MV)): print(f'{n} ({len(v)}):', ' '.join(sorted(v)))
    sys.exit()
P = sys.argv[1]; tl = json.load(open(os.path.join(P, 'timeline.json'), encoding='utf-8')); bad, warn = [], []
cast, sets, shots = tl['cast'], tl.get('sets', {}), tl['shots']
def items(n, sp):
    for it in (sp.get('items') or []) + (sp.get('add') or []):
        if it.get('k') not in I3: bad.append(f"set {n}: unknown item \"{it.get('k')}\"")
        if len(it.get('at', [])) != 2: bad.append(f"set {n}: item {it.get('k')} needs \"at\": [x, z]")
for n, sp in sets.items():
    if isinstance(sp, dict):
        if sp.get('base') and sp['base'] not in SETS: bad.append(f"set {n}: unknown base \"{sp['base']}\"")
        if not (sp.get('base') or sp.get('room') or sp.get('outdoor')): bad.append(f'set {n}: needs base, room or outdoor')
        items(n, sp)
    elif sp not in SETS: bad.append(f'set {n}: unknown place "{sp}"')
hero = cast.get('you')
if not hero: bad.append('cast needs "you" (the hero)')
for n, c in cast.items():
    if not c.get('animal') and c.get('style', 'crop') not in HAIR: bad.append(f"cast {n}: unknown hair style \"{c.get('style')}\"")
if hero:
    t = hero.get('top', '#888888').lstrip('#'); r, g, b = (int(t[i:i + 2], 16) for i in (0, 2, 4))
    if (not hero.get('hair') or hero.get('style') in ('bald', 'none')) and b > 150 and b > r * 1.6 and (hero.get('hoodie') or hero.get('hood')): bad.append('the hero is a bald white head in a blue hoodie: that is another channel\'s character. Give this channel its own hero (style/HERO.md)')
def names(v): return [] if v is None else [v] if isinstance(v, str) else [q if isinstance(q, str) else q[0] for q in v]
sizes = []; prev = None; sfx = 0
for i, s in enumerate(shots, 1):
    n = f"shot {i} (line {s.get('l')}, {s.get('_f')})"; d = s['duration']; c = s.get('cam') or {}; c = {'p': c} if isinstance(c, str) else c
    if s.get('set') and s['set'] not in SETS and s['set'] not in sets: bad.append(f"{n}: unknown set \"{s['set']}\"")
    if not s.get('set') and not s.get('insert'): bad.append(f'{n}: needs "set" or "insert"')
    if s.get('insert') and s['insert'].get('k') not in IN: bad.append(f"{n}: unknown insert \"{s['insert'].get('k')}\"")
    if s.get('insert', {}).get('item') and s['insert']['item'] not in H2: bad.append(f"{n}: unknown insert item \"{s['insert']['item']}\"")
    if c.get('p', 'medium') not in CAM: bad.append(f"{n}: unknown camera \"{c.get('p')}\"")
    if c.get('move', 'hold') not in MV: bad.append(f"{n}: unknown camera move \"{c.get('move')}\"")
    W = s.get('who') or []
    if not s.get('insert') and not W and not c.get('pos') and c.get('p') not in ('wide', None): warn.append(f'{n}: no actor in a {c.get("p")} shot')
    if c.get('on', 0) >= max(1, len(W)) and W: bad.append(f"{n}: camera looks at actor {c.get('on')} but there are {len(W)}")
    if c.get('p') == 'ots' and len(W) < 2: bad.append(f'{n}: ots needs two actors')
    if d < .45: bad.append(f'{n}: only {d:.2f} s, too short to see')
    if d > 5: warn.append(f'{n}: {d:.1f} s is long, split it with "at"')
    for a in W:
        a = {'c': a} if isinstance(a, str) else a
        if isinstance(a.get('c'), str) and a['c'] not in cast and not a['c'].startswith('kid'): bad.append(f"{n}: \"{a['c']}\" is not in cast (or use kid1, kid2 ... for extras)")
        for p in names(a.get('do')):
            if p in ('pull', 'push') and not a.get('grip') and not a.get('hold'): warn.append(f'{n}: "{p}" with empty hands: nobody sees what is pulled or pushed. Add "grip" (a point or a person) or "hold"')
            if p not in POSES: bad.append(f'{n}: unknown pose "{p}"')
        for p in names(a.get('ex')):
            if p not in EXS: bad.append(f'{n}: unknown expression "{p}"')
        for p in names(a.get('f')):
            if p not in FACE: bad.append(f'{n}: unknown facing "{p}"')
        h = a.get('hold'); h = h if isinstance(h, str) else (h or {}).get('k')
        if h and h not in H2: bad.append(f'{n}: unknown hand item "{h}"')
        if a.get('loop') and a['loop'] not in LOOPS: bad.append(f"{n}: unknown loop \"{a['loop']}\"")
    for o in s.get('over') or []:
        if o.get('k') not in OV: bad.append(f"{n}: unknown overlay \"{o.get('k')}\"")
    for o in s.get('props') or []:
        if o.get('k') not in I3: bad.append(f"{n}: unknown prop \"{o.get('k')}\"")
    for q in s.get('sfx') or []:
        sfx += 1
        if not os.path.exists(os.path.join(SK, 'assets', 'sfx', q[0] + '.ogg')) and q[0] not in ('thud', 'ting', 'clank', 'pop', 'whoosh', 'riser', 'beep', 'boom'): bad.append(f'{n}: unknown sound "{q[0]}"')
    k = 'insert' if s.get('insert') else c.get('p', 'medium'); sizes.append(k); moving = bool(names(s.get('who') and None)) or any(isinstance(a, dict) and (a.get('to') or (isinstance(a.get('do'), list) and len(a['do']) > 1) or (isinstance(a.get('ex'), list) and len(a['ex']) > 1)) for a in W) or c.get('move', 'hold') != 'hold' or s.get('over') or s.get('insert') or s.get('props')
    if c.get('p') in ('full', 'medium', 'low', 'high') and not c.get('dx') and len(W) > 1:
        x0 = (W[c.get('on', 0)].get('at') or [0, 0])[0]; far = [a.get('c') for a in W if isinstance(a, dict) and abs((a.get('at') or [0, 0])[0] - x0) > (1.75 if c.get('p') in ('full', 'high') else 1.0) / (c.get('zoom') or 1)]
        if far: warn.append(f'{n}: {far} may be outside the picture ("{c.get("p")}" follows one person): use "two" or put them closer')
    if d > 2.4 and not moving: warn.append(f'{n}: {d:.1f} s and nothing changes: add a second pose, an expression change or a camera move')
    if len(sizes) > 2 and sizes[-1] == sizes[-2] == sizes[-3]: warn.append(f'{n}: three "{k}" shots in a row')
T = sum(s['duration'] for s in shots); m = T / 60; med = sorted(s['duration'] for s in shots)[len(shots) // 2]; cnt = collections.Counter(sizes); used = collections.Counter(s.get('set') for s in shots if s.get('set'))
print(f'{len(shots)} shots, {T / 60:.1f} min | {len(shots) / m:.0f} shots/min (target 30-38) | median {med:.2f} s (target 1.4-1.9) | sounds {sfx / m:.0f}/min (target 8-15)\nsizes: ' + ', '.join(f'{k} {v}' for k, v in cnt.most_common()) + '\nplaces: ' + ', '.join(f'{k} {v}' for k, v in used.most_common()))
if len(shots) / m < 26: warn.append('too slow: split lines into two shots')
if T > 300 and len(used) < 9: warn.append(f'only {len(used)} places in {m:.0f} min (target 10-16): move the story around')
own = [k for k in used if isinstance(sets.get(k), dict)]
if T > 300 and len(own) < 6: warn.append(f'only {len(own)} places made for this story (target 6 or more): build own sets in story.json')
if cnt['insert'] < len(shots) * .06: warn.append('few inserts: show key objects and numbers full screen (about 1 shot in 10)')
if len(shots) / m > 39: warn.append(f'{len(shots) / m:.0f} shots a minute is hectic: join a few very short shots')
if sfx / m > 15: warn.append(f'{sfx / m:.0f} sounds a minute is too much: remove every sound the viewer would not miss')
for w in warn[:40]: print('warning:', w)
if len(warn) > 40: print(f'... {len(warn) - 40} more warnings')
for b in bad: print('PROBLEM:', b)
print('CHECK OK' if not bad else f'CHECK FAILED ({len(bad)} problems)'); sys.exit(bool(bad))
