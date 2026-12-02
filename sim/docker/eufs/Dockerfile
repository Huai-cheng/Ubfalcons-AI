# NOT USED (2 Dec 2026). Superseded by docker/dev/Dockerfile + src/vendor (ADR 0007).
# Kept as a base for a future CI/release image. Its image ubf/eufs-sim2:dev is broken.
# eufs_sim2 + ROS 2 Humble image for the UBFalcons simulation loop.
# Uses the public clone steps from the eufs_sim2 Getting Started guide
# (the upstream Dockerfile needs GitLab SSH keys; see docs/troubleshooting.md #13).
# Build:  docker build -t ubf/eufs-sim2:dev sim/docker/eufs
FROM ros:humble
SHELL ["/bin/bash", "-c"]
ENV DEBIAN_FRONTEND=noninteractive

# Optional China mirrors (Tsinghua TUNA). Off by default; build with --build-arg USE_CN_MIRROR=1
ARG USE_CN_MIRROR=0
RUN if [ "$USE_CN_MIRROR" = "1" ]; then \
      sed -i -E 's#https?://(archive|security)\.ubuntu\.com/ubuntu#http://mirrors.tuna.tsinghua.edu.cn/ubuntu#g' /etc/apt/sources.list; \
      for f in /etc/apt/sources.list.d/*; do [ -f "$f" ] && sed -i -E \
        -e 's#https?://packages\.ros\.org/ros2/ubuntu#http://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu#g' \
        -e 's#^Types: deb deb-src#Types: deb#' -e '/^deb-src /d' "$f"; done; \
      pip3 config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple 2>/dev/null || \
      (mkdir -p /etc && printf '[global]\nindex-url = https://pypi.tuna.tsinghua.edu.cn/simple\n' > /etc/pip.conf); \
    fi

# System and ROS dependencies (list taken from the upstream eufs_sim2 Dockerfile)
RUN apt-get update && apt-get install -y --no-install-recommends \
      git unzip sudo ca-certificates python3-pip python3-rosdep \
      python3-colcon-common-extensions python3-skimage \
      libignition-common3-dev libfmt-dev libgoogle-glog-dev libceres-dev libjsoncpp-dev \
      ros-humble-ackermann-msgs ros-humble-geodesy ros-humble-foxglove-bridge \
      ros-humble-xacro ros-humble-joy ros-humble-velodyne-driver \
      ros-humble-rosbag2-storage-mcap \
    && rm -rf /var/lib/apt/lists/*
RUN pip3 install --no-cache-dir xacro tqdm pytest-cov "setuptools==68"

# Public eufs repositories. Pin commits later (EUFS_REF) for reproducible builds.
ARG EUFS_REF=master
ENV EUFS_WS=/opt/eufs_ws
WORKDIR ${EUFS_WS}/src
RUN for r in public/eufs_sim2 public/eufs_msgs public/eufs-gmock-matchers public/eufs-logger \
             public/state_lib public/map_lib public/vehicle_models public/pybind11_conversions; do \
      git clone --depth 1 --branch ${EUFS_REF} https://gitlab.com/eufs/${r}.git || \
      git clone --depth 1 https://gitlab.com/eufs/${r}.git ; \
    done && for d in */; do echo "$d $(git -C $d rev-parse --short HEAD)"; done | tee ${EUFS_WS}/COMMITS.txt

# eufs rosdep rules + dependencies
RUN echo 'yaml https://gitlab.com/eufs/eufs_rosdep/-/raw/master/python.yaml' > /etc/ros/rosdep/sources.list.d/19-eufs.list \
    && apt-get update && rosdep update --rosdistro humble \
    && rosdep install --from-paths ${EUFS_WS}/src --ignore-src -r -y --rosdistro humble \
    && rm -rf /var/lib/apt/lists/*

# Build
WORKDIR ${EUFS_WS}
# pipefail: a failed colcon build must fail the image build (do not hide it behind `tail`)
RUN set -o pipefail && source /opt/ros/humble/setup.bash \
    && colcon build --symlink-install --event-handlers console_direct- 2>&1 | tail -n 60

RUN echo "source /opt/ros/humble/setup.bash && source ${EUFS_WS}/install/setup.bash" >> /root/.bashrc
EXPOSE 8765
CMD ["bash"]
