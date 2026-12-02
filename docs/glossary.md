# Glossary

| Term | Meaning |
|---|---|
| **ADR** | Architecture Decision Record: one short file per decision (`docs/decisions/`) |
| **AMI** | Autonomous Mission Indicator: shows the selected mission |
| **APE / RPE** | Absolute / Relative Pose Error: position error vs truth overall / over short segments (tool: evo) |
| **AS** | Autonomous System. States: Off, Ready, Driving, Emergency, Finished |
| **ASMS** | Autonomous System Master Switch |
| **ASSI** | AS Status Indicator lights (yellow/blue patterns per state) |
| **base_link** | Frame fixed to the car (x forward, y left) |
| **CAN** | The car's internal data network |
| **Cone fusion** | eufs_sim2 plugin that outputs simulated cone detections |
| **CTE** | Cross-track error: distance from the car to the path |
| **Dead reckoning** | Position from speed and turn rate only; drifts over time |
| **DDS / QoS** | ROS 2 transport layer / its delivery settings (reliable, best effort, depth) |
| **Delaunay triangulation** | Joins cones into triangles; midpoints of blue–yellow edges give a centreline |
| **EBS** | Emergency Brake System (react ≤ 200 ms, > 10 m/s², rule T13.4) |
| **EKF / SLAM** | Extended Kalman Filter / Simultaneous Localisation and Mapping |
| **Fault injection** | Deliberately drop, delay, corrupt or age messages to test reactions |
| **Golden file** | Stored expected result; regression tests compare new runs with it |
| **Ground truth** | Simulator's true values; evaluation only |
| **HIL** | Hardware in the loop: real computer, simulated world |
| **Kinematic bicycle model** | Simple car model: position, heading, speed; no tyre forces |
| **Launch file** | Starts several ROS 2 nodes with settings in one command |
| **MCAP** | Recording file format for rosbag2; opens in Foxglove |
| **NEES / NIS** | Filter honesty tests: is the stated uncertainty consistent with real error (χ² test) |
| **Node / topic / message** | Program / named channel / data form, in ROS 2 |
| **Property-based test** | Test that checks a rule over many generated inputs (Hypothesis) |
| **Pure pursuit** | Steer towards a point a set distance ahead on the path |
| **R2D** | Ready to drive |
| **REP-103 / 105** | ROS standards for units/axes and frame names |
| **RES** | Remote Emergency System: remote stop and "Go" |
| **RTF** | Real-time factor: sim seconds per real second |
| **Scenario** | Fixed, seeded test: track, start, faults, expected behaviour |
| **SCS** | System Critical Signal (rule T9.7): loss/delay must lead to safe state, max delay 500 ms |
| **SDC** | Shutdown circuit |
| **Seed** | Number that makes "random" noise repeatable |
| **Sim-to-real gap** | Difference between simulation and real-car results |
| **Stand-in** | Simple temporary part that keeps the loop running |
| **Stale data** | Message whose timestamp is too old |
| **VCU** | Vehicle Control Unit: drives motor, steering, brakes |

More terms with full explanations (WSL, Docker image/container, mount, `source`, colcon, node/topic/service, frame, URDF, WebSocket, state machine): `docs/journal/env-setup-explained_windows-wsl-docker-ros-eufs.md`.
