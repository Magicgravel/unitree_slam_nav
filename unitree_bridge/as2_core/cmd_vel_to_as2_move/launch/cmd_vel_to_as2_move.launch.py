from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    input_topic_arg = DeclareLaunchArgument(
        'cmd_vel_input_topic',
        default_value='/cmd_vel',
        description='Input Twist topic to forward to the robot',
    )
    zero_threshold_arg = DeclareLaunchArgument(
        'cmd_vel_zero_threshold',
        default_value='0.001',
        description='Absolute bound under which a velocity counts as zero',
    )
    stop_on_zero_arg = DeclareLaunchArgument(
        'cmd_vel_stop_on_zero',
        default_value='true',
        description='Send StopMove instead of Move(0,0,0) for zero commands',
    )
    cmd_vel_timeout_arg = DeclareLaunchArgument(
        'cmd_vel_timeout_sec',
        default_value='0.5',
        description='Stop the robot after this many seconds without cmd_vel',
    )

    cmd_vel_to_as2_move_node = Node(
        package='cmd_vel_to_as2_move',
        executable='cmd_vel_to_as2_move',
        name='cmd_vel_to_as2_move',
        output='screen',
        parameters=[{
            'input_topic': LaunchConfiguration('cmd_vel_input_topic'),
            'zero_threshold': ParameterValue(
                LaunchConfiguration('cmd_vel_zero_threshold'), value_type=float),
            'stop_on_zero': ParameterValue(
                LaunchConfiguration('cmd_vel_stop_on_zero'), value_type=bool),
            'cmd_vel_timeout': ParameterValue(
                LaunchConfiguration('cmd_vel_timeout_sec'), value_type=float),
        }],
    )

    return LaunchDescription([
        input_topic_arg,
        zero_threshold_arg,
        stop_on_zero_arg,
        cmd_vel_timeout_arg,
        cmd_vel_to_as2_move_node,
    ])
