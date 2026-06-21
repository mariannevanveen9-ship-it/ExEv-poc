#!/usr/bin/env python3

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
    whole_seconds = int(seconds)
    nanoseconds = int((seconds - whole_seconds) * 1_000_000_000)

    duration = Duration()
    duration.sec = whole_seconds
    duration.nanosec = nanoseconds
    return duration


def degrees_to_radians(values: List[float]) -> List[float]:
    return [math.radians(value) for value in values]


class SimpleRobotArmPOC(Node):
    def __init__(self, action_name: str, joint_names: List[str]):
        super().__init__("simple_robot_arm_poc")

        self.action_name = action_name
        self.joint_names = joint_names

        self.get_logger().info("Starting simple robot arm proof of concept")
        self.get_logger().info(f"Trajectory action: {self.action_name}")
        self.get_logger().info(f"Joint names: {self.joint_names}")

        self.trajectory_client = ActionClient(
            self,
            FollowJointTrajectory,
            self.action_name
        )

    def wait_for_controller(self) -> bool:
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
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = seconds_to_duration(time_from_start)
        return point

    def send_motion(self, target_positions: List[float]):
        if len(target_positions) != len(self.joint_names):
            self.get_logger().error("Number of target positions does not match number of joints")
            return

        home_position = [0.0 for _ in self.joint_names]

        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joint_names

        goal.trajectory.points = [
            self.make_point(target_positions, 3.0),
            self.make_point(home_position, 6.0),
        ]

        goal.goal_time_tolerance = seconds_to_duration(1.0)

        self.get_logger().info("Sending movement to simulated robot arm...")

        send_goal_future = self.trajectory_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_goal_future)

        goal_handle = send_goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error("Movement was rejected by the controller")
            return

        self.get_logger().info("Movement accepted, waiting until finished...")

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        result = result_future.result().result

        if result.error_code == 0:
            self.get_logger().info("Movement completed successfully")
        else:
            self.get_logger().error(f"Movement failed with error code: {result.error_code}")
            self.get_logger().error(f"Message: {result.error_string}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--action",
        default="/joint_trajectory_controller/follow_joint_trajectory",
        help="Trajectory action name"
    )

    parser.add_argument(
        "--joints",
        nargs="+",
        default=["J1", "J2", "J3", "J4", "J5", "J6"],
        help="Joint names of the robot"
    )

    parser.add_argument(
        "--target-degrees",
        nargs="+",
        type=float,
        default=[20.0, -15.0, 20.0, 0.0, 15.0, 0.0],
        help="Target joint positions in degrees"
    )

    args = parser.parse_args()

    rclpy.init()

    node = SimpleRobotArmPOC(
        action_name=args.action,
        joint_names=args.joints
    )

    if node.wait_for_controller():
        target_radians = degrees_to_radians(args.target_degrees)
        node.send_motion(target_radians)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
