#!/usr/bin/env python3
"""Create a project folder:  python new_video.py <name> [--dir <parent>]   (default parent: ~/CartoonStory)"""
import argparse, json, os, sys
ap = argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('--dir', default=os.path.join(os.path.expanduser('~'), 'CartoonStory')); a = ap.parse_args()
P = os.path.join(a.dir, a.name)
if os.path.exists(P): sys.exit(f'{P} already exists: pick another name')
for d in ('audio', 'data', 'renders', 'review', 'shots', 'package'): os.makedirs(os.path.join(P, d))
json.dump({'name': a.name, 'stage': 'start', 'channel': None, 'hero': None, 'voice': None, 'notes': []}, open(os.path.join(P, 'project.json'), 'w', encoding='utf-8'), indent=1)
print(P)
