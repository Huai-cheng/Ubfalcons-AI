# UBFalcons AI Team: Software Roadmap, Simulation to Competition

**Scope:** all AI and autonomy software (Perception, Estimation and Mapping, Planning and Control, Simulation and Validation, Platform and Integration), plus the interfaces with Electronics, Chassis and Vehicle Dynamics.
**Status:** draft v0.1, 2 Dec 2026. For team review. Owners and dates must be agreed in Notion.

> **Assumptions to check before use**
> - Competition: FS-AI Autonomous Platform Cup 2027, assumed **summer 2027** (FSUK is usually July). Confirm the date.
> - Event list (acceleration, skidpad, autocross, trackdrive) and the safety items (RES, EBS, ASMS, ASSI) come from general Formula Student Driverless knowledge. **Check them against the FS-AI 2027 rules** (main rules and the AP technical rules in `docs/sources/`).
> - Month ranges are suggestions. The sprint dates in Stage 0 come from the Weeks 2–3 brief.
> - Hardware names (Jetson Orin, Stereolabs ZED X, Dewesoft) are candidates from the briefs and the 28 Nov meeting. They are not final.

---

## How to read this file

Each stage has:
- **Goal** – one sentence.
- **Substages** – ordered steps. Each step has *What to do*, *Tools*, *Verify*, *Metrics*, *Experiments* (ablations), and *Learn and improve*.
- **Exit gate** – the checks that must pass before the next stage.
- **Key decisions** – choices with an owner and a deadline.

**Terms used often**

| Term | Meaning |
|---|---|
| **Stand-in** | A simple fake part that keeps the loop running until the real part exists |
| **Ground truth** | The simulator's true values. Used **only to check** results, never as input to the driving code |
| **Ablation** | An experiment that removes or changes one part to measure its effect |
| **Scenario** | A fixed, repeatable test: track, start, noise, faults, random seed |
| **Cross-track error (CTE)** | Distance between the car and the planned path |
| **RTF** | Real-time factor: simulated seconds per real second |
| **Latency** | Delay from a sensor event to the command that reacts to it |
| **CAN** | The car's internal data network between computers and controllers |
| **VCU** | Vehicle Control Unit: the car computer that drives the motor, steering and brakes |
| **RES / EBS** | Remote Emergency System / Emergency Brake System (safety stop) |
| **Sim-to-real gap** | The difference between results in simulation and on the real car |

**Rules for every step (from the Weeks 2–3 brief)**
1. Code in the team GitHub repository, through a reviewed pull request.
2. Inputs and outputs written down.
3. Demonstrated, with evidence linked in Notion.
4. **Reproduced by someone other than the author.** Only then is it "Verified".

---

## Overview

| Stage | Window (suggested) | Goal | Exit gate in one line |
|---|---|---|---|
| **0. Foundations** | 28 Nov – 12 Dec 2026 | One loop in simulation with stand-ins | One command runs a normal and a failure run. 3D demo lap. |
| **1. Full autonomy in simulation** | Dec 2026 – Feb 2027 | Our software drives every event in simulation, without ground truth | All events pass the scenario pack, in CI, 10 times in a row |
| **2. Hardware in the loop (bench)** | Feb – Mar 2027 | The same software runs on the real computer with real sensors | Real cones in metres, within the latency budget, commands reach the VCU |
| **3. Real car, low speed** | Mar – May 2027 | The car drives itself safely | Safe stops always work. Slow laps with cones. |
| **4. Optimisation and reliability** | May – Jun 2027 | Faster and more reliable | Target lap times. No failure in N back-to-back runs. |
| **5. Competition** | Summer 2027 | Pass inspection and finish every event | Scrutineering passed. All runs finished. |

```
Stage 0 ──► Stage 1 ──► Stage 2 ──► Stage 3 ──► Stage 4 ──► Stage 5
 sim loop    sim race    bench HW    real car    fast+safe   compete
             (software)  (computer,  (low speed)
                          sensors)
   Electronics, Chassis, Vehicle Dynamics feed in from Stage 1 onward
```

---

## System architecture (target)

```
 Sensors (camera, IMU, wheel speed, GNSS*)            * if allowed and useful
     │
     ▼
 PERCEPTION ──cones (class, x, y, cov, t)──► ESTIMATION & MAPPING ──pose, cone map──► PLANNING ──path + speed──► CONTROL
                                              ▲                                                                   │
 Motion sensors (IMU, wheel speed) ───────────┘                                                                   ▼
                                                                                    steering, throttle, brake → VCU (CAN)
 MISSION / STATE MACHINE (Off, Ready, Driving, Finished, Emergency) supervises all nodes
 PLATFORM: ROS 2 Humble, interfaces package, launch files, logging (rosbag2), CI, container
 SIMULATION: replaces sensors and the car in Stages 0–1; used for regression tests in all stages
```

**Proposed ROS 2 topics** (Platform owns the final list)

| Topic | Message (proposal) | Producer | Consumer | Rate |
|---|---|---|---|---|
| `/sensors/imu` | `sensor_msgs/Imu` | sim or driver | estimation | 100 Hz |
| `/sensors/wheel_speed` | team message | sim or VCU | estimation | 50 Hz |
| `/perception/cones` | team `ConeArray` (class, x, y, covariance, confidence, header) | sim or perception | estimation | 10–30 Hz |
| `/estimation/odom` | `nav_msgs/Odometry` | estimation | planning, control | 50 Hz |
| `/estimation/cone_map` | team `ConeArray` | estimation | planning | 5–10 Hz |
| `/planning/path` | `nav_msgs/Path` + speed profile | planning | control | 5–10 Hz |
| `/control/cmd` | team `DriveCommand` (steer, accel or speed, brake, mode, header) | control | sim or VCU bridge | 50 Hz |
| `/mission/state` | team `AsState` | mission node | all | 10 Hz |
| `/sim/ground_truth/*` | `nav_msgs/Odometry`, `ConeArray` | sim | **evaluation only** | — |

**Conventions** (decide once, by 3 Dec): SI units; ROS REP-103 axes (x forward, y left, z up); yaw counter-clockwise positive; frames `map`, `odom`, `base_link`, sensor frames; every message has `header.stamp` and `header.frame_id`.

---

## Stage 0 – Foundations (28 Nov – 12 Dec 2026)

**Goal:** one documented command runs a slow simulated driving loop, with a normal run and a run where one input fails. A 3D demo lap is recorded.

| # | Substage | Owner group | Due | Verify |
|---|---|---|---|---|
| 0.1 | Close out Week 1 (what built, learned, unfinished) | All | 30 Nov | Posted in Notion |
| 0.2 | ROS 2 distro pinned (**Humble**), team container | Platform | 30 Nov | Container builds on Windows and Apple Silicon |
| 0.3 | Simulator chosen (FSDS vs eufs_sim2) | Simulation | 2 Dec | Comparison table + recommendation |
| 0.4 | Interfaces frozen (messages, frames, units, timestamps) | Platform + all | 3 Dec | `interfaces` package builds; validation tests pass |
| 0.5 | Barebones kinematic model + sensor streams | Simulation | 3 Dec | Stop, straight, curve tests pass |
| 0.6 | Supplied-path loop (sim + estimator + controller) | Platform, Sim, P&C, E&M | 7 Dec | Car follows the path using the **estimate** |
| 0.7 | Estimated-map loop (planner builds path from map) | E&M, P&C | 10 Dec | Path from the team's cone map |
| 0.8 | Normal + failure runs, logs | Simulation, P&C | 12 Dec | Two comparable logs with stop reason |
| 0.9 | 3D demo lap | Simulation + 1 P&C member | 12 Dec | Screen recording + start command |
| 0.10 | Perception: frozen dataset, baseline, trained model | Perception | 12 Dec | Same test set, metric table |

Details for these are in the Weeks 2–3 brief. Stage 0 is the base for Stage 1.

**Exit gate (Sprint review, 12 Dec):** all Targets verified; one command runs normal and failure runs; demo lap recorded; list of what does not work.

---

## Stage 1 – Full autonomy in simulation (Dec 2026 – Feb 2027)

**Goal:** the full software stack drives every competition event in simulation, with **no ground truth in the driving path**, and passes a fixed scenario pack automatically.

**Why this stage matters:** simulation is cheap. Every fault found here costs minutes. The same fault on the real car costs a test day or a crash.

### Stage 1 overview

| # | Substage | Main owner | Depends on |
|---|---|---|---|
| 1.1 | Simulation platform v1 (realism, sensors, events) | Simulation | 0.3, 0.5 |
| 1.2 | Evaluation harness and metrics | Simulation + Platform | 1.1 |
| 1.3 | Perception in simulation (camera → cones) | Perception | 1.1 |
| 1.4 | Estimation: robust EKF-SLAM | E&M | 1.1, 1.2 |
| 1.5 | Planning: unknown track (first lap) | P&C | 1.4 |
| 1.6 | Control: tracking and speed profile | P&C | 1.5 |
| 1.7 | Mission logic and state machine | P&C + Platform | 1.6 |
| 1.8 | Fault handling and safe stop | All, led by Platform | 1.7 |
| 1.9 | Full-stack integration and regression CI | Platform | all above |
| 1.10 | Sensor and compute requirements from simulation | Perception + Simulation | 1.3 |

---

### 1.1 Simulation platform v1

**What to do**
1. Adopt the simulator chosen in 0.3 (FSDS and/or eufs_sim2). Keep the barebones Python model as a fast reference.
2. Write a **simulator adapter** node: simulator topics → team topics (table above). Changing simulator changes only this node.
3. Build the **track library**: competition-style tracks for each event, plus "nasty" tracks (hairpin, chicane, missing cones, close cones, long straight). Store as CSV (`class, x, y`) in `simulation/tracks/`.
4. Put our **vehicle parameters** in (from the parameter registry): wheelbase, track width, mass, steering limit, max accel and brake. Mark each value *confirmed / estimated / pending*.
5. Add a **dynamic model** (bicycle model with simple tyre forces) to the Python reference, beside the kinematic model. This is needed for higher speeds.
6. Add sensor models: noise, bias, drift, dropouts, delay, false cones, missed cones, colour errors. All configurable with a **fixed random seed**.

**Tools:** FSDS v2.2.0 (Windows, Unreal Engine 4) and/or eufs_sim2 (ROS 2 Humble, Foxglove); Python 3 + NumPy for the reference model; YAML for configs.

**Verify**
- Kinematic and dynamic models: stop, straight, constant-steer circle. Circle radius matches `L / tan(δ)` at low speed within 2%.
- Same manoeuvre in reference model and simulator: plot both paths. Explain the difference.
- Same seed → identical log (byte-for-byte or within float tolerance).

**Metrics**
- RTF (target ≥ 1.0 on a team laptop; ≥ 10 headless for the reference model).
- Sensor rate and maximum gap per topic (`ros2 topic hz`, `ros2 topic delay`).
- Model match: position error between reference model and simulator after a 10 s manoeuvre.

**Experiments**
- Kinematic vs dynamic model at 5, 10, 15 m/s: at what speed do they disagree by more than 0.5 m on a 20 m radius corner?
- Simulator load: cameras on/off, lidar on/off → effect on RTF and FPS.

**Learn and improve**
- If models disagree only at speed, kinematic is enough for Stage 3 low-speed tests; dynamic is needed for Stage 4.
- If RTF < 1, reduce sensors or render size, or run headless.

---

### 1.2 Evaluation harness and metrics

**What to do**
1. One script runs a scenario by name: `run_scenario <name> --seed N` → saves a rosbag2 file + a results row.
2. Standard **results table** (CSV) per run: software commit, scenario, seed, outcome, and all metrics below.
3. Plot tools: path vs truth, error over time, cone map vs truth, commands over time.
4. Viewer: **Foxglove** layout saved in the repo (works on Windows and Mac).
5. **Leaderboard** page comparing software versions on the same scenarios.

**Standard metrics (used in every later step)**

| Area | Metric | Definition |
|---|---|---|
| Mission | Completion | Finished / did not finish |
| Mission | Lap time | Seconds per lap |
| Mission | Cone hits, off-track events | Counts (FS penalties apply) |
| Estimation | Position RMSE / max error | vs ground truth, metres |
| Estimation | Heading RMSE | degrees |
| Estimation | NEES | Is the filter's stated uncertainty honest? (should average ≈ state size) |
| Mapping | Cone precision / recall | Matched within 0.5 m (tune threshold) |
| Mapping | Cone position RMSE | metres |
| Mapping | Duplicates, colour errors | counts |
| Planning | Path validity | Path stays inside boundaries (yes/no, % of time) |
| Planning | Centreline error | Distance to true centreline, metres |
| Control | CTE mean / max | metres |
| Control | Heading error, steering rate | degrees, degrees/s |
| Safety | Stop latency | Time from fault to stop command, ms |
| System | End-to-end latency | sensor stamp → command stamp, ms |
| System | CPU, RAM, GPU use | % |

**Verify:** run the same scenario twice → identical table rows (seeded). Another member runs it from the README.

**Learn and improve:** every bug found later gets a **new scenario** that reproduces it. The pack only grows.

---

### 1.3 Perception in simulation

**What to do**
1. Run the trained detector (from 0.10) on **simulator camera images** (FSDS cameras).
2. Build the full **camera → cones in metres** chain: detection box → depth (stereo or known cone size) → position in `base_link` using calibration.
3. Publish `/perception/cones` with covariance and confidence.
4. Compare with the simulator's "perfect" cones (cone_fusion in eufs_sim2, or FSDS ground truth).

**Tools:** Ultralytics YOLO (chosen model), OpenCV, stereo depth (ZED SDK later; simulated stereo or known-height method now), ONNX / TensorRT export for speed tests.

**Verify**
- Hand-checked frames: 20 images with known cone positions. Error per cone.
- Range test: detection rate vs distance (5 m bins).

**Metrics**
- mAP@0.5, precision, recall **per class and per distance bin**.
- Position error vs distance (metres).
- Inference time per frame (ms) and FPS on the target-like GPU.
- **Sim-to-real gap:** mAP on FSOCO real test set vs on simulator images.

**Experiments (ablations)**
- Image size 640 vs 960 vs 1280 → small-cone recall vs speed (the 28 Nov finding: 95% recall large vs 60% small).
- Model size n / s / m → accuracy vs latency.
- Depth method: stereo vs known cone height → error vs distance.
- Train with simulator images added (0%, 25%, 50%) → effect on real test set.
- Confidence threshold sweep → precision/recall curve, chosen by downstream map quality, not by mAP alone.

**Learn and improve**
- If far cones fail, raise image size or crop the far region.
- If colour confusion (blue/yellow) dominates, add colour-focused augmentation or a second-stage classifier.
- Choose the threshold that gives the **best cone map** in 1.4, not the best detection score.

---

### 1.4 Estimation: robust EKF-SLAM

**What to do**
1. **State:** car pose (x, y, yaw), speed, yaw rate, plus cone positions (landmarks).
2. **Prediction:** motion model from IMU yaw rate + wheel speed.
3. **Update:** cone observations, with **data association** (which observed cone is which map cone).
4. Association: compare nearest-neighbour, Mahalanobis gating, colour-aware, JCBB (joint compatibility). Keep the best two.
5. Map management: add new cones after N sightings; remove cones seen once (false detections).
6. **Loop closure:** detect return to the start; lock the map after lap 1 for later laps (localisation-only mode).
7. Publish `/estimation/odom` and `/estimation/cone_map`.

**Tools:** Python first (fast to change), C++ (Eigen) when speed is needed. Compare with an open-source package as baseline (for example `robot_localization` for odometry fusion).

**Verify**
- Dead reckoning only vs EKF on the same seeded run: plots and RMSE.
- Consistency: NEES and NIS inside the 95% bounds.
- Map: precision/recall vs ground-truth cones after one lap.

**Metrics:** position RMSE and max, heading RMSE, NEES, cone precision/recall, duplicate count, compute time per update.

**Experiments (ablations)**
- Remove cone updates (dead reckoning only) → how much drift does SLAM remove? (28 Nov: 2.7 m → 0.15 m; repeat with seeds and noise levels.)
- Noise sweep: cone position noise σ = 0.05, 0.1, 0.2, 0.4 m → when does association break?
- Close cones (0.5–1.0 m apart) → duplicate and merge errors per association method.
- False and missed cones (5%, 10%, 20%) → map quality.
- Remove the IMU or wheel speed → which sensor matters most?
- Delay cone messages by 50, 100, 200 ms with and without time compensation.

**Learn and improve**
- If NEES is high, the filter is over-confident: increase process or measurement noise.
- If duplicates rise with noise, tighten gating or require more sightings.
- Results feed the **sensor requirement** (1.10): the position accuracy Perception must achieve.

---

### 1.5 Planning: unknown track (first lap)

**What to do**
1. Input: current cone map (unordered). Output: ordered path + boundaries.
2. Method A: **Delaunay triangulation** of cones → midpoints of blue–yellow edges → ordered by a tree search with cost (smoothness, width, colour).
3. Method B: colour-separated boundary fitting (nearest-neighbour chains of blue and of yellow, then centreline).
4. Handle missing colours, single-side visibility, and the orange start/finish cones.
5. Smooth the path (spline) and compute curvature.
6. After lap 1 and loop closure: plan on the full map (later, in 1.6 and Stage 4, a racing line).

**Tools:** SciPy (`scipy.spatial.Delaunay`), NumPy, splines (`scipy.interpolate`).

**Verify:** on every track in the library, with perfect cones and with noisy map from 1.4: path inside boundaries for 100% of length.

**Metrics:** path validity %, centreline error, curvature smoothness, planning time per cycle (ms), how far ahead the path is valid (m).

**Experiments**
- Method A vs B on hairpin, chicane, missing-cone tracks: where does each break?
- Remove colour information → effect on validity.
- Map noise sweep (from 1.4 results) → planning failures.

**Learn and improve:** keep the method with fewer invalid paths on the nasty tracks. Every failure becomes a scenario.

---

### 1.6 Control: tracking and speed profile

**What to do**
1. Lateral control: **pure pursuit** (baseline) vs **Stanley** vs **MPC** (later).
2. Look-ahead distance as a function of speed: `Ld = k·v + Ld_min`. Tune k.
3. Longitudinal control: speed profile from curvature: `v_max = sqrt(a_lat_max / κ)`, limited by accel and brake limits; PID on speed error.
4. Steering limits and steering-rate limits from the parameter registry.
5. Command output with a mode field (drive / stop / emergency).

**Tools:** Python, then C++ if needed; MPC options: `acados` or `CasADi` (decide later).

**Verify:** offset starts (1 m, 2 m), straight hold, constant radius, chicane, at fixed speeds 3, 5, 8 m/s.

**Metrics:** CTE mean/max, heading error, steering rate, lap time, cone hits, comfort (lateral jerk).

**Experiments**
- Pure pursuit vs Stanley on the same scenarios.
- Look-ahead gain sweep → CTE vs oscillation.
- Controller rate 20 / 50 / 100 Hz; added delay 0 / 50 / 100 ms → stability margin.
- `a_lat_max` sweep → lap time vs off-track events.

**Learn and improve:** pick the controller with the lowest max CTE on the nasty tracks, not the best average. Record the safe `a_lat_max` to use in Stage 3 (start at 50% of it).

---

### 1.7 Mission logic and state machine

**What to do**
1. State machine: **Off → Ready → Driving → Finished**, and **Emergency** from any state. (Check names and rules against the FS-AI rules.)
2. Mission selection: one profile per event (acceleration, skidpad, autocross, trackdrive) and an inspection/test mission.
3. Event-specific behaviour: skidpad figure-eight logic, lap counting, stop after the finish line within the allowed zone.
4. "Go" signal handling (from RES in real life; from a topic in simulation).

**Tools:** ROS 2 lifecycle nodes or a small state machine library (decide); a launch file per mission.

**Verify:** each mission end-to-end in simulation; every transition tested by a unit test; illegal transitions rejected.

**Metrics:** mission success rate over 20 seeded runs; time to stop after finish; correct lap count.

---

### 1.8 Fault handling and safe stop

**What to do**
1. Define each fault: empty cone list, missing message (timeout), stale message (old stamp), estimate divergence (covariance too large), path invalid, node crash, CPU overload.
2. Define the reaction for each: continue, slow down, controlled stop, emergency.
3. A **watchdog** node checks topic rates and stamps; it can request a stop.
4. Log the stop reason as a message and in the run log.

**Verify:** the scenario pack has one test per fault. Each test checks the reaction and its time.

**Metrics:** detection time per fault (ms); stop command latency; false stop rate in normal runs (target 0 in 50 runs).

**Experiments:** timeout thresholds 100 / 200 / 500 ms → false stops vs reaction time.

**Learn and improve:** a software stop is not a physical stop. Record the commanded decel so Stage 3 can measure the real distance.

---

### 1.9 Full-stack integration and regression CI

**What to do**
1. One launch command: `ros2 launch bringup sim.launch.py mission:=trackdrive sim:=fsds` (example name).
2. Swap stand-ins one by one (Stage 0 roadmap): control → estimation → mapping → planning → perception.
3. **GitHub Actions**: on every pull request run unit tests + a short headless scenario set with the reference model; nightly run the full pack.
4. Results posted to the leaderboard; a pull request may not make key metrics worse without a written reason.

**Exit check examples (must pass 10 runs in a row)**

| Scenario | Pass rule |
|---|---|
| Trackdrive, clean | 10 laps finished, 0 off-track, ≤ 2 cone hits total |
| Autocross, unknown track | 1 lap finished, path valid 100% |
| Acceleration | Finished, stopped in the allowed zone |
| Skidpad | Correct figure-eight, laps counted |
| Noise level "medium" | Finished all of the above |
| Each fault | Correct reaction within the time limit |

---

### 1.10 Sensor and compute requirements from simulation

**What to do (joint with Electronics)**
1. From 1.3–1.6, compute what the car needs:
   - **Detection range:** stop distance at top speed + planning look-ahead. Example: at 10 m/s, 1 s reaction + braking at 5 m/s² → 10 + 10 = 20 m. Add margin.
   - **Field of view:** cones on both sides in the tightest corner (hairpin).
   - **Frame rate:** at speed v, distance travelled per frame `v / fps` must be small vs cone spacing.
   - **Position accuracy:** from the 1.4 noise sweep: σ at which association breaks, ÷ 2 as margin.
   - **Latency budget:** total sensor → command (for example ≤ 100 ms; set from 1.6 delay tests).
2. Test candidate sensors in the simulator (ZED X model vs others): FOV, resolution, rate.
3. Write the **one-page sensor requirements spec** and review it with Electronics.

**Verify:** each requirement has a number, a source experiment and a margin.

---

### Stage 1 exit gate
- All rows in the 1.9 table pass 10 times in a row in CI.
- No ground truth reaches the driving nodes (a test checks the topic graph).
- Sensor requirements spec signed by AI and Electronics.
- Results table and leaderboard public in Notion.

### Stage 1 key decisions

| Decision | Options | Owner | By |
|---|---|---|---|
| Main simulator | FSDS / eufs_sim2 / both | Simulation | 2 Dec 2026 |
| Sensor set | camera only / camera + lidar | Perception + Electronics | end Jan |
| Depth method | stereo / known size / lidar | Perception | end Jan |
| SLAM association | NN / Mahalanobis / JCBB | E&M | mid Jan |
| Controller | pure pursuit / Stanley / MPC | P&C | end Jan |
| Language for hot code | Python / C++ | Platform + owners | end Jan |
| State machine tool | lifecycle nodes / custom | Platform | mid Jan |

---

## Stage 2 – Hardware in the loop on a bench (Feb – Mar 2027)

**Goal:** the **same** software from Stage 1 runs on the real AI computer, reads real sensors, meets the latency budget, and sends commands to the VCU, all on a table before the car moves.

**Analogy:** a pilot in a cockpit on the ground. Every switch is real, but the plane does not fly.

### Stage 2 overview

| # | Substage | Main owner | With |
|---|---|---|---|
| 2.1 | AI computer bring-up (Jetson Orin) | Platform | Electronics |
| 2.2 | Software port and performance budget | Platform + all | — |
| 2.3 | Sensor drivers and recording | Perception + Platform | Electronics |
| 2.4 | Calibration (intrinsic, extrinsic, timing) | Perception | Chassis |
| 2.5 | Time synchronisation | Platform | Electronics |
| 2.6 | Real-data perception (bench and walk tests) | Perception | — |
| 2.7 | VCU and CAN interface | Platform + P&C | Electronics |
| 2.8 | Safety chain on the bench (RES, EBS signals, ASMS) | Platform + P&C | Electronics |
| 2.9 | Hardware-in-the-loop (HIL) simulation | Simulation + Platform | Electronics |
| 2.10 | Logging, replay and data pipeline | Platform | — |

---

### 2.1 AI computer bring-up

**What to do**
1. Flash the Jetson with the JetPack version that matches our ROS 2 Humble choice (check the version table first).
2. Install the team container for **ARM64** (multi-architecture build in CI).
3. Set power mode and fan profile; measure power draw against Electronics' limit.
4. Mount storage for logs (fast SSD).

**Verify:** container runs `ros2 launch bringup sim.launch.py` with the reference model on the Jetson; same results table as on a laptop (within tolerance).

**Metrics:** boot time, idle and full-load power (W), temperature after 30 min, free storage.

---

### 2.2 Software port and performance budget

**What to do**
1. Measure each node on the Jetson: time per cycle, CPU, GPU, RAM.
2. Export the detector to **TensorRT** (FP16, then INT8 if accuracy holds).
3. Set a **latency budget** per stage, for example:

| Stage | Budget (example, to agree) |
|---|---|
| Camera capture + transfer | 20 ms |
| Detection + depth | 30 ms |
| Estimation update | 10 ms |
| Planning | 20 ms |
| Control + CAN send | 5 ms |
| **Total** | **≤ 100 ms** (from 1.10) |

4. Use `ros2_tracing` or timestamps in headers to measure end-to-end latency.

**Experiments:** FP32 vs FP16 vs INT8 → mAP drop vs speed; Python vs C++ for the slowest node; ROS 2 DDS settings (QoS, intra-process) → latency.

**Learn and improve:** optimise the slowest stage first. If the total does not fit, lower camera resolution or rate only if 1.10 margins allow it.

---

### 2.3 Sensor drivers and recording

**What to do**
1. Install drivers: ZED SDK + ZED ROS 2 wrapper (if ZED X is chosen); IMU driver; wheel speed from VCU or encoders.
2. Map driver topics to team topics (adapter, same idea as the simulator adapter).
3. Record everything with **rosbag2** (MCAP format) on every test.

**Verify:** `ros2 topic hz` shows the expected rates for 30 min with no gaps > 2× the period; recordings replay in Foxglove.

**Metrics:** rate stability, dropped frames, bandwidth (MB/s), disk use per minute.

---

### 2.4 Calibration

**What to do**
1. **Camera intrinsics:** checkerboard calibration (OpenCV or the ZED factory calibration; check it).
2. **Extrinsics:** camera and IMU position and angle relative to `base_link`. Measure with Chassis on the real mount; store in the URDF and the parameter registry.
3. **Camera–IMU:** optionally with a tool such as Kalibr.
4. Validation board: cones placed at known positions (2, 5, 10, 15, 20 m; left, centre, right).

**Verify:** measured cone positions vs tape-measured truth.

**Metrics:** position error vs distance; reprojection error (pixels).

**Learn and improve:** if errors grow with distance faster than the 1.10 requirement allows, change depth method, camera, or mount height.

---

### 2.5 Time synchronisation

**What to do**
1. Decide with Electronics: hardware trigger / PTP clock / software timestamps (the question raised at the 28 Nov meeting).
2. Every message stamped at capture time, not receive time.
3. Test: a fast event seen by two sensors (for example a hand wave or LED flash seen by camera and an IMU tap) → compare stamps.

**Metrics:** clock offset and drift between devices (ms); stamp jitter.

**Target:** offset well below one camera frame (to agree, for example < 5 ms).

---

### 2.6 Real-data perception (bench and walk tests)

**What to do**
1. Record real cones: indoor, outdoor, sun, shade, wet, at different distances.
2. Label a team dataset (CVAT or Roboflow); add to the frozen splits without leaking near-identical frames.
3. Fine-tune and re-evaluate. Keep FSOCO test set as a fixed comparison.
4. **Walk test:** carry the sensor rig along a cone track at walking/jogging speed; run perception + SLAM live; compare the map with a tape-measured map.

**Metrics:** mAP per condition; map precision/recall and RMSE from the walk test; sim-to-real gap (1.3 metric) now with real numbers.

**Experiments:** model trained on FSOCO only vs FSOCO + team data vs + simulator data → real test set.

**Learn and improve:** update the sensor models in the simulator (noise, miss rate per distance) with measured values. Rerun the Stage 1 pack with these values.

---

### 2.7 VCU and CAN interface

**What to do (joint with Electronics)**
1. Agree a **CAN message list (DBC file)**: commands (steer angle, speed or torque, brake, mode, heartbeat) and feedback (wheel speeds, steer angle, motor state, AS state, faults).
2. Write a **CAN bridge** node: `/control/cmd` → CAN; CAN → team topics. Tools: SocketCAN, `cantools` (Python) or a C++ driver.
3. Heartbeat in both directions: if the AI computer stops, the VCU must go to a safe state (Electronics side); if the VCU stops, the AI requests a stop.
4. Limits enforced on both sides (max steer, max speed in test mode).

**Verify:** on the bench, commands change motor and steering actuators with the wheels off the ground (with Electronics present); every message checked with a CAN analyser.

**Metrics:** command-to-actuator latency, message loss, heartbeat timeout reaction time.

---

### 2.8 Safety chain on the bench

**What to do (Electronics owns the hardware; AI owns software reactions)**
1. Map the FS-AI safety items to signals: RES (remote stop and go), EBS (emergency brake), ASMS (master switch), ASSI (status lights), shutdown circuit. **Check each against the rules.**
2. State machine (1.7) reads these signals and drives the status outputs.
3. Test every transition and every emergency path on the bench.

**Verify:** a checklist, signed by the Electronics lead and the AI team lead, with test results for each item.

**Metrics:** time from RES press to brake request; correct state in 100% of tested sequences.

---

### 2.9 Hardware-in-the-loop (HIL)

**What to do**
1. Run the simulator on a laptop; send simulated sensor data to the **real Jetson**; Jetson commands go back through the CAN bridge (or a CAN-to-sim adapter).
2. Run the Stage 1 scenario pack in HIL.

**Verify / metric:** HIL results table vs pure-simulation table on the same scenarios. Differences show compute and timing problems before the car moves.

---

### 2.10 Logging, replay and data pipeline

**What to do**
1. Every run: rosbag2 (MCAP) + results row + commit hash + parameter file version.
2. Store large files outside Git (cloud drive or a team server); keep an index in Notion or a CSV.
3. **Replay tests:** recorded real data replayed into perception + SLAM in CI ("log replay"), so real data becomes regression tests.

---

### Stage 2 exit gate
- Software runs on the Jetson within the latency budget for 30 min.
- Calibrated cone positions within the 1.10 accuracy requirement at the required range.
- Time sync offset within target.
- CAN commands and feedback work; heartbeat loss gives a safe state.
- Safety chain checklist signed by Electronics and AI.
- HIL pack passes.

### Stage 2 key decisions

| Decision | Owner | Note |
|---|---|---|
| JetPack / Ubuntu / ROS 2 versions on Jetson | Platform | Must match Humble |
| Camera model and mount position | Perception + Electronics + Chassis | From 1.10 spec |
| Time sync method | Electronics + Platform | Hardware trigger, PTP or software |
| CAN message list (DBC) | Electronics + Platform | Version-controlled in Git |
| Data storage location | Platform | Outside Git |
| Data logging system (Dewesoft or rosbag2 only) | Electronics + Platform | Avoid two clocks |

---

## Stage 3 – Real car, low speed (Mar – May 2027)

**Goal:** the car drives itself safely at low speed on real cone tracks.

| # | Substage | Verify |
|---|---|---|
| 3.1 | Static tests on the car (sensors on mount, CAN, safety chain) | Same checklist as 2.8, on the car |
| 3.2 | Test-day procedure: roles (safety officer, RES holder, operator), checklists, weather rules | Written and rehearsed |
| 3.3 | Manual drive with full logging | Clean rosbag of the track |
| 3.4 | Open-loop tests: steering step, speed step | Measure real steering delay, accel, brake |
| 3.5 | System identification: fit vehicle model to measured data | Update parameter registry and simulator |
| 3.6 | Straight-line autonomy at 2–3 m/s, then emergency stop tests | Stop distance measured |
| 3.7 | Slow laps on known tracks, then unknown tracks | Completion, CTE, cone hits |
| 3.8 | Replay every test in simulation; compare | Sim-to-real gap table |

**Metrics:** stop distance vs speed, real CTE, map quality vs tape-measured cones, latency on the car, sim-to-real gap per metric.

**Learn and improve:** each real failure → reproduce in simulation → new scenario → fix → verify in sim → retest on the car.

**Exit gate:** 20 slow autonomous laps without safety-driver intervention; all safety tests pass.

---

## Stage 4 – Optimisation and reliability (May – Jun 2027)

| # | Substage | Notes |
|---|---|---|
| 4.1 | Racing line for laps after the first (minimum curvature or minimum time) | Uses the locked map |
| 4.2 | MPC controller | Compare with pure pursuit on lap time and CTE |
| 4.3 | Speed increase in steps (for example +1 m/s per verified step) | Stop when margins shrink |
| 4.4 | Optional: RL controller trained in the fast model with domain randomisation | Must beat the baseline in sim **and** be safe; experimental |
| 4.5 | Endurance: many back-to-back runs, battery and thermal limits | With Electronics |
| 4.6 | Failure drills: pull a sensor cable, kill a node, RES during a corner | Reaction as designed |
| 4.7 | Design documentation for the static events | Architecture, test evidence, results tables |

**Metrics:** lap time, success rate over N runs, max CTE, temperature, power.
**Exit gate:** target lap times met with no failures in N runs (N to agree).

---

## Stage 5 – Competition (summer 2027)

| # | Substage |
|---|---|
| 5.1 | Freeze software one week before; only critical fixes |
| 5.2 | Scrutineering and autonomous system inspection: checklist and evidence pack |
| 5.3 | Event-day runbook per mission: launch command, checks, backup parameters |
| 5.4 | Spare hardware and a known-good backup software image |
| 5.5 | Log every run; quick review between runs |
| 5.6 | Post-event review: what worked, what failed, priorities for 2028 |

---

## Working with Electronics, Chassis and Vehicle Dynamics

**Their decisions strongly affect our software.**

| Their decision | Effect on AI | What we give them | When |
|---|---|---|---|
| Sensors (camera, lidar) | Detection range and accuracy | Sensor requirement spec (1.10) | Jan 2027 |
| Power budget (< 60 V system) | Limits sensors and computer | Power needs of our hardware | Jan |
| AI computer (Jetson Orin) | Speed of all code | Compute budget (2.2) | Jan |
| Sensor mounting (with Chassis) | Calibration, field of view, vibration | Required positions and FOV | Feb |
| VCU choice and CAN | How commands reach actuators | CAN message list (2.7) | Feb |
| Time synchronisation | Data must match in time | Sync requirement (2.5) | Feb |
| Safety chain (RES, EBS, shutdown) | Our state machine must react | State machine design (1.7) | Feb |
| Vehicle geometry and dynamics | Simulator and controller accuracy | Parameter list needed | From Dec |
| Data logging (Dewesoft option) | How runs are recorded | Topics and rates needed | Feb |

**How to collaborate**
1. **Interface control document (ICD):** one shared document listing every signal between AI and Electronics: name, unit, rate, direction, owner. Changes only by agreement.
2. **Parameter registry:** every number from another team goes in, with source, status and date. Never invent a value; label assumptions.
3. **Short regular sync** (for example weekly, 15 min) between Electronics lead, Platform and Perception.
4. **Joint sign-off** for sensor purchase, CAN list and safety checklist.

**Open items from the 28 Nov meeting**
- Which AI group integrates the AI computer, VCU and safety system (Wasif named Groups 3 and 5).
- Minimum cone detection range and field of view (Electronics asked; answer through 1.10).
- Sensor synchronisation method (hardware vs timestamps).
- **DSS** (design document) due about mid-December; AI content not yet checked. **DCS** about April–May. Confirm deadlines and what AI must provide.
- Jetson Orin not yet available (Ronak's request).

---

## Risk register (top items)

| Risk | Effect | Mitigation |
|---|---|---|
| Real car late | Little real testing | Do Stage 2 fully on the bench; HIL |
| Sensor choice late | Perception and mounting blocked | Requirement spec by Jan; simulator tests |
| Integration problems | Loop does not run | Frozen interfaces, CI, one swap at a time |
| Members unavailable (exams) | Tasks stall | Tracker, small tasks, handover notes |
| Sim-to-real gap | Code that works in sim fails on car | System ID, measured sensor noise, log replay |
| Safety inspection failure | Car cannot run | Early safety checklist with Electronics |
| Compute too slow on Jetson | Late commands | Budget in Stage 2; TensorRT; C++ for hot code |

---

## Next actions (this week)

1. Simulation: simulator recommendation (2 Dec) — FSDS vs eufs_sim2, with load measurements.
2. Platform: interfaces and conventions frozen (3 Dec); use the topic table above as a draft.
3. All: Week 1 foundations verified (3 Dec).
4. Leads: confirm competition date, DSS deadline and its AI content.
5. Electronics + Perception: start the sensor requirement spec.
