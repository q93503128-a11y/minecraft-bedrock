#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LAB="$(cd "$HERE/../.." && pwd)"
OUT="$1"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
TEMP="$(mktemp -d)"
trap 'rm -rf "$TEMP"' EXIT
cp -r "$LAB/experiments/EXP-002-oracle" "$TEMP/oracle"
python3 "$TEMP/oracle/build.py"
RP="$TEMP/oracle/RP"
python3 "$HERE/oracle_bridge.py" prepare "$RP" "$OUT"
UPSTREAM=97a8a80d3a37bf95c5e136d93d2c7da399fff753
git init -q "$TEMP/upstream"
git -C "$TEMP/upstream" fetch --depth 1 https://github.com/jasonjgardner/blockbench-mcp-plugin.git "$UPSTREAM"
git -C "$TEMP/upstream" checkout -q --detach FETCH_HEAD
cd "$TEMP/upstream"
bun install --frozen-lockfile
call() { bun run headless/call.ts --root "$OUT" "$@"; }
call bbmodel_create "@$OUT/create.json"
call bbmodel_edit "@$OUT/edit.json"
python3 "$HERE/oracle_bridge.py" binding "$RP" "$OUT"
call bbmodel_export_bedrock_geometry '{"file":"oracle.bbmodel","output":"oracle.geo.json","identifier":"geometry.oracle.vx9"}'
call bbmodel_export_bedrock_animation '{"file":"oracle.bbmodel","output":"oracle.animation.json"}'
python3 "$HERE/oracle_bridge.py" verify "$RP" "$OUT"
# Independent model inspection only. No claim of actual player-held view.
for view in left right three-quarter top; do
  args="$(python3 -c 'import json,sys; v=sys.argv[1]; print(json.dumps(dict(file="oracle.bbmodel",view=v,width=768,height=768,output=v+".png",orthographic=True)))' "$view")"
  timeout 120s bun run headless/call.ts --root "$OUT" bbmodel_render "$args"
done
python3 - "$OUT" <<'PY'
from PIL import Image
from pathlib import Path
import sys
p=Path(sys.argv[1])
for name in ('left','right','three-quarter','top'):
    with Image.open(p/(name+'.png')) as im:
        im.load();assert im.size==(768,768)
        assert max(b-a for a,b in im.convert('RGB').getextrema())>20
print('ORACLE_MODEL_RENDER_PASS')
PY
rm -f "$OUT/create.json" "$OUT/edit.json"
