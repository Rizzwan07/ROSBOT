# Architecture Documentation

## Overview

TortoiseBot is a differential-drive Autonomous Mobile Robot built on ROS2. The system is organized into 7 packages that handle distinct layers of the robot stack: sensor drivers, physical description, hardware interface, manual control, SLAM, autonomous navigation, and orchestration.

---

## Component Hierarchy

```
Level 0: Hardware Layer
  - LD LiDAR LD19 (serial /dev/ttyUSB0, 230400 baud)
  - L298N/L293D Motor Driver (GPIO PWM pins 12, 13)
  - Raspberry Pi GPIO (direction pins 5, 6, 16, 20)

Level 1: Driver Layer
  - ldlidar_ros2/demo.cpp (C++ ROS2 node, LaserScan + PointCloud publishers)
  - tortoisebot_firmware/differential.py (Python ROS2 node, /cmd_vel subscriber, GPIO publisher)

Level 2: Description Layer
  - tortoisebot_description/ URDF/Xacro models
  - robot_state_publisher (processes Xacro, publishes /robot_description and TF)
  - joint_state_publisher (publishes joint states)
  - static_transform_publisher (base_link -> base_laser)

Level 3: Application Layer
  - tortoisebot_control/teleop_twist_keyboard.py (keyboard -> /cmd_vel)
  - tortoisebot_slam/ Cartographer (scan -> map building + localization)
  - tortoisebot_navigation/ Nav2 (map -> path planning -> /cmd_vel)

Level 4: Orchestration Layer
  - tortoisebot_bringup/autobringup.launch.py (launches everything)
  - tortoisebot_bringup/bringup.launch.py (launches sensors only)
```

---

## Launch Dependency Graph

### autobringup.launch.py (Full Bringup)

```
autobringup.launch.py
  |
  +-- SetEnvironmentVariable (RCUTILS_LOGGING_BUFFERED_STREAM)
  |
  +-- DeclareLaunchArgument: use_sim_time (default: False)
  +-- DeclareLaunchArgument: exploration (default: True)
  +-- DeclareLaunchArgument: model (default: tortoisebotreal.xacro)
  +-- DeclareLaunchArgument: map (default: room1.yaml)
  +-- DeclareLaunchArgument: rvizconfig (default: full.rviz)
  |
  +-- rviz2 node (visualization)
  |
  +-- state_publisher.launch.py (included)
  |     +-- robot_state_publisher (real robot model, unless use_sim_time)
  |     +-- joint_state_publisher
  |
  +-- robot_state_publisher node (Xacro processing)
  +-- joint_state_publisher node
  |
  +-- ldlidar_ros2/ld19.launch.py (included, only if NOT use_sim_time)
  |     +-- ldlidar_ros2_node (LiDAR driver)
  |     +-- static_transform_publisher (base_link -> base_laser)
  |
  +-- differential.py (included, only if NOT use_sim_time)
  |     (GPIO motor control)
  |
  +-- navigation.launch.py (included)
  |     +-- nav2_bringup/bringup_launch.py
  |           +-- controller_server
  |           +-- planner_server
  |           +-- bt_navigator
  |           +-- behavior_server
  |           +-- waypoint_follower
  |           +-- velocity_smoother
  |           +-- collision_monitor
  |
  +-- cartographer.launch.py (included)
  |     +-- cartographer_node (SLAM engine)
  |     +-- cartographer_occupancy_grid_node
  |
  +-- nav2_map_server (only if NOT exploration)
  +-- nav2_lifecycle_manager (only if NOT exploration)
```

### bringup.launch.py (Minimal Bringup)

```
bringup.launch.py
  |
  +-- SetEnvironmentVariable (RCUTILS_LOGGING_BUFFERED_STREAM)
  |
  +-- DeclareLaunchArgument: use_sim_time (default: False)
  +-- DeclareLaunchArgument: model
  +-- DeclareLaunchArgument: rvizconfig
  |
  +-- rviz2 node
  +-- state_publisher.launch.py (included)
  +-- robot_state_publisher node
  +-- joint_state_publisher node
  +-- ldlidar_ros2/ld19.launch.py (included, only if NOT use_sim_time)
  +-- differential.py (included, only if NOT use_sim_time)
```

---

## Topic Map

### Publishers

| Topic | Message Type | Publisher | Description |
|-------|-------------|-----------|-------------|
| `/scan` | sensor_msgs/LaserScan | ldlidar_ros2_node | 2D laser scan data from LD19 |
| `/pointcloud2d` | sensor_msgs/PointCloud | ldlidar_ros2_node | 2D point cloud for visualization |
| `/cmd_vel` | geometry_msgs/Twist | teleop_twist_keyboard / Nav2 | Velocity commands |
| `/odom` | nav_msgs/Odometry | Cartographer / Gazebo plugin | Odometry estimate |
| `/robot_description` | std_msgs/String | robot_state_publisher | URDF XML |
| `/map` | nav_msgs/OccupancyGrid | cartographer_occupancy_grid_node / map_server | 2D occupancy grid |
| `/tf` | tf2_msgs/TFMessage | robot_state_publisher, Cartographer, static_transform_publisher | Transform tree |
| `/lpwm` | std_msgs/Int32 | differential.py | Left motor PWM value (0-100) |
| `/rpwm` | std_msgs/Int32 | differential.py | Right motor PWM value (0-100) |
| `/ldir` | std_msgs/Bool | differential.py | Left motor direction (True=forward) |
| `/rdir` | std_msgs/Bool | differential.py | Right motor direction (True=forward) |

### Subscribers

| Topic | Message Type | Subscriber | Description |
|-------|-------------|-----------|-------------|
| `/scan` | sensor_msgs/LaserScan | Cartographer, Nav2 costmaps | Obstacle detection |
| `/cmd_vel` | geometry_msgs/Twist | differential.py (robot) / Gazebo plugin (sim) | Motor control |
| `/odom` | nav_msgs/Odometry | Nav2 controller, EKF filter | Pose tracking |
| `/map` | nav_msgs/OccupancyGrid | Nav2 global costmap, RViz | Map display |

---

## TF Frame Relationships

```
Fixed Frames:
  map        - World reference frame, provided by Cartographer or map_server
  odom       - Odometry reference frame, continuous but drifts over time
  base_link  - Robot body center, origin of all robot-relative frames

Sensor Frames:
  lidar      - LiDAR sensor origin (offset from base_link: x=0.03275, z=0.167)
  base_laser - Alternate LiDAR frame from ld19.launch.py (offset: z=0.18)
  camera_link - Camera sensor origin
  camera_holder - Camera mounting bracket
  imu_link   - IMU sensor origin (offset: z=0.11)

Moving Frames:
  wheel_left  - Left wheel (continuous rotation)
  wheel_right - Right wheel (continuous rotation)
  castor_wheel - Rear support wheel (fixed to base_link)
```

### TF Publishers

| Transform | Publisher | Method |
|-----------|-----------|--------|
| map -> odom | Cartographer | Pose graph optimization, scan matching |
| odom -> base_link | Gazebo diff_drive plugin (sim) or wheel encoders (robot) | Kinematic integration |
| base_link -> lidar | URDF joint definition (fixed) | Static |
| base_link -> camera_holder | URDF joint definition (fixed) | Static |
| base_link -> imu_link | URDF joint definition (fixed) | Static |
| base_link -> base_laser | static_transform_publisher in ld19.launch.py | Static (0, 0, 0.18, 0, 0, 0) |

---

## Nav2 Stack Architecture

```
+-------------------------------------------------------------------+
|                        Nav2 Stack                                  |
+-------------------------------------------------------------------+
|                                                                   |
|  +-------------------+                                            |
|  |  BT Navigator     |  Behavior tree execution                   |
|  |  (navigate_to_pose|  Manages high-level navigation behavior     |
|  |   /navigate_through|                                           |
|  |   _poses)          |                                            |
|  +--------+----------+                                            |
|           |                                                       |
|  +--------v----------+     +------------------+                   |
|  | Planner Server    |---->| Global Costmap   |                   |
|  | (NavfnPlanner)    |     | - static_layer   |                   |
|  | A* or Dijkstra    |     | - obstacle_layer |                   |
|  +--------+----------+     | - inflation_layer|                   |
|           |                +------------------+                   |
|  +--------v----------+                                            |
|  | Controller Server |     +------------------+                   |
|  | (MPPI or DWB)     |<--->| Local Costmap    |                   |
|  | Trajectory gen    |     | - voxel_layer    |                   |
|  | 20Hz frequency    |     | - inflation_layer|                   |
|  +--------+----------+     +------------------+                   |
|           |                                                       |
|  +--------v----------+                                            |
|  | Velocity Smoother |                                            |
|  | Smooths commands  |                                            |
|  | max_vel: 0.5 m/s  |                                            |
|  +--------+----------+                                            |
|           |                                                       |
|  +--------v----------+                                            |
|  | Collision Monitor |                                            |
|  | Footprint check   |                                            |
|  | 1.2s look-ahead   |                                            |
|  +--------+----------+                                            |
|           |                                                       |
|           v                                                       |
|       /cmd_vel                                                    |
|                                                                   |
+-------------------------------------------------------------------+
```

---

## SLAM Architecture (Cartographer)

```
+-------------------------------------------------------------------+
|                     Cartographer SLAM                              |
+-------------------------------------------------------------------+
|                                                                   |
|  /scan (LaserScan)                                                |
|     |                                                             |
|     v                                                             |
|  +-------------------+                                            |
|  | cartographer_node |                                            |
|  |                   |                                            |
|  | TrajectoryBuilder |                                            |
|  |   - Scan matching |                                            |
|  |     (real-time    |                                            |
|  |      correlative) |                                            |
|  |   - Submap        |                                            |
|  |     building      |                                            |
|  |                   |                                            |
|  | PoseGraph         |                                            |
|  |   - Loop closure  |                                            |
|  |     detection     |                                            |
|  |   - Optimization  |                                            |
|  |     (every 35     |                                            |
|  |      nodes)       |                                            |
|  +--------+----------+                                            |
|           |                                                       |
|     +-----+-----+                                                 |
|     |           |                                                 |
|     v           v                                                 |
|  /tf          /submap_list                                        |
|  (map->odom)                                                       |
|               |                                                   |
|               v                                                   |
|  +---------------------------+                                    |
|  | cartographer_occupancy_   |                                    |
|  | grid_node                 |                                    |
|  |                           |                                    |
|  | Converts submaps to       |                                    |
|  | 2D occupancy grid         |                                    |
|  | Resolution: 0.05m         |                                    |
|  | Publish period: 1.0s      |                                    |
|  +---------------------------+                                    |
|           |                                                       |
|           v                                                       |
|       /map                                                        |
|                                                                   |
+-------------------------------------------------------------------+
```

---

## Differential Drive Kinematics

The firmware node implements standard differential drive inverse kinematics:

```
Input: /cmd_vel
  linear.x  = v   (forward velocity, m/s)
  angular.z = w   (angular velocity, rad/s)

Equations:
  Vr + Vl = 2 * v
  Vr - Vl = w * L    (L = wheel_separation = 0.17m)

Solving:
  Vr = v + (w * L) / 2
  Vl = v - (w * L) / 2

PWM conversion:
  PWM = |V| / max_speed
  max_speed = (2 * pi * wheel_radius * motor_rpm) / 60
            = (2 * pi * 0.0325 * 200) / 60
            = 0.6807 m/s

  PWM clamped to [0.15, 1.0]
```

---

## Robot Physical Model

```
                    Top View
        +---------------------------+
        |                           |
        |    LIDAR (center)         |
        |                           |
   left |                           | right
  wheel |                           | wheel
  (y=+7.8cm)                   (y=-7.8cm)
        |                           |
        |  CAMERA (front)           |
        |                           |
        +---------------------------+
                    |
                castor wheel (rear)

        Side View
        +--------+
        | LIDAR  |  z=0.167m
        +---+----+
            |
        +---+--------+
        |   BASE     |  z=0 (reference)
        |            |
        +-----+------+
              |
        castor wheel
        z=-0.0049m
```

---

## Node Lifecycle

```
Node Startup Sequence (autobringup.launch.py):

1. Set environment variables (logging)
2. Declare launch arguments
3. Launch state_publisher.launch.py
   a. robot_state_publisher processes Xacro -> URDF
   b. joint_state_publisher starts
4. Launch LiDAR driver (ld19.launch.py)
   a. Opens serial port /dev/ttyUSB0
   b. Verifies LiDAR communication
   c. Begins publishing /scan and /pointcloud2d
5. Launch differential.py
   a. Initializes GPIO pins
   b. Subscribes to /cmd_vel
6. Launch Cartographer
   a. cartographer_node starts SLAM
   b. cartographer_occupancy_grid_node begins publishing /map
7. Launch Nav2
   a. controller_server
   b. planner_server
   c. bt_navigator
   d. behavior_server
   e. velocity_smoother
   f. collision_monitor
8. Launch RViz2 for visualization
9. If exploration=False: launch map_server + lifecycle_manager
```

---

## Simulation vs Real Robot

| Aspect | Real Robot | Simulation (Gazebo) |
|--------|-----------|-------------------|
| LiDAR | ldlidar_ros2/demo.cpp (serial port) | Gazebo ray sensor plugin |
| Motor control | differential.py (GPIO PWM) | Gazebo diff_drive plugin |
| Odometry | Wheel encoders (not implemented) or scan matching | Gazebo diff_drive plugin |
| URDF model | tortoisebotreal.xacro | tortoisebot_simple.xacro + Gazebo plugins |
| Nav2 controller | MPPI (model predictive) | DWB (dynamic window) |
| Robot radius | 0.22m | 0.1m |
| Inflation radius | 0.70m | 0.2m |
| use_sim_time | False | True |
