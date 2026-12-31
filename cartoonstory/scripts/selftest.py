#!/usr/bin/env python3
"""Proves that this computer can make a video: builds the small example, checks it, mixes sound, renders 3 shots. Prints SELFTEST PASSED."""
import os, shutil, subprocess, sys, tempfile
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = os.path.join(tempfile.gettempdir(), 'cartoonstory_selftest'); shutil.rmtree(T, ignore_errors=True); shutil.copytree(os.path.join(SK, 'example'), T)
for d in ('data', 'renders', 'review'): os.makedirs(os.path.join(T, d), exist_ok=True)
def run(n, *a):
    print('>', n, *a, flush=True); r = subprocess.run([sys.executable, os.path.join(SK, 'scripts', n), T, *a], capture_output=True, text=True); print(r.stdout[-500:])
    if r.returncode: print(r.stderr[-1500:]); print('SELFTEST FAILED at', n); sys.exit(1)
run('build.py'); run('mix.py'); run('check.py'); run('render.py', '--draft', '--shots', '1-3', '--piece', '60')
o = os.path.join(T, 'renders', 'shots_1-3.mp4'); r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', o], capture_output=True, text=True).stdout
print('SELFTEST PASSED: ' + o if 'video' in r and 'audio' in r else 'SELFTEST FAILED: no picture or no sound')
