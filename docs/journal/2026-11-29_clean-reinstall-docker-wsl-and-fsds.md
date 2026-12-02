# 2026-11-29

## Summary
Clean rebuild of the dev environment on the author's laptop. Docker Desktop installed first (it brought WSL back), Ubuntu 24.04 installed, FSDS v2.2.0 runs on Windows and drives with the keyboard. Simulation team meeting assigned tasks.

## Session 1 – hu s + Claude
**Goal:** understand the project and the Simulation tasks; prepare a clean environment.

**Context:** Windows 11 Home (China edition), RTX 4060 8 GB, 15.8 GB RAM, i9-13900HX.

**Done:**
- Read briefs (Week 1, Weeks 2–3), 28 Nov meeting notes, part of the AP rules.
- Checked FSDS docs + GitHub: Windows binary v2.2.0 exists; ROS 2 bridge `fsds_ros2_bridge` in repo `ros2/` (Humble per release notes, Jazzy per CI). Earlier claim "ROS 1 only" was wrong; corrected.
- Removed old Docker data (~40 GB, old unrelated projects), then removed Docker, Ubuntu and WSL completely; restarted.
- Installed Docker Desktop 4.80 (all users, no WSL question on Home) → WSL 2.6.3, `docker-desktop` distro and the Explorer "Linux" entry came back. `hello-world` OK.
- FSDS v2.2.0 from `Downloads\fsds-v2.2.0-windows`: TrainingMap runs, no lag; GPU 88 %, 3.5 GB VRAM, 77 °C; port 41451 listening.
- `wsl --update` → 3.0.5 (stuck while Docker held WSL; completed at 16:09). First `wsl --install -d Ubuntu-24.04` failed with RPC error 0x800706ba; second attempt OK, user `hus96`.

**Learned:** the Explorer "Linux" entry belongs to WSL, not to Docker; Docker Desktop installs WSL itself.

**Problems → fixes:** see `docs/troubleshooting.md` rows 1–12.

**Decisions:** Humble in containers (later ADR 0001).

## Session 2 – Simulation team meeting (Gemini notes)
- Provisional: eufs_sim2 + Ubuntu/WSL2 + Docker Desktop; all work in APC autonomy repo `sim/`.
- Deadlines: 30 Nov soft, 2–3 Dec hard. Tasks: hu s – contract, handover, barebones, fault scenarios; Vishal – report, logging; Rehan – parameters from other teams.

**Next:** memory limit + WSL integration; eufs_sim2 container; roadmap.
