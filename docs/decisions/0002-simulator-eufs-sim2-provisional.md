# ADR 0002 – eufs_sim2 as main simulator (provisional), FSDS as backup

- **Date:** 29 Nov 2026 (meeting), recorded 2 Dec 2026 · **Status:** Provisional – final after measurements on two laptops
- **Context:** Brief requires comparing ≥ 2 simulators by 2 Dec. FSDS v2.2.0 runs on the author's Windows laptop (RTX 4060, ~88% GPU, 3.5 GB VRAM). eufs_sim2: ROS 2 Humble native, ≥ 4 GB RAM, dynamic bicycle model, simulated cone detections, built-in faults, updated Nov 2026; not yet run by the team (download problems reported).
- **Options:** FSDS only; eufs_sim2 only; both with roles.
- **Decision:** eufs_sim2 for the ROS 2 loop, fault tests and the integrated runs. FSDS for camera images (Perception), sim-to-real tests, and as the 3D-demo backup.
- **Reasons:** eufs_sim2 is lighter and ROS 2 native; FSDS has camera images and already runs.
- **Consequences:** one adapter per simulator; ask leads whether a Foxglove 3D view counts as the "3D demo"; use eufs public clone steps (its Dockerfile needs GitLab SSH keys).
- **Revisit when:** eufs_sim2 runs on two laptops and the comparison table has measured numbers.
