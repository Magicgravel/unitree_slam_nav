import numpy as np
from sensor_msgs.msg import PointCloud2, PointField

from process_cloud_deskewed.pointcloud_utils import build_layout, filter_points


def _make_cloud(points):
    """Create a PointCloud2 with x/y/z/intensity float32 fields."""
    array = np.asarray(points, dtype='<f4')
    cloud = PointCloud2()
    cloud.header.frame_id = 'odom'
    cloud.height = 1
    cloud.width = int(array.shape[0])
    cloud.fields = [
        PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
        PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
        PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1),
        PointField(
            name='intensity', offset=12,
            datatype=PointField.FLOAT32, count=1),
    ]
    cloud.is_bigendian = False
    cloud.point_step = 16
    cloud.row_step = cloud.point_step * cloud.width
    cloud.data = array.tobytes()
    cloud.is_dense = False
    return cloud


def test_build_layout_and_height_filter():
    points = [
        [1.0, 0.0, 0.1, 10.0],
        [2.0, 0.0, 0.5, 20.0],
        [3.0, 0.0, 1.0, 30.0],
        [4.0, 0.0, 1.5, 40.0],
    ]
    cloud = _make_cloud(points)
    layout = build_layout(cloud)
    assert layout is not None

    data, count = filter_points(cloud, layout, 0.2, 1.0)
    assert count == 2
    assert len(data) == count * cloud.point_step

    result = np.frombuffer(data, dtype='<f4').reshape(count, 4)
    assert result[:, 0].tolist() == [2.0, 3.0]
    assert result[:, 3].tolist() == [20.0, 30.0]


def test_filter_drops_non_finite_points():
    points = [
        [0.0, 0.0, 0.5, 1.0],
        [np.nan, 0.0, 0.5, 2.0],
        [1.0, 0.0, np.inf, 3.0],
    ]
    cloud = _make_cloud(points)
    layout = build_layout(cloud)
    data, count = filter_points(cloud, layout, 0.2, 1.0)
    assert count == 1
    result = np.frombuffer(data, dtype='<f4').reshape(count, 4)
    assert result[0, 0] == 0.0
