#!/usr/bin/env bash
# The report's Gazebo mission, fully detached from the terminal: it keeps running if SSH drops or the shell that
# started it dies. Run on the HOST (not in the container), with the organisers' container already running:
#
#   bash uavx_sim/gazebo/run_report_mission.sh 1200      # seconds of search (2500 = full mission, 600 = short)
#   tail -f ~/uavx_mission_<UTC>.log                     # follow it (safe to Ctrl-C the tail)
#
# Steps: fresh simulator (uavsim down, 8-drone scenario, up), the mission (no injected faults, panel on port 8766),
# uavsim down (packs the organisers' run log), SHA-256 of that archive, then tools/score_gazebo_run.py, whose
# JSON is written next to our results.json as score.json. Every step's output goes to the log.
# Env overrides: CONTAINER (meity_uav_challenge), PANEL_PORT (8766), SCENARIO (scenarios/forest_rescue.yaml).
set -u
DUR=${1:-1200}
C=${CONTAINER:-meity_uav_challenge}
PORT=${PANEL_PORT:-8766}
SCEN=${SCENARIO:-scenarios/forest_rescue.yaml}

if [ -z "${UAVX_DETACHED:-}" ]; then
    docker inspect -f '{{.State.Running}}' "$C" 2>/dev/null | grep -q true || {
        echo "container $C is not running: start it first (docs/GAZEBO.md, Set-up)"; exit 1; }
    LOG="$HOME/uavx_mission_$(date -u +%Y%m%dT%H%M%SZ).log"
    INH=""
    if command -v systemd-inhibit >/dev/null && systemd-inhibit --what=sleep:idle --why=check true 2>/dev/null; then
        INH="systemd-inhibit --what=sleep:idle --why=uavx-gazebo-mission"
    else
        echo "WARNING: cannot block sleep from here: set the laptop to never sleep (and lid close = do nothing)"
    fi
    UAVX_DETACHED=1 setsid nohup $INH bash "$0" "$@" > "$LOG" 2>&1 < /dev/null &
    echo "started in the background (pid $!), ${DUR}s of search; log: $LOG"
    echo "follow it with: tail -f $LOG"
    exit 0
fi

run() { docker exec "$C" bash -lc "source /opt/ros/humble/setup.bash && cd /workspace/uavsim && $1"; }
stamp() { echo "== $(date '+%F %T') $*"; }

stamp "start: container $C, ${DUR}s search, panel port $PORT, scenario $SCEN"
stamp "fresh simulator"
run "./bin/uavsim down /tmp/ace8.yaml >/dev/null 2>&1; true"
run "sed -e 's/count: 4/count: 8/' -e 's/headless: false/headless: true/' $SCEN > /tmp/ace8.yaml && grep -n 'count\|headless' /tmp/ace8.yaml && ./bin/uavsim up /tmp/ace8.yaml --team ACE" \
    || { stamp "FAILED: uavsim up"; exit 1; }
run "./bin/uavsim manifest | head -40"

stamp "mission"
T0=$(date +%s)
run "python3 /ace/gazebo/swarm_client.py --panel-port $PORT --duration $DUR"
RC=$?
stamp "mission exit code $RC after $(( $(date +%s) - T0 )) s wall"

stamp "uavsim down (packs the organisers' run log)"
run "./bin/uavsim down /tmp/ace8.yaml"
ARCH=$(run "ls -t /workspace/uavsim/uavsim_runs/ACE_*.tar.gz 2>/dev/null | head -1" | tail -1)
RES=$(run "ls -td /ace/results/gazebo_runs/*/ 2>/dev/null | head -1" | tail -1)
stamp "organisers' archive: ${ARCH:-none}"
[ -n "$ARCH" ] && run "sha256sum '$ARCH'"
stamp "our results: ${RES:-none}"
if [ -n "$ARCH" ] && [ -n "$RES" ] && run "test -f '${RES}results.json'"; then
    stamp "score"
    run "python3 /ace/tools/score_gazebo_run.py '${RES}results.json' '$ARCH' --id G1 --disturbances none | tee '${RES}score.json'"
else
    stamp "cannot score: archive or results.json missing"
fi
stamp "DONE"
