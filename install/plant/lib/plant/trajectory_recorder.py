#!/usr/bin/env python3
"""
Records drone trajectory during flight and publishes it as a nav_msgs/Path message.
Also saves trajectory data to a CSV file for later plotting.
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry, Path
from geometry_msgs.msg import PoseStamped
import csv
from pathlib import Path as PathlibPath


class TrajectoryRecorder(Node):
    def __init__(self):
        super().__init__('trajectory_recorder')
        
        # Subscribe to odometry
        self.odom_subscription = self.create_subscription(
            Odometry,
            '/cf0/odom',
            self.odom_callback,
            10
        )
        
        # Publisher for path
        self.path_publisher = self.create_publisher(
            Path,
            '/path',
            10
        )
        
        # Initialize path message
        self.path = Path()
        self.path.header.frame_id = 'odom'
        
        # Storage for trajectory data
        self.trajectory_data = []
        self.csv_file = '/tmp/drone_trajectory.csv'
        
        # CSV writer
        self.csv_file_handle = open(self.csv_file, 'w', newline='')
        self.csv_writer = csv.writer(self.csv_file_handle)
        self.csv_writer.writerow(['time_sec', 'x', 'y', 'z', 'qx', 'qy', 'qz', 'qw'])
        
        self.start_time = None
        self.get_logger().info(f'Trajectory recorder started. Data will be saved to {self.csv_file}')
    
    def odom_callback(self, msg):
        # Set start time on first callback
        if self.start_time is None:
            self.start_time = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        
        # Calculate elapsed time
        current_time = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        elapsed_time = current_time - self.start_time
        
        # Create pose stamped message
        pose = PoseStamped()
        pose.header = msg.header
        pose.pose = msg.pose.pose
        
        # Add to path
        self.path.header.stamp = msg.header.stamp
        self.path.poses.append(pose)
        
        # Publish path
        self.path_publisher.publish(self.path)
        
        # Save to CSV
        self.csv_writer.writerow([
            elapsed_time,
            msg.pose.pose.position.x,
            msg.pose.pose.position.y,
            msg.pose.pose.position.z,
            msg.pose.pose.orientation.x,
            msg.pose.pose.orientation.y,
            msg.pose.pose.orientation.z,
            msg.pose.pose.orientation.w
        ])
        self.csv_file_handle.flush()
    
    def __del__(self):
        """Close CSV file on shutdown"""
        if hasattr(self, 'csv_file_handle'):
            self.csv_file_handle.close()
            self.get_logger().info(f'Trajectory saved to {self.csv_file}')


def main(args=None):
    rclpy.init(args=args)
    node = TrajectoryRecorder()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
