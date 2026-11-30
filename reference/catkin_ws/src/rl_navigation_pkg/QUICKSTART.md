# 深度强化学习导航快速启动指南

本指南将帮助您快速开始使用深度强化学习导航系统。

## 前置条件

1. ROS Noetic 已安装并配置
2. Python 3.8+ 已安装
3. 必要的 Python 包已安装:
   ```bash
   pip3 install torch numpy tensorboard squaternion
   ```

## 快速开始

### 1. 编译工作空间

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

### 2. 仿真训练 (5-10 分钟)

#### 步骤 1: 启动仿真环境

打开终端，运行:
```bash
roslaunch rl_navigation_pkg rl_training.launch
```

等待 Gazebo 完全启动。

#### 步骤 2: 启动训练

打开新终端，运行:
```bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
bash start_training.sh
```

或直接运行:
```bash
python3 train_td3.py
```

#### 步骤 3: 监控训练 (可选)

打开第三个终端，运行:
```bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
tensorboard --logdir runs
```

在浏览器中访问 `http://localhost:6006` 查看训练进度。

**提示**: 训练可能需要几个小时才能收敛。您可以先使用预训练模型进行测试。

### 3. 模型测试 (2-3 分钟)

#### 步骤 1: 启动测试环境

打开终端，运行:
```bash
roslaunch rl_navigation_pkg rl_testing.launch
```

#### 步骤 2: 启动测试

打开新终端，运行:
```bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
bash start_testing.sh
```

或直接运行:
```bash
python3 test_td3.py
```

在 Rviz 中观察机器人的导航行为。

### 4. 实车部署 (5-10 分钟)

#### 步骤 1: 准备硬件

- 连接机器人底盘
- 连接激光雷达
- 连接 IMU (可选)
- 确保所有设备已校准

#### 步骤 2: 启动实车导航

打开终端，运行:
```bash
roslaunch rl_navigation_pkg rl_real_robot.launch
```

#### 步骤 3: 控制导航

在另一个终端中:
```bash
# 启动导航
rosservice call /rl_navigation/start "data: true"

# 停止导航
rosservice call /rl_navigation/stop "data: true"
```

#### 步骤 4: 可视化 (可选)

```bash
roslaunch rl_navigation_pkg rl_real_robot.launch RVIZ:=true
```

## 常用命令

### 训练相关

```bash
# 启动训练环境
roslaunch rl_navigation_pkg rl_training.launch

# 开始训练
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 train_td3.py

# 查看训练日志
tensorboard --logdir runs

# 停止所有进程
killall -9 roslaunch rosmaster gzserver gzclient python python3
```

### 测试相关

```bash
# 启动测试环境
roslaunch rl_navigation_pkg rl_testing.launch

# 开始测试
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 test_td3.py
```

### 实车部署

```bash
# 启动实车导航
roslaunch rl_navigation_pkg rl_real_robot.launch

# 启动导航
rosservice call /rl_navigation/start "data: true"

# 停止导航
rosservice call /rl_navigation/stop "data: true"

# 查看机器人状态
rostopic echo /odom
rostopic echo /scan
```

## 参数调整

### 快速调整训练参数

编辑 `scripts/train_td3.py`:

```python
# 减少训练时间以便快速测试
max_timesteps = 100000  # 从 5000000 减少到 100000

# 增加探索
expl_noise = 1.5  # 从 1.0 增加到 1.5
```

### 调整实车速度

编辑 `config/rl_real_robot_params.yaml`:

```yaml
max_linear_velocity: 0.3  # 降低最大速度
max_angular_velocity: 0.8  # 降低最大角速度
```

## 故障排除

### 问题: Gazebo 无法启动

**解决方案**:
```bash
# 清理 Gazebo 缓存
rm -rf ~/.gazebo/*

# 重新启动
killall gzserver gzclient
roslaunch rl_navigation_pkg rl_training.launch
```

### 问题: 训练脚本无法启动

**解决方案**:
```bash
# 检查 Python 环境
python3 --version

# 安装缺失的包
pip3 install torch numpy tensorboard squaternion

# 检查 ROS 环境
echo $ROS_PACKAGE_PATH
```

### 问题: 模型加载失败

**解决方案**:
```bash
# 检查模型文件是否存在
ls -l ~/catkin_ws/src/rl_navigation_pkg/scripts/pytorch_models/

# 如果没有模型，需要先进行训练
```

### 问题: 实车机器人不移动

**解决方案**:
```bash
# 检查底盘驱动
rostopic echo /cmd_vel

# 检查里程计
rostopic echo /odom

# 检查激光雷达
rostopic echo /scan
```

## 性能建议

### 训练加速

1. **使用 GPU**: 确保安装了 CUDA 版本的 PyTorch
2. **减少环境维度**: 降低 `environment_dim` 参数
3. **增加批次大小**: 适当增加 `batch_size`

### 实车优化

1. **降低速度**: 减少最大速度以提高安全性
2. **增加安全距离**: 调大 `collision_dist` 参数
3. **启用动作平滑**: 在配置中启用 `action_smoothing`

## 下一步

- 查看完整文档: `README.md`
- 自定义训练参数: 编辑 `config/rl_training_params.yaml`
- 修改环境: 编辑 `scripts/robot_env.py`
- 集成其他功能: 参考 ROS 文档

## 获取帮助

- 查看 README.md 了解详细信息
- 检查配置文件中的注释
- 查看 ROS 日志: `roslog`
- 提交 Issue 报告问题

祝您使用愉快！