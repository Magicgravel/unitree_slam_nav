#!/usr/bin/env python3
"""ROS 2 node that forwards /cmd_vel to the As2 SportClient::Move API.

The node subscribes to a ``geometry_msgs/msg/Twist`` topic (default
``/cmd_vel``) and calls ``SportClient.Move(vx, vy, vyaw)`` for every
non-zero command. When the command is zero (or no command arrives within
``cmd_vel_timeout``) it calls ``SportClient.StopMove()`` so the robot stops.
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

from unitree_as2.as2_sport_client import SportClient

from cmd_vel_to_as2_move.twist_utils import is_zero_twist


class CmdVelToAs2MoveNode(Node):
    """Subscribe to /cmd_vel and drive the AS2 via SportClient."""

    def __init__(self):
        super().__init__('cmd_vel_to_as2_move')

        self.declare_parameter('input_topic', '/cmd_vel')
        self.declare_parameter('zero_threshold', 0.001)
        self.declare_parameter('stop_on_zero', True)
        self.declare_parameter('cmd_vel_timeout', 0.5)

        self.input_topic = self.get_parameter('input_topic').value
        self.zero_threshold = float(self.get_parameter('zero_threshold').value)
        if self.zero_threshold < 0.0:
            self.get_logger().warning(
                'zero_threshold must be >= 0, falling back to 0.001')
            self.zero_threshold = 0.001
        self.stop_on_zero = bool(self.get_parameter('stop_on_zero').value)
        self.cmd_vel_timeout = float(
            self.get_parameter('cmd_vel_timeout').value)

        self.sport_client_ = SportClient(self)

        self.subscription = self.create_subscription(
            Twist, self.input_topic, self._cmd_vel_callback, 10)

        self._last_cmd_time = None
        self._stopped_by_watchdog = False
        self._watchdog_timer = None
        if self.cmd_vel_timeout > 0.0:
            self._watchdog_timer = self.create_timer(
                self.cmd_vel_timeout, self._watchdog_callback)

        self.get_logger().info(
            'cmd_vel_to_as2_move started: subscribing {} -> SportClient.Move '
            '(stop_on_zero={}, zero_threshold={}, cmd_vel_timeout={}s)'.format(
                self.input_topic, self.stop_on_zero,
                self.zero_threshold, self.cmd_vel_timeout))

    def _cmd_vel_callback(self, msg: Twist):
        vx = float(msg.linear.x)
        vy = float(msg.linear.y)
        vyaw = float(msg.angular.z)

        self._stopped_by_watchdog = False
        if self._watchdog_timer is not None:
            self._last_cmd_time = self.get_clock().now()

        if self.stop_on_zero and is_zero_twist(
                vx, vy, vyaw, self.zero_threshold):
            self.sport_client_.StopMove()
            self.get_logger().debug('Received zero cmd_vel; sent StopMove')
        else:
            self.sport_client_.Move(vx, vy, vyaw)
            self.get_logger().debug(
                'Move(vx={:.3f}, vy={:.3f}, vyaw={:.3f})'.format(
                    vx, vy, vyaw))

    def _watchdog_callback(self):
        if self._last_cmd_time is None or self._stopped_by_watchdog:
            return
        elapsed = (self.get_clock().now() - self._last_cmd_time).nanoseconds
        elapsed *= 1e-9
        if elapsed >= self.cmd_vel_timeout:
            self.sport_client_.StopMove()
            self._stopped_by_watchdog = True
            self.get_logger().warning(
                'No cmd_vel for {:.1f}s; sent StopMove'.format(elapsed),
                throttle_duration_sec=1.0)


def main(args=None):
    """Entry point for the cmd_vel_to_as2_move node."""
    rclpy.init(args=args)
    node = CmdVelToAs2MoveNode()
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
