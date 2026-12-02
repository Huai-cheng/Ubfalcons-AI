# ADR 0001 – ROS 2 Humble, only inside Docker containers

- **Date:** 2 Dec 2026 · **Status:** Accepted (Simulation team); ROS 2 distro final choice belongs to Platform
- **Context:** Team uses Windows and Mac laptops. Humble targets Ubuntu 22.04; host WSL is Ubuntu 24.04. eufs_sim2 requires Ubuntu 22.04 + Humble. FSDS v2.2.0 release notes name Humble.
- **Options:** (a) ROS natively in WSL; (b) VM; (c) Docker container with Humble; (d) Jazzy.
- **Decision:** (c) Humble in a container, run through Docker Desktop on WSL 2.
- **Reasons:** matches both simulators; same setup on Windows and Mac; easy reset; host Ubuntu stays clean. VM was slow and had no GPU (Zara's report).
- **Consequences:** repo must live in the Linux file system for speed; GUI viewing through Foxglove (port 8765) instead of X windows; Humble support ends May 2027 → revisit Jazzy later.
