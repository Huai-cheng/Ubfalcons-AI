# Setup guide: eufs_sim2 + ROS 2 Humble on Windows (WSL 2 + Docker)

**Who:** any team member with a Windows 11 laptop (Intel/AMD). **Result:** the eufs_sim2 car drives in simulation, visible in Foxglove, controlled by ROS 2 commands.
**Tested:** 2 Dec 2026, Windows 11 Home, RTX 4060, Docker Desktop 4.80, WSL 3.0.5, Ubuntu 24.04. Why each step exists: `docs/journal/env-setup-explained_windows-wsl-docker-ros-eufs.md`. Problems: `docs/troubleshooting.md`.
FSDS (Windows, camera images) has its own guide: `docs/guides/setup-fsds-windows.md`.

**Where to type:** `PS>` = Windows PowerShell · `ubuntu$` = Ubuntu terminal (`hus96@shc:~$`) · `ctr$` = inside the container (`I have no name!@...:/ws$`).

---

## 1. Install Docker Desktop (it also installs WSL 2)
1. Download **Docker Desktop for Windows (AMD64)** from docker.com, run it, click **Yes**. Restart if asked.
2. Start Docker Desktop, accept terms, skip sign-in. Wait for **Engine running**.
3. Check: `PS> docker run --rm hello-world` → `Hello from Docker!`

## 2. Install Ubuntu 24.04 and limit WSL memory
1. **Quit Docker Desktop** (tray icon) – it blocks WSL updates.
2. `PS> wsl --update` then `PS> wsl --install -d Ubuntu-24.04` (add `--web-download` if slow). Create a lowercase user name and password.
3. `PS> notepad $env:USERPROFILE\.wslconfig`, paste and save:
   ```ini
   [wsl2]
   memory=6GB
   processors=8
   ```
4. `PS> wsl --shutdown`, then start Docker Desktop again.
5. Check: `ubuntu$ free -h` → about 5.8 Gi total.

## 3. Let Ubuntu use Docker
Docker Desktop → **gear (Settings) → Resources → WSL integration** → switch on **Ubuntu-24.04** → **Apply & restart**.
Check: `ubuntu$ docker run --rm hello-world` → `Hello from Docker!`

## 4. Get the project into the Linux disk
Until the team GitHub repo is set up, copy the folder you received (later: `git clone` the APC autonomy repo):
```bash
ubuntu$ mkdir -p ~/ubfalcons && cp -r "/mnt/<drive>/<path>/ubfalcons/." ~/ubfalcons/
```
Keep it in `~/...`, never build from `/mnt/c` or `/mnt/d` (slow, permission problems).
Optional: VS Code + **WSL** extension, then `ubuntu$ cd ~/ubfalcons && code .`

## 5. Build the tools image (once; 10–30 min first time)
```bash
ubuntu$ cd ~/ubfalcons/sim
ubuntu$ docker build --build-arg USE_CN_MIRROR=1 -f docker/dev/Dockerfile -t ubf/ros-humble-dev:latest .
```
Use `USE_CN_MIRROR=0` outside China. Check: `docker images` lists `ubf/ros-humble-dev`.

## 6. Download the EUFS code (vendor)
```bash
ubuntu$ mkdir -p ~/ubfalcons/sim/src/vendor && cd ~/ubfalcons/sim/src/vendor
ubuntu$ for r in eufs_sim2 eufs_msgs eufs-gmock-matchers eufs-logger state_lib map_lib vehicle_models pybind11_conversions; do \
          git clone --depth 1 --branch master https://gitlab.com/eufs/public/$r.git; done
ubuntu$ for d in */; do echo "$d $(git -C "$d" rev-parse --short HEAD)"; done | tee ../../eufs.versions.txt
```
**Use `--branch master` for every repo.** `pybind11_conversions`' default branch is an empty template (troubleshooting #16). Check: 8 folders.

## 7. Start the container
```bash
ubuntu$ mkdir -p ~/ubfalcons/sim/eufs_master
ubuntu$ docker run -d --name ubf-dev -p 8765:8765 --user $(id -u):$(id -g) \
          -e EUFS_MASTER=/ws/eufs_master -v ~/ubfalcons/sim:/ws -w /ws ubf/ros-humble-dev:latest
```
Check: `docker ps` shows `ubf-dev` **Up**. After a laptop restart use `docker start ubf-dev` instead.

## 8. Compile and test (inside the container)
```bash
ubuntu$ docker exec -it ubf-dev bash
ctr$ source /opt/ros/humble/setup.bash
ctr$ colcon build --symlink-install            # expect: Summary: 9 packages finished (warnings in map_lib are OK)
ctr$ source install/setup.bash
ctr$ colcon test --packages-select sim_core && colcon test-result --verbose   # expect: 0 failures
```

## 9. Run the simulator and the viewer bridge
Every new container terminal: `docker exec -it ubf-dev bash`, then `source /opt/ros/humble/setup.bash && source /ws/install/setup.bash`.
- Terminal 1: `ctr$ ros2 launch eufs_sim2 eufs_sim2.launch.py` (keep running)
- Terminal 2: `ctr$ ros2 run foxglove_bridge foxglove_bridge --ros-args -p port:=8765` (keep running)
- Windows: open **app.foxglove.dev** (free sign-in) → **Open connection → Foxglove WebSocket** → `ws://localhost:8765` → add a **3D** panel. Turn on `/ground_truth/map` to see cones.

## 10. Drive once
```bash
ctr$ ros2 topic echo /sim/ros_can/state_str                                   # terminal 3: watch state
ctr$ ros2 service call /set_mission eufs_msgs/srv/SetMission "{mission: 4}"   # terminal 4: → READY
ctr$ ros2 service call /go std_srvs/srv/Trigger                               # wait ≥ 5 s first → DRIVING
ctr$ ros2 topic pub -r 10 /cmd ackermann_msgs/msg/AckermannDriveStamped "{drive: {acceleration: 0.5, steering_angle: 0.0}}"
ctr$ ros2 service call /ebs std_srvs/srv/Trigger                              # brake
ctr$ ros2 service call /reset std_srvs/srv/Trigger                            # start again
```
**Done when** the car moves in Foxglove.

## Stop
Ctrl+C in each terminal. `ubuntu$ docker stop ubf-dev` (keeps it) or `docker rm -f ubf-dev` (files on disk stay).

## Shortcut (later)
`sim/scripts/dev.sh` wraps steps 5–9 (`image`, `up`, `import`, `build`, `test`, `sim`). Learn the raw steps first.

## Not yet supported
Apple Silicon Macs (image is amd64 only) – see explainer §15.6.
