# UAV-X operator control guide

This guide describes the Team ACE operator panel served by the Gazebo client at <http://localhost:8765>. It is a simulator evaluation interface: controls inject disturbances so evaluators can observe detection, failure isolation, recovery, rerouting and logging. It is not a live-flight safety controller.

## Panel status

The top line shows simulation time and the number of UAVs connected to the GCS. Each UAV row shows its status, estimated battery and radio state.

## Controls and expected response

| Control | What it changes | Expected swarm response | Log evidence |
|---|---|---|---|
| **BER slider (0–1)** | Adds a per-hop packet-loss probability. 0 adds no extra loss; 1 makes every attempted link unusable while applied. | Heartbeats and commands may be delayed/lost; routes can break, reports can be carried by a data mule and the GCS can re-plan. Return to 0 to remove the added loss. | Channel counters and connectivity/route changes. Applied on the next simulation step. |
| **Power off** (per UAV) | Injects a full shutdown/failure for the selected active vehicle. | The vehicle leaves active service; the failure path marks it unavailable and the GCS re-plans/reassigns work. | `CONTROL: UAV<n> switched off (full)`, followed by failure and reassignment events. |
| **Radio off** (per UAV) | Disables that UAV's radio while leaving the simulated vehicle present. | The GCS loses updates; its task may be reassigned or it may enter lost-link recovery depending on onboard state and held data. | `CONTROL: UAV<n> switched off (radio)`, followed by link/route/recovery events. |
| **Swarm radio blackout** | Applies network-wide blackout for the Duration field interval. | UAV-to-UAV and UAV/GCS traffic is interrupted; after restoration, connectivity is rebuilt and pending work reconciled. | `CONTROL: blackout for <seconds>s`, plus outage and recovery events. |
| **GCS radio blackout** | Interrupts the GCS radio endpoint for the chosen duration. | UAVs continue on last valid assignments; reports/status cannot reach the GCS until it returns. | `CONTROL: gcs_blackout for <seconds>s`, followed by GCS link and report recovery events. |
| **New high-priority region** | Announces a high-priority point of interest. | When priority handling is enabled, a reachable UAV/standby is assigned. The Stage 2 organiser profile disables priority tasks because the organiser clarification says there is no priority class; this is a development control, not the scored task flow. | `CONTROL: priority`, then POI announcement/assignment if accepted by the active configuration. |
| **Restore all radios** | Clears injected radio faults and releases the GCS blackout state. | Restores communication. It does not undo a full power-off or revive a failed UAV. | `CONTROL: restore`, followed by link/route recovery events. |

The Duration field applies to blackout buttons. The UI allows 5–900 seconds and the server clamps submitted durations to 1–900 seconds. It does not apply to BER or UAV off controls.

## Reading the logs

The Gazebo client writes `events.log` and `results.json` under `uavx_sim/results/gazebo_runs/<UTC>/`. The organiser simulator separately creates its own archive when `uavsim down` is run.

Useful prefixes:
- `CONTROL:` — operator action accepted and applied by the simulation step.
- `WATCHDOG:` — the Gazebo client detected an in-air disarm, external flight-mode change or telemetry silence and passed the UAV through the failure path.
- `UAV<n>:` — detection, battery, landing or status transitions.
- `GCS:` / planner events — assignment, loss declaration, reassignment and report delivery.
- `FAULT:` — a fault was applied to a UAV or communication path.

An HTTP success response means the panel accepted the command, not that recovery has completed. Confirm the `CONTROL:` entry and subsequent swarm events in `events.log`.

## Suggested evaluator drill

1. Start a short, non-scored mission and open the panel.
2. Apply one disturbance at a time (for example, a 30–60 second blackout).
3. Confirm its `CONTROL:` event, observe route/assignment changes, then restore radios.
4. Repeat with radio-off and full power-off.
5. Keep injected faults out of a clean scored mission. The client defaults to no scripted faults; `--faults` is development-only.

## Important distinction

This panel belongs to Gazebo-backed `swarm_client.py`. The mission-control dashboard at <http://localhost:8090> is a separate read-only showcase of software swarm state and optional Jetson telemetry/perception; it has no disturbance controls.
