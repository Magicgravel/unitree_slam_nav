import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

slam_toolbox_config = os.path.join(
    get_package_share_directory('slam_nav_bringup'),
    'config',
    'slam_toolbox_mapping.yaml',
)

nav2_config = os.path.join(
    get_package_share_directory('slam_nav_bringup'),
    'config',
    'nav2_params.yaml',
)

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    slam_params_file = LaunchConfiguration('slam_params_file', default=slam_toolbox_config)
    nav2_params_file = LaunchConfiguration('nav2_params_file', default=nav2_config)

    # 获取 Nav2 和 slam_toolbox 的 launch 目录
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    slam_toolbox_dir = get_package_share_directory('slam_toolbox')

    # 1. slam_toolbox（异步建图模式）
    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(slam_toolbox_dir, 'launch', 'online_async_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'slam_params_file': slam_params_file,
        }.items(),
    )

    # 2. Nav2 导航栈（不启动 AMCL 和 map_server）
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': nav2_params_file,
        }.items(),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time', default_value='false',
            description='Use simulation clock if true'
        ),
        DeclareLaunchArgument(
            'slam_params_file',
            default_value=slam_toolbox_config,
            description='Full path to slam_toolbox params file'
        ),
        DeclareLaunchArgument(
            'nav2_params_file',
            default_value=nav2_config,
            description='Full path to Nav2 params file'
        ),
        slam_launch,
        nav2_launch,
    ])