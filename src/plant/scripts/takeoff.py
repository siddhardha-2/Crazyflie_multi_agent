#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist
from std_msgs.msg import Bool


class TakeoffNode(Node):

    def __init__(self):

        super().__init__('takeoff_node')

        # Velocity publisher
        self.cmd_pub = self.create_publisher(
            Twist,
            '/cf0/cmd_vel',
            10
        )

        # Motor enable publisher
        self.enable_pub = self.create_publisher(
            Bool,
            '/cf0/enable',
            10
        )

        # Timer
        self.timer = self.create_timer(
            0.1,
            self.timer_callback
        )

        self.start_time = self.get_clock().now()

    def timer_callback(self):

        elapsed = (
            self.get_clock().now() - self.start_time
        ).nanoseconds / 1e9

        msg = Twist()

        # -------------------------
        # ENABLE MOTORS
        # -------------------------
        enable_msg = Bool()

        # Keep motors enabled during flight
        if elapsed < 40.0:
            enable_msg.data = True
        else:
            enable_msg.data = False

        self.enable_pub.publish(enable_msg)

        # -------------------------
        # TAKEOFF
        # -------------------------
        if elapsed < 5.0:
            msg.linear.z = 0.05

        # -------------------------
        # FORWARD
        # -------------------------
        elif elapsed < 10.0:
            msg.linear.x = 0.08

        # -------------------------
        # LEFT
        # -------------------------
        elif elapsed < 15.0:
            msg.linear.y = 0.08

        # -------------------------
        # BACK
        # -------------------------
        elif elapsed < 20.0:
            msg.linear.x = -0.08

        # -------------------------
        # RIGHT
        # -------------------------
        elif elapsed < 25.0:
            msg.linear.y = -0.08

        # -------------------------
        # HOVER
        # -------------------------
        elif elapsed < 30.0:
            msg.linear.z = 0.0

        # -------------------------
        # LAND SLOWLY
        # -------------------------
        elif elapsed < 35.0:
            msg.linear.z = -0.04

        # -------------------------
        # FINAL DESCENT
        # -------------------------
        elif elapsed < 40.0:
            msg.linear.z = -0.02

        # -------------------------
        # STOP AFTER LANDING
        # -------------------------
        else:
            msg.linear.x = 0.0
            msg.linear.y = 0.0
            msg.linear.z = 0.0

        self.cmd_pub.publish(msg)


def main(args=None):

    rclpy.init(args=args)

    node = TakeoffNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()