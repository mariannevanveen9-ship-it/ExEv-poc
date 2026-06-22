#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash

cd "$SCRIPT_DIR"

/usr/bin/python3 "$SCRIPT_DIR/scripts/simple_robot_arm_poc.py" \
  --action /arm_controller/follow_joint_trajectory \
  "$@"
