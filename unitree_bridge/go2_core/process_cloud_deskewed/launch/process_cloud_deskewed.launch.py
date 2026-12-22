from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    input_topic_arg = DeclareLaunchArgument(
        'input_topic',
        default_value='/utlidar/cloud_deskewed',
        description='Input deskewed point cloud topic',
    )
    output_topic_arg = DeclareLaunchArgument(
        'output_topic',
        default_value='/go2_cloud',
        description='Output accumulated PointCloud2 topic',
    )
    frame_id_arg = DeclareLaunchArgument(
        'frame_id',
        default_value='odom',
        description='Frame id used for the output point cloud',
    )
    max_clouds_arg = DeclareLaunchArgument(
        'max_clouds',
        default_value='30',
        description='Maximum number of recent clouds to accumulate',
    )
    publish_rate_arg = DeclareLaunchArgument(
        'publish_rate',
        default_value='50.0',
        description='Output publish rate in Hz',
    )
    min_height_arg = DeclareLaunchArgument(
        'min_height',
        default_value='0.25',
        description='Minimum z value (in frame_id) to keep',
    )
    max_height_arg = DeclareLaunchArgument(
        'max_height',
        default_value='1.0',
        description='Maximum z value (in frame_id) to keep',
    )
    enable_laserscan_arg = DeclareLaunchArgument(
        'enable_laserscan',
        default_value='false',
        description='Convert the output point cloud to a LaserScan '
                    'using pointcloud_to_laserscan',
    )
    scan_topic_arg = DeclareLaunchArgument(
        'scan_topic',
        default_value='/scan',
        description='LaserScan output topic',
    )
    laserscan_frame_id_arg = DeclareLaunchArgument(
        'laserscan_frame_id',
        default_value='base_link',
        description='Target frame id for the LaserScan '
                    '(empty keeps the point cloud frame)',
    )

    process_cloud_deskewed_node = Node(
        package='process_cloud_deskewed',
        executable='process_cloud_deskewed',
        name='process_cloud_deskewed',
        output='screen',
        parameters=[{
            'input_topic': LaunchConfiguration('input_topic'),
            'output_topic': LaunchConfiguration('output_topic'),
            'frame_id': LaunchConfiguration('frame_id'),
            'max_clouds': ParameterValue(
                LaunchConfiguration('max_clouds'), value_type=int),
            'publish_rate': ParameterValue(
                LaunchConfiguration('publish_rate'), value_type=float),
            'min_height': ParameterValue(
                LaunchConfiguration('min_height'), value_type=float),
            'max_height': ParameterValue(
                LaunchConfiguration('max_height'), value_type=float),
        }],
    )

    pointcloud_to_laserscan_node = Node(
        package='pointcloud_to_laserscan',
        executable='pointcloud_to_laserscan_node',
        name='pointcloud_to_laserscan_node',
        output='screen',
        remappings=[
            ('cloud_in', LaunchConfiguration('output_topic')),
            ('scan', LaunchConfiguration('scan_topic')),
        ],
        parameters=[{
            'target_frame': LaunchConfiguration('laserscan_frame_id'),
            'transform_tolerance': 0.01,
            'min_height': -0.1,
            'max_height': 1.0,
            'angle_min': -3.14159,
            'angle_max': 3.14159,
            'angle_increment': 0.0087,
            'scan_time': 0.25,
            'range_min': 0.10,
            'range_max': 20.0,
            'use_inf': True,
            'inf_epsilon': 1.0,
        }],
        condition=IfCondition(LaunchConfiguration('enable_laserscan')),
    )

    return LaunchDescription([
        input_topic_arg,
        output_topic_arg,
        frame_id_arg,
        max_clouds_arg,
        publish_rate_arg,
        min_height_arg,
        max_height_arg,
        enable_laserscan_arg,
        scan_topic_arg,
        laserscan_frame_id_arg,
        process_cloud_deskewed_node,
        pointcloud_to_laserscan_node,
    ])
