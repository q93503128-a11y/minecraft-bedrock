#!/usr/bin/env bash
set -euo pipefail
UPSTREAM=97a8a80d3a37bf95c5e136d93d2c7da399fff753
TEMP="$(mktemp -d)"
trap 'rm -rf "$TEMP"' EXIT
ROOT="$TEMP/models"
mkdir -p "$ROOT"
node --version
bun --version
git init -q "$TEMP/upstream"
git -C "$TEMP/upstream" fetch --depth 1 https://github.com/jasonjgardner/blockbench-mcp-plugin.git "$UPSTREAM"
git -C "$TEMP/upstream" checkout -q --detach FETCH_HEAD
test "$(git -C "$TEMP/upstream" rev-parse HEAD)" = "$UPSTREAM"
cd "$TEMP/upstream"
bun install --frozen-lockfile
call() { bun run headless/call.ts --root "$ROOT" "$@"; }
call --list | tee "$TEMP/tools.txt"
grep -q '^bbmodel_export_bedrock_geometry$' "$TEMP/tools.txt"
call bbmodel_create '{"file":"probe.bbmodel","format":"bedrock","name":"Calibration cube","resolution":{"width":64,"height":64}}'
call bbmodel_edit '{"file":"probe.bbmodel","operations":[{"op":"add_group","name":"mount","origin":[0,0,0]},{"op":"add_cube","name":"marker","from":[-2,0,-2],"to":[2,4,2],"parent":"mount"},{"op":"add_animation","name":"animation.probe.turn","length":1,"loop":"loop"},{"op":"set_keyframe","animation":"animation.probe.turn","bone":"mount","channel":"rotation","time":0,"value":[0,0,0]},{"op":"set_keyframe","animation":"animation.probe.turn","bone":"mount","channel":"rotation","time":1,"value":[0,45,0]}]}'
call bbmodel_validate '{"file":"probe.bbmodel"}'
call bbmodel_export_bedrock_geometry '{"file":"probe.bbmodel","output":"probe.geo.json","identifier":"geometry.riglab.cube"}'
call bbmodel_export_bedrock_animation '{"file":"probe.bbmodel","output":"probe.animation.json"}'
python3 - "$ROOT" <<'PY'
import json,sys
from pathlib import Path
r=Path(sys.argv[1])
g=json.loads((r/'probe.geo.json').read_text())['minecraft:geometry'][0]
assert g['description']['identifier']=='geometry.riglab.cube'
assert any(b['name']=='mount' and b.get('cubes') for b in g['bones'])
a=json.loads((r/'probe.animation.json').read_text())['animations']
assert 'animation.probe.turn' in a
print('HEADLESS_EDIT_EXPORT_PASS')
PY
# Test rendering separately; a render failure must not erase edit/export evidence.
if timeout 240s bun run headless/call.ts --root "$ROOT" bbmodel_render '{"file":"probe.bbmodel","view":"three-quarter","width":256,"height":256,"output":"probe.png"}' && python3 - "$ROOT/probe.png" <<'PY'
import sys,struct
from pathlib import Path
b=Path(sys.argv[1]).read_bytes()
assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(256,256)
PY
then
  echo HEADLESS_RENDER_PASS
else
  echo '::warning::HEADLESS_RENDER_BLOCKED_OR_FAILED; edit/export tested separately'
fi
# No production model, pack or Minecraft client is modified.
