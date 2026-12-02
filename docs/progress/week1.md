# Simulation & Validation – Week 1 (and sprint start) progress

**Group:** Simulation and Validation (Cheng · Vishal · Rehan, plus "hu s" per 29 Nov meeting)
**Period:** 28 Nov – 3 Dec 2026 (Week 1 close-out + foundations). Sprint review 12 Dec.
**Last update:** 2 Dec 2026
**Status key:** Not started · In progress · Blocked · Ready for review · Verified (only Verified counts)

---

## 1. Goal for this period
A runnable loop in simulation:
**world (simulator) → sensor data → car brain (stand-ins now) → commands → world**, with a normal run and a failure run, logged and reproducible by another member.

```
  WORLD: eufs_sim2 (Docker, ROS 2 Humble)          BRAIN: our nodes (stand-ins until other groups plug in)
  /imu/data, /ros_can/wheel_speeds,      ──────►  cone relay → dead reckoning → midpoint planner → pure pursuit
  /camera/cones (cone_fusion), /tf                     │                                             │
  /cmd (AckermannDriveStamped)           ◄─────────────┴─────────────── watchdog (stop on missing/old data)
  /ground_truth/odom  ──► evaluation only (never to the brain)
```
Barebones kinematic model = **separate test tool** (Week 1 Task 1), not in the loop.

## 2. Facts gathered (Step 0)
### From FS-AI 2027 AP technical rules (`docs/sources/fs-ai-2027-autonomous-platform-technical-rules.pdf`)
| Rule | Content | Effect on our software |
|---|---|---|
| T12.10.1 | Missions: Acceleration, Skidpad, Autocross, Trackdrive, EBS test, Inspection | Scenario pack needs one scenario per mission |
| T12.8 / Fig. 6 | AS states: Off, Ready, Driving, Emergency, Finished | State machine in sim (eufs_sim2 has one) |
| T12.8.4 | R2D only by RES "Go" after ≥ 5 s in AS Ready | Test: go before 5 s must be rejected |
| T12.2.1 | Teleoperated driving not allowed | — |
| T9.7.2 / T9.7.4 | Loss or delay of digital messages must lead to safe state; max allowed delay **≤ 500 ms** | Watchdog timeouts must be < 500 ms; fault scenarios for loss and delay |
| T13.4.1–2 | EBS reaction ≤ 200 ms; mean decel > 10 m/s² | Stop-latency metric; parameter registry entry |
| IN4.2.3 | EBS test: accelerate 20 m at full performance, stop within 10 m after RES | EBS-test scenario |
| T2.8.1 | Narrower axle width ≥ 1200 mm | Parameter registry (confirmed rule value) |
| T12.3.1 | Officials may install a standard data logger | Keep logging interfaces simple |

### From eufs_sim2 docs (https://eufs.gitlab.io/simulation_group/eufs_sim2/, read 2 Dec 2026)
| Item | Value |
|---|---|
| Requirements | Ubuntu 22.04, ROS 2 Humble, ≥ 4 GB RAM |
| Vehicle model | 3-DoF dynamic bicycle model ("validated with real-world data") |
| Command input | `/cmd`, `ackermann_msgs/msg/AckermannDriveStamped` (only acceleration and steering angle used) |
| Ground truth | `/ground_truth/odom` (`nav_msgs/Odometry`), `/tf` map → vehicle |
| Sensors | `/imu/data` (Imu), `/plugin/gnss_plugin/fix`, `/plugin/oss_plugin/oss/data`, `/ros_can/wheel_speeds` |
| Cones | `cone_fusion` plugin: camera (FOV 1.919 rad, 1–20 m, colour) on `camera/cones`, lidar (FOV π, 1–100 m, no colour) on `lidar_grid/cones`, frame `base_footprint`, 15 Hz |
| Faults built in | `track_changer_plugin`: remove cones, change colours, shift cones; IMU drift; sensor noise covariance |
| State machine | services `/go`, `/ebs`, `/reset`, `/set_mission`; state on `/sim/ros_can/state` |
| Speed | `frequency` 200 Hz; `sim_step` can speed up the sim |
| Viewer | Foxglove + `foxglove_bridge` (port 8765) |
| Not yet checked | exact topic names at runtime, cone message type, sim time behaviour |

## 3. Task board

### 3.1 Notion tasks (Simulation and Validation)
| # | Task | Acceptance (Target) | Owner | Due | Status | Verification method | Evidence |
|---|---|---|---|---|---|---|---|
| N1 | Week 1 close-out post | Post: what built (repo + run command), learned, unfinished, who did what | all | 30 Nov | In progress | Lead review of post | Notion link |
| N2 | Choose the team simulator (comparison) | ≥ 2 simulators compared: setup effort, ROS 2, sensors, laptop load, Mac | Vishal | 2 Dec | In progress (provisional report) | Measured table (GPU, RAM, RTF, rates) for both | report link |
| N3 | Decide the team simulator | One recommended with evidence | Vishal + all | 2 Dec | In progress | Decision record (ADR) | ADR file |
| N4 | Week 1 foundations verified | Simulator running, barebones model, simulated readings, command loop, normal + failure runs, reproduced | hu s (barebones), all | 3 Dec | In progress (simulator runs, viewed, driven from ROS – 2 Dec) | L0 doctor + L1–L3 tests + teammate reproduction | CI/test output, bags |
| N5 | Vehicle parameter registry | Versioned file, units, source, status, owner, date; straight + turn runs use it | Rehan (values), hu s (file) | 5 Dec | In progress (requests sent) | Schema test: every entry has all fields; runs read it | `params/vehicle.yaml` |
| N6 | Repeatable fault scenarios | Pack with fixed seeds, documented inputs, expected behaviour; normal + failure | hu s | 5 Dec | Not started | Same seed → same result (determinism test); expected reaction asserted | `scenarios/` |
| N7 | 3D demo lap | Recording of full lap by our controller; start command; note on sim vs own inputs | all + 1 P&C member | 12 Dec | Not started | Lap completed (metrics) + recording | video link |
| N8 | Measure integrated performance | Logs, plots, results table; assumed vs confirmed separated | Vishal | 12 Dec | Not started | Evaluator output reproducible from bag | results CSV |

### 3.2 Week 1 PDF tasks → where they are covered
| PDF task | Covered by | Specific checks |
|---|---|---|
| T1 Car moves predictably (real sim + own barebones model) | N2, N4 | v=0 stays still; straight = straight; constant steer → circle R = L/tan δ (±2%); same manoeuvre in both, plotted |
| T2 Pretend sensor readings | N4 | Truth kept separate; requested vs actual speed separate; formats agreed |
| T3 Commands back to the car | N4, N7 | Changing command changes motion; next readings reflect it |
| T4 Normal run + failure run | N4, N6 | Same track/start/seed; one input removed for known period; stop reason logged |

## 4. Build steps for the loop (N4 → N7)
| # | Step | Automated check | Human check | Status |
|---|---|---|---|---|
| 1 | eufs_sim2 built in Humble container (public clone steps) | `doctor`: image builds; `ros2 pkg list` has `eufs_sim2` | Foxglove shows car + cones | ✅ 2 Dec (9 pkgs, by hand)
| 2 | Record raw output 60 s | Script lists topics, types, rates → `docs/progress/eufs_topics.md` | Review table | ✅ 2 Dec (topics in explainer §9; → interfaces.md)
| 3 | Drive from ROS (fixed `/cmd`) | Test: odom x increases > 1 m in 5 s | Car moves in Foxglove | ✅ 2 Dec (manual, not yet an automated test)
| 4 | Adapter: eufs → team topics | Unit: frame conversion; node test: input → output | — |
| 5 | Cone relay (level B, sim detections) | Node test: N cones in → N cones out, same positions | Overlay check |
| 6 | Dead reckoning (stand-in estimator) | Unit: straight/turn integration; scenario: error vs truth logged | Plot |
| 7 | Midpoint planner (stand-in) | Unit: path inside boundaries on straight/bend; edge: one-sided cones, no cones | Plot |
| 8 | Pure pursuit 2–3 m/s | Unit: geometry; scenario: max CTE < 0.5 m (provisional) | Plot |
| 9 | Watchdog | Node test: no wheel speed 200 ms → stop + reason | — |
| 10 | Full run `sim_loop.launch.py scenario:=normal_trackdrive` | Scenario test: lap complete, metrics in limits | Recording |
| 11 | Failure run `scenario:=fault_motion_loss` | Scenario test: stop within limit, reason logged | — |
| 12 | Reproduce | CI or teammate run from README gives same metrics | Teammate confirms |
| G | Guard | Test fails if a brain node subscribes to `/ground_truth/*` | — |

## 5. Verification layers (summary)
L0 environment doctor · L1 unit (pytest, property-based) · L2 node (launch_testing) · L3 scenario with metric thresholds · L4 regression (golden metrics, bag replay) · L5 performance (rates, latency) · L6 visual evidence (human).
Full method and tool choices: `docs/research/testing-and-architecture.md` (Pass 1, in progress).

## 6. Decisions log
| Date | Decision | By | Status |
|---|---|---|---|
| 29 Nov | Use eufs_sim2 + Ubuntu/WSL2 + Docker Desktop (provisional) | Sim team meeting | Provisional |
| 29 Nov | All sim work in UB Falcons APC autonomy repo, `sim` folder | Sim team meeting | Agreed |
| 29 Nov | If other teams do not reply in 1 day, use labelled synthetic data | Sim team meeting | Agreed |
| 2 Dec | Barebones model = separate test tool, not in the loop | hu s | Agreed |
| 2 Dec | Python first (rclpy, pytest) | hu s | Agreed |
| 2 Dec | FSDS kept as backup + camera source | proposed | Pending |

## 7. Blockers and risks
| Item | Owner | Action |
|---|---|---|
| eufs_sim2 setup failed for Rehan (package downloads) | hu s + Claude | Dev image + `eufs.repos` (ADR 0007), China mirrors on by default in `dev.sh` |
| Vehicle parameters not received | Rehan | Labelled assumptions after 1 day |
| P&C member for 3D demo not named | all | Ask in AI channel |
| Interfaces not frozen (due 3 Dec) | Platform | Propose draft from our topic table |
| Mac support (Vishal) | Vishal | Use team container, not VM |

## 8. Daily log
| Date | Who | Done |
|---|---|---|
| 29 Nov | hu s | Clean WSL/Docker setup; FSDS v2.2.0 runs on Windows (RTX 4060, port 41451 open); setup-guide.md |
| 29 Nov | Vishal | Preliminary FSDS vs EUFS report; synthetic cone readings in Python |
| 29 Nov | all | Sim team meeting, tasks assigned |
| 2 Dec | hu s + Claude | Rules + eufs_sim2 facts gathered; this progress file; research Pass 1 done (`docs/research/testing-and-architecture.md`) |
| 2 Dec | Claude | Foundation files: `CLAUDE.md`, `docs/interfaces.md`, ADRs 0001–0004, `docs/troubleshooting.md`, `docs/glossary.md` |
| 2 Dec | Claude | `sim_core` + 50 unit tests (pass); eufs image builds 1–4 (network, mirror, missing `pybind11_conversions`); stopped |
| 2 Dec | hu s | `.wslconfig` (6 GB/8 CPU) applied; Docker WSL integration on |
| 2 Dec | Claude | Dev pattern ADR 0007 (`docker/dev`, `eufs.repos`, `scripts/dev.sh`); tests re-run 50/50; decision: move project to WSL `~/ubfalcons` (option A); `docs/progress/handover-2026-12-02.md` |
