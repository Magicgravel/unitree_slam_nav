# 项目运行使用说明

这个 **Unitree 机器人 SLAM + 导航** 项目，分两部分：

| 部分 | 位置 | 作用 |
| --- | --- | --- |
| 机器人桥接 | go2_core | 里程计、点云→激光、`/cmd_vel` 转发、视频流 |
| SLAM + 导航 | slam_nav_bringup | slam_toolbox 建图 + Nav2 导航 |
| Unitree SDK | unitree_sdk | `unitree_msg` / `unitree_go2` 等消息与客户端 |


## 编译

```bash
cd ~/slam_nav_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

> 如果只想构建某一部分：
> ```bash
> colcon build --symlink-install --packages-up-to go2_core
> colcon build --symlink-install --packages-up-to slam_nav_bringup
> ```


## source 环境

```bash
source unitree_ros2/setup.sh
source install/setup.sh
```


## 启动

### 启动 Go2 机器狗桥接节点（里程计 / 点云 / cmd_vel / rviz）和 SLAM Nav

```bash
ros2 launch go2_core go2_startup.launch.py
```

它会拉起：
- `sportmodestate_to_odom`：`/sportmodestate` → `/odom`
- `process_cloud_deskewed`：`/utlidar/cloud_deskewed` → `/go2_cloud`，并启动 `pointcloud_to_laserscan` → `/scan`
- `cmd_vel_to_go2_move`：订阅 `/cmd_vel`，转成 Go2 的 `Move/StopMove`
- `rviz2`（配置在 `go2_core/rviz/default.rviz`）
- `slam_nav_bringup`

### 发目标

在 `rviz2` 里用 **“2D Goal Pose”** 按钮点目标，或用命令行：

```bash
ros2 topic pub /goal_pose geometry_msgs/msg/PoseStamped '{...}'
```

### 保存栅格图

```bash
mkdir -p ~/slam_nav_ws/maps
ros2 run nav2_map_server map_saver_cli -f ~/slam_nav_ws/maps/mymap
```

会生成 mymap.yaml 和 mymap.pgm 两个文件，这就是标准 Nav2 可加载的地图。