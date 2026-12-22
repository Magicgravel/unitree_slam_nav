"""Pure helpers for converting SportModeState into nav_msgs/Odometry."""

from builtin_interfaces.msg import Time
from geometry_msgs.msg import Quaternion
from nav_msgs.msg import Odometry

_QUATERNION_LEN = 4
_COVARIANCE_LEN = 6


def unitree_quaternion_to_ros(quaternion):
    """Convert a Unitree [w, x, y, z] quaternion to geometry_msgs/Quaternion.

    Unitree ``SportModeState.imu_state.quaternion`` stores the orientation as
    ``[w, x, y, z]`` while ROS uses ``[x, y, z, w]``.

    :param quaternion: sequence of at least 4 floats in [w, x, y, z] order
    :return: geometry_msgs/msg/Quaternion in ROS [x, y, z, w] order
    :raises ValueError: when fewer than 4 components are provided
    """
    if quaternion is None or len(quaternion) < _QUATERNION_LEN:
        raise ValueError(
            'Expected at least {} quaternion components, got {!r}'.format(
                _QUATERNION_LEN, quaternion))

    quat = Quaternion()
    quat.w = float(quaternion[0])
    quat.x = float(quaternion[1])
    quat.y = float(quaternion[2])
    quat.z = float(quaternion[3])
    return quat


def _fill_covariance(covariance, diagonal):
    """Fill the diagonal of a 6x6 covariance matrix from a 6-value list."""
    for i in range(_COVARIANCE_LEN):
        covariance[i * _COVARIANCE_LEN + i] = float(diagonal[i])
    return covariance


def sport_mode_state_to_odom(msg, frame_id='odom', child_frame_id='base_link',
                             stamp=None, pose_covariance_diagonal=None,
                             twist_covariance_diagonal=None):
    """Build an Odometry message from a unitree_go/SportModeState message.

    :param msg: ``unitree_go/msg/SportModeState`` message
    :param frame_id: odometry header frame id (default ``odom``)
    :param child_frame_id: odometry child frame id (default ``base_link``)
    :param stamp: ``builtin_interfaces/msg/Time``; when None the SportModeState
        stamp (``msg.stamp``) is copied into the header
    :param pose_covariance_diagonal: 6-value pose covariance diagonal, or None
        to leave the pose covariance at zero
    :param twist_covariance_diagonal: 6-value twist covariance diagonal, or
        None to leave the twist covariance at zero
    :return: ``nav_msgs/msg/Odometry``
    """
    odom = Odometry()
    odom.header.frame_id = frame_id
    odom.child_frame_id = child_frame_id

    if stamp is not None:
        odom.header.stamp = stamp
    else:
        odom.header.stamp = Time(
            sec=int(msg.stamp.sec), nanosec=int(msg.stamp.nanosec))

    position = msg.position
    odom.pose.pose.position.x = float(position[0])
    odom.pose.pose.position.y = float(position[1])
    odom.pose.pose.position.z = float(position[2])
    odom.pose.pose.orientation = unitree_quaternion_to_ros(
        msg.imu_state.quaternion)

    velocity = msg.velocity
    odom.twist.twist.linear.x = float(velocity[0])
    odom.twist.twist.linear.y = float(velocity[1])
    odom.twist.twist.linear.z = float(velocity[2])
    odom.twist.twist.angular.z = float(msg.yaw_speed)

    if pose_covariance_diagonal is not None:
        _fill_covariance(odom.pose.covariance, pose_covariance_diagonal)
    if twist_covariance_diagonal is not None:
        _fill_covariance(odom.twist.covariance, twist_covariance_diagonal)

    return odom
