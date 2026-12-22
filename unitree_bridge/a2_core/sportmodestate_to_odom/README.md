# sportmodestate_to_odom

订阅 `/sportmodestate`（`unitree_go/msg/SportModeState`），将其中的位姿与速度
转换为标准 ROS 2 里程计消息 `nav_msgs/msg/Odometry`，并发布到 `/odom`。

## 功能

- 订阅 `/sportmodestate`（默认话题，可配置）
- 位姿：`position` → `odom.pose.pose.position`
- 姿态：`imu_state.quaternion`（Unitree 顺序 `[w, x, y, z]`）→ ROS 顺序 `[x, y, z, w]`
- 线速度：`velocity` → `odom.twist.twist.linear`
- 角速度：`yaw_speed` → `odom.twist.twist.angular.z`
- 协方差：支持通过参数配置 `pose` / `twist` 的协方差对角线

## 编译

```bash
cd ~/slam_nav_ws
source /opt/ros/humble/setup.bash
colcon build --base-paths src/unitree_bridge --packages-select unitree_go sportmodestate_to_odom
source install/setup.bash
```

## 运行

```bash
ros2 launch sportmodestate_to_odom sportmodestate_to_odom.launch.py
```

或者直接运行节点：

```bash
ros2 run sportmodestate_to_odom sportmodestate_to_odom
```

带参数示例：

```bash
ros2 run sportmodestate_to_odom sportmodestate_to_odom --ros-args \
  -p input_topic:=/sportmodestate \
  -p output_topic:=/odom \
  -p frame_id:=odom \
  -p child_frame_id:=base_link \
  -p use_msg_stamp:=false \
  -p odom_reliability:=reliable
```

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `input_topic` | `/sportmodestate` | 输入 `SportModeState` 话题 |
| `output_topic` | `/odom` | 输出 `Odometry` 话题 |
| `frame_id` | `odom` | 里程计 header 的坐标系 |
| `child_frame_id` | `base_link` | 里程计子坐标系（twist 参考系） |
| `use_msg_stamp` | `false` | `true` 时使用 `SportModeState.stamp`，否则使用 ROS 时间 |
| `odom_reliability` | `reliable` | `/odom` 发布 QoS 可靠性（`reliable` 或 `best_effort`） |
| `pose_covariance_diagonal` | `[0.01, 0.01, 0.01, 0.1, 0.1, 0.1]` | 位姿协方差对角线（6 个值） |
| `twist_covariance_diagonal` | `[0.05, 0.05, 0.05, 0.1, 0.1, 0.1]` | 速度协方差对角线（6 个值） |

## 话题

| 方向 | 话题 | 类型 |
| --- | --- | --- |
| 订阅 | `/sportmodestate` | `unitree_go/msg/SportModeState` |
| 发布 | `/odom` | `nav_msgs/msg/Odometry` |

## 测试

```bash
colcon test --base-paths src/unitree_bridge --packages-select sportmodestate_to_odom
colcon test-result --verbose
```
