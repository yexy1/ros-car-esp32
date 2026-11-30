# Ubuntu 20.04 使用说明

## 问题修复

已修复以下问题：
1. ✅ Roscore冲突问题 - 移除了自动启动roscore的代码
2. ✅ ReplayBuffer初始化错误 - 修复了参数类型不匹配问题

## 正确的使用流程

### 1. 重新编译工作空间

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

### 2. 训练流程

#### 步骤 1: 启动 Gazebo 仿真环境

打开第一个终端：

```bash
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_training_simple.launch
```

**重要提示**：
- 等待 Gazebo 完全启动（看到机器人模型出现在仿真环境中）
- 确保没有错误信息
- 不要关闭这个终端

#### 步骤 2: 启动训练脚本

打开第二个终端：

```bash
source ~/catkin_ws/devel/setup.bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 train_td3.py
```

**预期输出**：
```
Environment initialized!
Starting training...
Timestep: 1000, Episode: 1, Reward: -10.5
Timestep: 2000, Episode: 2, Reward: 5.3
...
```

#### 步骤 3: 监控训练（可选）

打开第三个终端：

```bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
tensorboard --logdir runs
```

在浏览器中访问 `http://localhost:6006`

### 3. 测试流程

#### 步骤 1: 启动 Gazebo 仿真环境

打开第一个终端：

```bash
source ~/catkin_ws/devel/setup.bash
roslaunch rl_navigation_pkg rl_testing_simple.launch
```

#### 步骤 2: 启动测试脚本

打开第二个终端：

```bash
source ~/catkin_ws/devel/setup.bash
cd ~/catkin_ws/src/rl_navigation_pkg/scripts
python3 test_td3.py
```

**预期输出**：
```
Model loaded successfully!
Starting testing...
Episode completed. Reward: 100.0, Target reached: True
Episode completed. Reward: 100.0, Target reached: True
...
```

## 常见问题解决

### 问题 1: Roscore already running

**错误信息**：
```
roscore cannot run as another roscore/master is already running.
```

**解决方案**：
- 这是正常的，说明 roscore 已经在运行
- 不需要做任何操作，直接运行训练/测试脚本即可

### 问题 2: 机器人不移动

**检查步骤**：

```bash
# 检查话题是否正常
rostopic list

# 检查速度命令话题
rostopic echo /cmd_vel

# 检查里程计话题
rostopic echo /odom

# 检查激光雷达话题
rostopic echo /scan
```

**解决方案**：
- 确保所有话题都正常发布
- 检查 Gazebo 中的机器人模型是否正确加载
- 查看是否有错误信息

### 问题 3: 训练不收敛

**可能原因**：
1. 训练步数不足
2. 探索噪声设置不当
3. 奖励函数设计问题

**解决方案**：

编辑 `train_td3.py`，调整参数：

```python
# 增加训练步数
max_timesteps = 10000000  # 从 5000000 增加到 10000000

# 调整探索噪声
expl_noise = 1.5  # 从 1.0 增加到 1.5

# 调整批次大小
batch_size = 64  # 从 40 增加到 64
```

### 问题 4: 内存不足

**错误信息**：
```
MemoryError: Unable to allocate array
```

**解决方案**：

编辑 `train_td3.py`，减少缓冲区大小：

```python
# 减少经验回放缓冲区大小
buffer_size = 500000  # 从 1000000 减少到 500000
```

## 性能优化

### 使用 GPU 加速

```bash
# 检查 PyTorch 是否使用 GPU
python3 -c "import torch; print(torch.cuda.is_available())"

# 如果输出 True，说明 GPU 可用
# 训练脚本会自动使用 GPU
```

### 减少 Gazebo 负载

编辑 `rl_training_simple.launch`：

```xml
<!-- 添加这些参数来减少 Gazebo 负载 -->
<arg name="gui" default="false"/>  <!-- 禁用 GUI -->
<arg name="headless" default="true"/>  <!-- 无头模式 -->
```

### 调整控制频率

编辑 `robot_env.py`：

```python
TIME_DELTA = 0.2  # 从 0.1 增加到 0.2，降低控制频率
```

## 验证安装

### 检查 ROS 环境

```bash
# 检查 ROS 版本
rosversion -d

# 检查包路径
rospack find rl_navigation_pkg

# 检查节点
rosnode list

# 检查话题
rostopic list
```

### 检查 Python 环境

```bash
# 检查 Python 版本
python3 --version

# 检查必要的包
python3 -c "import torch, numpy, tensorboard, squaternion; print('All packages OK')"
```

### 检查 Gazebo

```bash
# 检查 Gazebo 版本
gazebo --version

# 测试 Gazebo
gazebo --verbose
```

## 下一步

1. ✅ 修复已完成，可以开始训练
2. 运行训练脚本，观察训练过程
3. 使用 TensorBoard 监控训练进度
4. 训练完成后测试模型
5. 部署到真实机器人

## 获取帮助

如果遇到问题：

1. 查看日志文件：
   ```bash
   ls -l ~/.ros/log/
   cat ~/.ros/log/latest/*.log
   ```

2. 检查 ROS 节点：
   ```bash
   rosnode list
   rosnode info /rl_navigation_env
   ```

3. 检查话题信息：
   ```bash
   rostopic info /cmd_vel
   rostopic info /scan
   rostopic info /odom
   ```

4. 重启系统：
   ```bash
   # 杀死所有 ROS 进程
   killall -9 roslaunch rosmaster gzserver gzclient python python3

   # 重新启动
   source ~/catkin_ws/devel/setup.bash
   ```

祝您训练顺利！