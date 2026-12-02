#!/usr/bin/env bash
# Team ACE organiser-run launcher. Execute inside the organisers' container.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
MANIFEST="${UAVX_MANIFEST:-/tmp/uavsim/rescue/manifest.json}"
DURATION_ARGS=()
if [[ -n "${UAVX_DURATION:-}" ]]; then
  DURATION_ARGS+=(--duration "$UAVX_DURATION")
fi

if [[ ! -f "$MANIFEST" ]]; then
  echo "ERROR: organiser manifest not found: $MANIFEST" >&2
  echo "Start the organiser scenario first with: ./bin/uavsim up /tmp/ace8.yaml --team ACE" >&2
  exit 2
fi

count="$(python3 - "$MANIFEST" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as handle:
    manifest = json.load(handle)
print(len(manifest.get("vehicles", [])))
PY
)"
if [[ "$count" -ne 8 ]]; then
  echo "ERROR: expected 8 vehicles in $MANIFEST; found $count" >&2
  exit 2
fi

source /opt/ros/humble/setup.bash
export UAVX_PROFILE=stage2
export UAVX_WORLD=organiser
export UAVX_SHADOW="${UAVX_SHADOW:-300}"
export UAVX_SHADOWMAX="${UAVX_SHADOWMAX:-500}"
export PYTHONUNBUFFERED=1

# Scripted development faults remain disabled unless --faults is explicitly passed.
exec python3 "$SCRIPT_DIR/gazebo/swarm_client.py" "${DURATION_ARGS[@]}" "$@"
