# 项目运行使用说明

这个 **Unitree 机器人 SLAM + 导航** 项目，分两部分：

| 部分 | 位置 | 作用 |
| --- | --- | --- |
| 机器人桥接 | go2_core | 里程计、点云→激光、`/cmd_vel` 转发、视频流 |
| SLAM + 导航 | slam_nav_bringup | slam_toolbox 建图 + Nav2 导航 |
| Unitree SDK | unitree_sdk | `unitree_msg` / `unitree_go2` 等消息与客户端 |

## 1. 前置条件

1. **ROS 2 Humble**（本机已装在 humble）。
2. **CycloneDDS** 作为 RMW（宇树要求），PC 端需安装 `ros-humble-rmw-cyclonedds-cpp`；`unitree_sdk/cyclonedds_ws/download.sh` 是自行编译用的脚本。
3. **PC 与 Go2 网络连通**（机器人 `192.168.123.x` 网段），并让 DDS 走对应网卡。
4. **机器人端已运行宇树官方 ROS2 bridge**：`/sportmodestate`、`/utlidar/cloud_deskewed` 等话题是由机器人端发布的，本仓库不含这个 bridge，只负责订阅。

## 2. 编译

```bash
cd ~/slam_nav_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

> 现在 src 下没有重复包名，直接全量构建即可；如果只想构建某一部分：
> ```bash
> colcon build --symlink-install --packages-up-to go2_core
> colcon build --symlink-install --packages-up-to slam_nav_bringup
> ```

## 3. 设置 DDS 环境

每个新终端都需要（或用 `.bashrc` 固化）：

```bash
source setup.bash
source ~/slam_nav_ws/install/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
# 按你的网卡设置（视频节点里用的是 enx00e04c680a0a，按实际修改）
export CYCLONEDDS_URI="<CycloneDDS>...</CycloneDDS>"   # 可选：指定网卡
```

## 4. 启动

### 终端 A —— 启动机器人桥接节点（里程计 / 点云 / cmd_vel / rviz）

```bash
ros2 launch go2_core go2_startup.launch.py
```

它会拉起：
- `sportmodestate_to_odom`：`/sportmodestate` → `/odom`
- `process_cloud_deskewed`：`/utlidar/cloud_deskewed` → `/go2_cloud`，并启动 `pointcloud_to_laserscan` → `/scan`
- `cmd_vel_to_go2_move`：订阅 `/cmd_vel`，转成 Go2 的 `Move/StopMove`
- `rviz2`（配置在 `go2_core/rviz/default.rviz`）

### 终端 B —— 启动 SLAM + Nav2

```bash
ros2 launch slam_nav_bringup slam_nav.launch.py
```

- slam_toolbox 异步建图（`mode: mapping`）
- Nav2 导航栈（不含 AMCL/map_server）

### 发目标

在 `rviz2` 里用 **“2D Goal Pose”** 按钮点目标，或用命令行：

```bash
ros2 topic pub /goal_pose geometry_msgs/msg/PoseStamped '{...}'
```

## 5. 可选：视频流

```bash
ros2 launch go2_core video_stream.launch.py video_enable:=true tcp_enable:=true tcp_port:=5432
```

- 默认 `video_enable=false`，按需开启。
- `video_stream_node.py` 顶部的 `GSTREAMER_STR` 里 `multicast-iface` 和 `address/port`（`230.1.1.1:1720`）需与本机实际网卡一致，否则收不到视频。
