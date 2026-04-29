# TortoiseBot ROS2 AMR - Complete Documentation

This workspace contains the complete software stack for TortoiseBot, a differential-drive Autonomous Mobile Robot (AMR) powered by ROS2. It includes low-level hardware control, sensor drivers, robot description, SLAM, and autonomous navigation packages.

---

## System Architecture

```
+-------------------------------------------------------------------+
|                     ROS2 AMR WORKSPACE (ros2_amr)                 |
+-------------------------------------------------------------------+
|                                                                   |
|  +------------------+    +------------------+                     |
|  | ldlidar_ros2     |    | tortoisebot_     |                     |
|  | (LiDAR Driver)   |--->|   description    |                     |
|  | C++ Node         |    | (URDF/Xacro)     |                     |
|  +--------+---------+    +--------+---------+                     |
|           | scan                  | TF Tree                       |
|           v                       v                               |
|  +----------------------------------------------------+           |
|  |              tortoisebot_bringup                    |           |
|  |        (Master Launch / Orchestration Layer)        |           |
|  |        - state_publisher                            |           |
|  |        - robot_state_publisher                      |           |
|  |        - joint_state_publisher                      |           |
|  |        - RViz2 visualization                        |           |
|  |        - LiDAR driver (ld19.launch.py)              |           |
|  |        - differential drive firmware node           |           |
|  +---------------------+------------------------------+           |
|                        |                                          |
|            +-----------+-----------+                              |
|            v                       v                              |
|  +------------------+    +------------------+                     |
|  | tortoisebot_slam |    | tortoisebot_     |                     |
|  | (Cartographer)   |    |   navigation     |                     |
|  | - slam.lua       |    | (Nav2 Stack)     |                     |
|  | - ekf.yaml       |    | - nav_launch     |                     |
|  | - cartographer   |    | - nav2_params    |                     |
|  |   .launch.py     |    | - waypoints.py   |                     |
|  +------------------+    +------------------+                     |
|                                                                   |
|  +------------------+    +------------------+                     |
|  | tortoisebot_     |    | tortoisebot_     |                     |
|  |   control        |    |   firmware       |                     |
|  | (teleop_twist)   |--->| (differential.py)|                     |
|  | keyboard input   |    | GPIO->PWM motors |                     |
|  +------------------+    +------------------+                     |
+-------------------------------------------------------------------+
```

---

## Repository Structure

| Package | Purpose |
|---------|---------|
| `ldlidar_ros2` | C++ driver for LD Robot LiDAR sensor. Publishes `sensor_msgs/LaserScan` and `sensor_msgs/PointCloud` |
| `tortoisebot_bringup` | Master launch files. Starts all nodes. Contains pre-built maps (`room1`, `room2`) |
| `tortoisebot_control` | Keyboard teleoperation via `teleop_twist_keyboard.py` |
| `tortoisebot_description` | URDF/Xacro robot model. 3D meshes (Collada `.dae`). RViz configs |
| `tortoisebot_firmware` | Hardware interface. Translates `/cmd_vel` to PWM signals via Raspberry Pi GPIO |
| `tortoisebot_navigation` | Nav2 configuration and launch files. Waypoint follower script |
| `tortoisebot_slam` | Cartographer SLAM integration. 2D occupancy grid mapping |

---

## Hardware Specifications

- **Drive**: Differential drive, 2 driven wheels + 1 rear castor
- **Wheel diameter**: 6.5 cm
- **Wheel separation**: 17 cm
- **Motor RPM**: 200 max
- **Max linear speed**: 0.68 m/s
- **Controller**: Raspberry Pi with GPIO pins
- **Motor driver**: L298N/L293D via PWM pins 12 and 13
- **Sensors**: LD LiDAR (centrally mounted), forward-facing camera, IMU

---

## Quick Start

### Build

```bash
cd ~/ros2_amr
colcon build --symlink-install
source install/setup.bash
```

### Full Autonomous Bringup (SLAM mode)

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py
```

### Teleoperation

```bash
ros2 launch tortoisebot_bringup bringup.launch.py
ros2 run tortoisebot_control teleop_twist_keyboard
```

### SLAM (Cartographer)

```bash
ros2 launch tortoisebot_slam cartographer.launch.py
```

### Navigation (Nav2)

```bash
ros2 launch tortoisebot_navigation navigation.launch.py
```

---

## Data Flow

```
KEYBOARD / NAV2
      |
      | /cmd_vel (Twist: linear.x, angular.z)
      v
+--------------+    Differential Drive Kinematics    +---------------+
|  Teleop OR   |  Vr+Vl=2*v, Vr-Vl=w*L               |  firmware/    |
|  Nav2        | ----------------------------------->| differential  |
|  Controller  |                                     | .py           |
+--------------+                                     +-------+-------+
                                                             |
                                                  GPIO PWM + Direction
                                                             |
                                                             v
                                                      +--------------+
                                                      | L298N/L293D  |
                                                      | Motor Driver |
                                                      | -> Motors    |
                                                      +--------------+

LiDAR Hardware (LD19)
      | Serial @ 230400 baud
      v
+--------------+    LaserScan + PointCloud     +------------------+
| ldlidar_ros2 | ----------------------------->| /scan (topic)    |
| /demo.cpp    |                               | /pointcloud2d    |
+--------------+                               +--------+---------+
                                                        |
                   +------------------------------------+
                   |                                    |
                   v                                    v
          +-----------------+                  +-----------------+
          | Cartographer    |                  | Nav2 Costmaps   |
          | (SLAM mode)     |                  | (Navigation)    |
          |                 |                  |                 |
          | /map (occupancy |                  | Global Costmap  |
          |  grid)          |                  | Local Costmap   |
          | /tf (map->odom) |                  |                 |
          +--------+--------+                  +--------+--------+
                   |                                    |
                   v                                    v
          +-----------------------------------------------------+
          |                    Nav2 Stack                        |
          |                                                      |
          |  Planner Server (Navfn) --> Global path              |
          |       v                                              |
          |  Controller Server (MPPI/DWB) --> Local trajectory   |
          |       v                                              |
          |  BT Navigator --> Behavior tree execution            |
          |       v                                              |
          |  Velocity Smoother --> Smoothed /cmd_vel             |
          +------------------------------------------------------+
```

---

## TF Transform Tree

```
map -------> odom -------> base_link
                |              |-- lidar
                |              |-- wheel_left (continuous)
                |              |-- wheel_right (continuous)
                |              |-- imu_link
                |              |-- camera_holder
                |              |     +-- camera_link
                |              +-- castor_wheel
                |
  map->odom:     Cartographer (SLAM mode) or AMCL (localization mode)
  odom->base_link: differential drive odometry
  base_link->sensors: static_transform_publisher or URDF joint definitions
```

---

## Operational Modes

| Mode | Command | Description |
|------|---------|-------------|
| Full bringup (SLAM) | `ros2 launch tortoisebot_bringup autobringup.launch.py` | All nodes + map building |
| Full bringup (Nav) | `ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False map:=room1.yaml` | All nodes + navigation with pre-built map |
| Minimal bringup | `ros2 launch tortoisebot_bringup bringup.launch.py` | Sensors + visualization only |
| Teleop | `ros2 run tortoisebot_control teleop_twist_keyboard` | Keyboard control |
| SLAM only | `ros2 launch tortoisebot_slam cartographer.launch.py` | Cartographer mapping |
| Navigation only | `ros2 launch tortoisebot_navigation navigation.launch.py` | Nav2 stack |
| Waypoint follow | `ros2 run tortoisebot_navigation waypoints.py` | Auto-navigate waypoints |
| LiDAR only | `ros2 launch ldlidar_ros2 ld19.launch.py` | LiDAR driver |
| URDF view | `ros2 launch tortoisebot_description display.launch.py` | Robot model in RViz |

---

## Detailed Documentation

For deeper information, see:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - System architecture, data flows, component diagrams
- [docs/PACKAGES.md](docs/PACKAGES.md) - Per-package file-by-file breakdown with code explanations
- [docs/CLI_COMMANDS.md](docs/CLI_COMMANDS.md) - Complete CLI command reference for all modes
- [docs/TF_TREE.md](docs/TF_TREE.md) - Transform tree documentation and TF debugging
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md) - All parameter files explained
- [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) - Bugs, fixes, and improvement recommendations
