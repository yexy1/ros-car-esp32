#!/bin/bash
# 启动 TD3 训练脚本

# 设置 ROS 环境
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash

# 进入脚本目录
cd "$(dirname "$0")"

# 检查 Python 环境
if ! command -v python3 &> /dev/null; then
    echo "错误: Python3 未安装"
    exit 1
fi

# 检查必要的 Python 包
python3 -c "import torch, numpy, tensorboard, squaternion" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "错误: 缺少必要的 Python 包"
    echo "请运行: pip3 install torch numpy tensorboard squaternion"
    exit 1
fi

# 创建必要的目录
mkdir -p results pytorch_models runs

# 启动训练
echo "启动 TD3 训练..."
python3 train_td3.py

echo "训练完成!"
echo "使用 'tensorboard --logdir runs' 查看训练结果"