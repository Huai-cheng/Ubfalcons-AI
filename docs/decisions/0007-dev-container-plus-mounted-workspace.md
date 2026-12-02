# ADR 0007 – Dev container + mounted workspace; vendor code by `.repos` file

- **Date:** 2 Dec 2026 · **Status:** Accepted (user decision)
- **Context:** `sim/docker/eufs/Dockerfile` cloned and compiled eufs_sim2 inside the image. Vendor code was hidden in the image; any change or update needed a full image rebuild.
- **Decision:**
  - **Image = environment only** (`sim/docker/dev/Dockerfile`): ROS 2 Humble, tools, and all rosdep dependencies of the vendor list. No source code.
  - **Workspace = source** (`sim/`, kept in WSL at `~/ubfalcons/sim`), mounted at `/ws`. Vendor repos listed in `sim/eufs.repos`, cloned with `vcs import` into `src/vendor/` (git-ignored); exact commits recorded in `sim/eufs.lock.repos`.
  - **One entry point:** `sim/scripts/dev.sh` (image, up, import, build, test, sim, shell, doctor, down, clean).
  - The old all-in-one Dockerfile stays as the base for a later CI/release image.
- **Consequences:** fast rebuilds; all code visible in the editor; vendor versions reviewable in Git. If `eufs.repos` adds a package with new system dependencies, rebuild the image.
- **Revisit when:** the team GitHub repo is cloned (then the workspace moves into that clone, for example `~/ubfalcons/apc-autonomy/sim`).
