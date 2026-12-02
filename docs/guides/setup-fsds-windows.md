> **Scope (2 Dec 2026):** FSDS on Windows (Parts 1–5 tested). Parts 6–8 (FSDS ROS 2 bridge) are untested. For the main simulator, use `docs/guides/setup-eufs-sim2.md`. Docker/WSL steps here are superseded by that guide.

# FSDS + ROS 2 Humble on Windows 11: setup guide

**Who this is for:** anyone on the team with a Windows 11 laptop and an NVIDIA GPU. You do not need a previous setup. If you already have Docker, WSL or Ubuntu installed, Part 1 (optional) shows how to remove them first.

**Goal:** end with **three things you can see**:
1. The FSDS simulator window with a car on a track (Windows).
2. A ROS 2 container that lists FSDS topics (`/fsds/...`).
3. A steering command from ROS 2 that moves the car.

**Tested hardware (author's laptop):** Windows 11 Home (China edition), RTX 4060 Laptop 8 GB, 15.8 GB RAM, i9-13900HX.

> **Honesty note.** Marks used in this guide:
> - **[VERIFIED]** the author ran it or read it from an official source.
> - **[UNVERIFIED]** not run by the author yet. If it fails, copy the exact error and report it. That is useful evidence for the simulator report.
>
> Parts 2 and 3 are an **experiment** (see Part 2). Parts 6 to 8 (the FSDS ROS 2 bridge) are **[UNVERIFIED]**.

---

## The picture

```
Windows 11
├─ FSDS.exe  (the simulator, uses your NVIDIA GPU)   <- listens on port 41451
└─ WSL 2  (small Linux VM, one shared Linux kernel)
   ├─ Ubuntu 24.04   (your own distro: files, Git)
   ├─ docker-desktop (Docker's engine, created by Docker Desktop)
   └─ Container: Ubuntu 22.04 + ROS 2 Humble + fsds_ros2_bridge
              └── calls Windows at  host.docker.internal : 41451
```

Why: the simulator needs your GPU, so it runs on Windows. ROS 2 runs in a container, so everyone gets the same setup.

## Terms
- **WSL 2:** Windows' built-in Linux layer. It supplies the Linux kernel.
- **Distro:** one Linux system inside WSL (for example Ubuntu).
- **Docker Desktop:** a program that runs containers. On Windows it uses WSL 2.
- **Container:** a sealed box with ROS 2 and our code. You can delete it and rebuild it.
- **Port 41451:** the simulator's "phone line". The ROS 2 bridge calls it.

---

## Part 0: Before you start

- [ ] Plug in the charger.
- [ ] Free disk space: about **20 GB** on C: (Docker image 3 to 5 GB, FSDS about 2 GB unzipped, Ubuntu about 2 GB, build files). Open **File Explorer > This PC** and look at the bar under C:.
- [ ] **Virtualization must be on.** Press **Ctrl+Shift+Esc** to open Task Manager. Click **Performance > CPU**. At the bottom right, **Virtualization** must say **Enabled**. If it says **Disabled**, turn on "Intel VT-x" or "SVM" in the BIOS, then come back.
- [ ] Know how to open **admin PowerShell**. From any PowerShell, run:
  ```powershell
  Start-Process powershell -Verb RunAs
  ```
  Click **Yes**. The new window's title bar must say **Administrator**. (Or: **Start**, type `PowerShell`, right-click **Windows PowerShell**, **Run as administrator**.)

---

## Part 1 (OPTIONAL): Remove an old setup

**Skip this whole part on a clean laptop.** Use it only if Docker, Ubuntu or WSL already exist and you want a fresh start. [VERIFIED on the author's laptop]

> **Warning.** Step 1.3 deletes every file inside your Ubuntu forever. Do 1.1 first if you want a backup.

All commands run in **admin PowerShell**.

### 1.1 (Optional) Back up Ubuntu
```powershell
mkdir D:\backup -Force
wsl --export Ubuntu D:\backup\ubuntu.tar
dir D:\backup
```
Verify: `ubuntu.tar` shows a real size.

### 1.2 Uninstall Docker Desktop
```powershell
Get-Process | Where-Object { $_.Name -like "*docker*" } | Stop-Process -Force
wsl --shutdown
& "C:\Program Files\Docker\Docker\Docker Desktop Installer.exe" uninstall
```
- A UAC prompt appears. Click **Yes**.
- The log may show `UnauthorizedAccessException` lines. This is normal. The uninstaller schedules locked files for deletion at the next reboot. The log ends with `Uninstalled finished`.
- **Fallback (clicks):** **Start > Settings > Apps > Installed apps**, find **Docker Desktop**, click **...**, **Uninstall**.

### 1.3 Remove Ubuntu
```powershell
wsl -l -v
wsl --unregister Ubuntu
```
Use the exact name that `wsl -l -v` shows. A message that `docker-desktop` does not exist is fine (the uninstaller already removed it).

### 1.4 Delete leftover Docker folders
```powershell
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Docker" -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force "$env:APPDATA\Docker" -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force "C:\ProgramData\DockerDesktop" -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force "C:\Program Files\Docker" -ErrorAction SilentlyContinue
```

### 1.5 Remove WSL itself
```powershell
wsl --uninstall
```
Result on the author's laptop: the **Linux** entry disappeared from File Explorer's left sidebar. `wsl --status` now prints an error (`REGDB_E_CLASSNOTREG`). This is expected. It means WSL is not installed.

### 1.6 Restart Windows
Click **Start > Power > Restart**. Use **Restart**, not **Shut down**. Fast Startup can keep the old state after a shutdown.

### 1.7 Verify the clean state
```powershell
Test-Path "C:\Program Files\Docker"
Test-Path "C:\ProgramData\DockerDesktop"
```
Both must print `False`. In File Explorer there is no **Linux** entry in the sidebar.

**Done when:** no Docker, no WSL, no Linux sidebar entry.

---

## Part 2: Install Docker Desktop FIRST (an experiment)

We install Docker **before** any Ubuntu. This answers a question for new team members: does Docker Desktop set up WSL 2 by itself on a clean laptop? **[UNVERIFIED]**. Write down what you see (the table at the end).

### 2.1 Install
1. Open `https://www.docker.com/products/docker-desktop/`. Click **Download for Windows (AMD64)**.
2. Run **Docker Desktop Installer.exe**. Click **Yes** on the UAC prompt.
3. Choose **all users** or only yourself (the author chose all users). On Windows Home no WSL 2 / Hyper-V question appeared. **[VERIFIED]** (version 4.80.0)
4. Watch for any message about WSL, a missing feature or a restart. Write it down.
5. If it asks to restart, restart. Then start **Docker Desktop** from the Start menu.
6. Accept the terms. If it asks you to sign in, click **Skip** (wording may differ).
7. Wait until the bottom-left of the window says **Engine running** (green).

### 2.2 If Docker says WSL is missing or old
In admin PowerShell:
```powershell
wsl --install --no-distribution
wsl --update
```
Restart if asked. Start Docker Desktop again.

### 2.3 Observe and record
Open a normal PowerShell:
```powershell
wsl -l -v
docker --version
docker run --rm hello-world
```
Then look at File Explorer's left sidebar.

| Question | Your answer |
|---|---|
| Did the installer ask to install or enable WSL? | |
| Did Windows need a restart? | |
| Does `wsl -l -v` list `docker-desktop`? | |
| Does File Explorer show a **Linux** entry? | |
| Does `docker run --rm hello-world` print `Hello from Docker!`? | |

**Author's result [VERIFIED]** (Windows 11 Home China, Docker Desktop 4.80.0, WSL removed beforehand): after the install, WSL 2.6.3 was present again, `docker-desktop` was listed, the **Linux** entry returned, and `hello-world` worked. The engine showed **Engine starting** for a few minutes on first start. This was a laptop that had WSL before, so a never-used laptop may still differ.

**Done when:** `Hello from Docker!` appears, with or without a distro of your own.

### 2.4 (Optional) Move Docker's data to D:
If C: is tight, do this **now**, before you pull images:
**Settings (gear icon) > Resources > Advanced > Disk image location**. The name may differ by version. Choose `D:\DockerData`. Click **Apply & restart**.

---

## Part 3: Install Ubuntu 24.04 and set memory limits

### 3.1 Install Ubuntu
Admin PowerShell:
```powershell
wsl --update
wsl --list --online
wsl --install -d Ubuntu-24.04
```
- If the download is slow, add `--web-download`, or use a VPN or proxy.
- A window opens. When it asks **Enter new UNIX username**, type a lowercase name without spaces. Press Enter. Type a password (nothing shows). Repeat it.
- If Windows asks to restart, restart. Then run `wsl -d Ubuntu-24.04`.

### 3.2 Verify Ubuntu
Inside Ubuntu:

| Command | Expect |
|---|---|
| `lsb_release -a` | `Description: Ubuntu 24.04...` |
| `nvidia-smi` | A table with your NVIDIA GPU |
| `python3 --version` | `Python 3.12.x` |

In PowerShell: `wsl -l -v` shows `Ubuntu-24.04` with `VERSION 2`.

### 3.3 Limit WSL memory
Windows needs RAM for FSDS.
```powershell
notepad $env:USERPROFILE\.wslconfig
```
Click **Yes** to create the file. Paste:
```ini
[wsl2]
memory=6GB
processors=8
```
Click **File > Save**. Apply it:
```powershell
wsl --shutdown
wsl -d Ubuntu-24.04
```
Verify: inside Ubuntu, `free -h` shows total memory of about 5.8 GB to 6 GB.

> `networkingMode=mirrored` is left out on purpose. The container reaches Windows through `host.docker.internal`, which Docker Desktop provides. Fewer settings means fewer problems.

### 3.4 (Optional) Move Ubuntu to D:
Do this before you add files. Admin PowerShell (replace `<name>` with your username):
```powershell
wsl --shutdown
mkdir D:\WSL
wsl --export Ubuntu-24.04 D:\WSL\ubuntu-24.04.tar
wsl --unregister Ubuntu-24.04
wsl --import Ubuntu-24.04 D:\WSL\Ubuntu-24.04 D:\WSL\ubuntu-24.04.tar --version 2
wsl -d Ubuntu-24.04 -u root -- bash -c "printf '[user]\ndefault=<name>\n' >> /etc/wsl.conf"
wsl --terminate Ubuntu-24.04
```
Verify: `wsl -d Ubuntu-24.04 -- whoami` prints your username. The disk file is at `D:\WSL\Ubuntu-24.04\ext4.vhdx`.

**Done when:** Ubuntu runs, `nvidia-smi` works inside it, and `free -h` shows the limit.

---

## Part 4: Let Ubuntu use Docker

1. Open **Docker Desktop**. Click the **gear icon** to open **Settings**.
2. **General:** check that **Use the WSL 2 based engine** is on.
3. **Resources > WSL integration:** turn **on** the switch next to **Ubuntu-24.04**. Click **Apply & restart**.
4. Verify, inside Ubuntu:
   ```bash
   docker --version
   docker run --rm hello-world
   ```
   Expect `Hello from Docker!`.

This turns on the **same engine** for Ubuntu. It does not install a second Docker.

---

## Part 5: Install and run the simulator on Windows (first visible success)

### 5.1 Download
1. Open `https://github.com/FS-Driverless/Formula-Student-Driverless-Simulator/releases`.
2. Under **v2.2.0**, click **Assets** if collapsed. Click **fsds-v2.2.0-windows.zip** (about 574 MB).

### 5.2 Unzip
1. Create the folder `C:\Users\<you>\Formula-Student-Driverless-Simulator`.
   - The docs say a black screen can appear if the simulator is not under your user folder.
2. Right-click the zip, click **Extract All...**. Set the destination to that folder. Click **Extract**.
3. Open the extracted folder. Find `FSDS.exe`. (If there is one more sub-folder, open it.)

### 5.3 Add settings.json
1. Open `https://raw.githubusercontent.com/FS-Driverless/Formula-Student-Driverless-Simulator/v2.2.0/settings.json` in a browser.
2. Press **Ctrl+A**, then **Ctrl+C**.
3. Open Notepad. Press **Ctrl+V**. Click **File > Save As**. For **Save as type** pick **All files**. Name it `settings.json`. Save it in `C:\Users\<you>\Formula-Student-Driverless-Simulator\` (the **parent** folder, next to the extracted folder).
4. Verify: File Explorer shows `settings.json`, not `settings.json.txt`. Turn on **View > Show > File name extensions**.

> The container needs the **same** content later (Part 7.4).

### 5.4 Make Windows use the NVIDIA GPU
Many laptops have two GPUs. Windows may choose the weak one.
1. **Start > Settings > System > Display > Graphics**.
2. Click **Add desktop app > Browse**. Select `FSDS.exe`. Click **Add**.
3. Click **FSDS.exe > Options**. Select **High performance**. Click **Save**.
4. **Start > Settings > System > Power & battery**. Set **Power mode** to **Best performance**.

### 5.5 Run it
1. Double-click `FSDS.exe`.
2. If Windows Defender Firewall asks, tick **Private networks** and click **Allow access**. The simulator opens port 41451.
3. A 3D window opens with a car on a track. Drive with the **arrow keys**.

**Verify:**
- You see the car and cones, and the car moves with the arrow keys.
- Task Manager (**Ctrl+Shift+Esc**) > **Performance** shows the NVIDIA GPU busy.

**Black screen with buttons?** Move the folder under `C:\Users\<you>\` and retry.

**Done when:** you can drive the car. Leave FSDS open for Part 8.

---

## Part 6: Build the ROS 2 Humble container **[UNVERIFIED]**

Commands run **inside Ubuntu** (open **Start > Ubuntu 24.04**).

### 6.1 Create the Dockerfile
```bash
mkdir -p ~/fsds-docker
cd ~/fsds-docker
nano Dockerfile
```
Paste:
```dockerfile
FROM ros:humble-ros-base

RUN apt-get update && apt-get install -y --no-install-recommends \
    git git-lfs build-essential cmake sudo nano \
    python3-colcon-common-extensions python3-rosdep \
    libyaml-cpp-dev libcurl4-openssl-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /root
CMD ["bash"]
```
Save: **Ctrl+O**, **Enter**, **Ctrl+X**.

### 6.2 Build the image
```bash
docker build -t ros-humble-fsds .
docker images
```
Verify: `ros-humble-fsds` is listed.

### 6.3 Start the container
```bash
docker run -it --name humble -v fsds-home:/root ros-humble-fsds
```
- The prompt becomes `root@...:/root#`. You are **inside the container**.
- `-v fsds-home:/root` keeps your files when the container stops.
- Leave: `exit`. Return: `docker start -ai humble`.

Verify, inside the container:
```bash
cat /etc/os-release | head -2     # Ubuntu 22.04
source /opt/ros/humble/setup.bash
ros2 --help | head -3             # prints ros2 usage
```

---

## Part 7: Build the FSDS ROS 2 bridge **[UNVERIFIED]**

Inside the container. The docs say the repo **must** be in the home folder of the machine that runs the bridge (`/root` here).

### 7.1 Get the code at the matching tag
```bash
cd ~
git lfs install
git clone https://github.com/FS-Driverless/Formula-Student-Driverless-Simulator.git --recurse-submodules
cd Formula-Student-Driverless-Simulator
git checkout tags/v2.2.0
git submodule update --init --recursive
```
Verify: `ls ros2/src` shows `fs_msgs` and `fsds_ros2_bridge`.

### 7.2 Build AirSim (a library the bridge needs)
```bash
cd ~/Formula-Student-Driverless-Simulator/AirSim
./setup.sh
./build.sh
```
This may take long and may fail. The project's automatic build runs these two commands, so they should work, but they are not tested in this container.

### 7.3 Build the bridge
```bash
cd ~/Formula-Student-Driverless-Simulator/ros2
source /opt/ros/humble/setup.bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y --rosdistro humble
colcon build
```
Verify: the end says `Summary: 2 packages finished`. Then:
```bash
source install/setup.bash
ros2 pkg list | grep fsds
```
Expect `fsds_ros2_bridge`.

### 7.4 Copy the same settings.json into the container
In a **new Windows PowerShell** (not the container):
```powershell
docker cp "$env:USERPROFILE\Formula-Student-Driverless-Simulator\settings.json" humble:/root/Formula-Student-Driverless-Simulator/settings.json
```
Verify, inside the container: `head -3 ~/Formula-Student-Driverless-Simulator/settings.json` shows `"SeeDocsAt"`.

> Rule: if you change `settings.json` on Windows, copy it into the container again and restart both.

---

## Part 8: Connect ROS 2 to the simulator **[UNVERIFIED]**

1. Windows: FSDS is running (Part 5.5).
2. Container, terminal 1:
   ```bash
   cd ~/Formula-Student-Driverless-Simulator/ros2
   source /opt/ros/humble/setup.bash
   source install/setup.bash
   ros2 launch fsds_ros2_bridge fsds_ros2_bridge.launch.py host:=host.docker.internal
   ```
   (The file name comes from the repo. The exact command is inferred, not from the docs.)

   **Verify (second visible success):** no `rpc::timeout` or `getServerVersion` errors appear.
3. A second container terminal. From PowerShell:
   ```powershell
   docker exec -it humble bash
   ```
   Then:
   ```bash
   source /opt/ros/humble/setup.bash
   source ~/Formula-Student-Driverless-Simulator/ros2/install/setup.bash
   ros2 topic list
   ```
   Expect topics like `/fsds/gps`, `/fsds/imu`, `/fsds/control_command`, `/fsds/testing_only/odom`.
4. Read one value:
   ```bash
   ros2 topic echo /fsds/gps --once
   ```
5. Send a steering command (third visible success). The field names are from memory. Check first with `ros2 interface show fs_msgs/msg/ControlCommand`.
   ```bash
   ros2 topic pub -r 10 /fsds/control_command fs_msgs/msg/ControlCommand "{throttle: 0.3, steering: 0.0, brake: 0.0}"
   ```
   **Verify:** the car on the Windows screen moves forward. Press **Ctrl+C** to stop.

> Once the bridge connects, keyboard control stops working. That is expected.

**Done when:** you see topics, one sensor value, and the car moving from a ROS 2 command.

---

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| Docker installer says WSL is missing | WSL not installed | Admin PowerShell: `wsl --install --no-distribution`, then `wsl --update`, restart |
| `wsl --install` is slow or fails | Network (common in China) | Add `--web-download`, or use a VPN or proxy |
| Docker engine will not start | WSL out of date, or virtualization off | `wsl --update`, `wsl --shutdown`, start Docker. Check Part 0 virtualization. |
| `FSDS.exe` black screen with buttons | Folder not under the user folder | Move it to `C:\Users\<you>\...` |
| Bridge prints `rpc::timeout ... getServerVersion` | Port 41451 unreachable or stuck | Check FSDS is open and the firewall allowed it. Stop the bridge first, then FSDS. If still stuck, restart Windows. |
| Windows slow or freezing | WSL uses too much RAM | Lower `memory=` in `.wslconfig` (try 5GB), then `wsl --shutdown` |
| Sim freezes for 1 to 2 seconds | Laptop overheating or sensors too heavy | Charger in, power mode **Best performance**, cooling pad. In `settings.json` remove unused camera and lidar entries. Do not set `"Enabled": false` on a lidar. Remove the whole entry. |
| `AirSim/setup.sh` fails | Missing tool or old script | Copy the first error line and report it |
| `colcon build` fails on `fs_msgs` | Submodule empty | `git submodule update --init --recursive` |
| Container cannot reach Windows | Firewall or wrong host | Inside the container: `getent hosts host.docker.internal` must print an IP |

## Cleanup commands
- Stop the container: `docker stop humble`
- Delete the container (keeps files): `docker rm humble`
- Delete the container **and** its files: `docker rm humble` then `docker volume rm fsds-home`
- See Docker disk use: `docker system df`
- Free space: `docker system prune -a`

## Evidence to keep (for Notion and the 2 Dec report)
- Screenshot of FSDS with the car (Part 5.5).
- Output of `ros2 topic list` (Part 8).
- Your Part 2.3 table.
- The first error you hit, with the command that caused it.
- Time taken for each part.

## Still unverified
- Whether Part 2 behaves the same on a laptop that never had WSL.
- Whether the `v2.2.0` tag's ROS 2 bridge builds on Humble in this container.
- Whether `AirSim/setup.sh` and `build.sh` work in `ros:humble-ros-base`.
- The exact launch command and the `ControlCommand` field names.
- That `host.docker.internal` reaches the simulator through the Windows firewall.
