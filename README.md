# ROSBOT - Complete Autonomous Mobile Robot Project

This repository contains two separate, fully functional ROS2 robot systems and a screenshot gallery:

| Folder | Project | Type | Status |
|--------|---------|------|--------|
| `ros2_amr/` | **TortoiseBot** | Physical AMR (Real Robot) | Complete -- 7 packages, full SLAM + Nav2 stack |
| `rosbotvem/` | **ROSbot** | Gazebo Simulation | Complete -- Robot description + Gazebo Sim + ros_gz_bridge |
| `screenshots/` | Virtual Environment Testing + CAD Design | Proof of Concept | 9 screenshots total (5 CAD + 4 simulation) |

---

## Directory Tree

```
ROSBOT/
|
+-- ros2_amr/                          # TortoiseBot -- Full Physical AMR
|   +-- src/
|       +-- ldlidar_ros2/              # LiDAR driver (C++)
|       +-- tortoisebot_bringup/        # Master launch orchestration + maps
|       +-- tortoisebot_control/        # Keyboard teleoperation
|       +-- tortoisebot_description/    # URDF/Xacro robot model + 3D meshes
|       +-- tortoisebot_firmware/       # GPIO motor control
|       +-- tortoisebot_navigation/     # Nav2 autonomous navigation
|       +-- tortoisebot_slam/           # Cartographer SLAM
|   +-- docs/                           # Detailed documentation
|       +-- ARCHITECTURE.md
|       +-- PACKAGES.md
|       +-- CLI_COMMANDS.md
|       +-- CONFIGURATION.md
|       +-- TF_TREE.md
|       +-- KNOWN_ISSUES.md
|   +-- README.md
|
+-- rosbotvem/                         # ROSbot -- Gazebo Simulation
|   +-- models/urdf/                    # Robot description files
|       +-- rosbot.xacro                # Main robot model
|       +-- rosbot.gazebo               # Gazebo plugins
|       +-- rosbot.ros2control          # ros2_control stub
|       +-- materials.xacro             # Material definitions
|   +-- models/meshes/                  # STL 3D models
|       +-- base_link.stl
|       +-- right_wheel_1.stl
|       +-- left_wheel_1.stl
|       +-- rightcaster_wheel_1.stl
|       +-- leftcaster_wheel_1.stl
|       +-- lidar_1.stl
|   +-- config/
|       +-- display.rviz                # RViz configuration
|       +-- ros_gz_bridge_gazebo.yaml   # Gazebo-ROS2 bridge config
|   +-- launch/
|       +-- display.launch.py           # RViz standalone visualization
|       +-- gazebo.launch.py            # Gazebo simulation spawn
|   +-- CMakeLists.txt
|   +-- package.xml
|   +-- setup.py
|   +-- README.md
|
+-- screenshots/
    +-- CAD Design/
        +-- Screenshot 2026-04-29 174525.png
        +-- Screenshot 2026-04-29 174543.png
        +-- Screenshot 2026-04-29 174603.png
        +-- Screenshot 2026-04-29 174634.png
        +-- Screenshot 2026-04-29 174705.png
    +-- Virtual environment testing/
        +-- Screenshot from 2026-04-29 09-43-59.png
        +-- Screenshot from 2026-04-29 09-44-18.png
        +-- Screenshot from 2026-04-29 09-44-39.png
        +-- Screenshot from 2026-04-29 09-45-55.png
```

---

# PART 1: ros2_amr -- TortoiseBot Physical AMR

## System Architecture

```
+---------------------------------------------------------------------------+
|                    ROS2 AMR WORKSPACE (ros2_amr)                           |
+---------------------------------------------------------------------------+
|                                                                           |
|  +------------------+    +------------------+                             |
|  | ldlidar_ros2     |    | tortoisebot_     |                             |
|  | (LiDAR Driver)   |--->|   description    |                             |
|  | C++ Node         |    | (URDF/Xacro)     |                             |
|  +--------+---------+    +--------+---------+                             |
|           | scan                  | TF Tree                               |
|           v                       v                                       |
|  +--------------------------------------------------------------+         |
|  |              tortoisebot_bringup (Master Orchestration)       |         |
|  |  - state_publisher  - robot_state_publisher                   |         |
|  |  - joint_state_publisher  - RViz2                            |         |
|  |  - LiDAR driver  - differential drive firmware               |         |
|  +---------------------+----------------------------------------+         |
|                        |                                                  |
|            +-----------+-----------+                                      |
|            v                       v                                      |
|  +------------------+    +------------------+                             |
|  | tortoisebot_slam |    | tortoisebot_     |                             |
|  | (Cartographer)   |    |   navigation     |                             |
|  | - slam.lua       |    | (Nav2 Stack)     |                             |
|  | - ekf.yaml       |    | - nav_launch     |                             |
|  | - cartographer   |    | - nav2_params    |                             |
|  |   .launch.py     |    | - waypoints.py   |                             |
|  +------------------+    +------------------+                             |
|                                                                           |
|  +------------------+    +------------------+                             |
|  | tortoisebot_     |    | tortoisebot_     |                             |
|  |   control        |    |   firmware       |                             |
|  | (teleop_twist)   |--->| (differential.py)|                             |
|  | keyboard input   |    | GPIO->PWM motors |                             |
|  +------------------+    +------------------+                             |
+---------------------------------------------------------------------------+
```

## Hardware Specifications

| Component | Specification |
|-----------|--------------|
| Drive Type | Differential drive (2 driven wheels + 1 rear castor) |
| Wheel Diameter | 6.5 cm |
| Wheel Separation | 17 cm |
| Wheel Radius | 0.0325 m |
| Max Motor RPM | 200 |
| Max Linear Speed | 0.68 m/s |
| Controller | Raspberry Pi with GPIO |
| Motor Driver | L298N/L293D via PWM pins 12 and 13 |
| LiDAR | LD Robot LD19 (serial /dev/ttyUSB0, 230400 baud) |
| LiDAR Range | 0.02m - 12.0m, 360-degree |
| Sensors | Forward-facing camera, IMU (placeholder) |

## Package Inventory

| Package | Build Type | Purpose |
|---------|-----------|---------|
| `ldlidar_ros2` | ament_cmake (C++) | Driver for LD Robot LiDAR sensors. Reads serial data, publishes `sensor_msgs/LaserScan` and `sensor_msgs/PointCloud` |
| `tortoisebot_bringup` | ament_cmake | Master launch orchestration. Starts all system nodes. Contains pre-built maps (room1, room2) |
| `tortoisebot_control` | ament_python | Keyboard teleoperation. Maps key presses to `geometry_msgs/Twist` on `/cmd_vel` |
| `tortoisebot_description` | ament_cmake | Robot physical model. URDF/Xacro files, Collada (.dae) 3D meshes, RViz configs |
| `tortoisebot_firmware` | ament_cmake + Python | Hardware interface. Translates `/cmd_vel` velocity commands to PWM signals via Raspberry Pi GPIO |
| `tortoisebot_navigation` | ament_cmake | Nav2 autonomous navigation. Configuration files (MPPI/DWB controllers), launch files, waypoint follower |
| `tortoisebot_slam` | ament_cmake | Cartographer SLAM integration. 2D occupancy grid mapping from LiDAR scans |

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

## Operational Modes & CLI Commands

### Build the Workspace

```bash
cd ~/ros2_amr
colcon build --symlink-install
source install/setup.bash
```

### Mode 1: Full Autonomous Bringup (SLAM Mode)

Builds a map while navigating. All sensors, SLAM, and Nav2 start together.

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py
```

With explicit parameters:

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=True use_sim_time:=False
```

### Mode 2: Full Autonomous Bringup (Navigation Mode)

Uses a pre-built map for autonomous navigation.

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False map:=~/ros2_amr/src/tortoisebot_bringup/maps/room1.yaml
```

### Mode 3: Minimal Bringup (Sensors Only)

Starts LiDAR, robot model, RViz -- no SLAM, no Nav2. Best for teleoperation.

```bash
ros2 launch tortoisebot_bringup bringup.launch.py
```

### Mode 4: Teleoperation

Terminal 1: Start sensors
```bash
ros2 launch tortoisebot_bringup bringup.launch.py
```

Terminal 2: Start keyboard control
```bash
ros2 run tortoisebot_control teleop_twist_keyboard
```

Keyboard controls:

| Key | Action | Key | Action |
|-----|--------|-----|--------|
| i | Forward | , | Backward |
| j | Turn left | l | Turn right |
| u | Forward + left | o | Forward + right |
| m | Backward + left | . | Backward + right |
| k | Stop | q/z | Speed up/down 10% |
| w/x | Linear speed up/down | e/c | Angular speed up/down |

Default speeds: linear 0.5 m/s, angular 1.0 rad/s.

### Mode 5: SLAM Only

Terminal 1: Start sensors
```bash
ros2 launch tortoisebot_bringup bringup.launch.py
```

Terminal 2: Start Cartographer
```bash
ros2 launch tortoisebot_slam cartographer.launch.py exploration:=True
```

Terminal 3: Teleoperate to build map
```bash
ros2 run tortoisebot_control teleop_twist_keyboard
```

Save the generated map:
```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_map
```

### Mode 6: Autonomous Navigation (Nav2)

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False map:=~/ros2_amr/src/tortoisebot_bringup/maps/room1.yaml
```

Send a navigation goal:
```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: map}, pose: {position: {x: 1.0, y: 0.5, z: 0.0}, orientation: {w: 1.0}}}}"
```

### Mode 7: Waypoint Following

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False
ros2 run tortoisebot_navigation waypoints.py
```

### Mode 8: LiDAR Visualization Only

```bash
ros2 launch ldlidar_ros2 ld19.launch.py
```

Then in another terminal:
```bash
rviz2
```

Add LaserScan display, set topic to `/scan`, fixed frame to `base_laser`.

### Mode 9: Robot Model Visualization

```bash
ros2 launch tortoisebot_description display.launch.py
```

## Debugging Commands

```bash
# List all active nodes
ros2 node list

# List all topics
ros2 topic list

# Check topic data rate
ros2 topic hz /scan
ros2 topic bw /scan

# Echo topic data
ros2 topic echo /scan --once

# View TF tree
ros2 run tf2_tools view_frames

# Check specific transform
ros2 run tf2_ros tf2_echo map odom
ros2 run tf2_ros tf2_echo odom base_link

# Check node parameters
ros2 param list /controller_server
ros2 param get /controller_server controller_frequency

# Monitor lifecycle state
ros2 lifecycle get /controller_server

# List actions
ros2 action list
```

## Detailed Documentation

For in-depth breakdowns of every file, parameter, and configuration, see the `docs/` directory:

| File | Content |
|------|---------|
| `docs/ARCHITECTURE.md` | System hierarchy, launch dependency graphs, topic map, Nav2/SLAM architecture diagrams |
| `docs/PACKAGES.md` | Every file in every package with code explanations, tables, and flowcharts |
| `docs/CLI_COMMANDS.md` | Complete CLI command reference for all 9 operational modes |
| `docs/CONFIGURATION.md` | All YAML/Lua parameters explained in detail |
| `docs/TF_TREE.md` | Transform tree documentation, frame definitions, TF debugging |
| `docs/KNOWN_ISSUES.md` | Bug fixes, safety recommendations, performance improvements |

---

# PART 2: rosbotvem -- ROSbot Gazebo Simulation

## Overview

The `rosbotvem/` folder contains a single ROS2 package named `rosbot`. It is a Gazebo Ignition (Gazebo Sim) simulation package for a differential-drive robot. It defines the robot's physical model using URDF/Xacro with STL meshes, configures Gazebo physics and sensor plugins, and establishes ROS2-Gazebo communication via `ros_gz_bridge`.

This package is self-contained and fully functional -- no additional driver, firmware, or hardware packages are required because everything is simulated within Gazebo.

## Architecture

```
+-------------------------------------------------------------------+
|                    rosbot Gazebo Simulation                        |
+-------------------------------------------------------------------+
|                                                                   |
|  rosbot.xacro (URDF)                                             |
|       |                                                           |
|       v                                                           |
|  +-------------------+                                            |
|  | robot_state_pub   |                                            |
|  | (processes Xacro) |                                            |
|  +--------+----------+                                            |
|           | /robot_description                                    |
|           v                                                       |
|  +-------------------+     +-------------------+                   |
|  | Gazebo Sim Spawner|---->| Gazebo Sim        |                   |
|  | (ros_gz_sim create)     | (empty.sdf world) |                   |
|  +-------------------+     +--------+----------+                   |
|                                      |                            |
|           +--------------------------+-----------+                |
|           |                          |           |                |
|           v                          v           v                |
|  +----------------+  +------------------+  +----------------+     |
|  | DiffDrive      |  | GPU LiDAR Sensor |  | JointStatePub  |     |
|  | Plugin         |  | Plugin           |  | Plugin         |     |
|  | /cmd_vel input |  | /scan output     |  | /joint_states  |     |
|  | /odom output   |  |                  |  | output         |     |
|  +-------+--------+  +--------+---------+  +-------+--------+     |
|          |                      |                  |               |
|          v                      v                  v               |
|  +--------------------------------------------------+             |
|  |          ros_gz_bridge (parameter_bridge)         |            |
|  |                                                   |            |
|  |  /clock         GZ -> ROS                         |            |
|  |  /scan          GZ -> ROS                         |            |
|  |  /tf            GZ -> ROS                         |            |
|  |  /joint_states  GZ -> ROS                         |            |
|  |  /cmd_vel       ROS -> GZ                         |            |
|  +--------------------------------------------------+             |
|                                                                   |
+-------------------------------------------------------------------+
```

## Robot Specifications

| Component | Value |
|-----------|-------|
| Robot Name (Gazebo entity) | ROSBOT |
| Drive Type | Differential drive (2 driven wheels + 2 caster wheels) |
| Body Mass | 5.28 kg |
| Body Inertia | Ixx=0.021581, Iyy=0.021545, Izz=0.020609 |
| Wheel Separation | 0.2 m |
| Wheel Radius | 0.05 m |
| Wheel Mass (each) | 0.709 kg |
| Caster Wheel Mass (each) | 0.019 kg |
| LiDAR Mass | 0.755 kg |
| Wheel Friction | mu1=2.0, mu2=2.0 |
| Body Friction | mu1=0.2, mu2=0.2 |
| Castor Friction | mu1=0.1, mu2=0.1 |

## URDF Structure

### Links (6 total)

| Link | Mass (kg) | Mesh File | Joint Type |
|------|-----------|-----------|------------|
| base_link | 5.281 | base_link.stl | Parent |
| right_wheel_1 | 0.709 | right_wheel_1.stl | continuous |
| left_wheel_1 | 0.709 | left_wheel_1.stl | continuous |
| rightcaster_wheel_1 | 0.019 | rightcaster_wheel_1.stl | fixed |
| leftcaster_wheel_1 | 0.019 | leftcaster_wheel_1.stl | fixed |
| lidar_1 | 0.755 | lidar_1.stl | fixed |

### Joints (5 total)

| Joint | Type | Parent | Child | Axis | Origin (m) |
|-------|------|--------|-------|------|------------|
| right_wheel_joint | continuous | base_link | right_wheel_1 | (0, 1, 0) | (-0.0475, -0.125, 0.023) |
| left_wheel_joint | continuous | base_link | left_wheel_1 | (0, 1, 0) | (-0.0475, 0.125, 0.023) |
| Rigid 3 | fixed | base_link | rightcaster_wheel_1 | N/A | (0.073, -0.0375, 0.007) |
| Rigid 4 | fixed | base_link | leftcaster_wheel_1 | N/A | (0.0655, 0.0375, 0.007) |
| lidar_joint | fixed | base_link | lidar_1 | N/A | (0.0, 0.0, 0.132) |

### Xacro Includes

| File | Purpose |
|------|---------|
| `materials.xacro` | Defines the `silver` material (RGBA: 0.7, 0.7, 0.7, 1.0) |
| `rosbot.gazebo` | Gazebo physics properties and plugins |
| `rosbot.ros2control` | Empty ros2_control stub (not used; Gazebo plugins handle control directly) |

## Gazebo Plugins

### 1. DiffDrive Plugin (`gz-sim-diff-drive-system`)

| Parameter | Value | Description |
|-----------|-------|-------------|
| left_joint | left_wheel_joint | Left wheel joint name |
| right_joint | right_wheel_joint | Right wheel joint name |
| wheel_separation | 0.2 m | Distance between wheel centers |
| wheel_radius | 0.05 m | Radius of each wheel |
| odom_publish_frequency | 30 Hz | Odometry publish rate |
| topic | /cmd_vel | Input velocity command topic |
| tf_topic | /tf | Transform topic output |
| frame_id | odom | Odometry reference frame |
| odom_topic | /odom | Published odometry topic |
| child_frame_id | base_link | Robot body frame |

### 2. JointStatePublisher Plugin (`gz-sim-joint-state-publisher-system`)

| Parameter | Value | Description |
|-----------|-------|-------------|
| topic | /joint_states | Output topic for joint state messages |

Publishes the state of all joints (position, velocity) to ROS2.

### 3. GPU LiDAR Sensor Plugin (`gz-sim-sensors-system`)

| Parameter | Value | Description |
|-----------|-------|-------------|
| sensor name | gpu_lidar | Sensor identifier |
| sensor type | gpu_lidar | GPU-accelerated ray casting |
| topic | /scan | Output topic for laser scan messages |
| gz_frame_id | lidar_1 | TF frame for scan data |
| update_rate | 10 Hz | Scan publish rate |
| horizontal samples | 640 | Points per scan |
| horizontal resolution | 1.0 | Resolution factor |
| min_angle | -1.396 rad (-80 deg) | Start angle |
| max_angle | +1.396 rad (+80 deg) | End angle |
| range min | 0.08 m | Minimum detectable distance |
| range max | 10.0 m | Maximum detectable distance |
| range resolution | 0.01 m | Distance precision |
| visualize | true | Show laser rays in Gazebo |

### 4. Sensors System (`gz-sim-sensors-system`)

| Parameter | Value | Description |
|-----------|-------|-------------|
| render_engine | ogre2 | GPU rendering engine |

## ros_gz_bridge Configuration

File: `config/ros_gz_bridge_gazebo.yaml`

This file configures the `parameter_bridge` node that translates messages between Gazebo's internal messaging system and ROS2 topics.

| ROS Topic | Gazebo Topic | ROS Type | Gazebo Type | Direction |
|-----------|-------------|----------|-------------|-----------|
| /clock | /clock | rosgraph_msgs/msg/Clock | gz.msgs.Clock | GZ -> ROS |
| /scan | /scan | sensor_msgs/msg/LaserScan | gz.msgs.LaserScan | GZ -> ROS |
| /tf | /tf | tf2_msgs/msg/TFMessage | gz.msgs.Pose_V | GZ -> ROS |
| /joint_states | /joint_states | sensor_msgs/msg/JointState | gz.msgs.Model | GZ -> ROS |
| /cmd_vel | /cmd_vel | geometry_msgs/msg/Twist | gz.msgs.Twist | ROS -> GZ |

Only `/cmd_vel` is ROS-to-Gazebo (commands go in). All other topics are Gazebo-to-ROS (sensor/state data comes out).

## Launch Files

### display.launch.py -- RViz Standalone Visualization

Launches the robot model in RViz2 without Gazebo. Useful for inspecting the URDF.

**Nodes launched:**
1. `robot_state_publisher` -- processes `rosbot.xacro`, publishes `/robot_description` and static TF transforms
2. `joint_state_publisher` -- publishes joint states (no GUI)
3. `joint_state_publisher_gui` -- interactive joint sliders (when `gui:=True`)
4. `rviz2` -- visualization with `display.rviz` config

**Launch arguments:**
- `gui` (default: True) -- show joint state slider GUI

**Usage:**
```bash
ros2 launch rosbot display.launch.py
ros2 launch rosbot display.launch.py gui:=False
```

### gazebo.launch.py -- Gazebo Simulation

Launches Gazebo Sim, spawns the robot, and sets up the ROS-Gazebo bridge.

**Nodes launched:**
1. `gz_sim.launch.py` -- starts Gazebo Sim with `empty.sdf` world (`-r` = auto-start, `-v 4` = verbosity level)
2. `robot_state_publisher` -- processes `rosbot.xacro`, publishes `/robot_description`
3. `ros_gz_sim create` -- spawns robot entity "ROSBOT" at position (0, 0, 0.05) with orientation Y=0
4. `ros_gz_bridge parameter_bridge` -- loads bridge config from `ros_gz_bridge_gazebo.yaml`

**Spawn position:** x=0.0, y=0.0, z=0.05 (slightly above ground to prevent physics jitter)

**Usage:**
```bash
ros2 launch rosbot gazebo.launch.py
```

## CLI Commands

### Build

```bash
cd ~/Desktop/ROSBOT/rosbotvem
colcon build --symlink-install
source install/setup.bash
```

### Launch RViz (Standalone)

```bash
ros2 launch rosbot display.launch.py
```

### Launch Gazebo Simulation

```bash
ros2 launch rosbot gazebo.launch.py
```

### Teleoperate the Simulated Robot

Terminal 1: Launch Gazebo
```bash
ros2 launch rosbot gazebo.launch.py
```

Terminal 2: Send velocity commands (use teleop from ros2_amr or any Twist publisher)
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

### Check Simulation Topics

```bash
# Verify bridge is working
ros2 topic list
ros2 topic echo /scan --once
ros2 topic echo /odom --once
ros2 topic hz /scan
ros2 topic hz /odom
```

### Check TF

```bash
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_tools view_frames
```

---

# PART 3: Screenshots

## CAD Design

The `screenshots/CAD Design/` folder contains 5 screenshots of the robot's 3D CAD model:

![CAD Design 1](screenshots/CAD%20Design/Screenshot%202026-04-29%20174525.png)

![CAD Design 2](screenshots/CAD%20Design/Screenshot%202026-04-29%20174543.png)

![CAD Design 3](screenshots/CAD%20Design/Screenshot%202026-04-29%20174603.png)

![CAD Design 4](screenshots/CAD%20Design/Screenshot%202026-04-29%20174634.png)

![CAD Design 5](screenshots/CAD%20Design/Screenshot%202026-04-29%20174705.png)

---

## Virtual Environment Testing

The `screenshots/Virtual environment testing/` folder contains 4 screenshots documenting the ROSbot simulation in action:

![Screenshot 1](screenshots/Virtual%20environment%20testing/Screenshot%20from%202026-04-29%2009-43-59.png)

![Screenshot 2](screenshots/Virtual%20environment%20testing/Screenshot%20from%202026-04-29%2009-44-18.png)

![Screenshot 3](screenshots/Virtual%20environment%20testing/Screenshot%20from%202026-04-29%2009-44-39.png)

![Screenshot 4](screenshots/Virtual%20environment%20testing/Screenshot%20from%202026-04-29%2009-45-55.png)

These screenshots demonstrate the Gazebo simulation environment with the ROSbot model spawned, LiDAR visualization, and RViz2 integration.

---

# Comparison: TortoiseBot vs ROSbot

| Aspect | TortoiseBot (ros2_amr) | ROSbot (rosbotvem) |
|--------|----------------------|-------------------|
| **Type** | Physical robot | Gazebo simulation |
| **Build** | 7 packages | 1 package |
| **Robot Mass** | 1.13 kg (body) | 5.28 kg (body) |
| **Wheel Radius** | 0.0325 m | 0.05 m |
| **Wheel Separation** | 0.17 m | 0.2 m |
| **Drive Wheels** | 2 + 1 castor | 2 + 2 castors |
| **LiDAR** | LD19 (360 deg, 0.02-12m) | GPU LiDAR (160 deg FOV, 0.08-10m) |
| **Motor Control** | GPIO PWM (real hardware) | Gazebo DiffDrive plugin |
| **Odometry** | Cartographer scan matching | Gazebo DiffDrive plugin |
| **SLAM** | Cartographer | Not included (can be added) |
| **Navigation** | Nav2 (MPPI controller) | Not included (can be added) |
| **Teleop** | Built-in (teleop_twist_keyboard) | External (use any Twist publisher) |
| **Mesh Format** | Collada (.dae) | STL (.stl) |
| **Collision Meshes** | Same as visual (or convex variants) | Same as visual |
| **ROS-Gazebo Bridge** | Not needed (real hardware) | ros_gz_bridge (5 topics) |
| **Map Files** | room1.yaml, room2.yaml | None (simulation) |
| **TF Frames** | base_link, lidar, camera, imu | base_link, lidar_1, caster wheels |
| **Gazebo Plugins** | DiffDrive, LiDAR, Camera | DiffDrive, LiDAR, JointState, Sensors |
| **ROS2 Version** | Humble/Foxy | Humble (uses ros_gz_sim) |
| **Gazebo Version** | Classic Gazebo (via libgazebo) | Gazebo Sim (Ignition) |
