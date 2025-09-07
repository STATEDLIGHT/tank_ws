import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    # This line finds your 'tank_control' package
    pkg_dir = get_package_share_directory('tank_control')

    # This line builds the correct path to your config file
    # It looks for 'config/mqtt_bridge.yaml' inside the package
    params_file = os.path.join(
        pkg_dir,
        'config',
        'mqtt_bridge.yaml'
    )

    # The node is then given this correct path
    mqtt_bridge_node = Node(
        package='mqtt_client',
        executable='mqtt_client',
        name='mqtt_bridge',
        output='screen',
        parameters=[params_file]
    )

    return LaunchDescription([
        mqtt_bridge_node
    ])
