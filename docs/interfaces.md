# Interfaces – Simulation loop (draft v0.1, 2 Dec 2026)

**Status:** draft from the Simulation team, for Platform (owner of final interfaces, due 3 Dec). Items marked **[UNVERIFIED]** are not yet checked at runtime.

## 1. Conventions
| Item | Rule |
|---|---|
| Units | SI: m, s, rad, m/s, rad/s, m/s² |
| Axes | REP-103: x forward, y left, z up; yaw counter-clockwise positive |
| Frames | `map` (fixed), `odom` (smooth, drifts), `base_link` (car, rear axle or CoG – **to decide**), sensor frames. eufs_sim2 uses `base_footprint` → adapter converts |
| Time | `header.stamp` = capture time. In simulation use sim time (`use_sim_time`) **[UNVERIFIED for eufs_sim2]** |
| Angles | Wrapped to (−π, π] |
| Ground truth | Topics under `/ground_truth/*` or `/sim/ground_truth/*`; evaluation only |

## 2. Team topics (proposal)
| Topic | Type | Producer | Consumer | Rate | Timeout |
|---|---|---|---|---|---|
| `/sensors/imu` | `sensor_msgs/Imu` | adapter | estimation | 100 Hz | 100 ms |
| `/sensors/wheel_speed` | team msg or `geometry_msgs/TwistStamped` (to decide) | adapter | estimation | 50 Hz | 100 ms |
| `/perception/cones` | cone array (class, x, y, covariance, confidence) | adapter (sim detections) / perception later | estimation | 15 Hz | 300 ms |
| `/estimation/odom` | `nav_msgs/Odometry` | estimation | planning, control | 50 Hz | 100 ms |
| `/estimation/cone_map` | cone array | estimation | planning | 5–10 Hz | 500 ms |
| `/planning/path` | `nav_msgs/Path` (+ speed profile later) | planning | control | 5–10 Hz | 400 ms |
| `/control/cmd` | `ackermann_msgs/AckermannDriveStamped` | control | adapter → sim / VCU bridge later | 50 Hz | 100 ms (sim side) |
| `/safety/stop_request` | team msg (reason, source, stamp) | watchdog | control, mission | on event | — |
| `/mission/state` | team msg (AS state, mission) | mission | all | 10 Hz | 500 ms |

Timeouts are proposals; all must stay **< 500 ms** (rule T9.7.4).

**Data cases (must be handled differently):**
| Case | Meaning | Default reaction |
|---|---|---|
| Empty | Message arrived, zero cones | Keep last valid path; stop only if path runs out |
| Missing | No message within timeout | Stop request, reason logged |
| Stale | Message arrived, stamp older than timeout | Treat as missing |

## 3. eufs_sim2 side (from docs, read 2 Dec 2026)
| Topic / service | Type | Use |
|---|---|---|
| `/cmd` | `ackermann_msgs/msg/AckermannDriveStamped` (acceleration + steering angle used) | Our command input |
| `/imu/data` | `sensor_msgs/Imu` | → `/sensors/imu` |
| `/ros_can/wheel_speeds` | `eufs_msgs/WheelSpeedsStamped` | → `/sensors/wheel_speed` |
| `/plugin/gnss_plugin/fix` | `sensor_msgs/NavSatFix` | Not used yet |
| `/plugin/oss_plugin/oss/data` | `geometry_msgs/TwistWithCovarianceStamped` | Not used yet |
| `camera/cones`, `lidar_grid/cones` (cone_fusion) | eufs cone array **[UNVERIFIED type]** | → `/perception/cones` |
| `/ground_truth/odom` | `nav_msgs/Odometry` | Evaluation only |
| `/tf` (gt_transform) | `TransformStamped` map → vehicle | Evaluation only **[check: may expose truth to all nodes]** |
| `/go`, `/ebs`, `/reset`, `/set_mission` | `std_srvs/Trigger`, `eufs_msgs/SetMission` | Mission control |
| `/sim/ros_can/state` | AS + AMI state | Mission state |

**Note:** the eufs docs list two different AS enumerations (state-machine page: EMERGENCY_BRAKE = 3, FINISHED = 4; architecture page: FINISHED = 3, EMERGENCY_BRAKE = 4). Check `eufs_msgs` source before use.

## 4. Open items
- Cone message type for team topics (reuse eufs_msgs or define our own) – Platform.
- Command semantics: acceleration vs speed in `AckermannDriveStamped` – check eufs_sim2 control_input.
- `base_link` origin (rear axle or CoG).
- Whether `/tf` from gt_transform leaks truth; if yes, remap it away from brain nodes.
