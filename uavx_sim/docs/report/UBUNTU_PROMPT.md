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
6. **Survive disconnects:** I reach this laptop over SSH and the link can drop. Run this Claude session inside
   `tmux` (re-attach with `tmux attach -t ace`), and start the mission only with `gazebo/run_report_mission.sh`
   (step 3): it detaches itself from the terminal, blocks sleep while it runs, and does the whole run including
   packing, checksum and scoring, so it finishes even if SSH or this session dies. Never start the mission with a
   plain `docker exec -it`.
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
   Make sure the container is running (step 0), then from the repo root on the HOST:
   `bash uavx_sim/gazebo/run_report_mission.sh <seconds>` and follow it with `tail -f ~/uavx_mission_<UTC>.log`.
   - **5.5 h or more left:** `2500` (full mission, about 3.5-4 h);
   - **3.5 to 5.5 h left:** `1200` (about 2 h);
   - **2.5 to 3.5 h left:** `600` (about 1 h); below 2.5 h, do not start a run: tell me.
   The script restarts the simulator fresh (8 drones), runs the mission with the panel on port 8766, packs the
   organisers' log (`uavsim down`), prints its SHA-256 and writes the scorer's output to
   `results/gazebo_runs/<UTC>/score.json`. If the log shows `FAILED` or a Traceback, stop and tell me.
   Tell me the expected end time before you start. Keep 1.5 h after the run for steps 4-6.

4. **Check the score** in `results/gazebo_runs/<UTC>/score.json` (the script ran `tools/score_gazebo_run.py`): the
   sites (appeared / reported / time to the GCS / position error), the safety numbers and a `row` for the table. Sanity check: no site may be reported
   before it appears; if one is, the time offset is wrong, so tell me instead of writing numbers.

5. **Write `uavx_sim/docs/report/gazebo_results.json`** with the keys above (plain strings; `runs` is a list with
   the scorer's `row`; `logs` is a list of strings), then `pip install lxml` if needed and
   `python3 docs/report/build_report.py`. It lists the placeholders left: only `[[TEAM: ...]]` may remain (team ID,
   names, contact, video link): I will fill those.

6. **Commit and push to main:** `docs/report/gazebo_results.json`, the rebuilt `.docx`,
   `results/gazebo_runs/<UTC>/` (events.log, results.json, detections/), and the organisers' `.tar.gz` only if it is
   under 50 MB. Then print the full `gazebo_results.json` and the scorer output for me, and list anything that went
   wrong.
