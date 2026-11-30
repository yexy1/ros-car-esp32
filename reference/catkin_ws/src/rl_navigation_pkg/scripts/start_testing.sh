#!/bin/bash
# 启动 TD3 测试脚本

# 设置 ROS 环境
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash

# 进入脚本目录
cd "$(dirname "$0")"

# 检查模型文件
if [ ! -f "pytorch_models/TD3_robot_actor.pth" ]; then
    echo "错误: 模型文件不存在"
    echo "请先训练模型或检查模型路径"
    exit 1
fi

# 检查 Python 环境
if ! command -v python3 &> /dev/null; then
    echo "错误: Python3 未安装"
    exit 1
fi

# 检查必要的 Python 包
python3 -c "import torch, numpy, squaternion" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "错误: 缺少必要的 Python 包"
    echo "请运行: pip3 install torch numpy squaternion"
    exit 1
fi

# 启动测试
echo "启动 TD3 测试..."
echo "确保 Gazebo 仿真环境已启动: roslaunch rl_navigation_pkg rl_testing.launch"
python3 test_td3.py

echo "测试完成!"