# Prompt for Claude Code on the Ubuntu laptop (Gazebo results for the Stage 2 report)

Paste everything below the line into Claude Code, started in the folder that holds the clone of
`github.com/atharv-namdeo/uavx-swarm` (branch `main`).

---

You are on our team's Ubuntu laptop (GPU). Our Stage 2 report for the PUSHPAK GC-1 UAV-X challenge is due **today,
2 Dec 2026**. The report is already written and filled from our Python-simulator results:
`uavx_sim/docs/report/UAVX_Stage2_Report_TeamACE.docx`, built from the organisers' template by
`uavx_sim/docs/report/build_report.py`. What is missing is everything that can only be measured in the **organisers'
Gazebo + ArduPilot SITL simulator** on this machine. Your job: run those tests, put the measured values into
`uavx_sim/docs/report/gazebo_results.json`, rebuild the report, and push. Read `uavx_sim/docs/GAZEBO.md`,
`uavx_sim/docs/ORGANISER_ENV.md` and `uavx_sim/docs/UBUNTU_TODO.md` (sections 6a and 6b) first.

## Rules

1. **Do not change mission code** (`uavx_sim/controllers/`, `uavx_sim/gazebo/swarm_client.py`, `mav.py`,
   `uavx_sim/perception/`): every number in the report comes from that exact code. If something fails, stop, show
   me the error and propose a fix; change code only after I say yes, and then tell me which report numbers it affects.
2. **Never invent or round up a number.** Every value you write must come from a log or output you saw. If a run
   failed, was cut short or gave a bad result, write exactly that. A missing value stays a placeholder.
3. **Fair play:** the mission client must never read ground truth, the world SDF or `ground_truth.json`
   (`tests/test_fair_play.py` enforces this). `gazebo/cam_test.py` reads ground truth: it is a dev tool for the
   camera check only, never run during a mission.
4. Commits: author is the repo's configured user (atharv-namdeo). Do not add Co-Authored-By or any other AI credit
   lines. Never commit `.handoff.local` or any other secret. Stage files by name (no `git add -A`).
5. Only one Gazebo instance at a time. Keep me updated with one line after each step.

## Steps (in this order; stop rules in step 9)

0. **Repo check.** `git pull`, then `cd uavx_sim && pip install numpy Pillow opencv-contrib-python-headless lxml`
   (skip the full requirements.txt: it pulls the optional YOLO/torch stack) and
   `python3 -m unittest discover -s tests`, which must print OK (107 tests). Then
   `python3 gazebo/fake_sitl_run.py`, which must print `FAKE_SITL PASS` (about 1 min). Record the one-line result as
   `fake_sitl`. Record `git rev-parse --short HEAD` as `commit`.

1. **Organisers' environment.** Pull the latest organisers' repo (`TheAmanAnsari/meity_grand_challenge`; their
   30 Nov update has R_COMM 100 and the new geofence) and the Docker image `theamanansari/meity-uav-challenge:latest`.
   Start the container exactly as in `docs/GAZEBO.md` "Set-up", **including the GPU fix** (the EGL vendor file;
   without it the real-time factor is 0.03 instead of ~0.2). Record:
   - `uavsim_version`: uavsim commit (`git -C <uavsim> rev-parse --short HEAD`) + image digest;
   - `host`: CPU model, GPU, RAM, OS (`lscpu`, `nvidia-smi`, `free -g`, `lsb_release -d`).
   Check that the organisers' `test/params.yaml` matches `uavx_sim/params.yaml` (R_SAFE 20, R_COMM 100,
   T_MAX_BATTERY 20). If it differs, tell me before going on.

2. **8-drone scenario and manifest.** In the container:
   `sed -e "s/count: 4/count: 8/" -e "s/headless: false/headless: true/" scenarios/forest_rescue.yaml > /tmp/ace8.yaml`,
   then `./bin/uavsim up /tmp/ace8.yaml --team ACE` and `./bin/uavsim manifest`. Check that the GCS is at (−615, 0) and
   the pads are 6 per row from (−606, −15), 6 m apart, with further rows 6 m west (our config; the client reads the
   pads from the manifest, so a mismatch only needs a note). Bring it down again before step 3.

3. **Camera check at the swarm's cruise speed (12 m/s).** Bring up a 1-drone scenario, then run
   `python3 /ace/gazebo/cam_test.py --speed 12 --alts 25 --passes 25`.
   Record `cam_12ms` from the "pass at 25 m" line: frames with the marker / frames, wrong ids, median error. At
   8.5 m/s we had 53 frames per pass at 25 m with 0 false detections; at 12 m/s about 28–40 are expected. **If the
   marker is not decoded in the pass, stop and tell me:** the fallback is `UAVX_SPEED=10` for the missions, and the
   report text then needs changing.

**Choose the Gazebo runs by the time left** (ask me for the deadline; one Gazebo run at a time, ~0.2x real time;
keep 1.5 h after the last run for steps 6-10):
- **8 h or more left:** Run A (step 4), then Run B (step 5).
- **5.5-8 h left:** instead of A and B, one full-length run with the disturbances (**Run AB**): the same commands as
  Run A but without `--duration` (2500 s search), about 4 h. It gives both a full 8-drone mission and a recovery.
  Report it as G1 ("full mission with disturbances") and say in `full_mission` that no separate fault-free run was made.
- **Less than 5.5 h left:** Run A only, and say plainly in `full_mission` that no full-length Gazebo mission was run.

4. **Run A: disturbances, about 2 h wall.** 8 drones, 1200 s of search, so it covers the first
   battery-swap wave, a failure and a blackout. Write `/ace/results/runA_script.json` containing
   `[[400, "fail", "hard random"], [700, "blackout", 60], [900, "gcs_blackout", 90]]`, then:
   `./bin/uavsim up /tmp/ace8.yaml --team ACE` and
   `python3 /ace/gazebo/swarm_client.py --duration 1200 --script /ace/results/runA_script.json`.
   Note the wall-clock start and end times. Watch the first battery-swap wave around sim 900–1200 s: no UAV
   should hover over the apron for long while another waits (look for "clearance withdrawn" lines in `events.log`;
   they are fine if the mission goes on). When the client prints `done:`, run `./bin/uavsim down /tmp/ace8.yaml` (this
   packs the organisers' run log `uavsim_runs/ACE_<UTC>.tar.gz`) and `sha256sum` it.
   *Optional, ask me first:* screen-record the operator panel (http://localhost:8765) during the failure and the
   blackout, for the demo video.

5. **Run B: full mission, no injected faults, about 3.5–4 h wall (if time allows).**
   `python3 /ace/gazebo/swarm_client.py` (default 2500 s search, no scripted disturbances), then
   `./bin/uavsim down` and `sha256sum` as above (only in the 8 h+ plan above).

6. **Extract the numbers** from each run's `uavx_sim/results/gazebo_runs/<UTC>/results.json` and `events.log`:
   sites reported / 10, mean time from a site appearing to its report at the GCS, share of reports within 10 s of
   sending, minimum separation between any two UAVs, UAVs landed on their pads, geofence violations, battery
   depletions, the failure-to-reassignment time in Run A, and the real-time factor (sim seconds / wall seconds) as
   `rtf_8`. Look at the keys in `results.json` first; they are the same metrics as the Python benchmark
   (`uavx/metrics.py`).

7. **Write `uavx_sim/docs/report/gazebo_results.json`** (keys used by `build_report.py`; plain strings):
   ```json
   {
     "uavsim_version": "...", "host": "...", "rtf_8": "0.xx (measured over Run A)", "commit": "abc1234",
     "fake_sitl": "FAKE_SITL PASS: ...",
     "cam_12ms": "25 m pass at 12.0 m/s: marker in N of M frames, 0 wrong ids, median error x.xx m",
     "full_mission": "Run B (G2): ... (or: not run, because ...)",
     "disturbance_run": "Run A (G1): hard failure at 400 s, 60 s swarm blackout at 700 s, 90 s GCS blackout at 900 s; ...",
     "runs": [
       {"id": "G1", "duration_s": "1200 + landing", "disturbances": "fail 400 s, blackout 700 s, GCS 900 s",
        "sites": "x/10", "spawn_to_gcs_s": "...", "min_sep_m": "...", "landed_fence_battery": "7/7 · 0 · 0"},
       {"id": "G2", "...": "..."}
     ],
     "logs": ["uavsim_runs/ACE_<UTC>.tar.gz  sha256 <hash>  (Run A)",
              "uavx_sim/results/gazebo_runs/<UTC>/  events.log, results.json, detections/*.jpg  (Run A)"],
     "abstract_sentence": "in the organisers' Gazebo world, ... (one sentence with the Run A / Run B results)",
     "video_description": "one line: what the demo video shows (it must show a recovery)"
   }
   ```

8. **Rebuild and check the report.** `python3 docs/report/build_report.py`. The only placeholders it may still list
   are `[[TEAM: ...]]` (team ID, institution, full names, leader contact, video link): ask me for those and put them
   in `uavx_sim/docs/report/team.json` (keys `team_id`, `institution`, `leader`, `members`, `video_link`,
   `m_atharv`, `m_azlaan`, `m_dhruv`, `m_amith`, `m_adhvik`), then rebuild. Convert to PDF:
   `libreoffice --headless --convert-to pdf docs/report/UAVX_Stage2_Report_TeamACE.docx --outdir docs/report`.
   Open the PDF and check that no yellow `[[...]]` is left and the Gazebo table is readable.

8b. **Radio field data (optional).** The report says the ESP32 radio model is not yet calibrated, because no range
   measurements are in the repo. If Amith's or Adhvik's ESP32 range-test data (delivery, RSSI, latency against
   distance) is on this laptop or they send it, tell me before adding anything. Never fill it in from memory or a plan.

9. **Stop rules.** If the 8-drone scenario will not start, or the real-time factor is below 0.1 (GPU fix not
   active), stop and tell me before spending hours. If Run A ends with a crash, a UAV that never lands, or a
   battery or geofence violation, do not hide it: report it in `gazebo_results.json` and tell me.

10. **Commit and push.** Update the "What has been run in Gazebo" table in `uavx_sim/docs/GAZEBO.md`. Commit
    `docs/report/gazebo_results.json`, `docs/report/team.json`, the rebuilt `.docx` and `.pdf`,
    `docs/GAZEBO.md` and `results/gazebo_runs/<UTC>/` (events.log, results.json, detections). Commit the organisers'
    `.tar.gz` only if it is under 50 MB; otherwise keep it for the email and list its SHA-256. Push to `main`. Then
    give me a short summary: each run's numbers, the files for the submission email (report PDF, logs with their
    SHA-256, commit hash), and anything that went wrong.
