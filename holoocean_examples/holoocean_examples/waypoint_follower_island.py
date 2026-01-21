from holoocean_interfaces.msg import AgentCommand #, SensorCommand
from nav_msgs.msg import Odometry

import rclpy
from rclpy.node import Node
from rclpy.duration import Duration

import numpy as np

from visualization_msgs.msg import Marker
from std_msgs.msg import ColorRGBA
from geometry_msgs.msg import Point

class CommandExample(Node):

    def __init__(self):
        super().__init__('waypoint_follower')

        self.waypoint_publisher = self.create_publisher(AgentCommand, 'command/agent', 10)
        self.gps_subscriber = self.create_subscription(Odometry, '/holoocean/asv0/GPSSensor', self.gps_callback, 10)

        self.waypoint_threshold = 4.0  # how close in meters the vessel needs to be to consider the waypoint reached
        self.waypoint_idx = 0
        self.waypoint_locations = np.array([
            [30, 670],
            [50, 857],
            [35, 981],
            [-66,1143],
            [-101,1157],
            [-117,1156],
            [-136,1177],
            [-168, 1184],
            [-216,1173],
            [-261,1155],
            [-316,1128],
            [-371,1098],
            [-426,1065],
            [-498,1065],
            [-519,1027],
            [-591,989],
            [-639,947],
            [-707,846],
            [-743,777],
            [-709,742],
            [-685,745],
            [-673,711],
            [-627,701],
            [-602,668],
            [-591,623],
            [-561,520],
            [-736,395],
            [-760,398],
            [-940,265],
            [-1011,42],
            [-950,5],
            [-920,3],
            [-530,0],
            [-462,37],
            [-300,0]
        ])
        
        self.current_position = np.array([0.0, 0.0]) # Only tracking XY position for surface vessel

        # Simulated clock-based timing using ROS time
        self.sim_clock = self.get_clock()

        # Immediately publish the first setpoint
        self.last_publish_time = self.sim_clock.now()
        self.publish_interval = Duration(seconds=0.5)

        self.create_timer(0.1, self.timer_callback)
        
    def gps_callback(self, msg):
        self.current_position = np.array([msg.pose.pose.position.x,
                                          msg.pose.pose.position.y])
    def timer_callback(self):
        distance = np.linalg.norm(self.current_position - self.waypoint_locations[self.waypoint_idx])
        # self.get_logger().info(f"Distance to waypoint: {distance:.2f} meters")
        if np.linalg.norm(self.current_position - self.waypoint_locations[self.waypoint_idx]) < self.waypoint_threshold:
            self.waypoint_idx = (self.waypoint_idx + 1) # % len(self.waypoint_locations)
            if self.waypoint_idx >= len(self.waypoint_locations):
                self.get_logger().info("All waypoints reached. Stopping waypoint follower.")
                self.waypoint_idx = len(self.waypoint_locations) - 1
                
                # Check if we are already shutting down to avoid the RuntimeError
                if rclpy.ok():
                    # This will stop the spin and allow the script to exit
                    self.destroy_node() # Clean up the node first
                    rclpy.shutdown()
                return
            self.get_logger().info(f"Reached waypoint, moving to waypoint {self.waypoint_idx}")
        now = self.sim_clock.now()
        if now - self.last_publish_time >= self.publish_interval:
            self.publish_callback()
            self.last_publish_time = now

    def publish_callback(self):
        base_msg = AgentCommand()
        base_msg.header.stamp = self.sim_clock.now().to_msg()
        # TODO parameterize this as holoocean vehicle
        base_msg.header.frame_id = 'asv0'

        base_msg.command = self.waypoint_locations[self.waypoint_idx].tolist()
        self.waypoint_publisher.publish(base_msg)

def main(args=None):
    rclpy.init(args=args)

    command_node = CommandExample()

    rclpy.spin(command_node)

    command_node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
