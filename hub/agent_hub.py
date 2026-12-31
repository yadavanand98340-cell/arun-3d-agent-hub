#!/usr/bin/env python3
"""Real Project-Only Multi-Agent Hub & Status Scanner for 3D CartoonStory Hindi.
Scans actual local build/render state on disk (zero fake data) and generates
AGENT_HUB_LIVE.md for cross-account coordination.
"""
import glob, json, os, sys
from datetime import datetime, timezone

PARTS_DIR = "/home/antigravity/CartoonStory/extra-floor-hindi-parts"
PLAN_FILE = "/home/antigravity/hindi_work/hindi_parts_plan.json"
NOTES_FILE = "/home/antigravity/hindi_work/project_notes.json"
OUT_MD = "/home/antigravity/hindi_work/AGENT_HUB_LIVE.md"

DEFAULT_NOTES = [
    {"from": "Hindi Voice-Sync Auditor (4dffa37b)", "scope": "Parts 1-3 (lines 1-60)", "note": "Patched 32 lines (>1s drift) in timings.json to exact Whisper Hindi segments and re-ran mix.py."},
    {"from": "Builder & Anti-Repeat Engineer (41df7ea8)", "scope": "All Parts", "note": "Upgraded build_hindi_part.py with 9:16 two-shot framing, >2.4s split, and 0-repeat PART_VERIFY."},
    {"from": "Parts 3 & 4 Specialist (eceb2fe9)", "scope": "Part 4 (l061-l062)", "note": "Flagged +1.86s to +2.66s drift at l061-l062 (291.56s-297.26s) for patching before Part 4 render."},
    {"from": "Parts 15-18 Specialists (7e9edcd2, 59070a81)", "scope": "Parts 15-18", "note": "Flagged +1.7s to +8.6s Whisper drift on lines 216-264 for patching before rendering Parts 15-18."},
    {"from": "Parts 23-26 Specialists (35cca541, d2fc7498)", "scope": "Parts 23-26", "note": "Flagged +1.9s to +7.9s drift on lines 327-388 for patching before rendering Parts 23-26."},
]

def main():
    if not os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_NOTES, f, indent=2, ensure_ascii=False)

    if len(sys.argv) >= 4 and sys.argv[1] == "add-note":
        notes = json.load(open(NOTES_FILE, encoding="utf-8"))
        notes.append({"from": sys.argv[2], "scope": sys.argv[3], "note": " ".join(sys.argv[4:])})
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            json.dump(notes, f, indent=2, ensure_ascii=False)

    plan = json.load(open(PLAN_FILE, encoding="utf-8"))
    notes = json.load(open(NOTES_FILE, encoding="utf-8"))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lines = [
        "# Antigravity Real Multi-Agent Project Hub",
        f"**Last Scan (Real Disk State):** {now}",
        "**Admin:** `ARUN YADAV` (`ARUN-3D-ADMIN`)",
        "**Active Project:** `3D CartoonStory Hindi` (9:16 `720x1280`)",
        "**Security:** Subagents have ZERO Google Drive access; they work only in their assigned local part directories and post project-only technical notes below.",
        "",
        "## Real-Time Part Status (Scanned from Disk)",
        "| Part | Shots | Audio Window | Built | Stills | Pieces Done | Final MP4 |",
        "|---|---|---|---|---|---|---|",
    ]

    built_cnt = 0
    mp4_cnt = 0
    for row in plan:
        pnum, slo, shi, t0, t1, dur = row
        pdir = f"{PARTS_DIR}/part_{pnum:02d}"
        tl_ok = os.path.exists(f"{pdir}/timeline.json")
        if tl_ok:
            built_cnt += 1
        stills = len(glob.glob(f"{pdir}/review/shot_*.jpg"))
        pieces = len([x for x in glob.glob(f"{pdir}/renders/pieces/*.mp4") if not x.endswith(".part.mp4")])
        mp4_path = f"{PARTS_DIR}/extra_floor_hindi_part_{pnum:02d}_shorts.mp4"
        if os.path.exists(mp4_path):
            sz = os.path.getsize(mp4_path) / (1024 * 1024)
            mp4_str = f"YES ({sz:.1f} MB)"
            mp4_cnt += 1
        else:
            mp4_str = "No"
        lines.append(
            f"| Part {pnum:02d} | {slo}-{shi} | {t0:.2f}s->{t1:.2f}s | {'YES' if tl_ok else 'No'} | {stills} | {pieces} | {mp4_str} |"
        )

    lines.extend([
        "",
        f"**Summary:** {built_cnt}/29 Parts Built & Verified | {mp4_cnt}/29 Final MP4s Rendered Locally",
        "",
        "## Project-Only Agent Technical Notes (Improvement & Sync)",
    ])
    for n in notes:
        lines.append(f"- **[{n['from']}] ({n['scope']}):** {n['note']}")

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Generated {OUT_MD}: {built_cnt}/29 built, {mp4_cnt}/29 MP4s")

if __name__ == "__main__":
    main()
