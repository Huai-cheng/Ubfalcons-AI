# ADR 0006 – Testing tools and pull-request policy

- **Date:** 2 Dec 2026 · **Status:** Accepted
- **Context:** Research Pass 1 (`docs/research/testing-and-architecture.md`) compared 41 candidates.
- **Decision (tools):** pytest + Hypothesis (L1), launch_pytest with launch_testing_ros helpers (L2), scenario YAML + own evaluator + own fault injector + eufs_sim2 fault plugins (L3), evo, NEES, CTE/completion/lap time/cone hits, stop latency (metrics), rosbag2 MCAP + pytest-regressions golden metrics (L4), header-stamp latency + `ros2 topic hz` (L5), Foxglove (L6), `doctor.sh` (L0), GitHub Actions running the team container (CI).
- **Decision (PR policy):** every pull request runs L0 + L1 + L2 + 2 fast scenarios. The full scenario pack runs nightly. Scenarios run N times to measure flakiness.
- **Reasons:** standard, free, Python-friendly; fast feedback; slow or flaky simulator runs do not block every change.
