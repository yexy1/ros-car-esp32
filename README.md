# ros-car-esp32

基于 **ESP32-S3（ESP-IDF）** 与 **ROS 1（Ubuntu 虚拟机）** 的智能小车开源项目仓库，完整整理了本机下位机固件、本地虚拟机 ROS 工作空间、PCB 生产 Gerber 文件及参考 ROS 工作空间代码。

---

## 演示视频

### 1. 自动循迹 + 避障功能演示

https://github.com/user-attachments/assets/20718a69-647a-4f0b-aa12-5f46fbcf4ad2

### 2. 强化学习训练演示

https://github.com/user-attachments/assets/2c0a1773-f27b-4dff-8a72-d8352de727e0

---

## 目录结构

```text
ros-car-esp32/
├── firmware/
│   └── ros_car/               # 本机本地运行的 ESP32-S3 下位机固件（ESP-IDF 工程 + YDLIDAR X2 文档）
├── ros_vm/
│   ├── car_ws/                # 本地虚拟机运行的 ROS 工作空间（底盘驱动、URDF、激光雷达、建图导航及通信桥接）
│   └── catkin_class/          # 本地虚拟机中的 C++ / Makefile / CMake 练习代码
├── hardware/
│   └── pcb/                   # PCB 生产 Gerber 文件（含原始打包 zip 及解压后的 Gerber 层文件）
└── reference/
    └── catkin_ws/             # 参考 ROS 工作空间（YDLidar-SDK、imu_calib、rl_navigation_pkg 等）
```

### 各模块说明

1. **`firmware/ros_car/`（下位机固件 — 本机运行）**
   - 基于 ESP-IDF v5.5.5（目标芯片 `esp32s3`）。
   - 核心功能：
     - 双轮差速电机控制（默认启用 `USE_TB6612_DRIVER`，亦支持 DRV8833）与编码器闭环 PID 调速。
     - MPU6050 六轴传感器数据采集与姿态解算（I2C0：`SCL = GPIO42`，`SDA = GPIO41`）。
     - OLED 屏幕状态与 IP 地址显示。
     - UART 接收 YDLidar X2 激光雷达数据并通过 Wi-Fi UDP 转发至上位机；支持 mDNS（`micu-ros-car.local:8080`）。
   - `docs/` 目录附带 YDLIDAR X2 使用/数据/开发手册 PDF。

2. **`ros_vm/`（上位机环境 — 本地虚拟机运行）**
   - **`car_ws/`**：ROS 工作空间，包含：
     - `start_conn.py`：在虚拟机中通过 `socat` 创建虚拟串口并与 ESP32-S3 建立 TCP/UDP 无线数据桥接（`chassis` 与 `lidar`）。
     - `src/chassis_bringup`：底盘驱动节点 `chassis_drive_node`、里程计与 `robot_pose_ekf` 融合启动配置。
     - `src/robot_description`：小车 URDF 模型与 STL 网格文件。
     - `src/ydlidar_ros_driver`：YDLidar ROS 驱动（含 `X2.launch`）。
     - `src/robot_navigation`：基于激光雷达的建图（Gmapping / Hector / Karto / Cartographer）与 `move_base` 导航配置。
     - `src/topic_demo_package`、`src/service_demo_pkg`、`src/test_pkg`：ROS 话题与服务通信示例包。
   - **`catkin_class/`**：C++ 基础工程（`CMakeLists.txt`、`makefile`、`include/`、`src/`、`lib/`）。

3. **`hardware/pcb/`（PCB 硬件文件）**
   - 包含 `Gerber_PCB1_2026-03-07.zip`（可直接上传至嘉立创等 PCB 板厂下单）及其解压后的 Gerber / 钻孔文件目录 `Gerber_PCB1_2026-03-07/`。

4. **`reference/catkin_ws/`（参考代码）**
   - 参考 ROS 工作空间源码，包含 `YDLidar-SDK`、`imu_calib`、`rl_navigation_pkg`、`robot_navigation`、`robot_description`、`chassis_bringup`、`topic_demo_pkg`、`service_demo_pkg` 等。

---

## 硬件与关键参数（源自 `firmware/ros_car/main/main.c`）

| 参数项 | 配置值 |
| --- | --- |
| 主控芯片 | ESP32-S3 |
| 电机驱动 | TB6612FNG（默认 `#define USE_TB6612_DRIVER`） / DRV8833 |
| 轮距 (`MOTOR_WHEEL_SPACING`) | `128.6 mm` |
| 轮子周长 (`MOTOR_WHEEL_CIRCLE`) | `150.8 mm`（轮径 48 mm） |
| 编码器每圈脉冲数 (`PLUSE_PER_ROUND`) | `1040`（13 线 × 20 减速比 × 4 倍频） |
| PID 参数 (`P / I / D`) | `1.15 / 1.1 / 0.01`（控制周期 100 ms） |
| I2C0 引脚（MPU6050 & OLED） | `SCL = GPIO42`，`SDA = GPIO41` |
| 无线通信 | Wi-Fi STA/AP + mDNS (`micu-ros-car.local:8080`) + UDP |

---

## 快速开始

### 1. 下位机固件编译与烧录（ESP-IDF）

> 注意：`firmware/ros_car/CMakeLists.txt` 中设置了 `set(IDF_COMPONENT_MANAGER "0")`。如果在本地没有 `managed_components/` 的环境下首次重新编译，请开启组件管理器或临时移除该设置，以便 ESP-IDF 自动拉取 `dependencies.lock` 中声明的依赖（`espressif/mdns`、`espressif/mpu6050`、`espressif/pid_ctrl`、`espressif/bdc_motor`）。  
> 使用前请按实际网络环境检查 `firmware/ros_car/components/wifi/include/wifi.h` 中的 Wi-Fi 配置。

```bash
cd firmware/ros_car
idf.py set-target esp32s3
idf.py build
idf.py -p <串口端口> flash monitor
```

### 2. 虚拟机 ROS 工作空间编译与运行

```bash
cd ros_vm/car_ws
catkin_make
source devel/setup.bash
```

1. 启动无线虚拟串口桥接（需安装 `socat` 与 `pyserial`）：
   ```bash
   python3 start_conn.py
   ```
2. 启动底盘、雷达与建图/导航：
   ```bash
   roslaunch chassis_bringup bringup.launch
   roslaunch ydlidar_ros_driver X2.launch
   roslaunch robot_navigation slam_laser.launch
   # 或导航：roslaunch robot_navigation navigation.launch
   ```

### 3. PCB 打板

直接使用 `hardware/pcb/Gerber_PCB1_2026-03-07.zip` 上传至 PCB 制板厂商下单即可。

---

## 说明与致谢

- 本仓库完整保留了原始源码文件与各子模块的原有版权及开源协议声明（如 `ESP-IDF` 组件、`YDLidar-SDK`、`ydlidar_ros_driver`、`imu_calib`、`esp32_i2c_rw` 等）。
- 仓库已清理本地编译产物（`build/`、`devel/`、`managed_components/` 等）与嵌套 `.git` 目录，仅保留源码、文档与 PCB 生产文件。
