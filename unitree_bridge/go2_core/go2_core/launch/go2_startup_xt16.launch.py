from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    ld = LaunchDescription()

    # 获取包路径
    go2_core_dir = get_package_share_directory('go2_core')
    process_lidar_points_dir = get_package_share_directory('process_lidar_points')
    sportmodestate_to_odom_dir = get_package_share_directory('sportmodestate_to_odom')
    cmd_vel_to_go2_move_dir = get_package_share_directory('cmd_vel_to_go2_move')
    slam_nav_bringup_dir = get_package_share_directory('slam_nav_bringup')

    # 设置配置文件路径
    rviz_config_path = os.path.join(go2_core_dir, 'rviz', 'default.rviz')

    # 启动点云处理节点（xt16雷达）
    pointcloud_process_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(process_lidar_points_dir, 'launch', 'process_lidar_points.launch.py')
        ]),
        launch_arguments={
            'enable_laserscan': 'true',
        }.items()
    )
    
    # 发布 base_link -> hesai_lidar
    static_transform_publisher_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_transform_publisher',
        output='screen',
        arguments=[
            '--x', '0.171', '--y', '0.0', '--z', '0.0908',
            '--roll', '0', '--pitch', '0', '--yaw', '1.5707963',
            '--frame-id', 'base_link', '--child-frame-id', 'hesai_lidar'
        ],
    )

    # 启动里程计处理节点
    sportmodestate_to_odom_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(sportmodestate_to_odom_dir, 'launch', 'sportmodestate_to_odom.launch.py')
        ])
    )
    
    # 启动速度指令转换节点
    cmd_vel_to_go2_move_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(cmd_vel_to_go2_move_dir, 'launch', 'cmd_vel_to_go2_move.launch.py')
        ])
    )
    
    # 启动 slam_nav_bringup
    slam_nav_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(slam_nav_bringup_dir, 'launch', 'slam_nav.launch.py')
        ])
    )

    # 启动可视化工具
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )

    ld.add_action(pointcloud_process_launch)
    ld.add_action(sportmodestate_to_odom_launch)
    ld.add_action(cmd_vel_to_go2_move_launch)
    ld.add_action(slam_nav_bringup_launch)
    ld.add_action(static_transform_publisher_node)
    ld.add_action(rviz_node)

    return ld
