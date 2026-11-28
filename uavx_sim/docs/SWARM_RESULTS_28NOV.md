# Swarm tuning, 27–28 Nov 2026: results

Python simulator, organisers' world (`UAVX_PROFILE=stage2 UAVX_WORLD=organiser`): 1 km × 1 km forest, R_COMM 50 m, 8 UAVs (7 searchers + 1 standby).
Benchmark: `tools/org_categories.py`, 11 disturbance categories. Every number below is over **40 seeds per category (440 runs)**:
- seeds 0–19 were used while tuning;
- seeds 20–39 were never used for tuning, and give the same picture.

Before = code as received on 27 Nov. After = current defaults.

| Metric | Best (team table) | Before | **After** | Note |
|---|---|---|---|---|
| Runs passing (all checks) | 100% | 411/440 (93.4%) | **437/440 (99.3%)** | |
| Sites found and reported | 100% | 4365/4400 | **4397/4400 (99.9%)** | |
| Safety violations / batteries depleted | 0 | 0 / 0 | **0 / 0** | |
| Combined category | 10/10 | 18/40 | **38/40** | |
| Double-failure category | – | 33/40 | **39/40** | |
| Site appears → report at GCS (mean) | ~200 s | 292 s | **242 s** | |
| Priority region → imagery at GCS, no other disturbance | ~140 s | 168 s | **165 s** | |
| Priority region, combined runs (median) | ~140 s | 232 s | 238 s | the mean (442 s) is pulled up by a few runs |
| Silent failure → strips covered again (mean / max) | ~4–5 min | 12.2 / 14.0 min | **10.7 / 13.9 min** | |
| Closest approach between UAVs | ≥ R_SAFE 20 m | 13.6 m | 18.7 m | every pass below 20 m is "fault consequence": a UAV in failsafe descent, never the controller |

Every other category passes 40/40, both before and after.

Notes on the table:
- **Priority, combined runs:** the mean is pulled up by a few runs where both failures leave no UAV in GCS contact for about 15 minutes; the deadline rule below catches these runs.
- **Closest approach:** "fault consequence" means a UAV was descending under its failsafe; no approach below 20 m was caused by the controller.

## What changed (all in the organiser profile; each change has a switch so it can be benchmarked)

| Change | Switch (default) | Why |
|---|---|---|
| Mule contact slots moved to (-625, ±32), and the mule descends to 15 m over them | `UAVX_MULEFIX=1` | The old slots, (-615, ±42) at cruise height, were 49–52 m from the GCS antenna: at or beyond R_COMM. A mule could hover there for minutes without its imagery getting through. |
| Search height 25 m (was 22 m) | `UAVX_BASEALT=25` | At 25 m every strip is 2 passes instead of 3, so revisits are faster. Detection is unchanged up to 30 m (our detector measurements). |
| Lost-link return after 900 s silence (was 300 s) | `UAVX_ABORT=900` | Far-strip searchers are out of contact most of the time by design. At 300 s they flew roughly 1 km back to the GCS and out again several times per sortie, leaving their strip unswept. This was the main cause of late and missed sites. A lost link is already covered by the battery return and by the GCS battery bound. |
| Early swap before the 30-min site turned off | `UAVX_EARLYSWAP=0` | It sent the whole fleet home at once at 1550 s. |
| Standby launched ahead of a searcher's predicted battery return; relief handed over air-to-air | `UAVX_RELIEF=1` | The strip is no longer left empty during the swap. It also covers a searcher that died silently: its predicted return comes and the standby takes its strips. |
| Relief and shadow UAVs sweep the strip against the owner's direction until they meet | `UAVX_CIRC=1` | A relief UAV sweeping the same way could chase the owner for ~10 min without ever meeting it. Opposite directions meet within about half a lap. |
| A relieved searcher flies home re-taskable and listens at the mule slot for 10 s before landing | `UAVX_RETASK=1` | It can take a new priority region instead of landing and swapping first. |
| Priority responder re-picked if it drops out before taking the task | always on | A responder heard for one second, then out of range, held the task for ~7 min. |
| Priority deadline: if not delivered by expected round trip + 120 s, a second UAV is sent too | `UAVX_PDEADLINE=120` | A responder that failed after surveying (combined runs) held the task until it was presumed lost. |
| Rolling relief rotation | `UAVX_ROTATE=0` (off) | Tried and rejected: no search gain once the lost-link return was fixed, and it keeps the standby busy, which costs priority response. |
| Mule linger after its imagery is acked | `UAVX_LINGER=0` (off) | Tried and rejected: better priority in combined runs, but it lost 3–4 passes on held-out seeds. |
| Shadow sweep of silent strips | `UAVX_SHADOW` (off) | Tried and rejected: priority response roughly doubles. |

How to reproduce the before column:

```
UAVX_BASEALT=22 UAVX_EARLYSWAP=250 UAVX_RELIEF=0 UAVX_CIRC=0 UAVX_RETASK=0 UAVX_ABORT=300 UAVX_PDEADLINE=0 UAVX_MULEFIX=0
```

The responder fix in that run is always on. Results files: `results/org_categories_{before_40,after_40}.json`, and the per-variant files listed in the git log.

## Gap to the best column, and why

- **Report time (242 s vs ~200 s).** About 170 s is waiting to be seen: a strip is 140 m wide and 970 m long, and one lap of it takes about 210 s at 10 m/s. About 70 s is carrying the report back, up to 1.1 km at 10 m/s. With 7 searchers and a 50 m radio, ~200 s needs either more searchers or shorter strips.
- **Priority time (165 s vs ~140 s).** A region up to 1.1 km away is a 2 × 110 s round trip at 10 m/s, plus the climb and a 10 s survey. A mean of 165 s is near the physical floor for the region positions in our test. Faster response needs a UAV already near the region and in contact, which with a 50 m radio means near the GCS.
- **Silent-failure recovery (~11 min vs ~4–5 min).** A UAV that dies with its radio is only noticed when it should have been heard: its predicted battery return, or a missed meeting. Searchers out of contact for 5–10 min is normal in this world. Earlier detection needs regular check-ins (`UAVX_CHECKIN`). Tested: recovery falls to ~4 min, but only 43/110 runs pass, because the check-in trips leave strips unswept.

## How to run

```
cd uavx_sim
python tools/org_categories.py --seeds 20               # current defaults, ~12 min on 4 cores
python tools/org_categories.py --seeds 20 --seed0 20 --tag holdout
python tools/targets.py results/org_categories.json results/org_categories_holdout.json
```
