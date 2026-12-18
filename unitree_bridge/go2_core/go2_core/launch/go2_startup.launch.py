from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    ld = LaunchDescription()

    # 获取包路径
    # go2_core_dir = get_package_share_directory('go2_core')
    # go2_navigation_dir = get_package_share_directory('go2_navigation')
    # go2_slam_dir = get_package_share_directory('go2_slam')
    # go2_perception_dir = get_package_share_directory('go2_perception')
    
    go2_core_dir = get_package_share_directory('go2_core')
    process_cloud_deskewed_dir = get_package_share_directory('process_cloud_deskewed')
    sportmodestate_to_odom_dir = get_package_share_directory('sportmodestate_to_odom')
    cmd_vel_to_go2_move_dir = get_package_share_directory('cmd_vel_to_go2_move')

    # 设置配置文件路径
    rviz_config_path = os.path.join(go2_core_dir, 'rviz', 'default.rviz')

    # # 启动视频流节点
    # video_stream_launch = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource([
    #         os.path.join(go2_core_dir, 'launch', 'video_stream.launch.py')
    #     ]),
    #     launch_arguments={
    #         'video_enable': 'true',
    #         'image_topic': '/camera/image_raw',
    #         'tcp_enable': 'true',
    #         'tcp_host': '127.0.0.1',
    #         'tcp_port': '5432',
    #         'target_fps': '30',
    #     }.items()
    # )

    # 启动点云处理节点
    pointcloud_process_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(process_cloud_deskewed_dir, 'launch', 'process_cloud_deskewed.launch.py')
        ]),
        launch_arguments={
            'enable_laserscan': 'true',
        }.items()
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

    # 启动可视化工具
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )

    # ld.add_action(video_stream_launch)
    ld.add_action(pointcloud_process_launch)
    ld.add_action(sportmodestate_to_odom_launch)
    ld.add_action(cmd_vel_to_go2_move_launch)
    ld.add_action(rviz_node)

    return ld
