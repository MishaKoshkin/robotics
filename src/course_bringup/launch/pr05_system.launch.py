# course_bringup/launch/pr05_system.launch.py
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    namespace = LaunchConfiguration('namespace')
    record = LaunchConfiguration('record')
    reliability = LaunchConfiguration('reliability')
    bag_path = LaunchConfiguration('bag_path')

    # путь к config/qos-overrides.yaml внутри установленного пакета
    overrides = PathJoinSubstitution([
        FindPackageShare('course_bringup'),
        'config', 'qos-overrides.yaml',
    ])

    # /robot_a/sensor_pose — собирается из namespace во время запуска
    sensor_topic = PathJoinSubstitution(['/', namespace, 'sensor_pose'])

    return LaunchDescription([
        DeclareLaunchArgument('namespace', default_value='robot_a'),
        DeclareLaunchArgument('record', default_value='true'),
        DeclareLaunchArgument('reliability', default_value='reliable'),
        DeclareLaunchArgument('bag_path', default_value='/tmp/pr05_bag'),

        LogInfo(msg=['PR05 system up, namespace=', namespace,
                     ' reliability=', reliability]),

        # глобальный turtlesim, слушает /turtle1/cmd_vel
        Node(
            package='turtlesim', executable='turtlesim_node',
            name='turtlesim', output='screen'),

        # симулированный сенсор: best_effort publisher на /robot_a/sensor_pose
        Node(
            package='course_bringup', executable='pose_relay',
            name='sensor_sim', namespace=namespace,
            parameters=[{'role': 'sensor', 'rate_hz': 10.0}],
            output='screen'),

        # подписчик с настраиваемым QoS, публикует в /turtle1/cmd_vel
        Node(
            package='course_bringup', executable='pose_relay',
            name='pose_relay', namespace=namespace,
            parameters=[{'role': 'relay', 'reliability': reliability}],
            remappings=[('cmd_vel', '/turtle1/cmd_vel')],
            output='screen'),

        # запись в MCAP только одного потока — /robot_a/sensor_pose
        # --qos-profile-overrides-path заставляет recorder подписаться best_effort,
        # иначе он (default RELIABLE) не получит данные от best_effort сенсора
        ExecuteProcess(
            cmd=[
                'ros2', 'bag', 'record',
                '-s', 'mcap',
                '-o', bag_path,
                '--topics', sensor_topic,
                '--qos-profile-overrides-path', overrides,
            ],
            output='screen',
            condition=IfCondition(record),
        ),
    ])