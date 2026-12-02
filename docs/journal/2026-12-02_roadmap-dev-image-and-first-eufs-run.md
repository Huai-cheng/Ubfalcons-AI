# 2026-12-02

## Summary
Planning and foundation day. Wrote the roadmap, research Pass 1, architecture, foundation docs and ADRs 0001–0006. Core Python code with 50 tests passes Ruff and mypy. eufs_sim2 image build fixed twice (network mirrors, missing package); last build stopped unfinished because another agent took over the task.

## Session 1 – hu s + Claude – planning
**Done:**
- `docs/plans/roadmap.md` (Stages 0–5, detailed Stages 1–2, Electronics interfaces).
- Rules read (rest of AP rules): missions T12.10.1, AS states T12.8, SCS delay ≤ 500 ms T9.7.4, EBS ≤ 200 ms / > 10 m/s² T13.4, EBS test IN4.2.3.
- eufs_sim2 docs read: `/cmd` AckermannDriveStamped, `/ground_truth/odom`, cone_fusion (camera 1–20 m), fault plugins, state machine services.
- Research Pass 1: 41 sources scored → `docs/research/testing-and-architecture.md`.
- Foundation files: `CLAUDE.md`, `docs/interfaces.md`, `docs/architecture/sim-loop.md`, `docs/troubleshooting.md`, `docs/glossary.md`, ADRs 0001–0006, `docs/progress/week1.md`.

**Decisions:** ADR 0005 (Ruff + mypy + ament lint, aligned), ADR 0006 (test tools, PR policy).

## Session 2 – Claude – core code
**Done:** `sim/src/sim_core/` (geometry, kinematics, health, faults, planner, control, metrics), 50 unit tests incl. Hypothesis.

**Result:** pass. Run in `python:3.10-slim` with PyPI mirror: pytest 50/50 (2.4 s), `ruff check` + `ruff format --check` clean (after auto-fix + 2 manual `zip(strict=True)`), `mypy --strict` clean.

**Problems → fixes:** pip timeouts to pypi.org → Tsinghua mirror (troubleshooting #14). `wsl --shutdown` for `.wslconfig` stopped Docker (#15).

## Session 3 – Claude – eufs_sim2 image
**Context:** `sim/docker/eufs/Dockerfile`, base `ros:humble`, Docker 29.6.1, WSL limited to 6 GB / 8 CPUs.

**Done / results:**
1. Build 1 → failed: `apt` could not resolve `archive.ubuntu.com` (669 kB/s, then DNS fail).
2. Added optional `USE_CN_MIRROR=1` (Tsinghua for Ubuntu, ROS 2, PyPI). Build 2 → failed: ROS mirror has no `source/Sources` index (404). Fix: remove `deb-src` in mirror mode.
3. Build 3 → image created, but **colcon failed on `map_lib`** (missing `pybind11_conversions`); failure hidden because output was piped through `tail`. EUFS commits: eufs_sim2 67faebb, eufs_msgs 9e91868, map_lib a345719, state_lib ec83a14, vehicle_models 4fbe660, eufs-logger 375ea1d, eufs-gmock-matchers 7ef83d0.
4. Added `eufs/public/pybind11_conversions` (public) and `set -o pipefail`. Build 4 started, then **stopped by request** (another agent took the task).

**Learned:** a "successful" build can hide a failed compile — always fail on errors (`pipefail`), and check that the expected packages exist after a build.

**Next:** (other agent) finish image build; check `ros2 pkg list | grep eufs`; record topics; drive from `/cmd`.

**Open questions:** Foxglove 3D view acceptable as "3D demo"? P&C member for demo? Platform interface decisions (3 Dec).

## Session 4 – Claude (overview session) – dev pattern, status checks
**Goal:** move from the all-in-one image to a standard ROS 2 dev setup; check the environment and the verification status.

**Done:**
- Checked: `.wslconfig` applied (WSL 5.8 GiB, 8 CPUs); Docker WSL integration for Ubuntu-24.04 on by the user (`docker run hello-world` OK inside Ubuntu).
- Dev pattern (ADR 0007): `sim/docker/dev/Dockerfile` (tools + rosdep deps only, no source), `sim/eufs.repos` (8 public EUFS repos; default branches checked via GitLab API – `pybind11_conversions` default branch is `1-create-a-package`), `sim/scripts/dev.sh` (image, up, import, pull, build, test, sim, shell, doctor, down, clean), `sim/README.md`, `sim/.gitignore`. `bash -n dev.sh` OK; nothing run yet.
- Re-ran unit tests independently: `uv run --python 3.10 --with pytest --with hypothesis --with numpy python -m pytest src/sim_core/test` → **50 passed**.
- Verification status: L1 done; L0 partial (`dev.sh doctor`; `tools/doctor.sh` not written); L2–L5, ground-truth guard, CI not started (need running simulator and ROS nodes).
- Found `ubf/eufs-sim2:dev` (4.18 GB) from Build 3 still present; its colcon step had failed (`map_lib`), so the image is not usable. Remove when space is needed.

**Decisions:** ADR 0007 (dev container + mounted workspace). User chose **option A: move the whole project into WSL** (`~/ubf/...`), single copy; D: kept as backup until verified.

**Problems → fixes:** `mkdir -p ~/ubfalcons` typed in PowerShell created `C:\Users\Hus96\ubfalcons` (Windows), not a WSL folder → run Linux commands inside the Ubuntu terminal (`wsl -d Ubuntu-24.04`, prompt `hus96@shc:~$`).

**Next:** handover note; copy project into WSL; VS Code (WSL) + Claude Code in WSL; copy memory; `dev.sh image → import → build → test → sim`.

**Open questions:** final WSL folder name (`~/ubf/ub-falcons-ai` vs `~/ubfalcons`); does Claude Code `/resume` work with a copied transcript (unverified).

## Session 5 – Claude (overview session) – move to WSL
**Done:**
- Copied the whole project with `rsync` from `/mnt/d/Projects/UB Falcons AI/` to `~/ubfalcons` (4.8 MB, caches excluded); removed the old partial copy `~/ubf`; `chmod +x sim/scripts/dev.sh`.
- **From now on `~/ubfalcons` (WSL) is the only working copy.** `D:\Projects\UB Falcons AI` is a stale backup.
- Chat transfer: copied memory files and the two chat transcripts (`216f366c…`, `40926974…`) to `~/.claude/projects/-home-hus96-ubfalcons/`. The folder name assumes Claude Code's path-to-folder rule; `/resume` with copied transcripts is **[UNVERIFIED]**. Fallback: `docs/progress/handover-2026-12-02.md`.

**Next:** user opens `~/ubfalcons` in VS Code (WSL), starts Claude Code there, checks `/resume`; then `cd sim && ./scripts/dev.sh image`.

## Session 5 – hu s + Claude (WSL) – first run of eufs_sim2
**Goal:** simulator running, visible, controllable from ROS.

**Context:** project now in WSL `~/ubfalcons` (chat + memory moved); image `ubf/ros-humble-dev`; container `ubf-dev` (`-v ~/ubfalcons/sim:/ws`, user 1000, port 8765). All steps typed by hand (no `dev.sh`) for learning.

**Done / results:**
- `git clone --depth 1` × 8 EUFS repos into `sim/src/vendor`; versions in `sim/eufs.versions.txt` (eufs_sim2 67faebb, pybind11_conversions 6c97133 after fix).
- `colcon build --symlink-install`: 1st fail (`map_lib`, empty `pybind11_conversions` branch) → re-clone `master` → **9 packages finished** (1 min 27 s; only warnings).
- `colcon test --packages-select sim_core`: 1st fail (pytest 9 vs launch_testing) → pip pytest removed in container → **50 tests, 0 failures**. Image rebuilt with apt pytest 6.2.5 (verified).
- `ros2 launch eufs_sim2 eufs_sim2.launch.py`: 1st fail (`EUFS_MASTER`) → `export EUFS_MASTER=/ws/eufs_master` → running, FSUK 2023 trackdrive loaded.
- `foxglove_bridge` on 8765; Foxglove web (sign-in) shows car, IMU, GPS map.
- Measured topics/services (list in `docs/journal/env-setup-explained_windows-wsl-docker-ros-eufs.md` §9); `/imu/data` ≈ 204 Hz.
- Drove: `/set_mission {mission: 4}` → READY → `/go` → DRIVING → `/cmd` accel 0.5 for 417 msgs (~42 s, ~430 m) → `/ebs` success.

**Learned:** eufs_sim2 zeroes commands unless DRIVING; Go only works ≥ 5 s after READY (rule T12.8.4); `/sensor_failure/<plugin>` gives built-in fault switches; `/ground_truth/odom` does not exist (`/odom` likely truth, [UNVERIFIED]).

**Problems → fixes:** troubleshooting #16–21.

**Next:** update `docs/interfaces.md` with measured topics; adapter + stand-in brain nodes; normal + failure runs (due 3 Dec).

**Big explainer:** `docs/journal/env-setup-explained_windows-wsl-docker-ros-eufs.md`.
