"""Helpers for parsing, filtering and packing PointCloud2 messages."""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np
from sensor_msgs.msg import PointField

# Mapping from sensor_msgs/PointField datatype to (numpy type code, size in bytes).
_FIELD_TYPE_TO_NUMPY = {
    int(PointField.INT8): ('i1', 1),
    int(PointField.UINT8): ('u1', 1),
    int(PointField.INT16): ('i2', 2),
    int(PointField.UINT16): ('u2', 2),
    int(PointField.INT32): ('i4', 4),
    int(PointField.UINT32): ('u4', 4),
    int(PointField.FLOAT32): ('f4', 4),
    int(PointField.FLOAT64): ('f8', 8),
}


@dataclass
class PointCloudLayout:
    """Cached numpy layout description of a PointCloud2 message."""

    signature: tuple
    dtype: np.dtype
    x_field: str
    y_field: str
    z_field: str
    fields: Tuple[Tuple[str, int, int, int], ...]
    point_step: int
    is_bigendian: bool


def field_signature(msg) -> tuple:
    """Return a hashable signature of a PointCloud2 point layout."""
    return (
        int(msg.point_step),
        bool(msg.is_bigendian),
        tuple(
            (f.name, int(f.offset), int(f.datatype), int(f.count))
            for f in msg.fields
        ),
    )


def build_layout(msg) -> Optional[PointCloudLayout]:
    """Build a numpy dtype description from a PointCloud2 message.

    Returns ``None`` when the message layout is malformed or lacks the
    required ``x``/``y``/``z`` fields.
    """
    point_step = int(msg.point_step)
    if point_step <= 0 or not msg.fields:
        return None

    endian = '>' if msg.is_bigendian else '<'
    names = []
    formats = []
    offsets = []
    field_map = {}

    for index, field in enumerate(msg.fields):
        type_info = _FIELD_TYPE_TO_NUMPY.get(int(field.datatype))
        if type_info is None:
            return None
        code, size = type_info
        count = max(int(field.count), 1)
        offset = int(field.offset)
        if offset < 0 or offset + count * size > point_step:
            return None

        name = 'f{}'.format(index)
        if count == 1:
            formats.append('{}{}'.format(endian, code))
        else:
            formats.append(('{}{}'.format(endian, code), (count,)))
        names.append(name)
        offsets.append(offset)
        field_map[field.name] = name

    if not all(axis in field_map for axis in ('x', 'y', 'z')):
        return None

    try:
        dtype = np.dtype({
            'names': names,
            'formats': formats,
            'offsets': offsets,
            'itemsize': point_step,
        })
    except (TypeError, ValueError):
        return None

    fields = tuple(
        (f.name, int(f.offset), int(f.datatype), int(f.count))
        for f in msg.fields
    )
    return PointCloudLayout(
        signature=field_signature(msg),
        dtype=dtype,
        x_field=field_map['x'],
        y_field=field_map['y'],
        z_field=field_map['z'],
        fields=fields,
        point_step=point_step,
        is_bigendian=bool(msg.is_bigendian),
    )


def _as_uint8_array(data) -> np.ndarray:
    """Convert a PointCloud2 ``data`` field to a 1-D uint8 numpy array."""
    try:
        return np.frombuffer(data, dtype=np.uint8)
    except TypeError:
        return np.asarray(data, dtype=np.uint8)


def _axis_values(points: np.ndarray, field_name: str) -> np.ndarray:
    values = points[field_name]
    if values.ndim > 1:
        values = values[:, 0]
    return values


def filter_points(
    msg,
    layout: Optional[PointCloudLayout],
    min_height: Optional[float] = None,
    max_height: Optional[float] = None,
) -> Tuple[bytes, int]:
    """Filter the points of ``msg`` by height and finiteness.

    The original per-point byte layout is preserved, so extra fields such as
    ``intensity`` remain intact in the returned buffer.

    Returns a tuple of ``(packed_point_bytes, point_count)``.
    """
    if layout is None or layout.point_step <= 0 or msg.data is None:
        return b'', 0

    raw_bytes = _as_uint8_array(msg.data)
    available = raw_bytes.size // layout.point_step
    if available <= 0:
        return b'', 0

    declared = int(msg.width) * int(msg.height)
    count = min(available, declared) if declared > 0 else available
    if count <= 0:
        return b'', 0

    raw_points = raw_bytes[:count * layout.point_step].reshape(
        count, layout.point_step)
    points = np.frombuffer(raw_points, dtype=layout.dtype, count=count)

    x = _axis_values(points, layout.x_field)
    y = _axis_values(points, layout.y_field)
    z = _axis_values(points, layout.z_field)

    mask = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
    if min_height is not None:
        mask &= z >= float(min_height)
    if max_height is not None:
        mask &= z <= float(max_height)

    selected = raw_points[mask]
    return selected.tobytes(), int(selected.shape[0])
