# Troubleshooting – problems already solved

Format: symptom → cause → fix. Add a row every time we solve a new problem.

| # | Symptom | Cause | Fix | Date |
|---|---|---|---|---|
| 1 | C: drive nearly full; `docker_data.vhdx` 43 GB | Old images/containers; Docker's disk file never shrinks | `docker system df`; `docker system prune -a --volumes`; to shrink the file: quit Docker, `wsl --shutdown`, delete the empty `docker_data.vhdx` (Docker recreates it). Or move it: Settings > Resources > Advanced > Disk image location | 29 Nov |
| 2 | `wsl --update` stays stuck for minutes | Installer cannot close WSL processes held by Docker Desktop; restart required | Quit Docker Desktop before updating WSL; wait; check `wsl --version`; restart if asked | 29 Nov |
| 3 | `wsl --install -d Ubuntu-24.04` → `RPC 服务器不可用` / `Wsl/InstallDistro/Service/0x800706ba` | WSL service lost contact after the update (pending restart) | Quit Docker, restart Windows, install again (optionally `--web-download`) | 29 Nov |
| 4 | `wsl --status` → `REGDB_E_CLASSNOTREG` | WSL is uninstalled | Expected after `wsl --uninstall`; Docker Desktop install brings WSL back | 29 Nov |
| 5 | "Linux" entry in Explorer stays after deleting all distros | The entry belongs to WSL itself | Disappears after `wsl --uninstall`; comes back when WSL is installed (Docker Desktop does this) | 29 Nov |
| 6 | Uninstaller logs `UnauthorizedAccessException` | Files in use; scheduled for deletion on reboot | Normal; restart Windows | 29 Nov |
| 7 | Changes not applied after "Shut down" | Windows Fast Startup keeps state | Use **Restart**, not Shut down | 29 Nov |
| 8 | `wsl: Failed to translate 'E:\...'` warnings | Windows PATH lists folders on missing drives | Harmless; clean PATH if annoying | 29 Nov |
| 9 | Docker shows "Engine starting" for minutes after install | First start creating its WSL distro | Wait a few minutes; if stuck: quit, `wsl --update`, start again | 29 Nov |
| 10 | FSDS black screen with buttons | Simulator folder outside the user folder (docs) | Keep FSDS under `C:\Users\<you>\...` (Downloads works) | 29 Nov |
| 11 | FSDS bridge `rpc::timeout ... getServerVersion` after restart (GitHub issue #364) | Port 41451 still held | Stop bridge first, then FSDS; kill the process on 41451 or restart | from docs |
| 12 | FSDS 1–2 s freezes, clock jumps (issue #387) | Laptop overheating/throttling, heavy sensors | Power mode Best performance, charger in; remove unused camera/lidar entries (do not set `Enabled: false` on lidar) | from docs |
| 14 | `pip` ReadTimeout to files.pythonhosted.org; `apt` "Could not resolve archive.ubuntu.com" in Docker build | Slow/blocked international network (China) | VPN/proxy, or mirrors: `pip -i https://pypi.tuna.tsinghua.edu.cn/simple`; image build arg `--build-arg USE_CN_MIRROR=1` | 2 Dec |
| 15 | Docker engine gone after setting `.wslconfig` | `wsl --shutdown` stops Docker's VM too | Start Docker Desktop again | 2 Dec |
| 13 | eufs_sim2 Dockerfile fails on git clone | Needs GitLab SSH keys and private repos | Use the public clone steps from the eufs_sim2 Getting Started guide | 2 Dec |
| 16 | `colcon build`: `map_lib` CMake error "target pybind11_conversions::pybind11_conversions not found" | Cloned the repo's **default** branch `1-create-a-package`, an empty template; real code is on `master` | `git clone --branch master ...pybind11_conversions.git`; `rm -rf build install log`; rebuild | 2 Dec |
| 17 | `colcon test`: `PluginValidationError ... launch_testing ... {'path'}` | pip-installed pytest 9 vs ROS Humble `launch_testing` plugin (needs pytest 6.2.5 from apt) | `docker exec -u root ubf-dev pip3 uninstall -y pytest pytest-cov`; Dockerfile now uses apt pytest | 2 Dec |
| 18 | `ros2 launch eufs_sim2 ...` → `Caught exception in launch: 'EUFS_MASTER'` | eufs_sim2 reads env var `EUFS_MASTER` (logs, data) – set only in EUFS's private setup | `export EUFS_MASTER=/ws/eufs_master && mkdir -p $EUFS_MASTER` | 2 Dec |
| 19 | `vcs import ... error: Path 'src/vendor' does not exist` | Target folder missing | `mkdir -p src/vendor` first | 2 Dec |
| 20 | `echo $ROS_DISTRO` shows `humble` but `ros2` not found | `ROS_DISTRO` is a fixed label in the base image | `source /opt/ros/humble/setup.bash`; test with `which ros2` | 2 Dec |
| 21 | Foxglove web asks to sign in | Current Foxglove requires an account | Free sign-in, or Lichtblick / RViz2 | 2 Dec |
