#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json

class TwistToJsonConverter(Node):
    def __init__(self):
        super().__init__('twist_to_json_converter')
        
        # Subscribe to Twist messages
        self.twist_sub = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.twist_callback,
            10
        )
        
        # Publish JSON strings with sensor data QoS (best effort, volatile)
        self.json_pub = self.create_publisher(
            String,
            '/cmd_vel_json',
            qos_profile_sensor_data
        )
        
        self.get_logger().info('Twist to JSON converter started')
    
    def twist_callback(self, msg):
        # Convert Twist to JSON format expected by Pico
        json_data = {
            "linear": {
                "x": msg.linear.x,
                "y": msg.linear.y,
                "z": msg.linear.z
            },
            "angular": {
                "x": msg.angular.x,
                "y": msg.angular.y,
                "z": msg.angular.z
            }
        }
        
        # Create String message with JSON
        json_msg = String()
        json_msg.data = json.dumps(json_data)
        
        # Publish
        self.json_pub.publish(json_msg)
        
def main(args=None):
    rclpy.init(args=args)
    node = TwistToJsonConverter()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()