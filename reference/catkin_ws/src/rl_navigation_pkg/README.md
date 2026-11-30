# ROS 小车深度强化学习导航系统

本项目为 ROS 小车添加了基于 TD3 (Twin Delayed Deep Deterministic Policy Gradient) 算法的深度强化学习导航功能，支持仿真训练和实车部署。

## 功能特性

- **仿真训练**: 在 Gazebo 仿真环境中训练 TD3 模型
- **模型测试**: 在仿真环境中测试训练好的模型
- **实车部署**: 将训练好的模型部署到真实机器人上
- **避障导航**: 基于激光雷达的自主避障导航
- **目标导向**: 能够自主导航到指定目标点

## 系统架构

```
rl_navigation_pkg/
├── CMakeLists.txt              # CMake 构建配置
├── package.xml                 # ROS 包配置
├── README.md                   # 本文档
├── scripts/                    # Python 脚本
│   ├── robot_env.py           # ROS 环境接口
│   ├── replay_buffer.py       # 经验回放缓冲区
│   ├── train_td3.py           # TD3 训练脚本
│   ├── test_td3.py            # TD3 测试脚本
│   └── rl_navigation_node.py  # 实车部署节点
├── launch/                     # 启动文件
│   ├── rl_training.launch     # 训练环境启动文件
│   ├── rl_testing.launch      # 测试环境启动文件
│   └── rl_real_robot.launch   # 实车部署启动文件
└── config/                     # 配置文件
    ├── rl_training_params.yaml     # 训练参数配置
    ├── rl_real_robot_params.yaml   # 实车参数配置
    ├── rl_testing.rviz             # 测试环境 Rviz 配置
    └── rl_real_robot.rviz         # 实车 Rviz 配置
```

## 依赖项

### ROS 依赖
- ROS Noetic (或 Melodic)
- gazebo_ros
- sensor_msgs
- geometry_msgs
- nav_msgs
- std_msgs
- tf
- robot_state_publisher

### Python 依赖
```bash
pip3 install numpy torch tensorboard squaternion
```

或使用 conda:
```bash
conda install numpy pytorch tensorboard
pip install squaternion
```

## 安装步骤

### 1. 编译工作空间

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

### 2. 验证安装

```bash
rospack find rl_navigation_pkg
```

## 使用方法

### 仿真训练

#### 1. 启动训练环境

```bash
# 终端 1: 启动 Gazebo 仿真环境
roslaunch rl_navigation_pkg rl_training.launch

# 终端 2: 启动训练脚本
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 train_td3.py
```

#### 2. 监控训练过程

```bash
# 终端 3: 启动 TensorBoard
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
tensorboard --logdir runs
```

在浏览器中打开 `http://localhost:6006` 查看训练曲线。

#### 3. 训练参数调整

编辑 `scripts/train_td3.py` 中的参数：

```python
max_timesteps = 5000000  # 最大训练步数
expl_noise = 1.0         # 初始探索噪声
batch_size = 40          # 批次大小
discount = 0.99999       # 折扣因子
```

### 模型测试

#### 1. 启动测试环境

```bash
# 终端 1: 启动 Gazebo 仿真环境
roslaunch rl_navigation_pkg rl_testing.launch

# 终端 2: 启动测试脚本
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 test_td3.py
```

#### 2. 查看测试结果

在 Rviz 中观察机器人的导航行为和目标达成情况。

### 实车部署

#### 1. 准备工作

确保已完成以下步骤：
- 模型已训练完成
- 真实机器人硬件已连接
- 激光雷达和里程计已校准

#### 2. 启动实车导航

```bash
# 启动实车导航系统
roslaunch rl_navigation_pkg rl_real_robot.launch model_name:=TD3_robot goal_x:=1.0 goal_y:=0.0
```

#### 3. 控制导航

使用 ROS 服务控制导航：

```bash
# 启动导航
rosservice call /rl_navigation/start "data: true"

# 停止导航
rosservice call /rl_navigation/stop "data: true"

# 设置目标 (需要修改服务定义)
# rosservice call /rl_navigation/set_goal ...
```

#### 4. 监控导航

```bash
# 启动 Rviz 可视化
roslaunch rl_navigation_pkg rl_real_robot.launch RVIZ:=true
```

## 配置说明

### 训练参数 (`config/rl_training_params.yaml`)

主要参数：
- `environment_dim`: 激光雷达数据维度 (默认: 20)
- `max_timesteps`: 最大训练步数 (默认: 5000000)
- `expl_noise`: 初始探索噪声 (默认: 1.0)
- `batch_size`: 批次大小 (默认: 40)
- `discount`: 折扣因子 (默认: 0.99999)

### 实车参数 (`config/rl_real_robot_params.yaml`)

主要参数：
- `model_path`: 模型文件路径
- `model_name`: 模型文件名
- `goal_x`, `goal_y`: 目标点坐标
- `max_linear_velocity`: 最大线速度 (默认: 0.5 m/s)
- `max_angular_velocity`: 最大角速度 (默认: 1.0 rad/s)
- `collision_dist`: 碰撞检测距离 (默认: 0.35 m)

## 算法说明

### TD3 算法

TD3 (Twin Delayed Deep Deterministic Policy Gradient) 是一种改进的 DDPG 算法，主要改进包括：

1. **双 Critic 网络**: 使用两个 Critic 网络减少过估计偏差
2. **目标策略平滑**: 在目标策略上添加噪声
3. **延迟更新**: 延迟 Actor 网络的更新

### 状态空间

状态由以下部分组成：
- 激光雷达数据 (20 维): 环境障碍物距离
- 到目标的距离 (1 维)
- 到目标的角度 (1 维)
- 上一时刻的线速度 (1 维)
- 上一时刻的角速度 (1 维)

总状态维度: 24

### 动作空间

动作由以下部分组成：
- 线速度 (0.0 - 0.5 m/s)
- 角速度 (-1.0 - 1.0 rad/s)

### 奖励函数

```
奖励 = {
    100.0,  如果到达目标
    -100.0, 如果发生碰撞
    v/2 - |ω|/2 - r(d)/2,  其他情况
}
```

其中：
- v: 线速度
- ω: 角速度
- d: 最近障碍物距离
- r(d): 距离惩罚函数

## 故障排除

### 问题 1: 模型加载失败

**解决方案**:
- 检查模型文件路径是否正确
- 确保模型文件存在: `ls pytorch_models/TD3_robot_actor.pth`

### 问题 2: 机器人不移动

**解决方案**:
- 检查 `/cmd_vel` 话题是否正常发布
- 检查底盘驱动节点是否正常启动
- 查看激光雷达数据是否正常

### 问题 3: 训练不收敛

**解决方案**:
- 调整学习率
- 增加探索噪声
- 检查奖励函数设计
- 增加训练步数

### 问题 4: 实车导航性能差

**解决方案**:
- 检查仿真与实车的传感器差异
- 重新校准传感器
- 在仿真中添加更多噪声进行训练
- 调整速度限制和安全参数

## 性能优化

### 训练加速

1. **使用 GPU**: 确保 PyTorch 使用 CUDA
2. **并行环境**: 使用多个并行环境加速训练
3. **批次大小**: 适当增加批次大小
4. **经验回放**: 增加经验回放缓冲区大小

### 实时性能

1. **控制频率**: 调整控制循环频率 (默认: 10 Hz)
2. **动作平滑**: 启用动作平滑减少抖动
3. **传感器融合**: 结合多个传感器提高鲁棒性

## 扩展功能

### 添加新传感器

1. 在 `robot_env.py` 中添加传感器订阅
2. 扩展状态空间维度
3. 重新训练模型

### 多目标导航

1. 修改奖励函数支持多目标
2. 添加目标选择逻辑
3. 实现路径规划集成

### 动态环境

1. 添加动态障碍物检测
2. 实现预测和规避算法
3. 增强模型泛化能力

## 参考资料

- TD3 论文: [Addressing Function Approximation Error in Actor-Critic Methods](https://arxiv.org/abs/1802.09477)
- ROS 官方文档: http://wiki.ros.org/
- PyTorch 文档: https://pytorch.org/docs/
- Gazebo 教程: http://gazebosim.org/tutorials

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。

## 更新日志

### v1.0.0 (2026-04-06)
- 初始版本发布
- 实现 TD3 训练和测试
- 支持实车部署
- 完整的文档和配置文件