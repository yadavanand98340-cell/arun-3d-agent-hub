#!/usr/bin/env python3
"""Render on this computer, in pieces, and carry on after a stop.

  python render.py <project>                      final 1920x1080 -> renders/final.mp4
  python render.py <project> --draft              fast preview 960x540 -> renders/draft.mp4
  python render.py <project> --shots 1-20 [--draft]     only these shots -> renders/shots_1-20.mp4
  python render.py <project> --still 3,8,15@0.8   pictures of shots 3, 8 and 15 (@0.8 = 80% into the shot) -> review/
  --piece N: frames in one piece (default 250; smaller = less work lost if you stop)
  python render.py <project> --sheet [--shots 1-40]     one small picture of every shot on numbered sheets -> review/sheet_*.jpg (look at them!)
  options: --res 1080|720|1440   --concurrency N   --minutes M (stop after M minutes; run again to continue)
Finished pieces are kept in renders/pieces and reused as long as their shots do not change."""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tempfile, time
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ENG = os.path.join(SK, 'engine')
def chrome():
    import glob
    for p in [os.environ.get('CARTOON_CHROME', ''), *sorted(glob.glob('/opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell')), r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium']:   # the /opt one is the browser of Claude's own cloud computer
        if p and os.path.exists(p): return p
ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--draft', action='store_true'); ap.add_argument('--portrait', action='store_true'); ap.add_argument('--shots'); ap.add_argument('--still'); ap.add_argument('--sheet', action='store_true'); ap.add_argument('--res', type=int, default=1080); ap.add_argument('--concurrency', type=int); ap.add_argument('--gl'); ap.add_argument('--minutes', type=float); ap.add_argument('--piece', type=int, default=250); ap.add_argument('--out'); a = ap.parse_args()
P = os.path.abspath(a.project); tl = json.load(open(os.path.join(P, 'timeline.json'), encoding='utf-8')); fps = tl.get('fps', 25)
if not os.path.isdir(os.path.join(ENG, 'node_modules', 'remotion')): sys.exit('engine not installed: run  python scripts/setup.py  first')
npx = shutil.which('npx') or shutil.which('npx.cmd'); R = a.res if (not a.draft or a.res != 1080) else 540; tl['size'] = [R, R * 16 // 9] if a.portrait else [R * 16 // 9, R]; H = tl['size'][1]; tl['draft'] = a.draft
trk = tl.get('soundtrack') or tl.get('audio'); trk = os.path.join(P, trk) if trk else None; tl2 = {k: v for k, v in tl.items() if k not in ('soundtrack', 'audio')}
tmp = tempfile.mkdtemp(); props = os.path.join(tmp, 'props.json'); json.dump({'timeline': tl2}, open(props, 'w', encoding='utf-8'), ensure_ascii=False)
gl = a.gl or os.environ.get('CARTOON_GL') or ('swangle' if platform.system() == 'Linux' else 'angle'); com = [f'--props={props}', f'--gl={gl}', '--log=error', '--timeout=240000']
if chrome(): com.append(f'--browser-executable={chrome()}')
acc = 0.0; fr = []
for s in tl['shots']: x = round(acc * fps); acc += s['duration']; fr.append((x, max(1, round(acc * fps) - x)))
eng = hashlib.md5(b''.join(open(os.path.join(r, f), 'rb').read() for r, _, fs in sorted(os.walk(os.path.join(ENG, 'src'))) for f in sorted(fs))).hexdigest(); bundle = os.path.join(ENG, '.bundle', eng[:10])
def run(cmd): return subprocess.run([npx, 'remotion', *cmd], cwd=ENG).returncode
if not os.path.exists(os.path.join(bundle, 'index.html')): print('preparing the engine ...', flush=True); shutil.rmtree(os.path.dirname(bundle), ignore_errors=True)
if not os.path.exists(os.path.join(bundle, 'index.html')) and run(['bundle', 'src/index.ts', f'--out-dir={bundle}', '--log=error']): sys.exit('BUNDLE FAILED')
if a.sheet:
    from PIL import Image, ImageDraw
    lo, hi = (int(v) for v in ((a.shots.split('-') * 2)[:2] if a.shots else (1, len(tl['shots'])))); t3 = {**tl2, 'shots': tl['shots'][lo - 1:hi], 'sheet': .62, 'size': [640, 360], 'draft': False}; json.dump({'timeline': t3}, open(props, 'w', encoding='utf-8'), ensure_ascii=False); d = os.path.join(tmp, 'seq')
    if run(['render', bundle, 'Video', d, '--sequence', '--image-format=jpeg', '--muted', '--concurrency=1', *com]): sys.exit('SHEET FAILED')
    L = sorted((f for f in os.listdir(d) if f.endswith(('.jpeg', '.jpg'))), key=lambda f: int(''.join(c for c in f if c.isdigit()))); os.makedirs(os.path.join(P, 'review'), exist_ok=True)
    for k in range(0, len(L), 20):
        W = Image.new('RGB', (4 * 404, 5 * 230), 'white')
        for j, f in enumerate(L[k:k + 20]):
            im = Image.open(os.path.join(d, f)).resize((400, 225)); g = ImageDraw.Draw(im); n = lo + k + j; tx = f"{n}  line {tl['shots'][n - 1]['l']}"; g.rectangle((0, 0, 9 + 7 * len(tx), 15), fill='#27086a'); g.text((4, 2), tx, fill='white'); W.paste(im, (j % 4 * 404 + 2, j // 4 * 230 + 2))
        o = os.path.join(P, 'review', f'sheet_{lo + k:03d}-{lo + k + len(L[k:k + 20]) - 1:03d}.jpg'); W.save(o, quality=88); print(o)
    sys.exit()
if a.still:
    os.makedirs(os.path.join(P, 'review'), exist_ok=True)
    for q in a.still.split(','):
        n, _, f = q.partition('@'); n = int(n); f0, k = fr[n - 1]; out = os.path.join(P, 'review', f'shot_{n:03d}.jpg')
        if run(['still', bundle, 'Video', out, f'--frame={f0 + min(k - 1, int(k * float(f or .6)))}', '--image-format=jpeg', *com]): sys.exit('STILL FAILED')
        print(out, flush=True)
    sys.exit()
lo, hi = (int(v) for v in ((a.shots.split('-') * 2)[:2] if a.shots else (1, len(fr)))); os.makedirs(os.path.join(P, 'renders', 'pieces'), exist_ok=True)
base = json.dumps([tl['cast'], tl.get('sets'), H, a.draft, fps, eng], sort_keys=True)
con = a.concurrency or max(1, min((os.cpu_count() or 2) // 2, 4)); PC = []; i = lo - 1
while i < hi:   # pieces of about --piece frames, cut at shot borders
    j = i; n = 0
    while j < hi and n < a.piece: n += fr[j][1]; j += 1
    key = hashlib.md5((base + json.dumps(tl['shots'][i:j], sort_keys=True) + str(fr[i][0])).encode()).hexdigest()[:12]; PC.append((fr[i][0], n, os.path.join(P, 'renders', 'pieces', f'{key}.mp4'), i + 1, j)); i = j
T0 = time.time(); todo = [p for p in PC if not os.path.exists(p[2])]; done = 0; tot = sum(p[1] for p in todo); print(f'{len(PC)} pieces, {len(todo)} to render ({tot} frames, {tl["size"][0]}x{H}, {con} at a time)', flush=True)
for f0, n, out, s0, s1 in todo:
    if a.minutes and time.time() - T0 > a.minutes * 60: print(f'STOPPED at the time limit: {len([p for p in PC if not os.path.exists(p[2])])} pieces left. Run the same command again to continue.'); sys.exit(3)
    t = out + '.part.mp4'
    if run(['render', bundle, 'Video', t, f'--frames={f0}-{f0 + n - 1}', '--codec=h264', f'--crf={20 if a.draft else 16}', '--image-format=jpeg', '--jpeg-quality=92', '--muted', f'--concurrency={con}', *com]): sys.exit(f'RENDER FAILED in shots {s0}-{s1} (see above). Finished pieces are kept.')
    os.replace(t, out); done += n; el = time.time() - T0; print(f'  shots {s0}-{s1} done | {done}/{tot} frames | {el / done:.2f} s a frame | about {(tot - done) * el / done / 60:.0f} min left', flush=True)
lst = os.path.join(tmp, 'l.txt'); open(lst, 'w', encoding='utf-8').write(''.join("file '" + p[2].replace('\\', '/') + "'\n" for p in PC)); name = a.out or (f'shots_{lo}-{hi}.mp4' if a.shots else 'draft.mp4' if a.draft else 'final.mp4'); out = os.path.join(P, 'renders', name); s0 = PC[0][0] / fps; L = sum(p[1] for p in PC) / fps
cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst] + (['-ss', f'{s0:.3f}', '-t', f'{L:.3f}', '-i', trk] if trk and os.path.exists(trk) else []) + ['-map', '0:v'] + (['-map', '1:a', '-c:a', 'aac', '-b:a', '192k'] if trk and os.path.exists(trk) else []) + ['-c:v', 'copy', '-movflags', '+faststart', out]
if subprocess.run(cmd).returncode: sys.exit('JOIN FAILED')
shutil.rmtree(tmp, ignore_errors=True); print('DONE:', out)
