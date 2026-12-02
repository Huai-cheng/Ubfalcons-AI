# ADR 0004 – Python first, pure core with thin ROS nodes

- **Date:** 2 Dec 2026 · **Status:** Accepted (tooling choice Ruff + mypy pending team review)
- **Context:** Short deadlines; team skills mostly Python and ML. Need fast, testable code.
- **Decision:** Write in Python (rclpy). Algorithms live in plain Python modules with no ROS imports; ROS nodes only subscribe, call the core, publish. Tests: pytest + Hypothesis for the core, launch_pytest for nodes.
- **Reasons:** core logic testable in milliseconds without ROS or a simulator; easy to reuse in the barebones model and in CI.
- **Consequences:** move hot paths to C++ later only if profiling shows a need (Stage 2).
