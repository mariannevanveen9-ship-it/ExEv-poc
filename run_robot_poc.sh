#!/usr/bin/env bash

set -e

# Go to ROS workspace
cd ~/ros2_ws

# Load ROS2 and your workspace
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash

# Run robot arm proof of concept
python3 ~/ros2_ws/src/experimental_environment_poc/scripts/simple_robot_arm_poc.py \
  --action /arm_controller/follow_joint_trajectory
