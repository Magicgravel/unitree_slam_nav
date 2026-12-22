# cmd_vel_to_go2_move

订阅 `/cmd_vel`（`geometry_msgs/msg/Twist`），并将其转换为 Go2 的运动指令，
调用 `go2_sport_client.SportClient.Move()` 下发到机器人。

## 功能

- 订阅 `/cmd_vel`（默认话题，可配置）
- 非零速度：调用 `SportClient.Move(vx, vy, vyaw)`，其中
  `vx = linear.x`、`vy = linear.y`、`vyaw = angular.z`
- 零速度（低于 `zero_threshold`）：调用 `SportClient.StopMove()`
- 看门狗：超过 `cmd_vel_timeout`（默认 0.5 s）未收到 `cmd_vel` 时自动 `StopMove()`

## 编译

```bash
cd ~/slam_nav_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select unitree_go2 cmd_vel_to_go2_move
source install/setup.bash
```

## 运行

```bash
ros2 launch cmd_vel_to_go2_move cmd_vel_to_go2_move.launch.py
```

或者直接运行节点：

```bash
ros2 run cmd_vel_to_go2_move cmd_vel_to_go2_move
```

带参数示例：

```bash
ros2 run cmd_vel_to_go2_move cmd_vel_to_go2_move --ros-args \
  -p input_topic:=/cmd_vel \
  -p zero_threshold:=0.001 \
  -p stop_on_zero:=true \
  -p cmd_vel_timeout:=0.5
```

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `input_topic` | `/cmd_vel` | 输入速度话题 |
| `zero_threshold` | `0.001` | 判定为零速度的阈值 |
| `stop_on_zero` | `true` | 零速度时是否调用 `StopMove()` |
| `cmd_vel_timeout` | `0.5` | 看门狗超时（秒），`<= 0` 时禁用 |

## 话题

| 方向 | 话题 | 类型 |
| --- | --- | --- |
| 订阅 | `/cmd_vel` | `geometry_msgs/msg/Twist` |
| 发布 | `/api/sport/request` | `unitree_api/msg/Request`（由 `SportClient` 内部发布） |
