
# Experimental Environment Proof of Concept

This repository contains proof-of-concept scripts for a digital twin based experimental environment.

## Current contents

### scripts/simple_robot_arm_poc.py
A ROS2 Python proof of concept that sends a simple joint trajectory to the simulated robot arm.

### gui/
Small GUI experiments for the future dashboard of the experimental environment.

## Project goal

The goal is to explore how user-defined system variables can be manipulated and tested in simulation before changes are applied to a physical production system.

## Running the robot arm proof of concept

First start the simulation in one terminal:

source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch crx10ial_bringup simulation.launch.py

Then run the proof-of-concept script in another terminal:

cd ~/ros2_ws/src/experimental_environment_poc
./run_robot_poc.sh

The action name used by the script can be checked with:

ros2 action list | grep follow_joint_trajectory
