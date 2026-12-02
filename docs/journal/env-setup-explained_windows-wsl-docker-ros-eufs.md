# Environment setup, explained from the ground up

**Period covered:** 29 Nov – 2 Dec 2026 · **Author:** Claude, with hu s · **Status:** complete (setup works end to end) · §15 added 2 Dec, late

This is a long, "off-track" learning journal. It does not only list what we did. It explains **why** each step exists, **what** each command does, and the **concepts** underneath, so the setup can be understood, repeated, and fixed when it breaks. It includes every question asked during the setup, and more.

Short daily records live in `docs/journal/` (files named `YYYY-MM-DD_<what-happened>.md`). Decisions live in `docs/decisions/`. Solved errors live in `docs/troubleshooting.md`.

---

## Contents
1. [The goal and the big picture](#1-the-goal-and-the-big-picture)
2. [Timeline: what we did, in order](#2-timeline-what-we-did-in-order)
3. [Windows, WSL and Ubuntu](#3-windows-wsl-and-ubuntu)
4. [Docker](#4-docker)
5. [Git, GitHub, GitLab and vendor code](#5-git-github-gitlab-and-vendor-code)
6. [ROS 2 basics](#6-ros-2-basics)
7. [The shell: `source`, environment variables, `export`](#7-the-shell-source-environment-variables-export)
8. [Building with colcon](#8-building-with-colcon)
9. [The simulator: eufs_sim2](#9-the-simulator-eufs_sim2)
10. [Seeing it: Foxglove](#10-seeing-it-foxglove)
11. [Driving the car](#11-driving-the-car)
12. [Mistakes we made, and the lessons](#12-mistakes-we-made-and-the-lessons)
13. [All questions asked, with short answers](#13-all-questions-asked-with-short-answers)
14. [Command reference: the full run, by hand](#14-command-reference-the-full-run-by-hand)
15. [Daily use and maintenance](#15-daily-use-and-maintenance)
16. [What to learn next](#16-what-to-learn-next)

---

## 1. The goal and the big picture

**Goal of the Simulation team:** run the car in a virtual world, so the other groups can test their software without a real car:

```
world (simulator) → sensor data → brain (our code, later other groups') → commands → world
```

To get there we needed four layers. Each solves one problem:

| Layer | Problem it solves |
|---|---|
| **Windows 11** | The laptop. Runs the GPU-heavy simulator FSDS directly. |
| **WSL 2 + Ubuntu 24.04** | A real Linux system inside Windows, with a fast Linux disk. Robotics tools are made for Linux. |
| **Docker + an image with Ubuntu 22.04 and ROS 2 Humble** | ROS 2 Humble only installs on Ubuntu 22.04, and our Ubuntu is 24.04. Docker gives a sealed 22.04 system on top. |
| **A workspace folder** (`~/ubfalcons/sim`) shared into the container | Our code and EUFS code live on our disk. The container only brings the tools. |

```
Windows 11
├─ Docker Desktop (engine runs in WSL distro "docker-desktop")
├─ Browser: Foxglove ◄──────── ws://localhost:8765 ───────┐
└─ WSL 2 (one shared Linux kernel)                         │
   └─ Ubuntu 24.04  ← your desk: files, git, terminal      │
        ~/ubfalcons/sim ◄── shared as /ws ──► container "ubf-dev"
                                                 Ubuntu 22.04 + ROS 2 Humble (the toolbox)
                                                 ├─ eufs_sim2 (the world)
                                                 └─ foxglove_bridge (port 8765) ┘
```

**Analogy used throughout:** Ubuntu is your **desk**. The container is a **workshop next door** with special tools. The shared folder is a **window** between them: the same project is visible on both sides.

---

## 2. Timeline: what we did, in order

| # | When | Step | Why | Result |
|---|---|---|---|---|
| 1 | 29 Nov | Read briefs, meeting notes, rules | Understand tasks and deadlines | Roadmap, task list |
| 2 | 29 Nov | Freed 40 GB of old Docker data | C: was nearly full | C: 34 → 85 GB free |
| 3 | 29 Nov | Removed Docker, Ubuntu and WSL completely, restarted | Clean, known start | — |
| 4 | 29 Nov | Installed Docker Desktop **first**, with no Ubuntu | Experiment: does Docker bring WSL by itself? | **Yes.** WSL, `docker-desktop` and the Explorer "Linux" entry came back. |
| 5 | 29 Nov | Ran FSDS on Windows | Check the GPU simulator on this laptop | Drives with the keyboard, no lag, GPU 88 % |
| 6 | 29 Nov | `wsl --update` (2.6.3 → 3.0.5) | Up-to-date WSL | Stuck until Docker released WSL |
| 7 | 29 Nov | Installed Ubuntu 24.04 | Our Linux desk | First try: RPC error; second try OK |
| 8 | 2 Dec | `.wslconfig`: 6 GB, 8 CPUs | Leave RAM for Windows and FSDS | Ubuntu sees 5.8 GiB |
| 9 | 2 Dec | Docker WSL integration on | `docker` command inside Ubuntu | `hello-world` OK |
| 10 | 2 Dec | Decided the **dev pattern** (ADR 0007) | Tools in the image, code on disk | — |
| 11 | 2 Dec | Moved the project into WSL (`~/ubfalcons`) | One copy, fast disk | — |
| 12 | 2 Dec | Built the image `ubf/ros-humble-dev` | The toolbox | 4 GB |
| 13 | 2 Dec | `git clone` of 8 EUFS repos | The simulator's source code | `sim/src/vendor/` |
| 14 | 2 Dec | `docker run` the container, `docker exec` into it | Use the toolbox | — |
| 15 | 2 Dec | `colcon build` | Compile EUFS + our code | First fail (empty branch), then **9 packages OK** |
| 16 | 2 Dec | `colcon test` | Run our 50 tests | First fail (pytest version), then **50 pass** |
| 17 | 2 Dec | `ros2 launch eufs_sim2 ...` | Start the world | First fail (`EUFS_MASTER`), then running |
| 18 | 2 Dec | `foxglove_bridge` + Foxglove | See it | Car, IMU plots, GPS map |
| 19 | 2 Dec | Mission → Go → `/cmd` → EBS | Drive it from ROS | **Car drove ~430 m, then braked** |

---

## 3. Windows, WSL and Ubuntu

### 3.1 What WSL is
**WSL 2 (Windows Subsystem for Linux)** is a small virtual machine that Windows runs for you. It supplies **one real Linux kernel**.
- **Kernel:** the core of an operating system. It talks to the hardware. *Analogy: the engine of a car.*
- **Distro (distribution):** the files and programs on top of the kernel, such as Ubuntu 22.04 or 24.04. *Analogy: the car body and seats.*

On this laptop, WSL holds two distros, both on the **same** kernel:
| Distro | Made by | Purpose |
|---|---|---|
| `Ubuntu-24.04` | You (`wsl --install -d Ubuntu-24.04`) | Your desk |
| `docker-desktop` | Docker Desktop | Docker's engine. Do not use it directly. |

**Question asked:** *"If I delete Ubuntu, does Docker still work?"* **Yes.** Docker uses its own distro. It needs **WSL**, not your Ubuntu.

### 3.2 The "Linux" entry in File Explorer
It is a **virtual view** (`\\wsl$` / `\\wsl.localhost`) of the registered distros, not a real folder. The real data is one big disk file (`.vhdx`) per distro, on C: by default:
| Distro | Real location |
|---|---|
| Ubuntu | `C:\Users\Hus96\AppData\Local\wsl\{GUID}\ext4.vhdx` |
| docker-desktop | `C:\Users\Hus96\AppData\Local\Docker\wsl\main\` |
| Docker images and containers | `C:\Users\Hus96\AppData\Local\Docker\wsl\disk\docker_data.vhdx` |

**What we learned by experiment:** the entry belongs to **WSL itself**. With all distros deleted it stayed (empty). After `wsl --uninstall` it disappeared. Installing Docker Desktop brought WSL **and** the entry back.

### 3.3 `.wslconfig`
A text file at `C:\Users\Hus96\.wslconfig`, read when WSL starts:
```ini
[wsl2]
memory=6GB
processors=8
```
- Without it, WSL may take half of the RAM (7.7 GB here). With FSDS running, Windows had only 2.2 GB left.
- **It only takes effect after `wsl --shutdown`**, which stops **all** distros, including Docker's engine. Start Docker Desktop again afterwards.

### 3.4 Which terminal am I in?
| Prompt | Shell | `~` means |
|---|---|---|
| `PS D:\Projects\...>` | **PowerShell** (Windows) | `C:\Users\Hus96` |
| `hus96@shc:~$` | **bash in Ubuntu** (WSL) | `/home/hus96` |
| `I have no name!@bf2b32036924:/ws$` | **bash inside the container** | `/tmp/home` |

**Mistake made:** `mkdir -p ~/ubfalcons` typed in PowerShell created a **Windows** folder `C:\Users\Hus96\ubfalcons`. Linux commands belong in the Ubuntu terminal.

Also: `less` does not exist in PowerShell. Use `cat` or `Get-Content`. "Terminal" is just the window; the **shell** inside it decides the commands.

### 3.5 Why the project lives in WSL, not on `D:`
From Ubuntu, Windows drives appear as `/mnt/c`, `/mnt/d`. Crossing that boundary is **slow** (many small files, e.g. compiling) and causes **permission problems** (we saw `Permission denied` on `.hypothesis` files, and `777` permissions after copying). So the single working copy is `~/ubfalcons` on the Linux disk. `D:\Projects\UB Falcons AI` is a backup.

**Permissions (`777`, `644`, `755`):** three digits for owner / group / others; 4 = read, 2 = write, 1 = execute. `644` = owner reads and writes, others read. `755` = the same plus execute (needed for folders and scripts). Files copied from `/mnt/d` came over as `777` (everyone may do everything), which we reset.

### 3.6 Windows-side problems we met
| Problem | Cause | Lesson |
|---|---|---|
| `wsl --update` stuck 10 minutes | Docker Desktop held WSL programs open; installer wanted a restart | Quit Docker before updating WSL |
| `RPC server unavailable 0x800706ba` on Ubuntu install | WSL service lost contact after the update | Restart, then retry |
| `REGDB_E_CLASSNOTREG` from `wsl --status` | WSL uninstalled | Expected |
| "Shut down" did not finish changes | Windows Fast Startup | Use **Restart** |
| `wsl: Failed to translate 'E:\...'` | Windows PATH lists drives that do not exist | Harmless |

---

## 4. Docker

### 4.1 The pieces
| Piece | What it is | Restaurant analogy |
|---|---|---|
| **Docker Engine** | The program that builds and runs containers (inside `docker-desktop`) | The kitchen |
| **Docker Desktop** | Windows app: starts the engine, shows settings, images, containers | The manager's office |
| **`docker` CLI** | Commands you type; they send orders to the engine | The waiter |
| **Dockerfile** | A recipe: start from a base system, run commands | The recipe card |
| **Image** | The frozen result of a recipe | A frozen meal |
| **Container** | A running copy of an image | A served plate |
| **Mount (`-v`)** | A folder shared between host and container | A window between rooms |
| **Port (`-p`)** | A network door from container to Windows | A serving hatch |

**Question asked:** *"What role does Docker play as scripts and as this UI?"* The UI and the CLI control the **same engine**. A container started in the terminal appears in the UI.

### 4.2 Image vs container
- An **image** never changes. A **container** is a running instance with its own changes on top.
- Deleting a container (`docker rm`) does **not** delete the image or your mounted files.
- A container keeps the image it was **started** from. After we rebuilt the image (pytest fix), the running container still had the old one until it is recreated.

### 4.3 A Dockerfile is like a shell script, with three differences
1. It **starts from a fixed base**: `FROM ros:humble` = Ubuntu 22.04 with ROS 2 Humble already installed.
2. Each `RUN` line is a shell command whose result is saved as a **layer** (a snapshot).
3. Layers are **cached**: unchanged lines are reused; only a changed line and those after it run again. That is why the rebuild after the pytest fix took minutes, not the full time.

| Instruction | Meaning |
|---|---|
| `FROM` | Base image |
| `RUN` | Run a shell command, save the result |
| `ENV`, `ARG` | Fixed variable / build-time variable |
| `WORKDIR` | `cd` for later lines |
| `COPY` | Copy a file from the build folder into the image |
| `EXPOSE` | Document a port |
| `CMD` | Default command when a container starts (ours: `sleep infinity`, to stay alive) |

**Question asked:** *"When did we download ROS?"* We never did ourselves. `FROM ros:humble` downloaded the **official ROS image** from Docker Hub, made by the ROS maintainers, who installed ROS with `apt` into `/opt/ros/humble`. `docker image history ubf/ros-humble-dev` shows these layers.

### 4.4 What is in our toolbox (`ubf/ros-humble-dev`)
| Group | Contents |
|---|---|
| OS | Ubuntu 22.04.5 |
| ROS 2 Humble | 212 packages in `/opt/ros/humble` |
| Build tools | g++ 11.4, cmake 3.22, colcon |
| Code tools | git, vcs |
| Python | 3.10.12, pytest 6.2.5 (from apt), hypothesis |
| ROS extras for EUFS | ackermann_msgs, foxglove_bridge, rosbag2_storage_mcap, xacro |
| C++ libraries for EUFS | ceres, glog, fmt, ignition-common3 |
| **Not inside** | Any EUFS or team code |

### 4.5 Two ways to use Docker for development
| Pattern | How | Good for |
|---|---|---|
| **All-in-one image** (first try, `sim/docker/eufs/Dockerfile`) | The image clones and compiles EUFS inside itself | A frozen, shareable "just run it" box; CI |
| **Dev pattern** (chosen, ADR 0007) | Image = tools only; code on disk, mounted at `/ws` | Daily work: see and edit all code, rebuild in seconds |

**Question asked:** *"To get vendors we git clone them, not by fitting into Docker?"* Right. Standard ROS practice: the image is the **environment**, the workspace holds the **source**.

### 4.6 The container commands we used
```bash
docker run -d --name ubf-dev -p 8765:8765 --user $(id -u):$(id -g) -v ~/ubfalcons/sim:/ws -w /ws ubf/ros-humble-dev:latest
```
| Part | Meaning |
|---|---|
| `run` | Create **and** start a container |
| `-d` | Detached: in the background |
| `--name ubf-dev` | A name to refer to it |
| `-p 8765:8765` | Host port 8765 → container port 8765 (Foxglove) |
| `--user $(id -u):$(id -g)` | Run as you (user 1000), so new files belong to `hus96`. `$(...)` runs a command and inserts its output. |
| `-v ~/ubfalcons/sim:/ws` | Mount: host folder appears as `/ws` |
| `-w /ws` | Start in `/ws` |

```bash
docker exec -it ubf-dev bash
```
`exec` runs a command in a **running** container. `-i` keeps input open, `-t` gives a terminal. Leaving with `exit` does not stop the container.

**Why `I have no name!` and `groups: cannot find name for group ID 1000`:** the container's user list has no entry for number 1000. Harmless. Files still belong to `hus96` on the host.

Other commands: `docker ps` (running), `docker ps -a` (all), `docker rm -f NAME` (stop + delete), `docker images`, `docker system df` (disk use), `docker system prune -a --volumes` (delete unused things), `docker exec -u root ...` (one command as administrator inside).

### 4.7 Docker's disk file never shrinks
Deleting images frees space **inside** `docker_data.vhdx`, but the file on C: keeps its size. We shrank it by quitting Docker, `wsl --shutdown`, deleting the (now empty) file; Docker recreated it at 1.5 GB.

---

## 5. Git, GitHub, GitLab and vendor code

| Term | What it is | Our use |
|---|---|---|
| **git** | A version-tracking tool | Installed in Ubuntu and in the image |
| **git clone** | Download a full copy of a repository | EUFS code |
| **GitHub** | A website hosting git repositories | **Our team's** code (APC autonomy repo) – not cloned yet |
| **GitLab** | Another such website | **EUFS's** code (`gitlab.com/eufs/public/...`) |
| **Branch** | A named line of development in a repo | `master`, `1-create-a-package` |
| **Commit** | One saved version, with a short ID like `67faebb` | Recorded in `sim/eufs.versions.txt` |

```bash
git clone --depth 1 --branch master https://gitlab.com/eufs/public/pybind11_conversions.git
```
- `--depth 1`: only the latest version, no history (faster).
- `--branch master`: which branch.

**Vendor code:** code from another organisation that we use but do not write. It lives in `sim/src/vendor/` and is **never edited** for our fixes. It is ignored by Git (`.gitignore`); `eufs.repos` (list) and `eufs.versions.txt` (exact commits) record what we used.

```bash
for d in */; do echo "$d $(git -C "$d" rev-parse --short HEAD)"; done | tee ../../eufs.versions.txt
```
- `for d in */` loops over folders. `git -C "$d"` runs git inside one. `rev-parse --short HEAD` prints the current commit. `tee` prints **and** writes to a file.

**The 8 EUFS repos:**
| Repo | Role |
|---|---|
| `eufs_sim2` | The simulator |
| `eufs_msgs` | Message and service types |
| `vehicle_models` | Car physics |
| `map_lib` | Track maps, cone association |
| `state_lib` | State helpers |
| `eufs-logger`, `eufs-gmock-matchers` | Logging, test helpers |
| `pybind11_conversions` | C++ ↔ Python conversions, needed by `map_lib` |

`vcs` (vcstool) reads a `.repos` list and clones many repos at once. It needs the target folder to exist (`mkdir -p` first).

---

## 6. ROS 2 basics

**ROS 2 (Robot Operating System 2)** is not an operating system. It is a set of tools and libraries that let many small programs talk to each other. *Analogy: a company mail system.*

| Term | Meaning | Example here |
|---|---|---|
| **Node** | One running program | `eufs_sim2`, `foxglove_bridge`, `robot_state_publisher` |
| **Topic** | A named data channel. Publishers write, subscribers read. | `/imu/data`, `/cmd` |
| **Message** | The fixed form of data on a topic | `sensor_msgs/msg/Imu` |
| **Service** | A request–reply call | `/go`, `/set_mission`, `/ebs` |
| **Parameter** | A setting of a node | `port:=8765` |
| **Package** | A folder of code with `package.xml` | `eufs_sim2`, `sim_core` |
| **Launch file** | Starts several nodes together | `eufs_sim2.launch.py` |
| **Frame** | A coordinate system attached to something | `map`, `base_footprint`, `imu_link` |
| **TF** | The system that tracks how frames relate (`/tf`, `/tf_static`) | Car parts on the 3D view |
| **URDF** | XML description of a robot's parts | The EUFS car model |
| **Distribution (distro)** | A ROS release | Humble (Ubuntu 22.04, support to May 2027), Jazzy (24.04, to 2029) |

**Why Humble:** eufs_sim2 states ROS 2 Humble + Ubuntu 22.04. Humble packages do not exist for Ubuntu 24.04, hence the container.

Commands used:
| Command | Does |
|---|---|
| `ros2 pkg list` | List installed packages |
| `ros2 launch PKG FILE` | Start a launch file |
| `ros2 run PKG PROGRAM --ros-args -p name:=value` | Start one node, with a parameter |
| `ros2 topic list -t` | All topics, with types |
| `ros2 topic echo TOPIC` | Print each message |
| `ros2 topic hz TOPIC` | Measure the message rate |
| `ros2 topic pub -r 10 TOPIC TYPE "{...}"` | Publish at 10 Hz |
| `ros2 service list` | All services |
| `ros2 service call NAME TYPE "{...}"` | Send one request |

---

## 7. The shell: `source`, environment variables, `export`

### 7.1 Environment variables
Settings stored **in one terminal session**, read by programs started from it. Examples:
| Variable | Purpose |
|---|---|
| `PATH` | Folders where the shell looks for commands |
| `PYTHONPATH` | Folders where Python looks for modules |
| `LD_LIBRARY_PATH` | Folders for C/C++ shared libraries |
| `AMENT_PREFIX_PATH` | Where ROS packages are installed |
| `ROS_DISTRO` | Only a **label** (`humble`) |
| `EUFS_MASTER` | Where EUFS writes logs and runtime data |

`echo $NAME` prints one. `$NAME` means "the value of NAME".

### 7.2 `source`
`source FILE` (a bash built-in) runs the file's lines **in the current shell**, so the settings stay.
```bash
which ros2                         # nothing
source /opt/ros/humble/setup.bash  # ROS 2 itself
which ros2                         # /opt/ros/humble/bin/ros2
source /ws/install/setup.bash      # our built packages, on top ("overlay")
```
- `bash FILE` would run it in a **new** shell that exits at once, losing the settings.
- Needed in **every new terminal** (settings vanish when it closes).
- `/opt/ros/humble/setup.bash` is **ROS's own file**, not ours.

**Mistake made:** `echo $ROS_DISTRO` printed `humble` before any `source`, which looked like ROS was loaded. The base image sets it as a fixed label. **Test with `which ros2` instead.**

### 7.3 `export`
`export NAME=value` creates a variable and passes it to programs started from this shell. We used it for `EUFS_MASTER=/ws/eufs_master`.

### 7.4 Other shell items
- `mkdir -p` creates a folder and any parents, no error if it exists.
- `rm -rf` deletes a folder and everything inside, without asking. Use with care.
- `Ctrl+C` stops the running program (for ROS, a clean shutdown).
- `|` sends one command's output to another; `tee` writes it to a file too.
- Typos like `sourse` give `command not found`.

---

## 8. Building with colcon

**colcon** is ROS's build tool. It finds every package under `src/`, works out the order from `package.xml` dependencies (messages first, then libraries, then the simulator), and runs each package's own build (CMake for C++, setuptools for Python).

```bash
colcon build --symlink-install
```
- `--symlink-install`: link Python files instead of copying, so Python edits work without rebuilding.
- Output: `build/` (temporary), `install/` (finished packages + `setup.bash`), `log/` (logs).

**Reading the result:**
- `Summary: 9 packages finished` and **no `failed` line** = success.
- `had stderr output` only means warnings were printed.
- **Warning vs error:** a warning (e.g. `unused parameter 'unknown_probability'` in `map_lib/.../cone.hpp:183`) still builds. An error stops the package. We do not fix warnings in vendor code. The same warning repeated ~25 times because a header file is included by many source files.

```bash
colcon test --packages-select sim_core && colcon test-result --verbose
```
Runs our tests through ROS's test system. Result: `50 tests, 0 errors, 0 failures`. The remaining warning `Unknown config option: pythonpath` comes from our `pyproject.toml` using a pytest-7 option with pytest 6.2.5; harmless under colcon.

---

## 9. The simulator: eufs_sim2

**What it is:** a lightweight Formula Student simulator by Edinburgh University Formula Student, built on ROS 2 Humble, with its own vehicle model (no Gazebo). It replaced their older `eufs_sim` (Gazebo Classic reached end of life). Repos are public on GitLab, last updated Nov 2026.

**Why eufs_sim2 and FSDS both:**
| | FSDS | eufs_sim2 |
|---|---|---|
| Engine | Unreal Engine 4 (game graphics) | Own lightweight model |
| Runs on | Windows directly, GPU | Linux, in our container |
| Camera images | Yes | No – simulated cone detections |
| ROS 2 | Separate bridge (Humble per release notes) | Native |
| Role (ADR 0002) | Camera data, 3D demo backup | Main loop, fault tests |

**Launch output, decoded:**
| Process | Role |
|---|---|
| `robot_state_publisher` | Reads the URDF, publishes car part frames (`got segment ...`) |
| `eufs_sim2_node` | The simulator; started 8 plugins (state machine, vehicle state, wheel speed, GNSS, OSS, IMU, cone fusion, cone collision tracker); loaded FSUK 2023 trackdrive |
| `trackdrive.csv"}'-3` | A one-off `ros2 service call` that loads the track, then exits cleanly |

**`EUFS_MASTER`:** in the EUFS team's private setup it is the root of their big repo. Their code writes `$EUFS_MASTER/data/current/setup.json` and `$EUFS_MASTER/log/sim2.log`. Our public setup had no such variable → `KeyError 'EUFS_MASTER'`. We point it to `/ws/eufs_master` (git-ignored).

**What eufs_sim2 publishes (measured 2 Dec):**
| Group | Topic | Type |
|---|---|---|
| Command in | `/cmd` | `ackermann_msgs/msg/AckermannDriveStamped` (only `drive.acceleration` and `drive.steering_angle` used, from source) |
| Motion | `/imu/data` (~204 Hz measured) | `sensor_msgs/msg/Imu` |
| | `/ros_can/wheel_speeds` | `eufs_msgs/msg/WheelSpeedsStamped` |
| | `/ros_can/twist`, `/plugin/oss_plugin/oss/data` | `geometry_msgs/msg/TwistWithCovarianceStamped` |
| | `/plugin/gnss_plugin/fix` | `sensor_msgs/msg/NavSatFix` |
| Cones (simulated perception) | `/camera/cones`, `/lidar_grid/cones`, `/cones`, `/cones/lenient` | `eufs_msgs/msg/ConeWithColorProbabilityArray` |
| Truth (evaluation only) | `/ground_truth/map` | same |
| | `/odom` | `nav_msgs/msg/Odometry` – probably true pose **[UNVERIFIED]** |
| State | `/sim/ros_can/state_str`, `/sim/ros_can/state` | String, `eufs_msgs/msg/CanState` |
| Services | `/set_mission`, `/go`, `/ebs`, `/reset`, `/sensor_failure/<plugin>`, `/eufs_sim2/file` | — |

`/sensor_failure/<plugin>` services are built-in fault switches – useful for our fault scenarios.

---

## 10. Seeing it: Foxglove

- **`foxglove_bridge`** (a ROS node) offers all topics over a **WebSocket** on port 8765.
- **Foxglove** (web app, needs a free sign-in) connects to `ws://localhost:8765`.

**Question asked:** *"How did it know it is a ws file?"* It is not a file. `ws://` is the **WebSocket protocol**, like `https://`. `localhost` = this computer; `8765` = the port. Foxglove pre-fills its default, and we chose the same port. Our container folder `/ws` ("workspace") is a coincidence of names.

```
eufs_sim2 → ROS topics → foxglove_bridge (container :8765) → docker -p 8765:8765 → Windows localhost:8765 → browser
```

**Panels seen:** 3D (car model + frame labels), `/imu/data` plots (noise around 0 while standing – EUFS adds sensor noise on purpose), Map (GPS in Edinburgh, where EUFS places its track), raw message view, playback bar.

---

## 11. Driving the car

**The state machine** (from `eufs_sim2/src/state_machine.cpp`, matches FS-AI rule T12.8):
```
OFF ──set_mission──► READY ──go (only ≥ 5 s after READY)──► DRIVING ──ebs──► EMERGENCY_BRAKE
                                                          └─mission finished─► FINISHED
```
While **not** DRIVING, the simulator overwrites commands with zero. So `/cmd` does nothing until mission + Go.

```bash
ros2 topic echo /sim/ros_can/state_str                                   # watch: AMIState / ASState
ros2 service call /set_mission eufs_msgs/srv/SetMission "{mission: 4}"   # 4 = TRACK_DRIVE → READY
ros2 service call /go std_srvs/srv/Trigger                               # after 5 s → DRIVING
ros2 topic pub -r 10 /cmd ackermann_msgs/msg/AckermannDriveStamped "{drive: {acceleration: 0.5, steering_angle: 0.0}}"
ros2 service call /ebs std_srvs/srv/Trigger                              # brake at -10 m/s²
ros2 service call /reset std_srvs/srv/Trigger                            # back to OFF
```
**Result:** 417 messages ≈ 42 s at 0.5 m/s² → ~21 m/s, ~430 m straight. Foxglove drew the path as a yellow line. EBS returned `success=True`.

**Note:** `ros2 topic pub` sent `stamp = 0` (no timestamp). Our own nodes must set real timestamps (hard rule 3 in `CLAUDE.md`).

---

## 12. Mistakes we made, and the lessons

| # | Mistake | Symptom | Cause | Lesson |
|---|---|---|---|---|
| 1 | Said the FSDS bridge was ROS 1 only | — | Read only the docs page, not the repo | Check the source repo, not only docs |
| 2 | `mkdir ~/ubfalcons` in PowerShell | Windows folder | Wrong shell | Check the prompt first |
| 3 | By-hand `vcs import` without `mkdir` | `Path 'src/vendor' does not exist` | Missing step | Copying a script's step, copy all of it |
| 4 | Cloned `pybind11_conversions` default branch | `map_lib` CMake error: target not found | Default branch `1-create-a-package` is an **empty template**; real code on `master` | Look inside a repo; "default" is not "correct" |
| 5 | Trusted `$ROS_DISTRO` as proof ROS was loaded | Misleading | It is a fixed label | Test with `which ros2` |
| 6 | pip-installed newest pytest in the image | `colcon test` crash: `launch_testing` hook `path` | pytest 9 vs ROS Humble plugin written for 6.2.5 | Use the distro's packages for ROS tooling |
| 7 | All-in-one image hid a failed compile | Image built, simulator missing | Output piped through `tail` hid the error | Use `pipefail`; check packages after building |
| 8 | Did not know `EUFS_MASTER` was needed | `KeyError 'EUFS_MASTER'` | Variable only set in EUFS's private setup | Grep the source for `getenv` / `os.environ` |
| 9 | Told the user a restart was not needed after the WSL update | Ubuntu install RPC error | A pending restart | Follow "restart required" messages |
| 10 | Two AI sessions edited the same folder | Overlapping work | No coordination | One session edits at a time; write to the journal |

---

## 13. All questions asked, with short answers

| Question | Short answer | Section |
|---|---|---|
| Does Docker on Windows need WSL 2? | Yes, on Windows Home it is the only backend | 3, 4 |
| How does Docker run with no Ubuntu? | It brings its own `docker-desktop` distro on the WSL kernel | 3.1 |
| Is a container slower than Ubuntu? | About the same; the real trap is files on `/mnt/c` | 3.5 |
| Do I need another Ubuntu inside Docker? | No; containers share the kernel and bring their own files | 3.1, 4.2 |
| Isn't Humble the only option? | Humble is safest; Jazzy possible with newer FSDS code | 6 |
| Will a clean laptop show the Linux folder after installing Docker? | Yes (tested) | 3.2 |
| Why is the Linux folder not on C:? | It is a view; data is on C: in AppData | 3.2 |
| What is the barebones model for? | A separate fast test tool, not in the main loop | ADR 0003 |
| Can EUFS run on Windows? | Not natively; in a Linux container, viewed in Foxglove | 9 |
| What is Ubuntu for, if Docker runs without it? | Fast disk, Linux terminal, git; Docker integration | 3.5 |
| GitHub vs GitLab vs git clone vs Docker? | Tool vs two hosting sites vs download vs container system | 5 |
| Why get vendors with git, not inside Docker? | Dev pattern: tools in image, code on disk | 4.5 |
| Is a Dockerfile like an `.sh` file? | Yes, plus a fixed base, saved layers and caching | 4.3 |
| What does Docker do as UI vs scripts? | Both control one engine | 4.1 |
| What is in the toolbox? | Ubuntu 22.04, ROS 2 Humble, compilers, EUFS libs | 4.4 |
| What does entering the container do? | Runs a shell inside it, with its tools, on the shared files | 4.6 |
| What does `source` do? | Loads settings into this terminal | 7.2 |
| When did we download ROS? | With the base image `ros:humble` | 4.3 |
| What does the build output mean? | 9 packages finished; warnings only | 8 |
| How did Foxglove know `ws`? | WebSocket protocol, default port | 10 |
| How is the chat moved to WSL? | Copied transcript + memory + handover note | `docs/progress/handover-2026-12-02.md` |

---

## 14. Command reference: the full run, by hand

**Once per machine** (Windows + Ubuntu): Docker Desktop, WSL integration, `.wslconfig`, project in `~/ubfalcons` – see `docs/guides/setup-eufs-sim2.md`.

**Once per image change** (Ubuntu, in `~/ubfalcons/sim`):
```bash
docker build --build-arg USE_CN_MIRROR=1 -f docker/dev/Dockerfile -t ubf/ros-humble-dev:latest .
```

**Once per workspace** (Ubuntu): clone the 8 repos into `sim/src/vendor` (section 5; `pybind11_conversions` with `--branch master`).

**Each session:**
```bash
# Ubuntu: start the container (skip if docker ps shows ubf-dev)
docker run -d --name ubf-dev -p 8765:8765 --user $(id -u):$(id -g) -v ~/ubfalcons/sim:/ws -w /ws ubf/ros-humble-dev:latest

# Every new terminal inside the container
docker exec -it ubf-dev bash
source /opt/ros/humble/setup.bash
export EUFS_MASTER=/ws/eufs_master && mkdir -p $EUFS_MASTER

# After code changes
colcon build --symlink-install
source install/setup.bash
colcon test --packages-select sim_core && colcon test-result --verbose

# Terminal 1: world        Terminal 2: viewer bridge
ros2 launch eufs_sim2 eufs_sim2.launch.py
ros2 run foxglove_bridge foxglove_bridge --ros-args -p port:=8765
# Windows: Foxglove → ws://localhost:8765 → 3D panel

# Terminal 3: drive (section 11)
```
**Stop:** Ctrl+C in each terminal; `docker rm -f ubf-dev` (files stay).

The script `sim/scripts/dev.sh` wraps these commands. It is the second option, for later.

---

## 15. Daily use and maintenance

The setup works. This section covers what happens **around** it: restarts, updates, disk space, teammates, and debugging. All commands run in **Ubuntu** (`hus96@shc`) unless marked "container".

### 15.1 After a laptop restart
**What happens:** Windows stops WSL, so Docker's engine stops and the container `ubf-dev` **stops**. It is **not deleted**. Its settings (name, ports, mount) are kept. Our container has `restart=no` (checked), so it does not start by itself.

**Steps:**
1. Start **Docker Desktop** (Start menu). Wait for **Engine running**.
2. Open VS Code in WSL (`cd ~/ubfalcons && code .`), or an Ubuntu terminal.
3. Start the existing container:
   ```bash
   docker ps -a                 # ubf-dev shows "Exited"
   docker start ubf-dev         # start it again, same settings
   docker ps                    # now "Up"
   ```
4. Every terminal inside needs `source` again (section 7.2).

**`start` vs `run`:**
| Command | Does | Use when |
|---|---|---|
| `docker run ...` | **Creates** a new container from an image, then starts it | First time, or after `docker rm` |
| `docker start NAME` | Starts an **existing**, stopped container | After a restart |
| `docker stop NAME` | Stops it, keeps it | Free RAM, keep settings |

If you type `docker run --name ubf-dev ...` while `ubf-dev` exists, Docker refuses: `Conflict. The container name "/ubf-dev" is already in use`. Use `docker start`, or remove the old one first.

**Optional:** `docker update --restart unless-stopped ubf-dev` makes it start whenever Docker starts. We left it off on purpose, so nothing runs in the background without you knowing.

### 15.2 Recreating the container (to use a rebuilt image)
**Why:** a container keeps the image it was **created** from. After we rebuilt `ubf/ros-humble-dev` (pytest fix), the running `ubf-dev` still uses the **old** image. I checked: its image ID is `6ca0712a…`, while the tag now points to `795d7907…`.

**Steps:**
```bash
docker rm -f ubf-dev
docker run -d --name ubf-dev -p 8765:8765 --user $(id -u):$(id -g) \
  -e EUFS_MASTER=/ws/eufs_master \
  -v ~/ubfalcons/sim:/ws -w /ws ubf/ros-humble-dev:latest
```
- `\` at a line end continues the command on the next line.
- **Kept:** everything in `~/ubfalcons/sim` (source, `build/`, `install/`), because it lives on your disk.
- **Lost:** anything changed **inside** the container only, e.g. the manual `pip3 uninstall pytest`. The new image no longer needs it.
- No rebuild of our code is needed: `install/` is still on disk.

**Check:** `docker exec ubf-dev python3 -c "import pytest; print(pytest.__version__)"` prints `6.2.5`.

### 15.3 Setting `EUFS_MASTER` once
**Today:** `export EUFS_MASTER=/ws/eufs_master` in every terminal before `ros2 launch`.

**Better:** pass it when the container is **created**, with `-e NAME=value` (shown in 15.2). Then every `docker exec` terminal already has it.
- `-e` sets an environment variable for the whole container.
- Create the folder once on your desk: `mkdir -p ~/ubfalcons/sim/eufs_master` (it is in `.gitignore`).
- **Check** (inside): `echo $EUFS_MASTER` prints `/ws/eufs_master` without any `export`.

**Why not `~/.bashrc` inside the container?** Because the container's home is `/tmp/home`, inside the container. It is lost when the container is recreated. `-e` is stored in the container's settings instead.

### 15.4 Disk space
**Measured on 2 Dec:**
| Item | Size | Status |
|---|---|---|
| `ubf/ros-humble-dev:latest` (new) | 3.99 GB | Keep |
| Old dev image `6ca0712a…` (untagged) | ~4 GB | Used by the running container until 15.2; then removable |
| `ubf/eufs-sim2:dev` (first all-in-one try) | 4.18 GB | **Broken** (its compile failed). Safe to delete. |
| `python:3.10-slim`, `hello-world` | 0.19 GB | Test leftovers. Safe to delete. |
| Build cache | 10.3 GB (3.6 GB reclaimable) | Speeds up rebuilds |

**Look first, then delete:**
```bash
docker system df                  # totals: images, containers, volumes, build cache
docker images                     # list images with sizes
docker images -f dangling=true    # untagged leftovers
```

**Clean up (each line is a decision):**
```bash
docker rmi ubf/eufs-sim2:dev python:3.10-slim hello-world   # remove named images
docker image prune                # remove untagged images not used by any container
docker builder prune              # remove unused build cache (next build is slower)
```
- `rmi` = remove image. Docker refuses if a container still uses it.
- `prune` asks for confirmation first.
- **Never** use `docker system prune -a --volumes` here without reading the list: it removes every image not in use right now.

**Remember:** this frees space **inside** Docker's disk file. The file on C: (`docker_data.vhdx`) keeps its size (section 4.7). To move it to D:, use Docker Desktop **Settings > Resources > Advanced > Disk image location**.

**Ubuntu's own disk:** `df -h ~` shows free space; `du -sh ~/ubfalcons/sim/*` shows what is big (`build/` and `install/` are rebuilt any time; delete them with `rm -rf build install log`).

### 15.5 Updating EUFS code
EUFS changes over time (eufs_sim2 last changed 12 Nov 2026, map_lib 1 Dec 2026).

**Steps:**
```bash
cd ~/ubfalcons/sim/src/vendor/eufs_sim2
git fetch --depth 1 origin master      # download the newest version
git log --oneline -1 FETCH_HEAD        # what is new
git reset --hard FETCH_HEAD            # switch to it (vendor code: we never edit it)
cd .. && for d in */; do echo "$d $(git -C "$d" rev-parse --short HEAD)"; done | tee ../../eufs.versions.txt
```
Then rebuild in the container: `colcon build --symlink-install`, and rerun the tests and a drive.

**Rules:**
- Update **on purpose**, one repo at a time, and record the versions. A surprise update the day before a demo can break the build.
- If an update adds a new system library, `rosdep` must install it: rebuild the **image** (the image's `rosdep install` step reads the vendor list).
- Never edit vendor code. If EUFS has a bug, note it in `docs/troubleshooting.md` and work around it in **our** code.

### 15.6 Teammates and other computers
| Teammate's machine | Works? | What to do |
|---|---|---|
| Windows + Intel/AMD | Yes | Same steps (`docs/guides/setup-eufs-sim2.md` + this file) |
| Linux + Intel/AMD | Yes | Docker Engine directly; no WSL needed |
| **Mac with Apple Silicon (M1–M4)** | **Not as is** | Our image is **amd64** (checked). ARM Macs need an **arm64** build: `docker buildx build --platform linux/arm64 ...`. `ros:humble` exists for arm64 [UNVERIFIED for every EUFS library]. Emulating amd64 works but is slow. |

**Sharing the image instead of rebuilding** (saves a long build, useful with slow networks):
```bash
docker save ubf/ros-humble-dev:latest | gzip > ros-humble-dev.tar.gz   # on your laptop
docker load < ros-humble-dev.tar.gz                                     # on the teammate's
```
A registry (GitHub Container Registry) is better later, when the team repo exists.

### 15.7 VS Code with WSL
- The **WSL** extension (Microsoft) lets VS Code on Windows edit files and run terminals **inside** Ubuntu. Bottom-left shows **WSL: Ubuntu-24.04**.
- Open: in Ubuntu, `cd ~/ubfalcons && code .`. Or VS Code: **F1 > WSL: Connect to WSL**, then **File > Open Folder** `/home/hus96/ubfalcons`.
- **Terminal panel:** **Ctrl+`** opens it; **+** adds a terminal; the list on the right shows all of them. A terminal named `docker` is running `docker exec`. Close one with the trash icon **only after** checking what runs in it (`Ctrl+C` first for the simulator and bridge).
- **Split** a terminal (icon next to the trash) to see the simulator and the state echo side by side.
- **Ports tab:** VS Code lists forwarded ports (it showed 3). Port 8765 works through Docker's `-p`, not through VS Code.

### 15.8 Debugging a container
| Question | Command |
|---|---|
| Is it running? Which ports? | `docker ps` |
| Why did it stop? | `docker ps -a` (exit code), `docker logs ubf-dev` |
| How was it created? | `docker inspect ubf-dev` (mounts, env, ports, image) |
| Who uses port 8765? | `docker ps --filter publish=8765`; in Windows PowerShell: `Get-NetTCPConnection -LocalPort 8765` |
| What runs inside? | `docker top ubf-dev` |
| How much CPU/RAM? | `docker stats` (Ctrl+C to quit) |
| A root shell inside, to fix something | `docker exec -it -u root ubf-dev bash` (changes are lost on recreate; fix the Dockerfile instead) |
| ROS sees nothing? | Inside: `which ros2` (sourced?), `ros2 node list`, `ros2 topic list` |
| Build output | `~/ubfalcons/sim/log/latest_build/<package>/stderr.log` |
| Simulator log | `~/ubfalcons/sim/eufs_master/log/sim2.log` |

**Port conflict** (`port is already allocated` on `docker run`): another container or program holds 8765. Find it with the commands above, or use another host port: `-p 8766:8765`, then connect to `ws://localhost:8766`.

### 15.9 The `D:` backup
`D:\Projects\UB Falcons AI` is the **old** copy from before the move. Nothing updates it.
- **Rename it** in Windows Explorer to `UB Falcons AI (old)`, so nobody edits it by mistake.
- After a week of working in WSL without needing it, delete it (decision for you).
- The Windows-side Claude Code chat history still lives in `C:\Users\Hus96\.claude\projects\D--Projects-UB-Falcons-AI\`.

### 15.10 The China mirror flag (`USE_CN_MIRROR`)
**What it changes** (in `sim/docker/dev/Dockerfile`, only when `--build-arg USE_CN_MIRROR=1`):
| Downloads | Default server | Mirror (Tsinghua TUNA) |
|---|---|---|
| Ubuntu packages (`apt`) | `archive.ubuntu.com` | `mirrors.tuna.tsinghua.edu.cn/ubuntu` |
| ROS 2 packages (`apt`) | `packages.ros.org` | `mirrors.tuna.tsinghua.edu.cn/ros2` |
| Python packages (`pip`) | `pypi.org` | `pypi.tuna.tsinghua.edu.cn` |

**Why:** from China, the default servers timed out (journal 2 Dec, builds 1–2). The mirror is a copy of the same packages, closer to us.
- `ARG` = a variable used only while **building**. `--build-arg NAME=value` sets it.
- **Outside China** (or for teammates abroad): leave it out (`0` is the default). The mirror may be slower there.
- The mirror has no "source" index, so the Dockerfile removes `deb-src` lines in mirror mode (that caused build 2's 404 error).
- **Not covered by the mirror:** Docker Hub (`FROM ros:humble`) and GitLab (`git clone`). If those are slow: VPN/proxy, or a Docker Hub mirror in Docker Desktop **Settings > Docker Engine** (`registry-mirrors`), which is a settings change.

---

## 16. What to learn next
1. **ROS 2 tutorials** (Humble): writing a publisher and subscriber in Python (rclpy). Our next code is exactly this: the adapter and stand-in nodes.
2. **TF and frames:** REP-103 (axes) and REP-105 (`map`, `odom`, `base_link`).
3. **Launch files** in Python: to start our whole loop with one command.
4. **rosbag2:** recording and replaying runs (`ros2 bag record`).
5. **Our design:** `docs/architecture/sim-loop.md`, `docs/interfaces.md`.

**Next task (Week 1, due 3 Dec):** adapter (EUFS topics → team topics), stand-in brain (dead reckoning, midpoint planner, pure pursuit, watchdog), then a normal run and a failure run.
