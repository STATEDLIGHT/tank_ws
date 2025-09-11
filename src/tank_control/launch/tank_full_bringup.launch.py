import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    pkg_dir = get_package_share_directory('tank_control')

    # MQTT Bridge configuration
    mqtt_params_file = os.path.join(pkg_dir, 'config', 'mqtt_bridge.yaml')

    # Path to preprocessed URDF
    processed_file = os.path.join(pkg_dir, 'urdf', 'tank_bot_processed.urdf')
    with open(processed_file, 'r') as file:
        robot_description_content = file.read()

    # 1. MQTT Bridge node
    mqtt_bridge_node = Node(
        package='mqtt_client',
        executable='mqtt_client',
        name='mqtt_bridge',
        output='screen',
        parameters=[mqtt_params_file]
    )

    # 2. Twist to JSON converter
    twist_to_json_node = Node(
        package='tank_control',
        executable='twist_to_json',
        name='twist_to_json_converter',
        output='screen'
    )

    # 3. Odometry node
    odometry_node = Node(
        package='tank_control',
        executable='odometry',
        name='wheel_encoder_odometry',
        output='screen'
    )

    # 4. Robot State Publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description_content,
            'use_sim_time': False
        }]
    )

    # 5. Joint State Publisher
    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': False
        }]
    )

    # 6. LiDAR socat bridge
    lidar_socat_process = ExecuteProcess(
        cmd=['sudo', '-E', 'bash', '-c',
             f'source {os.path.expanduser("~")}/tank_ws/install/setup.bash && ros2 run tank_control lidar_socat_bridge'],
        output='screen',
        shell=False
    )

    # 7. Include LDLidar launch file
    ldlidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ldlidar'),
                'launch',
                'ldlidar.launch.py'
            )
        ),
        launch_arguments=[
            ('serial_port', '/dev/ldlidar'),
            ('topic_name', 'scan'),
            ('lidar_frame', 'laser'),
            ('range_threshold', '0.005')
        ]
    )

    # 8. Static transform for laser frame
    laser_tf_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='laser_tf_publisher',
        arguments=['0', '0', '0.05', '0', '0', '0', 'base_link', 'laser']
    )

    return LaunchDescription([
        mqtt_bridge_node,
        twist_to_json_node,
        odometry_node,
        robot_state_publisher_node,
        joint_state_publisher_node,
        lidar_socat_process,
        ldlidar_launch,
        laser_tf_node
    ])
