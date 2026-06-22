#!/usr/bin/env bash
set -e

# Go to the folder where this script lives
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source ROS and your workspace
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash

# Run the robot PoC script with normal ROS Python, not the GUI venv Python
cd "$SCRIPT_DIR"
/usr/bin/python3 "$SCRIPT_DIR/scripts/simple_robot_arm_poc.py"
