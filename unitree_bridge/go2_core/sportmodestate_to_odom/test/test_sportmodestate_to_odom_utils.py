import pytest

from builtin_interfaces.msg import Time
from unitree_go.msg import IMUState, SportModeState

from sportmodestate_to_odom.odom_utils import (
    sport_mode_state_to_odom,
    unitree_quaternion_to_ros,
)


def _make_state():
    state = SportModeState()
    state.stamp.sec = 12
    state.stamp.nanosec = 34
    state.imu_state = IMUState()
    # Unitree quaternion order is [w, x, y, z]; identity is [1, 0, 0, 0].
    state.imu_state.quaternion = [1.0, 0.0, 0.0, 0.0]
    state.position = [1.0, 2.0, 3.0]
    state.velocity = [0.1, -0.2, 0.0]
    state.yaw_speed = 0.5
    return state


def test_quaternion_conversion_reorders_to_ros():
    quat = unitree_quaternion_to_ros([0.0, 0.0, 0.7071, 0.7071])
    assert quat.w == 0.0
    assert quat.x == 0.0
    assert quat.y == 0.7071
    assert quat.z == 0.7071


def test_quaternion_rejects_short_input():
    with pytest.raises(ValueError):
        unitree_quaternion_to_ros([1.0, 0.0])


def test_odom_defaults_copy_state_fields():
    odom = sport_mode_state_to_odom(_make_state())

    assert odom.header.frame_id == 'odom'
    assert odom.child_frame_id == 'base_link'
    assert odom.header.stamp.sec == 12
    assert odom.header.stamp.nanosec == 34

    assert odom.pose.pose.position.x == pytest.approx(1.0)
    assert odom.pose.pose.position.y == pytest.approx(2.0)
    assert odom.pose.pose.position.z == pytest.approx(3.0)

    assert odom.pose.pose.orientation.w == pytest.approx(1.0)
    assert odom.pose.pose.orientation.x == pytest.approx(0.0)
    assert odom.pose.pose.orientation.y == pytest.approx(0.0)
    assert odom.pose.pose.orientation.z == pytest.approx(0.0)

    assert odom.twist.twist.linear.x == pytest.approx(0.1)
    assert odom.twist.twist.linear.y == pytest.approx(-0.2)
    assert odom.twist.twist.linear.z == pytest.approx(0.0)
    assert odom.twist.twist.angular.z == pytest.approx(0.5)


def test_odom_overrides_and_covariances():
    odom = sport_mode_state_to_odom(
        _make_state(),
        frame_id='map',
        child_frame_id='base_footprint',
        stamp=Time(sec=99, nanosec=0),
        pose_covariance_diagonal=[1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
        twist_covariance_diagonal=[7.0, 8.0, 9.0, 10.0, 11.0, 12.0],
    )

    assert odom.header.frame_id == 'map'
    assert odom.child_frame_id == 'base_footprint'
    assert odom.header.stamp.sec == 99
    assert odom.header.stamp.nanosec == 0

    assert odom.pose.covariance[0] == 1.0
    assert odom.pose.covariance[7] == 2.0
    assert odom.pose.covariance[35] == 6.0
    assert odom.twist.covariance[0] == 7.0
    assert odom.twist.covariance[7] == 8.0
    assert odom.twist.covariance[35] == 12.0


def test_odom_without_covariances_is_zero():
    odom = sport_mode_state_to_odom(_make_state())
    assert all(value == 0.0 for value in odom.pose.covariance)
    assert all(value == 0.0 for value in odom.twist.covariance)
