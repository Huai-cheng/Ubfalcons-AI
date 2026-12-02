# Research Pass 1 – Testing, verification and architecture

**Date checked:** 2 Dec 2026 · **Author:** Claude (lead), for review by hu s
**Scope:** how to test and verify the Simulation team's loop (eufs_sim2 / FSDS world → brain stand-ins → commands), in Python first, ROS 2 Humble, Docker on Windows.
**Method:** web search → candidate list (A–K dimensions) → score 1–5 → rerank → select. Scores are my judgement; the "Evidence" column says what the source says. Items marked **(snippet)** were seen in search results only, not opened in full — verify before relying on details.

**Score columns:** R = relevance to our stack · M = maturity / maintained · C = adoption cost (5 = cheap) · S = fit with team skills · **Σ** = total /20.

---

## 1. Candidates

### A. ROS 2 testing tools
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| A1 | **pytest** (+ rclpy fixtures for node unit tests) | ROS 2 testing tutorials; [nnarain blog](https://nnarain.github.io/2025/01/25/ROS-2-Integration-Tests.html) (snippet) | Plain pytest is the usual way to unit-test Python ROS 2 code; module fixture wraps `rclpy.init/shutdown` | 5 | 5 | 5 | 5 | **20** |
| A2 | **launch_testing / launch_testing_ros** | [Integration tutorial (Jazzy)](https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Testing/Integration.html), [launch_testing_ros Humble](https://docs.ros.org/en/humble/p/launch_testing_ros/search.html) | Active tests + post-shutdown tests; checks process exit codes; CMake helper gives each test its own ROS domain ID (isolation). Humble has the packages; tutorial is for Jazzy, concepts carry over | 5 | 5 | 3 | 3 | **16** |
| A3 | **launch_pytest** | [index.ros.org/p/launch_pytest](https://index.ros.org/p/launch_pytest/) (snippet) | pytest plugin using fixtures to manage the launch service lifetime; for tests that need launched processes | 4 | 4 | 4 | 4 | **16** |
| A4 | **colcon test / colcon test-result** | ROS 2 docs (snippet) | Standard runner for all package tests; produces xUnit results | 5 | 5 | 5 | 4 | **19** |
| A5 | **ros2test** | [index.ros.org/p/ros2test](https://index.ros.org/p/ros2test/) (snippet) | CLI to run launch tests | 3 | 4 | 4 | 4 | 15 |

### B. CI
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| B1 | **ros-tooling/setup-ros + action-ros-ci** | [action-ros-ci](https://github.com/ros-tooling/action-ros-ci) via search; [Canonical blog](https://ubuntu.com/blog/ros-2-ci-with-github-actions) | Builds workspace, runs `colcon build` + `colcon test`; needs colcon/rosdep/vcs (setup-ros) or a Docker image; Windows support limited | 5 | 5 | 4 | 4 | **18** |
| B2 | **industrial_ci** | [ros-industrial/industrial_ci](https://index.ros.org/r/industrial_ci/), [MoveIt CI doc](https://moveit.ros.org/documentation/contributing/continuous_integration/) | Docker-based CI scripts; `rerun_ci` reproduces a CI run locally; Humble jobs in its config | 4 | 4 | 3 | 3 | 14 |
| B3 | **docker-ros (ika-rwth-aachen)** | [github](https://github.com/ika-rwth-aachen/docker-ros) (snippet) | Builds ROS images in CI, option to enable industrial_ci | 3 | 3 | 3 | 3 | 12 |
| B4 | **Own GitHub Actions job running our team container** | — (pattern) | Same image as dev → CI matches laptops | 5 | 5 | 4 | 4 | **18** |

### C. Simulation-based / scenario testing
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| C1 | **Autoware driving_log_replayer_v2** (pattern) | [overview](https://tier4.github.io/driving_log_replayer_v2/overview), [scenario format](https://tier4.github.io/driving_log_replayer_v2/scenario_format/) | Runs the stack open-loop on recorded rosbag2 data, evaluation node judges topics; scenario YAML per test; CLI runs scenarios in sequence | 4 | 5 | 2 | 3 | 14 (adopt the **pattern**, not the tool) |
| C2 | **Nav2 system tests** (pattern) | [nav2_system_tests README](https://api.nav2.org/nav2-jazzy/html/md_nav2_system_tests_README.html), [Marathon 2 paper](https://arxiv.org/pdf/2003.00368) | Component/subsystem/full-system smoke tests in simulation, used in CI before merges; known flakiness from timing → run repeatedly | 4 | 5 | 3 | 3 | 15 (pattern) |
| C3 | **CARLA Leaderboard metrics** (pattern) | [Evaluation criteria](https://leaderboard.carla.org/evaluation_v1_0) | Driving score = route completion × infraction penalty (geometric); per-route then averaged | 4 | 5 | 4 | 4 | **17** (metric design) |
| C4 | **ASAM OpenSCENARIO** | [Intro](https://openscenario.asam.net/ASAM_OpenSCENARIO_XML/latest/00_preface/01_introduction.html) | XML (v1) / DSL (v2) scenario standard; functional → logical → concrete scenarios; **no test verdicts** in the standard | 2 | 5 | 1 | 2 | 10 (too heavy; borrow the logical/concrete idea) |
| C5 | **Simulator built-in faults (eufs_sim2 track_changer, IMU drift, noise)** | [eufs_sim2 config](https://eufs.gitlab.io/simulation_group/eufs_sim2/plugins/configuration/) | Remove/shift/recolour cones, IMU drift, noise covariance, all via `plugin_params.yaml` | 5 | 4 | 5 | 4 | **18** |
| C6 | **topic_tools drop/delay (ROS 2 port)** | [ros-tooling/topic_tools](https://index.ros.org/r/topic_tools/) (snippet) | Relay nodes that drop X of Y messages or delay them; delay only shifts timing, not real DDS behaviour | 4 | 4 | 5 | 4 | **17** |
| C7 | **ros2_fault_injection** | [docs](https://ros2-fault-injection.readthedocs.io/), [announcement](https://discourse.openrobotics.org/t/ros2-fault-injection-c-fault-injection-framework-for-ros-2-topics-services-and-assertions/57998) (snippet) | C++ framework, drop probability, delay_ms, runtime control; announced Sep 2026 → young | 4 | 2 | 3 | 2 | 11 |
| C8 | **Own Python fault-injector node** | — (pattern) | Small relay: drop window, delay, stale stamp, noise, seeded; fully controlled | 5 | — | 4 | 5 | **18** (assume M=4) |

### D. Metrics and evaluation
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| D1 | **evo** (APE/RPE for odometry/SLAM) | [GitHub README](https://raw.githubusercontent.com/MichaelGrupp/evo/master/README.md), [PyPI](https://pypi.python.org/pypi/evo) | Reads ROS bags **without ROS** (rosbags), TUM/KITTI formats; `evo_ape`, `evo_rpe`, `evo_res`; Python ≥ 3.8 | 5 | 5 | 5 | 4 | **19** |
| D2 | **NEES / NIS consistency tests** | [Chen et al. 1807.08855](https://arxiv.org/pdf/1807.08855), [1912.08601](https://arxiv.org/pdf/1912.08601) (snippet) | NEES needs ground truth (offline, sim); NIS works online; both χ² with n_x / n_z dof; Monte Carlo averaging; above bound = over-confident | 5 | 5 | 4 | 3 | **17** |
| D3 | **Cross-track error, lap time, cone hits, completion** | FS practice; CARLA-style aggregation (C3) | Standard control/mission metrics | 5 | 5 | 5 | 5 | **20** |
| D4 | **ros2_tracing + tracetools_analysis** | [Humble tutorial](https://docs.ros.org/en/humble/Tutorials/Advanced/ROS2-Tracing-Trace-and-Analyze.html), [paper 2201.00393](https://arxiv.org/abs/2201.00393v4) | LTTng-based; ~0.0033 ms added latency in their test; callback durations; CARET/Autoware_Perf build on it | 4 | 5 | 2 | 2 | 13 (Stage 2 tool) |
| D5 | **Header-stamp latency** (stamp → command stamp) | — (pattern) | Cheap end-to-end latency from message headers | 5 | — | 5 | 5 | **19** |

### E. Regression / golden data
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| E1 | **pytest-regressions** (`num_regression`, `dataframe_regression`) | [API docs](https://pytest-regressions.readthedocs.io/en/stable/api.html) | First run records expected file, later runs compare with tolerances; handles NaN/empty | 5 | 4 | 5 | 4 | **18** |
| E2 | **rosbag2 + MCAP** | [rosbag2_storage_mcap Humble](https://docs.ros.org/en/ros2_packages/humble/api/rosbag2_storage_mcap/), [Foxglove blog](https://foxglove.dev/blog/announcing-the-mcap-storage-plugin-for-ros2) | On Humble use `ros2 bag record -s mcap` (default changed in Iron); readable with rosbag2_py; plays in Foxglove without ROS | 5 | 5 | 5 | 4 | **19** |

### F. Property-based testing
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| F1 | **Hypothesis** | [docs](https://hypothesis.readthedocs.io/en/latest/) | `@given` + strategies generate many inputs; shrinks failures to a minimal example; targeted PBT | 5 | 5 | 4 | 4 | **18** |

### G. Architecture patterns
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| G1 | **Pure-core / thin-node** ("Clean Architecture" for ROS 2) | [ros2-testing skill](https://smithery.ai/skills/harunkurtdev/ros2-testing) (snippet), test-pyramid practice | Algorithms in plain Python (no ROS imports) → unit-testable; ROS node only wires topics | 5 | 4 | 5 | 5 | **19** |
| G2 | **Lifecycle (managed) nodes** | [Design article](https://design.ros2.org/articles/node_lifecycle.html), [Humble demo](https://docs.ros.org/en/humble/Tutorials/Demos/Managed-Nodes.html) | Configure → activate before running; launch can confirm all parts ready; Nav2 lifecycle manager uses it | 4 | 5 | 3 | 3 | 15 (Stage 1) |
| G3 | **Simulator adapter** (one node per simulator → team topics) | QUT "Racing with ROS 2" [2311.14276](https://arxiv.org/abs/2311.14276) (snippet); our roadmap | Isolates simulator-specific topics; QUT replaced custom code with ROS 2 nav packages | 5 | 4 | 5 | 5 | **19** |
| G4 | **REP-103/105 frames** (`map`, `odom`, `base_link`; x fwd, y left) | ROS REPs (known standard; not reopened today) | Common frame conventions | 5 | 5 | 5 | 4 | **19** |

### H. Code quality / conventions (Python)
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| H1 | **ROS 2 code style + ament_lint** (flake8, pep257, copyright, xmllint) | [Code style (Humble)](https://docs.ros.org/en/humble/The-ROS2-Project/Contributing/Code-Style-Language-Versions.html), [ROS 2 QA static analysis](https://ros2-quality-assurance.readthedocs.io/en/latest/tutorials/static-analysis.html) | PEP 8 based; ament_flake8 cannot auto-fix; recommended static test set | 4 | 5 | 4 | 4 | 17 |
| H2 | **Ruff (lint + format) + mypy via pre-commit** | [Ruff](https://github.com/astral-sh/ruff), [Scientific Python guide](https://learn.scientific-python.org/development/guides/style/) (snippet) | One fast tool replaces flake8/isort/black; mypy needs stubs | 5 | 5 | 5 | 4 | **19** |
| H3 | **REP-2004 quality levels** | [REP-2004](https://reps.openrobotics.org/rep-2004/) (snippet) | Levels require CI, peer review, coverage policy for higher levels | 3 | 5 | 4 | 3 | 15 (guide, not target) |

### I. Formula Student stacks (real examples)
| # | Candidate | Source | Evidence | R | M | C | S | Σ |
|---|---|---|---|---|---|---|---|---|
| I1 | **QUT Motorsport QUTMS_Driverless** (ROS 2, Python, MIT) + eufs_sim fork | [org](https://github.com/QUT-Motorsport), [paper 2311.14276](https://arxiv.org/abs/2311.14276) | ROS 2 perception/planning/control; uses Nav2 packages; last update Nov 2024 (snippet) | 5 | 3 | 4 | 4 | 16 (reference) |
| I2 | **UOA-FSAE/autonomous** (Humble, devcontainer) | [github](https://www.github.com/UOA-FSAE/autonomous) (snippet) | Dev container + Codespaces; wiki docs; updated Jul 2024 | 4 | 3 | 4 | 4 | 15 (reference for devcontainer) |
| I3 | **szenergy/formula_student_packages** (Humble) | [github](https://github.com/szenergy/formula_student_packages) (snippet) | Cone detection LiDAR/camera, bringup launch, colcon | 3 | 3 | 4 | 3 | 13 |
| I4 | **Urinay** (Delaunay planner, C++/ROS) | [github](https://github.com/origovi/urinay) | Delaunay + height-limited tree search from cones + car position; credit requested | 4 | 3 | 3 | 3 | 13 (for P&C) |
| I5 | **"Software stack that won FSD"** paper | [arXiv 2210.10933](https://arxiv.org/pdf/2210.10933) | Delaunay planner, splines, minimum-curvature trajectory | 4 | 4 | 4 | 3 | 15 (reference) |
| I6 | **FRED-003C stack (BME)** | [arXiv 2504.18439](https://arxiv.org/html/2504.18439v1) (snippet) | Full FS autonomous stack description | 3 | 4 | 4 | 3 | 14 (reference) |
| I7 | **CARLA + ROS 2 FS-AI 2025 stack** | [arXiv 2511.11310](https://arxiv.org/html/2511.11310v1) (snippet) | Complete ROS 2 stack validated in CARLA for FS-AI 2025 | 3 | 3 | 3 | 3 | 12 |

### J. Research on robotics testing (to avoid known traps)
| # | Source | Key point |
|---|---|---|
| J1 | [Afzal et al., Challenges of using robotics simulators for testing (2004.07368)](https://arxiv.org/abs/2004.07368) | 85% of 82 developers use simulation for testing; main problems: sim-to-real gap, **lack of reproducibility**, resource cost |
| J2 | [Delta debugging for CPS with flaky tests (2607.25695)](https://arxiv.org/pdf/2607.25695) (snippet) | Physics, floating point, scheduling, ROS delays make same inputs give different results → **flakiness is expected; design for it** |
| J3 | [Software testing in robotics mapping study (2602.02293)](https://arxiv.org/pdf/2602.02293) (snippet) | No unified process; large sim test suites are expensive → keep a small fast set per PR, big set nightly |
| J4 | [Simulation-based testing roadmap for CPS (2405.01064)](https://arxiv.org/html/2405.01064v1) (snippet) | Open problems: realism, cost, simulator complexity, **oracle problem** (what is "correct"?) |

**Count:** 41 candidates and sources across 10 dimensions.

---

## 2. Rerank and selection

### Selected (adopt now)
| Layer | Tool / method | Why chosen |
|---|---|---|
| L0 Environment | **Own `doctor.sh`** (versions, GPU, Docker, ROS distro, ports, disk) | Cheap; catches setup drift that breaks silently |
| L1 Unit | **pytest** + **Hypothesis** | Standard, fast, finds edge cases (angles near ±π, empty cone lists, zero speed) |
| L1 design rule | **Pure-core / thin-node** (G1) | Algorithms test without ROS or a simulator |
| L2 Node | **launch_pytest** (pytest style) with **launch_testing_ros** helpers; domain-ID isolation via CMake/runner | One test style (pytest) for the team |
| L3 Scenario | **Scenario YAML + own evaluator**, pattern from driving_log_replayer (C1) and Nav2 (C2); faults from **eufs_sim2 plugins** (C5) + **own Python fault injector** (C8); `topic_tools` as a quick fallback (C6) | Fits our size; full control and seeding |
| L3 Metrics | CTE, completion, lap time, cone hits (D3); **evo** APE/RPE for pose (D1); **NEES** in sim (D2); stop latency; CARLA-style aggregate score (C3) | Standard, comparable, partly free tooling |
| L4 Regression | **rosbag2 + MCAP** (E2) recordings; **pytest-regressions** golden metrics with tolerances (E1); bag replay into nodes | Catches silent changes in numbers |
| L5 Performance | **Header-stamp latency + `ros2 topic hz`** now (D5); **ros2_tracing** later on Jetson (D4) | Cheap now, deep later |
| L6 Visual | **Foxglove** layouts in repo | Works on Windows and Mac |
| CI | **GitHub Actions running our team container** (B4); action-ros-ci (B1) as an option | Same image as laptops |
| Quality | **Ruff + mypy + pre-commit** (H2) for our code; ament lint tests only where required by ROS packaging (H1) | One fast tool; consistent |
| Architecture | **Simulator adapter** (G3), **REP-103/105 frames** (G4); lifecycle nodes later (G2) | Swap simulators without touching the brain |

### Not selected now (with reason)
| Item | Reason | Revisit |
|---|---|---|
| OpenSCENARIO (C4) | Heavy, made for road traffic, no verdicts | Never for FS; borrow logical/concrete idea only |
| ros2_fault_injection (C7) | C++, announced Sep 2026, young | If our injector is not enough |
| industrial_ci (B2), docker-ros (B3) | Our own container + Actions is simpler | If CI grows to many distros |
| ros2_tracing (D4) | Setup cost; LTTng in WSL/Docker unverified | Stage 2 on Jetson |
| Lifecycle nodes (G2) | Adds complexity in Week 1 | Stage 1 (mission state machine) |
| REP-2004 levels (H3) | Too formal for a student team | Use as checklist ideas |
| FS team stacks (I1–I7) | References, not dependencies | Read for P&C / E&M ideas |

---

## 3. Proposed structure

### 3.1 Test pyramid (counts are targets)
```
           L6 visual (human)              few
         L5 performance                   few, nightly
       L3/L4 scenario + regression        ~5–10 scenarios, PR: 2 fast, nightly: all
     L2 node tests (launch_pytest)        1–3 per node
   L1 unit + property tests (pytest)      many, < 10 s total
 L0 doctor (environment)                  every session / CI start
```

### 3.2 Repository layout (sim folder)
```
sim/
├─ pyproject.toml              ruff, mypy, pytest config
├─ .pre-commit-config.yaml
├─ tools/doctor.sh             L0
├─ params/vehicle.yaml         parameter registry (+ schema test)
├─ scenarios/*.yaml            L3 definitions (track, seed, faults, expected)
├─ src/
│  ├─ sim_core/                pure Python, NO rclpy: kinematics, frames, pure pursuit, planner, noise
│  │  └─ tests/                L1 unit + Hypothesis
│  ├─ sim_adapter_eufs/        thin rclpy node
│  ├─ brain_standins/          thin rclpy nodes calling sim_core
│  ├─ fault_injector/
│  ├─ evaluation/              bag → metrics (evo for pose), golden files
│  │  └─ tests/                L4 pytest-regressions
│  └─ bringup/launch/          sim_loop.launch.py
├─ tests/
│  ├─ node/                    L2 launch_pytest
│  └─ scenario/                L3 runner tests (call evaluator, assert thresholds)
└─ barebones/                  separate test tool (Week 1 Task 1)
```

### 3.3 What each layer must catch (edge cases)
| Area | Examples of cases the tests must include |
|---|---|
| Env | wrong ROS distro sourced; Docker not running; GPU missing; port 41451/8765 busy; disk < 10 GB; WSL memory limit not applied |
| Frames / maths | yaw wrap at ±π; degrees vs radians; left = +y; map vs base_link mix-up; NaN/inf input |
| Model logic | v = 0 stays still; straight; circle R = L/tan δ; steering clipped at δmax; dt = 0; negative speed request |
| Planner | no cones; one side only; colour missing; duplicate cones; hairpin; orange start cones |
| Controller | path behind car; path shorter than look-ahead; offset start; steering saturation |
| Messages / timing | empty cone list ≠ missing ≠ stale (3 different reactions); timeout < 500 ms (rule T9.7.4); stamps in sim time vs wall time |
| Safety guard | no brain node subscribes to `/ground_truth/*` |
| Determinism | same seed → same metrics (within tolerance); run each scenario N times to measure flakiness |
| Performance | topic rate ≥ target; end-to-end latency ≤ budget; RTF ≥ 1 |

### 3.4 Roles (AI agent + you)
| Step | Claude (verification lead) | hu s (cross-verify) |
|---|---|---|
| Write tests | Writes L0–L5 tests with each feature | Reviews test list: are cases missing? |
| Run | Runs all layers, reports pass/fail + numbers | Re-runs on own command; spot-checks one result by hand |
| Visual | Prepares Foxglove layout and plots | Looks at the car, plots and recordings |
| Done | Marks "Ready for review" only with green tests + evidence | Marks "Verified" after reproducing |
| Disagreement | Shows the raw data | Decides, or we discuss |

---

## 4. Questions for your review
1. Do you accept the **selected** list in section 2?
2. Is **Ruff + mypy** acceptable to the team, or must we follow ament_flake8 only?
3. PR rule: run L1 + L2 + **2 fast scenarios** on every PR, full pack nightly. OK?
4. After approval: I write `docs/architecture/sim-loop.md`, then Pass 2 (`engineering-knowledge.md`, 50+ sources).
