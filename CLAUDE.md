# CLAUDE.md – UBFalcons AI, Simulation & Validation

## Project
- FS-AI 2027 Autonomous Platform Cup (UBFalcons Racing, University of Birmingham Dubai). AI team has 5 groups; this workspace is **Simulation & Validation**.
- Goal now: a runnable loop in simulation: **world (simulator) → sensor data → brain (stand-ins, later other groups' code) → commands → world**.
- Team code home: UB Falcons **APC autonomy** GitHub repo, `sim/` folder (not cloned yet). Until then the single working copy is **`~/ubfalcons` in WSL** (ADR 0007); `D:\Projects\UB Falcons AI` is a backup only.

## Read first
- Overview for humans: `README.md`. Setup: `docs/guides/setup-eufs-sim2.md`.
- Current plan and status: `docs/progress/week1.md` (latest `docs/progress/weekN.md`); daily lab notebook and explainers: `docs/journal/`
- Interfaces (topics, frames, units, timeouts): `docs/interfaces.md`
- Decisions: `docs/decisions/` · Roadmap: `docs/plans/roadmap.md` · Setup: `docs/guides/setup-eufs-sim2.md`
- Testing method: `docs/research/testing-and-architecture.md`
- Errors already solved: `docs/troubleshooting.md` · Terms: `docs/glossary.md`
- Source documents (briefs, meeting notes, rules PDF): `docs/sources/`

## Environment
Windows 11 Home · WSL 2 (Ubuntu 24.04) · Docker Desktop · **ROS 2 Humble only inside containers** · FSDS v2.2.0 runs on Windows · eufs_sim2 runs in a Humble container · RTX 4060 8 GB, 15.8 GB RAM (WSL limited to 6 GB).

## Hard rules
1. **Ground truth never reaches a brain node.** `/ground_truth/*` is for evaluation only. A test must enforce this.
2. SI units; REP-103/105 frames (`map`, `odom`, `base_link`; x forward, y left, yaw CCW positive).
3. Every message has a timestamp. Empty, missing and stale data are three different cases. Timeouts **< 500 ms** (rule T9.7.4).
4. Never invent a value. Every number from another team goes in `params/vehicle.yaml` with status `confirmed | estimated | pending | assumed`, source, owner, date.
5. Mark any fact not checked by running or by reading a primary source as **[UNVERIFIED]**.

## Code conventions
- Python first (rclpy). **Pure core, thin node:** algorithms in plain Python with no ROS imports; nodes only wire topics.
- Ruff (lint + format, ROS 2 style, line length 99) + mypy in pre-commit; ament lint tests in each ROS package (ADR 0005).
- Tests: pytest + Hypothesis, launch_pytest, scenario YAML + evaluator (ADR 0006). PR: L0–L2 + 2 fast scenarios; full pack nightly.
- One simulator adapter per simulator; the brain reads team topics only.
- Seed every random source; same seed → same result.

## Verification (Claude leads, user cross-verifies)
Layers: L0 environment doctor · L1 unit · L2 node · L3 scenario with metric limits · L4 regression · L5 performance · L6 visual (human evidence).
- "Ready for review" = tests green + evidence linked. "Verified" = a second person reproduced it.
- Every bug gets a test or scenario that would have caught it.

## Agent behaviour
- Session start: read this file and the latest `docs/progress/weekN.md`.
- Session end: update `weekN.md` (done, evidence, next); add new errors to `docs/troubleshooting.md`; new decisions → new ADR.
- Discovery and read-only checks: do them, do not ask. Ask before: deleting files or data, changing Windows or WSL settings, installing on the Windows host, pushing to GitHub.
- Writing for the user: Simplified Technical English (short sentences, active voice), define terms, use analogies, tables and headings.

## Commands
Raw commands (preferred while the user is learning) are in `docs/guides/setup-eufs-sim2.md` §5–10. Key facts: container `ubf-dev` (`-v ~/ubfalcons/sim:/ws`, user 1000, port 8765, `-e EUFS_MASTER=/ws/eufs_master`); in every container terminal `source /opt/ros/humble/setup.bash && source /ws/install/setup.bash`; eufs_sim2 uses **sim time** (`/clock`) → our nodes need `use_sim_time:=true`; car only obeys `/cmd` in state DRIVING (`/set_mission`, wait 5 s, `/go`).

Shortcut script, run in WSL from `~/ubfalcons/sim`:
`./scripts/dev.sh image` (tools image) · `up` · `import` (vendor repos) · `build` · `test` · `sim` (eufs_sim2 + Foxglove :8765) · `shell` · `doctor` · `down` · `clean`
