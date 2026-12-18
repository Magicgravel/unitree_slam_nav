from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    input_topic_arg = DeclareLaunchArgument(
        'sport_input_topic',
        default_value='/sportmodestate',
        description='Input SportModeState topic',
    )
    output_topic_arg = DeclareLaunchArgument(
        'sport_output_topic',
        default_value='/odom',
        description='Output Odometry topic',
    )
    frame_id_arg = DeclareLaunchArgument(
        'sport_frame_id',
        default_value='odom',
        description='Frame id of the odometry header',
    )
    child_frame_id_arg = DeclareLaunchArgument(
        'sport_child_frame_id',
        default_value='base_link',
        description='Child frame id of the odometry message',
    )
    use_msg_stamp_arg = DeclareLaunchArgument(
        'sport_use_msg_stamp',
        default_value='false',
        description='Use the SportModeState stamp instead of the ROS time',
    )
    publish_tf_arg = DeclareLaunchArgument(
        'sport_publish_tf',
        default_value='true',
        description='Broadcast the odom -> child_frame transform',
    )
    odom_reliability_arg = DeclareLaunchArgument(
        'sport_odom_reliability',
        default_value='reliable',
        description='QoS reliability for /odom publisher '
                    '("reliable" or "best_effort")',
    )

    sportmodestate_to_odom_node = Node(
        package='sportmodestate_to_odom',
        executable='sportmodestate_to_odom',
        name='sportmodestate_to_odom',
        output='screen',
        parameters=[{
            'input_topic': LaunchConfiguration('sport_input_topic'),
            'output_topic': LaunchConfiguration('sport_output_topic'),
            'frame_id': LaunchConfiguration('sport_frame_id'),
            'child_frame_id': LaunchConfiguration('sport_child_frame_id'),
            'use_msg_stamp': ParameterValue(
                LaunchConfiguration('sport_use_msg_stamp'), value_type=bool),
            'publish_tf': ParameterValue(
                LaunchConfiguration('sport_publish_tf'), value_type=bool),
            'odom_reliability': LaunchConfiguration('sport_odom_reliability'),
        }],
    )

    return LaunchDescription([
        input_topic_arg,
        output_topic_arg,
        frame_id_arg,
        child_frame_id_arg,
        use_msg_stamp_arg,
        publish_tf_arg,
        odom_reliability_arg,
        sportmodestate_to_odom_node,
    ])
