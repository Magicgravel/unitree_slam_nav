#!/usr/bin/env python3
"""ROS 2 node that converts /sportmodestate into a standard /odom topic.

The node subscribes to a ``unitree_go/msg/SportModeState`` topic (default
``/sportmodestate``) and republishes the robot pose and twist carried by that
message as a standard ``nav_msgs/msg/Odometry`` message on ``/odom``.
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)
from builtin_interfaces.msg import Time
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from tf2_ros import TransformBroadcaster
from unitree_go.msg import SportModeState

from sportmodestate_to_odom.odom_utils import sport_mode_state_to_odom

_DEFAULT_POSE_COVARIANCE = [0.01, 0.01, 0.01, 0.1, 0.1, 0.1]
_DEFAULT_TWIST_COVARIANCE = [0.05, 0.05, 0.05, 0.1, 0.1, 0.1]


class SportmodestateToOdomNode(Node):
    """Subscribe to /sportmodestate and publish /odom."""

    def __init__(self):
        super().__init__('sportmodestate_to_odom')

        self.declare_parameter('input_topic', '/sportmodestate')
        self.declare_parameter('output_topic', '/odom')
        self.declare_parameter('frame_id', 'odom')
        self.declare_parameter('child_frame_id', 'base_link')
        self.declare_parameter('use_msg_stamp', False)
        self.declare_parameter('publish_tf', True)
        self.declare_parameter('odom_reliability', 'reliable')
        self.declare_parameter(
            'pose_covariance_diagonal', _DEFAULT_POSE_COVARIANCE)
        self.declare_parameter(
            'twist_covariance_diagonal', _DEFAULT_TWIST_COVARIANCE)

        self.input_topic = self.get_parameter('input_topic').value
        self.output_topic = self.get_parameter('output_topic').value
        self.frame_id = self.get_parameter('frame_id').value
        self.child_frame_id = self.get_parameter('child_frame_id').value
        self.use_msg_stamp = self.get_parameter(
            'use_msg_stamp').get_parameter_value().bool_value
        self.publish_tf = self.get_parameter(
            'publish_tf').get_parameter_value().bool_value
        self.odom_reliability = self._read_output_reliability(
            self.get_parameter('odom_reliability').value)
        self.pose_covariance_diagonal = self._read_covariance(
            'pose_covariance_diagonal', _DEFAULT_POSE_COVARIANCE)
        self.twist_covariance_diagonal = self._read_covariance(
            'twist_covariance_diagonal', _DEFAULT_TWIST_COVARIANCE)

        publisher_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=self.odom_reliability,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.publisher = self.create_publisher(
            Odometry,
            self.output_topic,
            5,
            # publisher_qos,
        )

        # The Unitree bridge publishes /sportmodestate with RELIABLE QoS,
        # so the subscription must be RELIABLE to receive it.
        subscriber_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.subscription = self.create_subscription(
            SportModeState,
            self.input_topic,
            self._state_callback,
            5,
            # subscriber_qos,
        )

        self.tf_broadcaster = (
            TransformBroadcaster(self) if self.publish_tf else None)

        self._received_count = 0

        self.get_logger().info(
            'sportmodestate_to_odom started: {} -> {} (frame_id={}, '
            'child_frame_id={}, use_msg_stamp={}, publish_tf={}, '
            'odom_reliability={})'.format(
                self.input_topic, self.output_topic, self.frame_id,
                self.child_frame_id, self.use_msg_stamp, self.publish_tf,
                self._reliability_name(self.odom_reliability)))

    def _read_output_reliability(self, value):
        if not isinstance(value, str):
            self.get_logger().warning(
                'odom_reliability must be a string, got {}; falling back to '
                'reliable'.format(type(value).__name__))
            return ReliabilityPolicy.RELIABLE
        normalized = value.strip().lower()
        if normalized == 'reliable':
            return ReliabilityPolicy.RELIABLE
        if normalized in ('best_effort', 'besteffort'):
            return ReliabilityPolicy.BEST_EFFORT
        self.get_logger().warning(
            'Unsupported odom_reliability "{}"; expected "reliable" or '
            '"best_effort". Falling back to reliable'.format(value))
        return ReliabilityPolicy.RELIABLE

    def _reliability_name(self, reliability):
        if reliability == ReliabilityPolicy.RELIABLE:
            return 'reliable'
        if reliability == ReliabilityPolicy.BEST_EFFORT:
            return 'best_effort'
        return str(reliability)

    def _read_covariance(self, name, default):
        """Read and validate a 6-value covariance diagonal parameter."""
        raw = self.get_parameter(name).value
        try:
            values = [float(v) for v in raw]
        except (TypeError, ValueError):
            self.get_logger().warning(
                '{} must be a list of numbers, falling back to '
                '{}'.format(name, default))
            return default
        if len(values) != 6:
            self.get_logger().warning(
                '{} must have exactly 6 values, got {}; falling back to '
                '{}'.format(name, len(values), default))
            return default
        return values

    def _state_callback(self, msg: SportModeState):
        if self.use_msg_stamp:
            stamp = Time(sec=int(msg.stamp.sec), nanosec=int(msg.stamp.nanosec))
        else:
            stamp = self.get_clock().now().to_msg()

        odom = sport_mode_state_to_odom(
            msg,
            frame_id=self.frame_id,
            child_frame_id=self.child_frame_id,
            stamp=stamp,
            pose_covariance_diagonal=self.pose_covariance_diagonal,
            twist_covariance_diagonal=self.twist_covariance_diagonal,
        )
        self.publisher.publish(odom)
        if self.publish_tf:
            self._broadcast_odom_tf(odom, stamp)

        self._received_count += 1
        if self._received_count == 1:
            self.get_logger().info(
                'Received first SportModeState on {}; publishing odom on '
                '{}'.format(self.input_topic, self.output_topic))

    def _broadcast_odom_tf(self, odom, stamp):
        """Broadcast the odom -> child_frame transform."""
        tf = TransformStamped()
        tf.header.stamp = stamp
        tf.header.frame_id = self.frame_id
        tf.child_frame_id = self.child_frame_id
        tf.transform.translation.x = odom.pose.pose.position.x
        tf.transform.translation.y = odom.pose.pose.position.y
        tf.transform.translation.z = odom.pose.pose.position.z
        tf.transform.rotation = odom.pose.pose.orientation
        self.tf_broadcaster.sendTransform(tf)


def main(args=None):
    """Entry point for the sportmodestate_to_odom node."""
    rclpy.init(args=args)
    node = SportmodestateToOdomNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
