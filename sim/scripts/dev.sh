#!/usr/bin/env bash
# One entry point for the dev workflow. Run from WSL (Ubuntu), anywhere inside sim/.
#   ./scripts/dev.sh help
set -euo pipefail

WS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # the sim/ folder = the workspace
IMAGE="ubf/ros-humble-dev:latest"
NAME="ubf-dev"
MIRROR="${USE_CN_MIRROR:-1}"                             # set USE_CN_MIRROR=0 outside China

running() { docker ps --format '{{.Names}}' | grep -qx "$NAME"; }

up() {
  if ! running; then
    docker rm -f "$NAME" >/dev/null 2>&1 || true
    docker run -d --name "$NAME" -p 8765:8765 \
      --user "$(id -u):$(id -g)" -v "$WS":/ws "$IMAGE" >/dev/null
    echo "container $NAME started (workspace $WS -> /ws)"
  fi
}

# Run a command inside the container with ROS sourced (and our install/ if it exists)
in_ctr() {
  local tty=""; [ -t 0 ] && tty="-it"
  docker exec $tty -w /ws "$NAME" bash -c \
    "source /opt/ros/humble/setup.bash; [ -f install/setup.bash ] && source install/setup.bash; $*"
}

cmd="${1:-help}"; shift || true
case "$cmd" in
  image)   # 1. build the tools-only image (slow, rarely)
    docker build --build-arg USE_CN_MIRROR="$MIRROR" \
      -f "$WS/docker/dev/Dockerfile" -t "$IMAGE" "$WS" ;;
  up)      # 2. start the long-running dev container
    up ;;
  import)  # 3. clone vendor repos into src/vendor and record exact commits
    up
    in_ctr "mkdir -p src/vendor && vcs import --shallow src/vendor < eufs.repos \
            && vcs export --exact src/vendor > eufs.lock.repos && echo 'locked -> eufs.lock.repos'" ;;
  pull)    # update vendor repos to the latest of their branches
    up; in_ctr "vcs pull src/vendor && vcs export --exact src/vendor > eufs.lock.repos" ;;
  build)   # 4. compile the workspace (extra args go to colcon, e.g. --packages-select sim_core)
    up; in_ctr "colcon build --symlink-install $*" ;;
  test)    # 5. run tests of our packages
    up; in_ctr "colcon test --packages-select sim_core $* && colcon test-result --verbose" ;;
  sim)     # 6. start eufs_sim2 + foxglove bridge (Foxglove: ws://localhost:8765)
    up; in_ctr "ros2 launch eufs_sim2 eufs_sim2.launch.py & \
                ros2 run foxglove_bridge foxglove_bridge --ros-args -p port:=8765 & wait" ;;
  shell)   # a shell inside the container (open as many as you like)
    up; in_ctr "exec bash" ;;
  doctor)  # check every layer of the setup
    echo "docker:     $(docker --version 2>/dev/null || echo MISSING)"
    echo "image:      $(docker images -q "$IMAGE" | grep -q . && echo ok || echo 'MISSING -> dev.sh image')"
    echo "container:  $(running && echo running || echo 'stopped -> dev.sh up')"
    echo "vendor src: $(ls "$WS/src/vendor" 2>/dev/null | wc -l) repos (expect 8)"
    echo "built:      $([ -f "$WS/install/setup.bash" ] && echo yes || echo 'no -> dev.sh build')"
    if running && [ -f "$WS/install/setup.bash" ]; then
      echo "eufs pkgs:  $(in_ctr 'ros2 pkg list' | grep -c eufs) packages named eufs*"
    fi ;;
  down)    # stop and remove the container (workspace files stay)
    docker rm -f "$NAME" ;;
  clean)   # delete build output (keeps sources)
    rm -rf "$WS/build" "$WS/install" "$WS/log" ;;
  *)
    sed -n '2,3p' "$0"; grep -E '^  [a-z]+\)' "$0" | sed 's/)//' ;;
esac
