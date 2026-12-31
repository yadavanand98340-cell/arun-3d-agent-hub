#!/usr/bin/env bash
# Non-stop sandbox render helper for Partner Agents.
# Usage: bash hub/partner_daemon_render.sh <part_dir> <out_mp4>
set -e
PART_DIR="$1"
OUT_MP4="$2"
while [ ! -f "$OUT_MP4" ]; do
  rm -f "$PART_DIR/renders/pieces/"*.part.mp4
  python3 /home/antigravity/cartoonstory/scripts/render.py "$PART_DIR" --portrait --res 720 --piece 90 --minutes 6 --out "$OUT_MP4" || true
  sleep 2
done
echo "RENDER COMPLETE: $OUT_MP4"
