# sim/ – Simulation & Validation workspace

This folder is a **ROS 2 workspace**. It holds our code (`src/sim_core`) and, after the import
step, the eufs_sim2 vendor code (`src/vendor/`, not in Git). The **dev container** brings the
tools (Ubuntu 22.04 + ROS 2 Humble + libraries). The workspace is mounted into it at `/ws`.

```
WSL Ubuntu: ~/ubfalcons/sim  ──mounted as /ws──►  container "ubf-dev" (image ubf/ros-humble-dev)
  eufs.repos            vendor list           vcs import  → src/vendor/
  src/sim_core          our code              colcon build → build/ install/ log/
  scripts/dev.sh        one entry point       ros2 launch eufs_sim2 …  + foxglove_bridge :8765
```

**Raw commands (learn these first):** `docs/guides/setup-eufs-sim2.md` §5–10. The table below is the `dev.sh` shortcut.

## Pipeline (run in WSL, inside `~/ubfalcons/sim`)

| # | Command | What it does | Check |
|---|---|---|---|
| 0 | `chmod +x scripts/dev.sh` | Make the script runnable (once) | — |
| 1 | `./scripts/dev.sh image` | Build the tools-only image (slow, once per dependency change) | `docker images` shows `ubf/ros-humble-dev` |
| 2 | `./scripts/dev.sh up` | Start the dev container | `docker ps` shows `ubf-dev` |
| 3 | `./scripts/dev.sh import` | Clone vendor repos into `src/vendor`, write exact commits to `eufs.lock.repos` | 8 folders in `src/vendor` |
| 4 | `./scripts/dev.sh build` | `colcon build` of vendor + our code | `Summary: N packages finished`, no failures |
| 5 | `./scripts/dev.sh test` | Run our tests | All pass |
| 6 | `./scripts/dev.sh sim` | Start eufs_sim2 + Foxglove bridge | Foxglove `ws://localhost:8765` shows car and cones |
| — | `./scripts/dev.sh shell` | Shell inside the container (for `ros2 topic list` etc.) | — |
| — | `./scripts/dev.sh doctor` | Check every layer | All lines OK |
| — | `./scripts/dev.sh down` / `clean` | Remove container / delete build output | — |

Outside China, run with `USE_CN_MIRROR=0 ./scripts/dev.sh image`.

## Rules
- Keep this folder in the **WSL file system** (`~/...`), not on `C:`/`D:` (slow builds).
- Never edit `src/vendor/` for our fixes; vendor versions are set in `eufs.repos` (exact ones in `eufs.lock.repos`).
- `docker/eufs/Dockerfile` is the older all-in-one image; keep it for a later CI/release image (ADR 0007).
