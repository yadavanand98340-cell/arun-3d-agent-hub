#!/usr/bin/env python3
"""Build a 9:16 Hindi Shorts part with zero character cropping, anti-repeat guard, and a cliffhanger ending."""
import copy, json, os, subprocess, sys

part_num = int(sys.argv[1])
shot_lo = int(sys.argv[2])  # 1-based inclusive
shot_hi = int(sys.argv[3])  # 1-based inclusive
is_last = '--last' in sys.argv

SRC = "/home/antigravity/CartoonStory/extra-floor-hindi"
DST = f"/home/antigravity/CartoonStory/extra-floor-hindi-parts/part_{part_num:02d}"
os.makedirs(f"{DST}/audio", exist_ok=True)
os.makedirs(f"{DST}/data", exist_ok=True)
os.makedirs(f"{DST}/renders", exist_ok=True)
os.makedirs(f"{DST}/review", exist_ok=True)

POSE_ALTS = {
    "lean": ["look", "think", "stand"],
    "look": ["think", "stand", "shrug"],
    "sit": ["think", "look", "shrug"],
    "walk": ["stand", "look", "point"],
    "run": ["walk", "stand", "look"],
    "shock": ["gasp", "scared", "facepalm"],
    "scared": ["gasp", "shock", "facepalm"],
    "facepalm": ["shrug", "think", "scared"],
    "shrug": ["think", "look", "stand"],
    "think": ["look", "shrug", "stand"],
    "stand": ["look", "think", "shrug", "hips"],
    "call": ["wave", "point", "look"],
    "wave": ["call", "stand", "look"],
    "point": ["look", "think", "stand"],
    "pointup": ["look", "point", "think"],
    "reachup": ["look", "pointup", "think"],
    "hold": ["stand", "look", "think"],
    "give": ["offer", "stand", "look"],
    "offer": ["give", "stand", "look"],
}
DEFAULT_POSE_ALTS = ["stand", "look", "think", "shrug", "hips"]

EXPR_ALTS = {
    "bored": ["tired", "neutral", "suspicious"],
    "tired": ["bored", "sad", "neutral"],
    "neutral": ["suspicious", "soft", "bored"],
    "suspicious": ["neutral", "strain", "glare"],
    "shock": ["panic", "wow", "strain"],
    "panic": ["shock", "strain", "wow"],
    "wow": ["shock", "happy", "grin"],
    "happy": ["grin", "laugh", "soft"],
    "grin": ["happy", "proud", "smug"],
    "sad": ["hurt", "tired", "soft"],
    "angry": ["glare", "sneer", "strain"],
    "proud": ["grin", "happy", "smug"],
}
DEFAULT_EXPR_ALTS = ["neutral", "suspicious", "strain", "soft", "tired"]


def primary_pose(a):
    if not isinstance(a, dict):
        return ""
    d = a.get("do", "")
    return d[0][0] if isinstance(d, list) and d else str(d)


def primary_expr(a):
    if not isinstance(a, dict):
        return ""
    e = a.get("ex", "")
    return e[0][0] if isinstance(e, list) and e else str(e)


def set_primary_pose(a, new_pose):
    if not isinstance(a, dict):
        return
    d = a.get("do")
    if isinstance(d, list) and d:
        d[0][0] = new_pose
    else:
        a["do"] = new_pose


def set_primary_expr(a, new_expr):
    if not isinstance(a, dict):
        return
    e = a.get("ex")
    if isinstance(e, list) and e:
        e[0][0] = new_expr
    else:
        a["ex"] = new_expr


def has_wide_two_actors(shot):
    W = shot.get("who") or []
    if len(W) < 2:
        return False
    xs = [a.get("at", [0, 0])[0] for a in W if isinstance(a, dict)]
    return bool(xs and (max(xs) - min(xs)) > 0.7)


def enforce_916_framing(shot):
    cam = shot.get("cam")
    if isinstance(cam, str):
        cam = {"p": cam}
    elif cam is None:
        cam = {"p": "medium"}
    else:
        cam = copy.deepcopy(cam)

    p = cam.get("p", "medium")
    if has_wide_two_actors(shot) and p in ("wide", "full", "medium", "low", "high", "ots"):
        cam["p"] = "two"
    if cam.get("zoom", 1.0) > 1.05:
        cam["zoom"] = 1.05
    if cam.get("p") in ("wide", "full", "two") and cam.get("zoom", 1.0) > 1.0:
        cam["zoom"] = 1.0
    if "move" not in cam:
        cam["move"] = "punch" if shot["duration"] < 1.5 else "push"
    shot["cam"] = cam
    return shot


def cam_candidates(shot):
    if has_wide_two_actors(shot):
        return ["two", "close", "face"]
    return ["medium", "close", "face", "low", "high"]


def is_moving(shot):
    W = shot.get("who") or []
    c = shot.get("cam") or {}
    cam_m = "hold" if isinstance(c, str) else c.get("move", "hold")
    return (
        any(
            isinstance(w, dict)
            and (
                w.get("to")
                or (isinstance(w.get("do"), list) and len(w["do"]) > 1)
                or (isinstance(w.get("ex"), list) and len(w["ex"]) > 1)
                or w.get("loop")
            )
            for w in W
        )
        or cam_m != "hold"
        or bool(shot.get("insert"))
        or bool(shot.get("over"))
        or bool(shot.get("props"))
    )


def pick_alt(cur, pool, forbidden):
    for cand in pool:
        if cand != cur and cand not in forbidden:
            return cand
    for cand in pool:
        if cand != cur:
            return cand
    return cur


tl = json.load(open(f"{SRC}/timeline.json", encoding="utf-8"))
raw_shots = copy.deepcopy(tl["shots"][shot_lo - 1 : shot_hi])

t_start = raw_shots[0]["t0"]
t_end = raw_shots[-1]["t0"] + raw_shots[-1]["duration"]
tail = 0.85

split_shots = []
for s in raw_shots:
    s["t0"] = round(s["t0"] - t_start, 3)
    enforce_916_framing(s)

    if s["duration"] > 2.4 and not s.get("insert"):
        n_parts = max(2, int(round(s["duration"] / 1.6)))
        sub_dur = round(s["duration"] / n_parts, 3)
        c_pool = cam_candidates(s)
        base_p = s["cam"].get("p", "medium")
        for k in range(n_parts):
            sub = copy.deepcopy(s)
            sub["t0"] = round(s["t0"] + k * sub_dur, 3)
            sub["duration"] = round(s["duration"] - k * sub_dur, 3) if k == n_parts - 1 else sub_dur
            if k > 0:
                sub["over"] = [o for o in (sub.get("over") or []) if o.get("k") in ("rain", "dark")]
                sub["sfx"] = []
                c = copy.deepcopy(s["cam"])
                idx = c_pool.index(base_p) if base_p in c_pool else 0
                new_p = c_pool[(idx + k) % len(c_pool)]
                c["p"] = new_p
                if new_p in ("close", "face") and len(sub.get("who") or []) >= 2:
                    c["on"] = (s["cam"].get("on", 0) + k) % len(sub["who"])
                c["a"] = -c.get("a", 5) if k % 2 else c.get("a", 5)
                c["move"] = "push" if k % 2 else "creep"
                sub["cam"] = c
                enforce_916_framing(sub)
            split_shots.append(sub)
    else:
        split_shots.append(s)

# Anti-repeat & static-shot guard pass
shots = []
prev_sig = None
cam_hist, pose_hist, expr_hist = [], [], []

for s in split_shots:
    enforce_916_framing(s)
    if s["duration"] > 2.2 and not is_moving(s):
        s["cam"]["move"] = "push"

    W = s.get("who") or []
    cam_p = s["cam"].get("p", "medium")
    p0 = primary_pose(W[0]) if W else ""
    e0 = primary_expr(W[0]) if W else ""

    # 1. Prevent 3 consecutive identical poses
    if p0 and len(pose_hist) >= 2 and pose_hist[-1] == pose_hist[-2] == p0:
        pool = POSE_ALTS.get(p0, DEFAULT_POSE_ALTS)
        new_p0 = pick_alt(p0, pool, {pose_hist[-1]})
        set_primary_pose(W[0], new_p0)
        p0 = new_p0

    # 2. Prevent 3 consecutive identical expressions
    if e0 and len(expr_hist) >= 2 and expr_hist[-1] == expr_hist[-2] == e0:
        pool = EXPR_ALTS.get(e0, DEFAULT_EXPR_ALTS)
        new_e0 = pick_alt(e0, pool, {expr_hist[-1]})
        set_primary_expr(W[0], new_e0)
        e0 = new_e0

    # 3. Prevent 3 consecutive identical cam.p
    if len(cam_hist) >= 2 and cam_hist[-1] == cam_hist[-2] == cam_p:
        pool = cam_candidates(s)
        new_cam_p = pick_alt(cam_p, pool, {cam_hist[-1]})
        s["cam"]["p"] = new_cam_p
        if new_cam_p in ("close", "face") and len(W) >= 2:
            s["cam"]["on"] = (s["cam"].get("on", 0) + 1) % len(W)
        enforce_916_framing(s)
        cam_p = s["cam"].get("p", "medium")

    # 4. Prevent 2 consecutive identical (set, insert, cam.p, primary_pose, primary_expr)
    sig = (s.get("set"), (s.get("insert") or {}).get("k"), cam_p, p0, e0)
    if sig == prev_sig and not s.get("insert"):
        pool = cam_candidates(s)
        forbidden = {cam_p}
        if len(cam_hist) >= 2 and cam_hist[-1] == cam_hist[-2]:
            forbidden.add(cam_hist[-1])
        new_cam_p = pick_alt(cam_p, pool, forbidden)
        if new_cam_p != cam_p:
            s["cam"]["p"] = new_cam_p
            if new_cam_p in ("close", "face") and len(W) >= 2:
                s["cam"]["on"] = (s["cam"].get("on", 0) + 1) % len(W)
            enforce_916_framing(s)
            cam_p = s["cam"].get("p", "medium")
        elif W and e0:
            new_e0 = pick_alt(e0, EXPR_ALTS.get(e0, DEFAULT_EXPR_ALTS), {e0})
            set_primary_expr(W[0], new_e0)
            e0 = new_e0
        elif W and p0:
            new_p0 = pick_alt(p0, POSE_ALTS.get(p0, DEFAULT_POSE_ALTS), {p0})
            set_primary_pose(W[0], new_p0)
            p0 = new_p0
        sig = (s.get("set"), (s.get("insert") or {}).get("k"), cam_p, p0, e0)

    prev_sig = sig
    cam_hist.append(cam_p)
    if p0:
        pose_hist.append(p0)
    if e0:
        expr_hist.append(e0)
    shots.append(s)

if not is_last:
    last = shots[-1]
    last["duration"] = round(last["duration"] + tail, 3)
    last["shake"] = 0.35
    last.setdefault("over", []).extend([
        {"k": "dark", "v": 0.78, "at": 0.30},
        {"k": "text", "t": f"WAIT FOR PART {part_num + 1}!", "x": 960, "y": 1520, "s": 135, "c": "#ffd34d", "r": -0.02, "at": 0.35},
    ])
    last.setdefault("sfx", []).extend([
        ["riser", 0.1, 0.75],
        ["boom", 0.65, 0.9],
    ])

src_wav = f"{SRC}/audio/soundtrack.wav"
dst_wav = f"{DST}/audio/soundtrack.wav"
dur_total = t_end - t_start + (tail if not is_last else 0.3)
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-ss", f"{t_start:.3f}", "-t", f"{dur_total:.3f}", "-i", src_wav,
    "-af", f"afade=t=in:st=0:d=0.05,afade=t=out:st={max(0, dur_total-0.35):.3f}:d=0.35",
    "-ar", "48000", "-ac", "1", dst_wav
], check=True)

env = tl.get("env") or []
i0 = int(t_start * 25)
i1 = int((t_end + tail) * 25) + 5
part_env = env[i0:i1] if env else []

part_tl = {
    "fps": tl.get("fps", 25),
    "title": f"{tl.get('title', '')} (Hindi) — Part {part_num}",
    "cast": tl["cast"],
    "sets": tl.get("sets", {}),
    "shots": shots,
    "music": tl.get("music", "story"),
    "soundtrack": "audio/soundtrack.wav",
    "env": part_env,
}
json.dump(part_tl, open(f"{DST}/timeline.json", "w", encoding="utf-8"), ensure_ascii=False)

# Copy sliced script.json if present in SRC
src_script = f"{SRC}/script.json"
if os.path.exists(src_script):
    sc = json.load(open(src_script, encoding="utf-8"))
    lines = sc.get("lines", [])
    used_lines = sorted({s["l"] for s in shots if "l" in s})
    if used_lines:
        lo_l, hi_l = used_lines[0], used_lines[-1]
        json.dump({"lines": lines[lo_l - 1 : hi_l]}, open(f"{DST}/script.json", "w", encoding="utf-8"), ensure_ascii=False)

# Verify built part against sync_verify anti-repeat & static-shot rules
v_issues, v_warns = [], []
v_prev_sig = None
v_cam_h, v_pose_h, v_expr_h = [], [], []
for i, s in enumerate(shots, 1):
    W = s.get("who") or []
    c = s.get("cam") or {}
    cp = c if isinstance(c, str) else c.get("p", "medium")
    p0 = primary_pose(W[0]) if W else ""
    e0 = primary_expr(W[0]) if W else ""
    sig = (s.get("set"), (s.get("insert") or {}).get("k"), cp, p0, e0)
    if sig == v_prev_sig and not s.get("insert"):
        v_issues.append(f"REPEAT SHOT: shot {i} (line {s.get('l')})")
    v_prev_sig = sig
    v_cam_h.append(cp)
    if len(v_cam_h) >= 3 and v_cam_h[-1] == v_cam_h[-2] == v_cam_h[-3]:
        v_warns.append(f"REPEAT CAM: shots {i-2}-{i} ({cp})")
    if p0:
        v_pose_h.append(p0)
        if len(v_pose_h) >= 3 and v_pose_h[-1] == v_pose_h[-2] == v_pose_h[-3]:
            v_warns.append(f"REPEAT POSE: shots {i-2}-{i} ({p0})")
    if e0:
        v_expr_h.append(e0)
        if len(v_expr_h) >= 3 and v_expr_h[-1] == v_expr_h[-2] == v_expr_h[-3]:
            v_warns.append(f"REPEAT EXPR: shots {i-2}-{i} ({e0})")
    if s["duration"] > 2.2 and not is_moving(s):
        v_issues.append(f"STATIC SHOT: shot {i} ({s['duration']:.2f}s)")

print(f"Built Hindi Part {part_num}: {len(shots)} shots, {dur_total:.2f}s ({t_start:.2f}s -> {t_end:.2f}s)")
print(f"PART_VERIFY: {len(shots)} shots, {len(v_issues)} failures, {len(v_warns)} warnings")
for w in v_warns:
    print("  WARN:", w)
for b in v_issues:
    print("  FAIL:", b)
if v_issues or v_warns:
    sys.exit(1)
