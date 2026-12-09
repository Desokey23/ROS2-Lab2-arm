# 4-DOF Robotic Arm: URDF, Gazebo Simulation, MoveIt 2 & Arduino Control (ROS 2 Humble)

## Overview
Complete ROS 2 Humble workspace and Arduino firmware for modeling, simulating, and controlling a 4-DOF robotic arm:
- **`robotic_arm_description`**: URDF model matching exact link dimensions (`Base = 8 cm`, `L1 = 12 cm`, `L2 = 15 cm`, `L3 = 9 cm`, `End-Effector = 6 cm`) with `<visual>`, `<collision>`, and `<inertial>` properties.
- **`robotic_arm_bringup`**: Gazebo (`gz sim`) world SDF, `ros_gz_bridge`, `gz_ros2_control` (`JointTrajectoryController`), and synchronized RViz2 visualization.
- **`robotic_arm_control`**: Python `JointTrajectory` publisher, interactive Tkinter GUI slider controller, and USB Serial hardware bridge (supports both `/arm_controller/joint_trajectory` and live MoveIt 2 `/joint_states`).
- **`robotic_arm_moveit_config`**: MoveIt 2 configuration (`SRDF`, kinematics, joint limits, OMPL planning, and RViz2 `MotionPlanning` setup).
- **`firmware/servo_controller`**: Arduino sketch driving real PWM servo motors.

## Dependencies
```bash
sudo apt update
sudo apt install -y \
  ros-humble-ros-gz \
  ros-humble-gz-ros2-control \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-xacro \
  ros-humble-joint-state-publisher-gui \
  ros-humble-moveit \
  python3-serial \
  python3-tk
```

## Build Instructions
```bash
colcon build
source install/setup.bash
```

## Run Instructions

### 1. Launch Gazebo & RViz2 Simulation
```bash
ros2 launch robotic_arm_bringup sim.launch.py
```

### 2. Automated Trajectory Publisher (Gazebo + RViz2)
```bash
ros2 run robotic_arm_control trajectory_publisher
```

### 3. Full Pipeline Demo (GUI Sliders + Gazebo + RViz2 + Arduino)
1. Upload `firmware/servo_controller/servo_controller.ino` to the Arduino board.
2. Start the hardware bridge (replace `/dev/ttyACM0` with your board's serial port):
   ```bash
   ros2 run robotic_arm_control hardware_bridge --ros-args -p serial_port:=/dev/ttyACM0
   ```
3. Launch the interactive slider GUI:
   ```bash
   ros2 run robotic_arm_control slider_gui
   ```

### 4. Optional: MoveIt 2 Motion Planning + Arduino Mirroring
```bash
ros2 launch robotic_arm_moveit_config moveit_gazebo.launch.py
ros2 run robotic_arm_control hardware_bridge --ros-args -p serial_port:=/dev/ttyACM0 -p follow_moveit:=true
```

## Hardware Communication Protocol
- **Transport:** USB Serial (`115200` baud, 8N1) via `pyserial`.
- **Message Format:** Plain-text CSV line terminated by newline: `<servo1_deg>,<servo2_deg>\n` (e.g., `90,45\n`).
- **Angle Mapping:** Joint angles in radians (`[-1.57, +1.57]`) are converted via `deg = clamp(round(degrees(rad) + 90), 0, 180)` so `0.0 rad` maps to the servo center (`90°`).

## Pin Mapping (Arduino Uno / Nano)
| Board Pin | Connects To |
| :--- | :--- |
| **Pin 9 (PWM)** | Servo 1 signal wire (`joint1` - Base rotation) |
| **Pin 10 (PWM)** | Servo 2 signal wire (`joint2` - Shoulder joint) |
| **GND** | Common ground with external 5V servo power supply |
