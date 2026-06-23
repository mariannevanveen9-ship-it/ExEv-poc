These scripts are AI generated to test how ros2 works and if/how the robot can be started from a gui. 

scripts/simple_robot_arm_poc.py
is a ROS2 Python proof of concept that sends a simple joint trajectory to the simulated robot arm.

gui/hello_gui.py
is a small GUI experiment to test controlling the robot arm from a dashboard environment.

To run the robot arm proof of concept:

First start the simulation in one terminal:

source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch crx10ial_bringup simulation.launch.py

Then in another terminal start the gui and press "start":

cd ~/ros2_ws/src/experimental_environment_poc
source ~/ros2_ws/gui_poc/venv/bin/activate
python3 gui/hello_gui.py
