#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from std_msgs.msg import String
from tf2_ros import TransformBroadcaster
import json
import math

class WheelEncoderOdometry(Node):
    def __init__(self):
        super().__init__('wheel_encoder_odometry')
        
        # Robot physical parameters (from your main.py)
        self.WHEEL_RADIUS = 0.03871  # meters
        self.WHEEL_BASE = 0.1438     # meters (track width)
        self.COUNTS_PER_WHEEL_REV = 1540
        self.DISTANCE_PER_TICK = (2.0 * math.pi * self.WHEEL_RADIUS) / self.COUNTS_PER_WHEEL_REV
        
        # Odometry state
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0
        self.last_left_ticks = None
        self.last_right_ticks = None
        self.last_time = self.get_clock().now()
        
        # Publishers
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.tf_broadcaster = TransformBroadcaster(self)
        
        # Subscriber to encoder data
        self.encoder_sub = self.create_subscription(
            String,
            '/wheel_encoders',
            self.encoder_callback,
            10
        )
        
        self.get_logger().info('Wheel Encoder Odometry node started')
        self.get_logger().info(f'Wheel radius: {self.WHEEL_RADIUS}m, Base: {self.WHEEL_BASE}m')
        self.get_logger().info(f'Distance per tick: {self.DISTANCE_PER_TICK:.6f}m')
    
    def encoder_callback(self, msg):
        """Process encoder data and update odometry"""
        try:
            # Parse JSON encoder data
            data = json.loads(msg.data)
            left_ticks = data.get('left_ticks', 0)
            right_ticks = data.get('right_ticks', 0)
            
            # Initialize on first message
            if self.last_left_ticks is None:
                self.last_left_ticks = left_ticks
                self.last_right_ticks = right_ticks
                return
            
            # Calculate tick deltas
            delta_left = left_ticks - self.last_left_ticks
            delta_right = right_ticks - self.last_right_ticks
            
            # Convert ticks to distances
            left_distance = delta_left * self.DISTANCE_PER_TICK
            right_distance = delta_right * self.DISTANCE_PER_TICK
            
            # Calculate robot motion using differential drive kinematics
            # Average distance traveled
            distance = (left_distance + right_distance) / 2.0
            
            # Change in heading
            delta_theta = (right_distance - left_distance) / self.WHEEL_BASE
            
            # Update pose using simple integration
            # For small angles, this approximation is reasonable
            if abs(delta_theta) < 0.001:
                # Straight line motion
                delta_x = distance * math.cos(self.theta)
                delta_y = distance * math.sin(self.theta)
            else:
                # Arc motion
                radius = distance / delta_theta
                delta_x = radius * (math.sin(self.theta + delta_theta) - math.sin(self.theta))
                delta_y = radius * (-math.cos(self.theta + delta_theta) + math.cos(self.theta))
            
            # Update pose
            self.x += delta_x
            self.y += delta_y
            self.theta += delta_theta
            
            # Normalize theta to [-pi, pi]
            while self.theta > math.pi:
                self.theta -= 2 * math.pi
            while self.theta < -math.pi:
                self.theta += 2 * math.pi
            
            # Calculate velocities
            current_time = self.get_clock().now()
            dt = (current_time - self.last_time).nanoseconds / 1e9
            
            if dt > 0:
                vx = distance / dt
                vth = delta_theta / dt
            else:
                vx = 0.0
                vth = 0.0
            
            # Publish odometry
            self.publish_odometry(current_time, vx, vth)
            
            # Update state for next iteration
            self.last_left_ticks = left_ticks
            self.last_right_ticks = right_ticks
            self.last_time = current_time
            
        except Exception as e:
            self.get_logger().error(f'Error processing encoder data: {e}')
    
    def publish_odometry(self, timestamp, vx, vth):
        """Publish odometry message and TF transform"""
        
        # Create quaternion from theta
        # For 2D navigation, we only rotate around Z axis
        qz = math.sin(self.theta / 2.0)
        qw = math.cos(self.theta / 2.0)
        
        # Publish TF transform
        transform = TransformStamped()
        transform.header.stamp = timestamp.to_msg()
        transform.header.frame_id = 'odom'
        transform.child_frame_id = 'base_link'
        transform.transform.translation.x = self.x
        transform.transform.translation.y = self.y
        transform.transform.translation.z = 0.0
        transform.transform.rotation.x = 0.0
        transform.transform.rotation.y = 0.0
        transform.transform.rotation.z = qz
        transform.transform.rotation.w = qw
        
        self.tf_broadcaster.sendTransform(transform)
        
        # Publish odometry message
        odom = Odometry()
        odom.header.stamp = timestamp.to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        
        # Set position
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0
        odom.pose.pose.orientation.x = 0.0
        odom.pose.pose.orientation.y = 0.0
        odom.pose.pose.orientation.z = qz
        odom.pose.pose.orientation.w = qw
        
        # Set velocity
        odom.twist.twist.linear.x = vx
        odom.twist.twist.linear.y = 0.0
        odom.twist.twist.angular.z = vth
        
        # Set covariance (using reasonable values for encoder odometry)
        # Position covariance
        odom.pose.covariance[0] = 0.01  # x
        odom.pose.covariance[7] = 0.01  # y
        odom.pose.covariance[35] = 0.05  # theta
        
        # Velocity covariance
        odom.twist.covariance[0] = 0.01  # vx
        odom.twist.covariance[35] = 0.05  # vth
        
        self.odom_pub.publish(odom)

def main(args=None):
    rclpy.init(args=args)
    node = WheelEncoderOdometry()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
