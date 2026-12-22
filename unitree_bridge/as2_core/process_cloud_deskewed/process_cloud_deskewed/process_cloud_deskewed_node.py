#!/usr/bin/env python3
"""ROS 2 node that converts /utlidar/cloud_deskewed into /cloud.

The node accumulates recent deskewed point clouds in the ``odom`` frame,
filters points by height and publishes the merged cloud as a standard
``sensor_msgs/msg/PointCloud2`` message at a fixed rate.
"""

import array
from collections import deque
from typing import Optional

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
    qos_profile_sensor_data,
)
from sensor_msgs.msg import PointCloud2, PointField

from process_cloud_deskewed.pointcloud_utils import (
    PointCloudLayout,
    build_layout,
    field_signature,
    filter_points,
)


class ProcessCloudDeskewedNode(Node):
    """Accumulate and republish the Go2 deskewed point cloud."""

    def __init__(self):
        super().__init__('process_cloud_deskewed')

        self.declare_parameter('input_topic', '/utlidar/cloud_deskewed')
        self.declare_parameter('output_topic', '/cloud')
        self.declare_parameter('frame_id', 'odom')
        self.declare_parameter('max_clouds', 30)
        self.declare_parameter('publish_rate', 50.0)
        self.declare_parameter('min_height', 0.2)
        self.declare_parameter('max_height', 1.0)

        self.input_topic = self.get_parameter('input_topic').value
        self.output_topic = self.get_parameter('output_topic').value
        self.frame_id = self.get_parameter('frame_id').value
        self.max_clouds = max(1, int(self.get_parameter('max_clouds').value))
        publish_rate = float(self.get_parameter('publish_rate').value)
        if publish_rate <= 0.0:
            self.get_logger().warning(
                'publish_rate must be > 0, falling back to 50.0 Hz')
            publish_rate = 50.0
        self.publish_rate = publish_rate
        self.min_height = float(self.get_parameter('min_height').value)
        self.max_height = float(self.get_parameter('max_height').value)
        if self.min_height > self.max_height:
            self.get_logger().warning(
                'min_height ({}) > max_height ({}) for topic {}; '
                'no points will pass the height filter'.format(
                    self.min_height, self.max_height, self.output_topic))

        self._frames = deque()
        self._total_points = 0
        self._layout: Optional[PointCloudLayout] = None
        self._merged_data = None
        self._output_fields = None
        self._output_msg: Optional[PointCloud2] = None
        self._received_count = 0
        self._warned_no_data = False

        publisher_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=5,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.publisher = self.create_publisher(
            PointCloud2, self.output_topic, publisher_qos)
        self.subscription = self.create_subscription(
            PointCloud2,
            self.input_topic,
            self._cloud_callback,
            qos_profile_sensor_data,
        )
        self.timer = self.create_timer(
            1.0 / self.publish_rate, self._publish_timer_callback)

        self.get_logger().info(
            'process_cloud_deskewed started: {} -> {} (frame_id={}, max_clouds={}, '
            'publish_rate={:.1f} Hz, height=[{}, {}])'.format(
                self.input_topic, self.output_topic, self.frame_id,
                self.max_clouds, self.publish_rate,
                self.min_height, self.max_height))

    def _reset_layout(self, layout: PointCloudLayout):
        self._layout = layout
        self._frames.clear()
        self._total_points = 0
        self._merged_data = None
        self._output_msg = None
        self._output_fields = [
            PointField(
                name=name,
                offset=offset,
                datatype=datatype,
                count=count,
            )
            for name, offset, datatype, count in layout.fields
        ]

    def _cloud_callback(self, msg: PointCloud2):
        if self._layout is None or self._layout.signature != field_signature(msg):
            layout = build_layout(msg)
            if layout is None:
                self.get_logger().warning(
                    'Unsupported point cloud layout on {}: missing or '
                    'invalid x/y/z fields'.format(self.input_topic),
                    throttle_duration_sec=5.0)
                return
            if self._layout is not None:
                self.get_logger().warning(
                    'Point cloud layout changed on {}; clearing '
                    'accumulation buffer'.format(self.input_topic))
            self._reset_layout(layout)

        filtered_bytes, point_count = filter_points(
            msg, self._layout, self.min_height, self.max_height)

        self._frames.append((filtered_bytes, point_count))
        self._total_points += point_count
        while len(self._frames) > self.max_clouds:
            _, removed_count = self._frames.popleft()
            self._total_points -= removed_count

        merged = array.array('B')
        for frame_bytes, _ in self._frames:
            merged.frombytes(frame_bytes)
        self._merged_data = merged
        self._update_output_msg()

        self._received_count += 1
        if self._received_count == 1:
            self.get_logger().info(
                'Received first cloud from {} (input width={}, height={}, '
                'frame_id="{}"); publishing on {}'.format(
                    self.input_topic, msg.width, msg.height,
                    msg.header.frame_id, self.output_topic))

    def _update_output_msg(self):
        if self._layout is None or self._merged_data is None:
            self._output_msg = None
            return

        cloud = PointCloud2()
        cloud.header.frame_id = self.frame_id
        cloud.height = 1
        cloud.width = self._total_points
        cloud.fields = self._output_fields
        cloud.is_bigendian = self._layout.is_bigendian
        cloud.point_step = self._layout.point_step
        cloud.row_step = self._layout.point_step * self._total_points
        cloud.data = self._merged_data
        cloud.is_dense = False
        self._output_msg = cloud

    def _publish_timer_callback(self):
        if self._output_msg is None or self._total_points <= 0:
            self.get_logger().warning(
                'Waiting for valid point cloud data on {}'.format(
                    self.input_topic),
                throttle_duration_sec=5.0)
            return

        self._output_msg.header.stamp = self.get_clock().now().to_msg()
        self.publisher.publish(self._output_msg)


def main(args=None):
    """Entry point for the trans_cloud node."""
    rclpy.init(args=args)
    node = ProcessCloudDeskewedNode()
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
