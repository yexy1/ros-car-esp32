# 修复说明 - 节点名称冲突问题

## 问题描述

在 Ubuntu 20.04 上运行 `roslaunch rl_navigation_pkg rl_training.launch` 时遇到错误：
```
RLException: roslaunch file contains multiple nodes named [/joint_state_publisher].
```

## 解决方案

我已经修复了这个问题。现在有两种方式启动仿真环境：

### 方式 1: 使用简化版 launch 文件（推荐）

#### 训练环境：
```bash
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_training_simple.launch
```

#### 测试环境：
```bash
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_testing_simple.launch
```

### 方式 2: 使用修复后的原版 launch 文件

我已经修复了原版 launch 文件，注释掉了可能导致冲突的节点。

#### 训练环境：
```bash
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_training.launch
```

#### 测试环境：
```bash
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_testing.launch
```

## 修改内容

### 1. 修复了节点名称冲突
- 注释掉了 `chassis_bringup` 的启动（在仿真环境中不需要）
- 注释掉了 `ydlidar_ros_driver` 的启动（在仿真环境中使用 Gazebo 插件）

### 2. 创建了简化版 launch 文件
- `rl_training_simple.launch` - 简化的训练环境
- `rl_testing_simple.launch` - 简化的测试环境

### 3. 更新了训练和测试脚本
- `train_td3.py` - 使用简化版 launch 文件
- `test_td3.py` - 使用简化版 launch 文件

## 重新编译

在 Ubuntu 系统上，需要重新编译工作空间：

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 完整运行流程

### 1. 训练

```bash
# 终端 1: 启动仿真环境
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_training_simple.launch

# 终端 2: 开始训练（等待Gazebo完全启动后再运行）
source ~/catkin_ws/devel/setup.bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 train_td3.py
```

### 2. 测试

```bash
# 终端 1: 启动仿真环境
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_testing_simple.launch

# 终端 2: 开始测试（等待Gazebo完全启动后再运行）
source ~/catkin_ws/devel/setup.bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 test_td3.py
```

**重要提示**：
- 必须先启动Gazebo仿真环境，等待完全启动后再运行训练/测试脚本
- 不要在训练/测试脚本中再次启动roscore
- 确保Gazebo中的机器人模型已经加载完成

## 注意事项

1. **仿真环境**: 在仿真环境中，Gazebo 会提供所有必要的传感器数据，不需要启动真实的硬件驱动。

2. **实车部署**: 实车部署使用 `rl_real_robot.launch`，这个文件不受此问题影响。

3. **URDF 文件**: 确保 `robot_description/urdf/robot_description.urdf` 包含激光雷达的 Gazebo 插件。

4. **话题名称**: 确保激光雷达话题是 `/scan`，里程计话题是 `/odom`，速度命令话题是 `/cmd_vel`。

## 故障排除

如果仍然遇到问题，请检查：

```bash
# 检查节点列表
rosnode list

# 检查话题列表
rostopic list

# 检查话题数据
rostopic echo /scan
rostopic echo /odom

# 检查 TF 树
rosrun tf view_frames
```

## 下一步

修复完成后，您可以：
1. 重新编译工作空间
2. 启动仿真环境进行训练
3. 测试训练好的模型
4. 部署到真实机器人

如有问题，请检查 ROS 日志文件：
```bash
ls -l ~/.ros/log/
```