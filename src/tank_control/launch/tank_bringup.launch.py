import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Get the package directory
    pkg_dir = get_package_share_directory('tank_control')
    
    # Path to the config file
    params_file = os.path.join(
        pkg_dir,
        'config',
        'mqtt_bridge.yaml'
    )
    
    # MQTT Bridge node
    mqtt_bridge_node = Node(
        package='mqtt_client',
        executable='mqtt_client',
        name='mqtt_bridge',
        output='screen',
        parameters=[params_file]
    )
    
    # Twist to JSON converter node
    twist_to_json_node = Node(
        package='tank_control',
        executable='twist_to_json',
        name='twist_to_json_converter',
        output='screen'
    )
    
    # Odometry node
    odometry_node = Node(
        package='tank_control',
        executable='odometry',
        name='wheel_encoder_odometry',
        output='screen'
    )
    
    return LaunchDescription([
        mqtt_bridge_node,
        twist_to_json_node,
        odometry_node
    ])
