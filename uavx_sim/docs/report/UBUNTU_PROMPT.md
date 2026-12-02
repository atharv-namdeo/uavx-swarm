# Prompt for Claude Code on the Ubuntu laptop (Gazebo values for the Stage 2 report)

Paste everything below the line into Claude Code, in the folder that holds (or will hold) the clone of
`github.com/atharv-namdeo/uavx-swarm` (branch `main`).

---

You are on our team's Ubuntu laptop (GPU). Our Stage 2 report (PUSHPAK GC-1 UAV-X) is due **today, 2 Dec 2026**.
It is already written: `uavx_sim/docs/report/UAVX_Stage2_Report_TeamACE.docx`, built by
`uavx_sim/docs/report/build_report.py`. It only lacks the values that need the **organisers' Gazebo + ArduPilot
SITL simulator** on this machine. Collect exactly those values, write them to
`uavx_sim/docs/report/gazebo_results.json`, rebuild the report and push. Nothing else. Background:
`uavx_sim/docs/GAZEBO.md` and `uavx_sim/docs/ORGANISER_ENV.md`.

## Rules

1. Do not change any code. If something fails, stop, show me the error and wait.
2. Never invent, estimate or round up a value: write only what you measured. If something failed, write that.
3. Fair play: the mission client never reads ground truth. Only `tools/score_gazebo_run.py` reads the organisers'
   `ground_truth.json`, and only after the run has ended (that is scoring, not flying). `gazebo/cam_test.py` reads
   ground truth too, so run it only for the camera check, never during a mission.
4. Commits: the repo's configured author (atharv-namdeo); no Co-Authored-By or other AI credit lines; never commit
   `.handoff.local` or any secret; stage files by name.
5. One Gazebo instance at a time. Give me a one-line update after each step.
6. **Survive disconnects:** I reach this laptop over SSH, and a dropped SSH session kills whatever it started. Run
   the simulator and the mission inside `tmux` on the host (`tmux new -s ace`, detach with Ctrl-b d, re-attach with
   `tmux attach -t ace`), and stop the laptop from sleeping while it runs: prefix the long command with
   `systemd-inhibit --what=sleep:idle --why="uavx gazebo run"`, or ask me to change the power settings.
7. **Port 8765 is taken on this laptop** (PhoneBoxAgent): always pass `--panel-port 8766` to `swarm_client.py`.

## The values to collect

| Key in gazebo_results.json | What |
|---|---|
| `commit` | `git rev-parse --short HEAD` of this repo when you start the run |
| `uavsim_version` | organisers' uavsim commit + Docker image digest |
| `host` | CPU model, GPU, RAM, OS |
| `cam_12ms` | camera flyover at 12 m/s (step 2) |
| `rtf_8` | real-time factor of the 8-drone run (`rtf` in results.json) |
| `runs` | one row for the mission (step 3), from the scorer's `row` |
| `full_mission` | 2-3 sentences: what ran, how long, sites reported, report time, landings, fence/battery |
| `logs` | the organisers' run archive with its SHA-256, and our `results/gazebo_runs/<UTC>/` folder |
| `abstract_sentence` | one sentence with the mission's headline result |

## Steps

0. **Setup.** `git pull`. Pull the latest organisers' repo (`TheAmanAnsari/meity_grand_challenge`, with the 30 Nov
   update: R_COMM 100 and the new geofence) and the image `theamanansari/meity-uav-challenge:latest`. Start the
   container as in `docs/GAZEBO.md` "Set-up", **including the GPU fix** (the EGL vendor file, `docs/ORGANISER_ENV.md`;
   without it Gazebo runs about 9x slower). Record `commit`, `uavsim_version` and `host`. Check that the
   organisers' `test/params.yaml` says R_SAFE 20, R_COMM 100, T_MAX_BATTERY 20 (as `uavx_sim/params.yaml`); if not,
   tell me.

1. **Ask me for the deadline** and work out the time left.

2. **Camera check at 12 m/s** (about 15 min). Bring up a 1-drone scenario and run
   `python3 /ace/gazebo/cam_test.py --speed 12 --alts 25 --passes 25`. From the "pass at 25 m" line, record
   `cam_12ms`: frames with the marker / frames, wrong ids, median error. If the marker is not decoded at all,
   stop and tell me before the mission (the fallback is cruising at 10 m/s).

3. **The mission** (8 drones, no injected faults: the scenario that shows the system at its best).
   `sed -e "s/count: 4/count: 8/" -e "s/headless: false/headless: true/" scenarios/forest_rescue.yaml > /tmp/ace8.yaml`,
   `./bin/uavsim up /tmp/ace8.yaml --team ACE`, then:
   - **5.5 h or more left:** `python3 /ace/gazebo/swarm_client.py --panel-port 8766` (full 2500 s search, ~3.5-4 h);
   - **3.5 to 5.5 h left:** `python3 /ace/gazebo/swarm_client.py --panel-port 8766 --duration 1200` (about 2 h);
   - **less than 3.5 h left:** `--duration 600` (about 1 h); below 2.5 h, do not start a run: tell me.
   Start the simulator fresh for the mission (`./bin/uavsim down` then `up`), so the sites start on a clean clock.
   Launch it from tmux with sleep inhibited (rules 6-7), e.g. from the host:
   `systemd-inhibit --what=sleep:idle --why="uavx run" docker exec meity_uav_challenge bash -lc "source /opt/ros/humble/setup.bash && cd /workspace/uavsim && python3 /ace/gazebo/swarm_client.py --panel-port 8766 --duration 1200"`.
   Tell me the expected end time before you start. Keep 1.5 h after the run for steps 4-6. When it prints `done:`,
   run `./bin/uavsim down /tmp/ace8.yaml` (packs `uavsim_runs/ACE_<UTC>.tar.gz`) and `sha256sum` that file.

4. **Score it.** `cd uavx_sim && python3 tools/score_gazebo_run.py results/gazebo_runs/<UTC>/results.json
   <path to ACE_<UTC>.tar.gz> --id G1 --disturbances none`. It prints the sites (appeared / reported / time to the
   GCS / position error), the safety numbers and a `row` for the table. Sanity check: no site may be reported
   before it appears; if one is, the time offset is wrong, so tell me instead of writing numbers.

5. **Write `uavx_sim/docs/report/gazebo_results.json`** with the keys above (plain strings; `runs` is a list with
   the scorer's `row`; `logs` is a list of strings), then `pip install lxml` if needed and
   `python3 docs/report/build_report.py`. It lists the placeholders left: only `[[TEAM: ...]]` may remain (team ID,
   names, contact, video link): I will fill those.

6. **Commit and push to main:** `docs/report/gazebo_results.json`, the rebuilt `.docx`,
   `results/gazebo_runs/<UTC>/` (events.log, results.json, detections/), and the organisers' `.tar.gz` only if it is
   under 50 MB. Then print the full `gazebo_results.json` and the scorer output for me, and list anything that went
   wrong.
