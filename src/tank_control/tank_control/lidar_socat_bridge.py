#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import subprocess
import os
import threading
import time

class LidarSocatBridge(Node):
    def __init__(self):
        super().__init__('lidar_socat_bridge')
        
        # Parameters
        self.declare_parameter('virtual_port', '/dev/ldlidar')
        self.declare_parameter('tcp_server', '192.168.50.141')
        self.declare_parameter('tcp_port', '1111')
        
        self.virtual_port = self.get_parameter('virtual_port').value
        self.tcp_server = self.get_parameter('tcp_server').value
        self.tcp_port = self.get_parameter('tcp_port').value
        
        self.socat_process = None
        self.running = True
        
        # Start socat in a separate thread
        self.socat_thread = threading.Thread(target=self.run_socat)
        self.socat_thread.daemon = True
        self.socat_thread.start()
        
        self.get_logger().info(f'LiDAR socat bridge started: {self.tcp_server}:{self.tcp_port} -> {self.virtual_port}')
        
    def run_socat(self):
        """Run socat with automatic restart on failure"""
        while self.running:
            try:
                # First check if TCP server is reachable
                self.get_logger().info(f'Checking connection to {self.tcp_server}:{self.tcp_port}...')
                
                # Try to connect with timeout
                test_cmd = ['nc', '-z', '-w', '2', self.tcp_server, self.tcp_port]
                result = subprocess.run(test_cmd, capture_output=True)
                
                if result.returncode != 0:
                    self.get_logger().warn(f'Cannot reach {self.tcp_server}:{self.tcp_port}, retrying in 5 seconds...')
                    time.sleep(5)
                    continue
                
                cmd = [
                    'socat', '-d', '-d',
                    f'pty,raw,echo=0,link={self.virtual_port},mode=0666',
                    f'tcp:{self.tcp_server}:{self.tcp_port}'
                ]
                
                self.get_logger().info(f'Starting socat: {" ".join(cmd)}')
                
                # Run socat (requires sudo, so this node needs sudo)
                self.socat_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                
                # Wait for process to complete
                self.socat_process.wait()
                
                if self.running:
                    self.get_logger().warn('Socat connection lost, reconnecting in 2 seconds...')
                    time.sleep(2)
                    
            except Exception as e:
                self.get_logger().error(f'Error running socat: {e}')
                time.sleep(2)
    
    def destroy_node(self):
        """Clean shutdown"""
        self.running = False
        if self.socat_process:
            self.socat_process.terminate()
            self.socat_process.wait()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    
    # Check if running as root (required for socat)
    if os.geteuid() != 0:
        print("ERROR: This node requires sudo/root privileges for socat")
        print("Run with: sudo -E ros2 run tank_control lidar_socat_bridge")
        return
    
    node = LidarSocatBridge()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
