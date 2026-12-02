# Dev image: ROS 2 Humble + every build dependency of our workspace. NO source code inside.
# The workspace (sim/) is mounted at /ws at run time. See sim/README.md and ADR 0007.
# Build (from WSL):  ./scripts/dev.sh image
FROM ros:humble
SHELL ["/bin/bash", "-c"]
ENV DEBIAN_FRONTEND=noninteractive

# Optional China mirrors (Tsinghua TUNA). dev.sh passes USE_CN_MIRROR=1 by default.
ARG USE_CN_MIRROR=0
RUN if [ "$USE_CN_MIRROR" = "1" ]; then \
      sed -i -E 's#https?://(archive|security)\.ubuntu\.com/ubuntu#http://mirrors.tuna.tsinghua.edu.cn/ubuntu#g' /etc/apt/sources.list; \
      for f in /etc/apt/sources.list.d/*; do [ -f "$f" ] && sed -i -E \
        -e 's#https?://packages\.ros\.org/ros2/ubuntu#http://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu#g' \
        -e 's#^Types: deb deb-src#Types: deb#' -e '/^deb-src /d' "$f"; done; \
      printf '[global]\nindex-url = https://pypi.tuna.tsinghua.edu.cn/simple\n' > /etc/pip.conf; \
    fi

# Tools + known eufs_sim2 dependencies (list from the upstream eufs_sim2 Dockerfile)
RUN apt-get update && apt-get install -y --no-install-recommends \
      git unzip sudo ca-certificates python3-pip python3-rosdep python3-vcstool \
      python3-colcon-common-extensions python3-skimage \
      libignition-common3-dev libfmt-dev libgoogle-glog-dev libceres-dev libjsoncpp-dev \
      ros-humble-ackermann-msgs ros-humble-geodesy ros-humble-foxglove-bridge \
      ros-humble-xacro ros-humble-joy ros-humble-velodyne-driver \
      ros-humble-rosbag2-storage-mcap \
    && rm -rf /var/lib/apt/lists/*
# Do NOT pip-install a new pytest: ROS 2 Humble's launch_testing plugin only works with the
# Ubuntu 22.04 pytest (6.2.5, from apt). pytest 9 breaks `colcon test` (journal 2026-12-02).
RUN apt-get update && apt-get install -y --no-install-recommends python3-pytest python3-pytest-cov \
    && rm -rf /var/lib/apt/lists/*
RUN pip3 install --no-cache-dir xacro tqdm hypothesis "setuptools==68"

# Dependency layer: clone the vendor list only to read package.xml files, install what they
# need, then delete the sources. The image stays tools-only, but complete.
COPY eufs.repos /tmp/deps/eufs.repos
RUN echo 'yaml https://gitlab.com/eufs/eufs_rosdep/-/raw/master/python.yaml' \
      > /etc/ros/rosdep/sources.list.d/19-eufs.list \
    && mkdir -p /tmp/deps/src && cd /tmp/deps \
    && vcs import --shallow src < eufs.repos \
    && apt-get update && rosdep update --rosdistro humble \
    && rosdep install --from-paths src --ignore-src -r -y --rosdistro humble \
    && rm -rf /tmp/deps /var/lib/apt/lists/*

# Any user can use the rosdep cache and a writable HOME
RUN mkdir -p /tmp/home && chmod 1777 /tmp/home && cp -r /root/.ros /tmp/home/.ros 2>/dev/null; \
    chmod -R a+rwX /tmp/home
ENV HOME=/tmp/home
WORKDIR /ws
EXPOSE 8765
CMD ["sleep", "infinity"]
