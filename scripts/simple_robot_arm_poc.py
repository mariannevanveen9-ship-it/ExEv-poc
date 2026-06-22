#!/usr/bin/env python3

"""
Simple robot arm proof of concept.

This script sends one joint trajectory to the simulated robot arm.

Important idea:
- The GUI does not move the robot directly.
- The GUI starts run_robot_poc.sh.
- run_robot_poc.sh starts this Python script.
- This Python script sends a ROS2 FollowJointTrajectory action.

For now, the experimental variable is movement duration:
- Short duration = faster movement
- Long duration = slower movement
"""

import argparse
import math
from typing import List

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration


def seconds_to_duration(seconds: float) -> Duration:
    """
    ROS2 does not use normal Python floats for trajectory timing.
    It uses a Duration message with seconds and nanoseconds.

    Example:
    3.5 seconds becomes:
    sec = 3
    nanosec = 500000000
    """
    whole_seconds = int(seconds)
    nanoseconds = int((seconds - whole_seconds) * 1_000_000_000)

    duration = Duration()
    duration.sec = whole_seconds
    duration.nanosec = nanoseconds
    return duration


def degrees_to_radians(values: List[float]) -> List[float]:
    """
    Humans usually understand joint angles in degrees.
    ROS trajectory controllers expect joint angles in radians.
    """
    return [math.radians(value) for value in values]


class SimpleRobotArmPOC(Node):
    """
    ROS2 node that sends a trajectory to the robot arm controller.
    """

    def __init__(self, action_name: str, joint_names: List[str]):
        super().__init__("simple_robot_arm_poc")

        # Store the controller/action name and joint names.
        self.action_name = action_name
        self.joint_names = joint_names

        self.get_logger().info("Starting simple robot arm proof of concept")
        self.get_logger().info(f"Trajectory action: {self.action_name}")
        self.get_logger().info(f"Joint names: {self.joint_names}")

        # Create an action client.
        # This is the ROS2 connection to the FollowJointTrajectory controller.
        self.trajectory_client = ActionClient(
            self,
            FollowJointTrajectory,
            self.action_name,
        )

    def wait_for_controller(self) -> bool:
        """
        Wait until the robot trajectory controller is available.

        If the controller is not found, the robot cannot receive the movement.
        """
        self.get_logger().info("Waiting for robot trajectory controller...")

        controller_found = self.trajectory_client.wait_for_server(timeout_sec=10.0)

        if controller_found:
            self.get_logger().info("Controller found")
            return True

        self.get_logger().error("Controller not found")
        self.get_logger().error("Use this command to check the correct action name:")
        self.get_logger().error("ros2 action list | grep follow_joint_trajectory")
        return False

    def make_point(self, positions: List[float], time_from_start: float):
        """
        Create one point in the robot trajectory.

        positions:
            The joint angles the robot should reach.

        time_from_start:
            When the robot should reach this point.
        """
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = seconds_to_duration(time_from_start)
        return point

    def send_motion(self, target_positions: List[float], move_duration: float):
        """
        Send the actual robot movement.

        The robot moves:
        1. From the current position to the target position
        2. Then back to the home position

        move_duration controls how fast/slow this happens.
        """
        if len(target_positions) != len(self.joint_names):
            self.get_logger().error("Number of target positions does not match number of joints")
            return

        if move_duration <= 0:
            self.get_logger().error("Movement duration must be larger than 0")
            return

        # Home position: all joints at 0 radians.
        home_position = [0.0 for _ in self.joint_names]

        # Create the ROS2 trajectory goal.
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joint_names

        # The first point is the experimental target.
        # The second point returns the robot to the home position.
        #
        # Example with move_duration = 3:
        # - Reach target after 3 seconds
        # - Return home after 6 seconds
        goal.trajectory.points = [
            self.make_point(target_positions, move_duration),
            self.make_point(home_position, move_duration * 2.0),
        ]

        # Give the controller a little tolerance in timing.
        goal.goal_time_tolerance = seconds_to_duration(1.0)

        self.get_logger().info(f"Movement duration to target: {move_duration:.2f} seconds")
        self.get_logger().info("Sending movement to simulated robot arm...")

        # Send the goal to the controller.
        send_goal_future = self.trajectory_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_goal_future)

        goal_handle = send_goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error("Movement was rejected by the controller")
            return

        self.get_logger().info("Movement accepted, waiting until finished...")

        # Wait until the movement is finished.
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        result = result_future.result().result

        if result.error_code == 0:
            self.get_logger().info("Movement completed successfully")
        else:
            self.get_logger().error(f"Movement failed with error code: {result.error_code}")
            self.get_logger().error(f"Message: {result.error_string}")


def main():
    """
    Read input values, start ROS2, and run the movement.
    """

    parser = argparse.ArgumentParser()

    # The ROS2 action/controller that receives the trajectory.
    parser.add_argument(
        "--action",
        default="/arm_controller/follow_joint_trajectory",
        help="Trajectory action name",
    )

    # The joint names used by the FANUC CRX setup.
    parser.add_argument(
        "--joints",
        nargs="+",
        default=["J1", "J2", "J3", "J4", "J5", "J6"],
        help="Joint names of the robot",
    )

    # Target pose in degrees, because that is easier to understand.
    parser.add_argument(
        "--target-degrees",
        nargs="+",
        type=float,
        default=[20.0, -15.0, 20.0, 0.0, 15.0, 0.0],
        help="Target joint positions in degrees",
    )

    # This is the variable we will control from the GUI.
    parser.add_argument(
        "--move-duration",
        type=float,
        default=3.0,
        help="Time in seconds to move to the target position. Higher means slower.",
    )

    args = parser.parse_args()

    # Start ROS2 communication.
    rclpy.init()

    node = SimpleRobotArmPOC(
        action_name=args.action,
        joint_names=args.joints,
    )

    # Only send the movement if the controller exists.
    if node.wait_for_controller():
        target_radians = degrees_to_radians(args.target_degrees)
        node.send_motion(target_radians, args.move_duration)

    # Cleanly shut down the ROS2 node.
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()