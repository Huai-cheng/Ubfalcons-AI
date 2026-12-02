# Architecture – Simulation loop v1

**Date:** 2 Dec 2026 · **Status:** draft for review · **Based on:** ADR 0001–0006, `docs/interfaces.md`, `docs/research/testing-and-architecture.md`

## 1. Goal
Run the car in simulation: **world → sensor data → brain → commands → world**, record every run, score it automatically, and let other groups replace our stand-ins one at a time.

## 2. Runtime picture
```
Windows 11 host
├─ Foxglove (app or browser) ── ws://localhost:8765 ──┐
├─ FSDS.exe (backup world, port 41451)                │
└─ WSL 2 ── Docker Desktop                           │
   └─ container "sim" (ros:humble based image)        │
      ├─ WORLD:  eufs_sim2 node (200 Hz)              │
      ├─ foxglove_bridge ─────────────────────────────┘
      ├─ ADAPTER: sim_adapter_eufs
      ├─ BRAIN (namespace /brain): cone_relay · dead_reckoning · midpoint_planner · pure_pursuit · watchdog
      ├─ TEST TOOLS: fault_injector · recorder (rosbag2 MCAP)
      └─ /workspace  ← bind mount of the repo from the WSL Linux file system (~/ubfalcons/...)
```
- One image for now (simulator + our packages). Split into two services (world / brain) later, when other groups plug in.
- Repo lives in WSL (`~/ubfalcons`, later the APC autonomy clone), not on `C:`/`D:` (speed).

## 3. Data flow per cycle
```
eufs_sim2 ──/imu/data, /ros_can/wheel_speeds, camera/cones──► sim_adapter_eufs
sim_adapter_eufs ──/sensors/imu, /sensors/wheel_speed, /perception/cones──► [fault_injector] ──► brain
brain: cone_relay → /perception/cones (base_link)
       dead_reckoning → /estimation/odom
       midpoint_planner → /planning/path
       pure_pursuit → /control/cmd
       watchdog (rates + stamps) → /safety/stop_request → pure_pursuit outputs stop
sim_adapter_eufs ◄──/control/cmd── ; adapter → /cmd (AckermannDriveStamped) → eufs_sim2
/ground_truth/odom, gt /tf ──► recorder + evaluator ONLY
```
The fault injector sits between adapter and brain, so faults look like real sensor faults to the brain.

## 4. Components
| Component | Kind | Input | Output | Core module (pure Python) | Replaced by |
|---|---|---|---|---|---|
| sim_adapter_eufs | node | eufs topics, `/control/cmd` | team topics, `/cmd` | `sim_core.convert` (frames, units) | — (one per simulator) |
| fault_injector | node | team sensor topics | same topics, faulted | `sim_core.faults` (drop window, delay, stale stamp, noise; seeded) | — |
| cone_relay | node | eufs cones | `/perception/cones` | `sim_core.cones` | Group 1 |
| dead_reckoning | node | IMU, wheel speed | `/estimation/odom` | `sim_core.kinematics` | Group 2 EKF |
| midpoint_planner | node | cones, odom | `/planning/path` | `sim_core.planner` | Group 3 planner |
| pure_pursuit | node | path, odom, stop request | `/control/cmd` | `sim_core.control` | Group 3 controller |
| watchdog | node | all brain inputs | `/safety/stop_request` | `sim_core.health` (timeouts, stale rules) | Groups 3/5 |
| recorder | process | all topics | `runs/<id>/bag.mcap` | — | — |
| evaluator | CLI | bag + scenario | `runs/<id>/metrics.json`, plots | `sim_core.metrics` (+ evo) | — |
| barebones | separate tool | command | state, readings | `sim_core.kinematics` | — (ADR 0003) |

## 5. Configuration files
### 5.1 `params/vehicle.yaml` (registry)
```yaml
wheelbase:      {value: 1.55, unit: m,   status: assumed,   source: "similar FS cars", owner: Rehan, date: 2026-12-02}
max_steer:      {value: 0.40, unit: rad, status: assumed,   source: "estimate",        owner: Rehan, date: 2026-12-02}
axle_width_min: {value: 1.20, unit: m,   status: confirmed, source: "AP rule T2.8.1",  owner: Rehan, date: 2026-12-02}
```
Values above are placeholders. A schema test checks every entry has all fields and a valid status.

### 5.2 `scenarios/<name>.yaml`
```yaml
name: fault_motion_loss
track: small_track            # eufs map name
seed: 42
duration_s: 60
speed_limit_mps: 3.0
faults:
  - {type: drop, topic: /sensors/wheel_speed, start_s: 5.0, end_s: 7.0}
expected:
  stop_request: {reason: wheel_speed_timeout, within_ms: 300, after_s: 5.0}
  max_cte_m: 0.5              # before the fault
pass_if: [stop_request_ok, no_ground_truth_in_brain]
```

## 6. Launch
`ros2 launch bringup sim_loop.launch.py scenario:=normal_trackdrive record:=true`
Starts: eufs_sim2, foxglove_bridge, adapter, fault_injector (from scenario), brain nodes in `/brain`, recorder. Ends after `duration_s` or on mission finished; then runs the evaluator.

## 7. Evaluation output (`runs/<id>/metrics.json`)
| Group | Metrics |
|---|---|
| Run info | git commit, scenario, seed, start time, vehicle.yaml version, simulator + version |
| Mission | completed, lap time, cone hits, off-track count |
| Control | CTE mean / max / p95, steering rate max |
| Estimation | position RMSE / max (evo APE), heading RMSE, drift per 10 m |
| Safety | fault start time, stop request time, stop latency, reason |
| System | topic rates and max gaps, end-to-end latency (stamps), RTF |
| Data quality | assumed vs confirmed parameters used (list) |

## 8. Ground-truth guard
- Brain nodes run in namespace `/brain` and subscribe only to team topics.
- If eufs `/tf` carries the true map → vehicle transform, the brain uses a remapped tf topic, or the gt_transform plugin is off.
- Test: after launch, list subscriptions of every `/brain/*` node; fail if any topic matches `/ground_truth/*` or the true tf.

## 9. Tests per component
| Component | L1 unit (pytest + Hypothesis) | L2 node (launch_pytest) | L3 scenario |
|---|---|---|---|
| convert | frames, units, yaw wrap, NaN rejected | adapter maps one message correctly | all |
| faults | drop/delay/stale windows exact; same seed same output | injector drops in window only | fault_* |
| kinematics | v=0, straight, circle R=L/tanδ, clipping, dt edge | dead_reckoning publishes at rate | drift metric |
| planner | straight, bend, one-sided, empty, duplicates | path published from cones | path valid % |
| control | geometry, look-ahead edge, saturation | cmd published; stop overrides | CTE limits |
| health | empty ≠ missing ≠ stale; timeout < 500 ms | stop on silence | stop latency |
| metrics | known inputs → known CTE/RMSE | — | regression goldens |

## 10. Build order (matches `docs/progress/week1.md` §4)
1. Image with eufs_sim2 (public clone) → topics recorded and checked.
2. `sim_core` modules with L1 tests (can start in parallel with 1).
3. Adapter → drive from `/cmd`.
4. Brain stand-ins one by one, each with L2 test.
5. Launch + recorder + evaluator → normal run.
6. Fault injector → failure run.
7. CI job + teammate reproduction.

## 11. Open questions
- eufs_sim2 cone message type, AS enum values, `/cmd` acceleration semantics, sim time behaviour – check at runtime.
- `base_link` origin (rear axle vs CoG) – agree with Groups 2 and 3.
- Does a Foxglove 3D view count as the "3D demo" – ask leads.
