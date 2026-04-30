import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():

    pkg_path = get_package_share_directory('autonomous_bot')
    map_file = os.path.join(pkg_path, 'maps', 'my_map.yaml')

    # 1. Gazebo + Robot
    gazebo_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(pkg_path, 'launch', 'launch_sim.launch.py')
        ])
    )

    # 2. Map Server (delayed to let Gazebo start first)
    map_server = TimerAction(
        period=8.0,
        actions=[
            Node(
                package='nav2_map_server',
                executable='map_server',
                name='map_server',
                output='screen',
                parameters=[{
                    'use_sim_time': True,
                    'yaml_filename': map_file
                }]
            )
        ]
    )

    # 3. AMCL with auto initial pose
    amcl = TimerAction(
        period=8.0,
        actions=[
            Node(
                package='nav2_amcl',
                executable='amcl',
                name='amcl',
                output='screen',
                parameters=[{
                    'use_sim_time': True,
                    'base_frame_id': 'base_footprint',
                    'odom_frame_id': 'odom',
                    'global_frame_id': 'map',
                    'scan_topic': '/scan',
                    'set_initial_pose': True,
                    'initial_pose.x': 0.0,
                    'initial_pose.y': 0.0,
                    'initial_pose.z': 0.0,
                    'initial_pose.yaw': 0.0
                }]
            )
        ]
    )

    # 4. Lifecycle manager for localization (activates map_server + amcl)
    lifecycle_localization = TimerAction(
        period=10.0,
        actions=[
            Node(
                package='nav2_lifecycle_manager',
                executable='lifecycle_manager',
                name='lifecycle_manager_localization',
                output='screen',
                parameters=[{
                    'use_sim_time': True,
                    'autostart': True,
                    'node_names': ['map_server', 'amcl']
                }]
            )
        ]
    )

    # 5. Nav2 navigation stack (planner, controller, BT, etc.)
    nav2_params = os.path.join(pkg_path, 'config', 'nav2_params.yaml')
    nav2_navigation = TimerAction(
        period=14.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource([
                    os.path.join(get_package_share_directory('nav2_bringup'),
                                 'launch', 'navigation_launch.py')
                ]),
                launch_arguments={
                    'use_sim_time': 'true',
                    'params_file': nav2_params,
                    'autostart': 'true'
                }.items()
            )
        ]
    )

    # 6. RViz
    rviz = TimerAction(
        period=18.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource([
                    os.path.join(get_package_share_directory('nav2_bringup'),
                                 'launch', 'rviz_launch.py')
                ])
            )
        ]
    )

    return LaunchDescription([
        gazebo_sim,
        map_server,
        amcl,
        lifecycle_localization,
        nav2_navigation,
        rviz
    ])