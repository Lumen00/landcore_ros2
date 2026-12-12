"""
Launch file for Land_V2_Assembly in Gazebo simulation to test model and commands. 

Usage:
    ros2 launch Land_V2_Assembly_description display.launch.py
    ros2 launch Land_V2_Assembly_description display.launch.py namespace:=robot1
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node, PushRosNamespace, SetRemap
from launch_ros.parameter_descriptions import ParameterValue
from ros_gz_sim.actions import GzServer
from ros_gz_bridge.actions import RosGzBridge
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import AppendEnvironmentVariable, ExecuteProcess

def generate_launch_description():
    pkg_dir = get_package_share_directory('land_v2_description')
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')

    world_path = os.path.join(pkg_dir, 'world', 'my_world.sdf')
    bridge_config_path = os.path.join(pkg_dir, 'config', 'bridge_config.yaml')
    gz_spawn_model_launch_source = os.path.join(ros_gz_sim_share, "launch", "gz_spawn_model.launch.py")
    slam_toolbox_sim_share = get_package_share_directory('slam_toolbox')

    slam_toolbox_launch_source = os.path.join(slam_toolbox_sim_share, "launch", "online_async_launch.py")
    nav2_pkg = get_package_share_directory('nav2_bringup')
    nav2_launch_source = os.path.join(nav2_pkg, "launch", "navigation_launch.py")
    slam_params = os.path.join(pkg_dir, 'config', 'slam_config.yaml')
    nav2_params = os.path.join(pkg_dir, 'config', 'nav2params.yaml')
    bringup_dir = get_package_share_directory('nav2_bringup')
    # default_model_path = os.path.join(pkg_dir, 'urdf', 'Land_V2_Assembly.urdf.xacro')

    xacro_file = os.path.join(pkg_dir, 'urdf', 'Land_V2_Assembly.sdf')
    rviz_file = os.path.join(pkg_dir, 'rviz', 'config.rviz')
    controllers_file = os.path.join(pkg_dir, 'config', 'controllers.yaml')

    set_resource_path = AppendEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH',
        os.path.dirname(pkg_dir),   # .../install/land_v2_description/share
    )

    ns = LaunchConfiguration('namespace')
    prefix = LaunchConfiguration('prefix')

    gz_server = GzServer(
        world_sdf_file=world_path,
        container_name='ros_gz_container',
        create_own_container='True',
        use_composition='True',
    )
    ros_gz_bridge = RosGzBridge(
        bridge_name='ros_gz_bridge',
        config_file=bridge_config_path,
        container_name='ros_gz_container',
        create_own_container='False',
        use_composition='True',
    )
    spawn_entity = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_spawn_model_launch_source),
        launch_arguments={
            'world': 'my_world',
            'topic': '/robot_description',
            'entity_name': 'land',
            'z': '0.85',
        }.items(),
    )

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_toolbox_launch_source),
        launch_arguments={
            'use_sim_time': 'True',
            'slam_params_file': slam_params
        }.items()
    )

    nav2_include = GroupAction(
        actions=[
            SetRemap(src='/cmd_vel', dst='/mecanum_drive_controller/reference'),
            IncludeLaunchDescription( 
                PythonLaunchDescriptionSource(nav2_launch_source),
                launch_arguments={
                    'use_sim_time': 'True', # Must run parameter use_sim_time:=true
                    # 'slam': 'True', # Run slam node
                    'params_file': nav2_params,
                    # 'autostart': 'True'
                }.items(),
            ),
        ]
    )

    robot_localization_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[os.path.join(pkg_dir, 'config/ekf.yaml'), {'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', LaunchConfiguration('model')])}, {'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument(
            'namespace', default_value='',
            description='ROS 2 namespace for topics and nodes',
        ),
        DeclareLaunchArgument(
            'prefix', default_value='',
            description='URDF link/joint name prefix (passed to xacro)',
        ),
        DeclareLaunchArgument(name='model', default_value=xacro_file, description='Absolute path to robot model file'),
        robot_state_publisher_node,

        GroupAction([
            # PushRosNamespace(ns),
            set_resource_path,
            ExecuteProcess(cmd=['gz', 'sim', '-g'], output='screen'),
            gz_server,
            ros_gz_bridge,
            spawn_entity,
            slam_launch,
            nav2_include,
            # robot_localization_node,

            # RViz2
            Node(
                package='rviz2',
                executable='rviz2',
                name='rviz2',
                arguments=['-d', rviz_file],
                output='screen',
            ),
        ]),
    ])
