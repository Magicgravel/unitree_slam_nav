```bash
# 编译
colcon build --packages-select slam_nav_bringup
source install/setup.bash

# 启动（假设机器人/仿真已运行，且 /tf 中 odom→base_link 已存在）
ros2 launch slam_nav_bringup slam_nav.launch.py \
  use_sim_time:=true \
  pointcloud_topic:=/你的点云话题
```