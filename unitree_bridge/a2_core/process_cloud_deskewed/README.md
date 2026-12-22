# process_cloud_deskewed

将 Go2 的 `/utlidar/cloud_deskewed` 去畸变点云累积最近若干帧并过滤上下限后发布到 `/go2_cloud`。

## 功能

- 订阅 `/utlidar/cloud_deskewed`（`sensor_msgs/msg/PointCloud2`）
- 缓存最近 `max_clouds`（默认 30）帧点云，过滤高度范围外的点（默认 `z ∈ [0.2, 1.0]`）
- 以固定频率（默认 50 Hz）在 `/go2_cloud` 发布合并后的标准 `PointCloud2`
- 输出 `header.frame_id` 默认 `odom`，时间戳使用当前节点时间
- 支持任意合法的 PointCloud2 字段布局（保留 `intensity` 等额外字段）
- 未收到点云时不会发布空 `frame_id` 的无效点云

## 编译

```bash
cd ~/slam_nav_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select process_cloud_deskewed
source install/setup.bash
```

## 运行

```bash
ros2 launch process_cloud_deskewed process_cloud_deskewed.launch.py
```

开启点云转激光扫描（调用 `pointcloud_to_laserscan`）：

```bash
ros2 launch process_cloud_deskewed process_cloud_deskewed.launch.py \
  enable_laserscan:=true scan_topic:=/scan
```

或者直接运行节点：

```bash
ros2 run process_cloud_deskewed process_cloud_deskewed
```

带参数示例：

```bash
ros2 run process_cloud_deskewed process_cloud_deskewed --ros-args \
  -p input_topic:=/utlidar/cloud_deskewed \
  -p output_topic:=/go2_cloud \
  -p frame_id:=odom \
  -p max_clouds:=30 \
  -p publish_rate:=50.0 \
  -p min_height:=0.2 \
  -p max_height:=1.0
```

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `input_topic` | `/utlidar/cloud_deskewed` | 输入点云话题 |
| `output_topic` | `/go2_cloud` | 输出点云话题 |
| `frame_id` | `odom` | 输出点云坐标系 |
| `max_clouds` | `30` | 累积的最大帧数 |
| `publish_rate` | `50.0` | 发布频率（Hz） |
| `min_height` | `0.2` | 高度过滤下限（m） |
| `max_height` | `1.0` | 高度过滤上限（m） |
| `enable_laserscan` | `false` | 是否将输出点云转换为 `LaserScan` |
| `scan_topic` | `/scan` | `LaserScan` 输出话题 |
| `laserscan_frame_id` | `` | `LaserScan` 坐标系（为空时沿用点云坐标系） |

## 话题

| 方向 | 话题 | 类型 |
| --- | --- | --- |
| 订阅 | `/utlidar/cloud_deskewed` | `sensor_msgs/msg/PointCloud2` |
| 发布 | `/go2_cloud` | `sensor_msgs/msg/PointCloud2` |
| 发布 | `/scan`（`enable_laserscan:=true` 时） | `sensor_msgs/msg/LaserScan` |
