# Package Documentation

Complete file-by-file breakdown of every package in the workspace.

---

## Package 1: ldlidar_ros2

**Build type**: ament_cmake (C++)
**Purpose**: ROS2 driver for LD Robot LiDAR sensors (LD06, LD14, LD14P, LD19)

### src/demo.cpp

**Role**: Main entry point, ROS2 node that reads LiDAR data from serial port and publishes ROS2 messages.

**Execution flow**:
1. Initialize ROS2: `rclcpp::init(argc, argv)`
2. Create node `ldlidar_published`
3. Declare and load 12 parameters (product name, topics, frame ID, serial port, scan direction, angle crop settings, range limits)
4. Create LiDAR driver instance: `LDLidarDriverLinuxInterface::Create()`
5. Connect to serial port
6. Verify LiDAR communication with 3500ms timeout
7. Start LiDAR driver
8. Create two publishers: LaserScan and PointCloud
9. Main loop at 10Hz:
   - Call `GetLaserScanData()` with 1500ms timeout
   - On NORMAL status: convert and publish data
   - On DATA_TIME_OUT: log error
   - On DATA_WAIT: skip (no data ready)
10. On shutdown: stop driver, disconnect, destroy instance, shutdown ROS2

**ToLaserscanMessagePublish function**:
- Takes raw LiDAR points (distance in mm, angle in degrees)
- Calculates angle_increment from beam count
- Fills LaserScan message with ranges and intensities
- Handles NaN for invalid readings (distance=0, intensity=0)
- Applies angle cropping if enabled (masks data within [angle_crop_min, angle_crop_max])
- Handles scan direction: clockwise vs counterclockwise indexing

**ToSensorPointCloudMessagePublish function**:
- Converts polar coordinates to Cartesian: `x = r*cos(theta), y = r*sin(theta), z = 0`
- Fills PointCloud message with points and intensity channel
- Adds timeincrement and scantime metadata channels

### include/ros2_api.h

**Role**: Header defining shared structures and includes.

**LaserScanSetting struct fields**:
- `frame_id`: TF frame name for the LiDAR
- `laser_scan_dir`: True=counterclockwise, False=clockwise
- `enable_angle_crop_func`: Enable/disable angle masking
- `angle_crop_min`, `angle_crop_max`: Crop range in degrees
- `range_min`, `range_max`: Valid range in meters

### CMakeLists.txt

- Requires C++14
- Finds dependencies: ament_cmake, rclcpp, sensor_msgs, geometry_msgs
- Includes sdk/ subdirectory (LD Robot SDK build)
- Builds `ldlidar_ros2_node` executable from demo.cpp
- Links: pthread, ldlidar_driver
- Installs executable, launch files, rviz2 configs, scripts

### launch/ld19.launch.py

**Launches two nodes**:
1. `ldlidar_ros2_node` with LD19-specific parameters:
   - product_name: LDLiDAR_LD19
   - laser_scan_topic_name: scan
   - point_cloud_2d_topic_name: pointcloud2d
   - frame_id: base_laser
   - port_name: /dev/ttyUSB0
   - serial_baudrate: 230400
   - laser_scan_dir: True (counterclockwise)
   - enable_angle_crop_func: False
   - angle_crop_min: 135.0, angle_crop_max: 225.0
   - range_min: 0.02m, range_max: 12.0m
2. `static_transform_publisher` from tf2_ros:
   - Arguments: `0 0 0.18 0 0 0 base_link base_laser`
   - Creates fixed TF transform: base_link -> base_laser at z=0.18m

### Other launch files (ld06, ld14, ld14p)

Same structure as ld19.launch.py but with product_name changed to match the specific LiDAR model.

---

## Package 2: tortoisebot_firmware

**Build type**: ament_cmake with Python support
**Purpose**: Bridges ROS2 velocity commands to physical motor PWM signals via Raspberry Pi GPIO

### scripts/differential.py

**Role**: Main motor control node. Subscribes to /cmd_vel and drives motors.

**Constants**:
```python
motor_rpm = 200
wheel_diameter = 0.065m
wheel_separation = 0.17m
wheel_radius = 0.0325m
circumference = 0.2042m
max_speed = 0.6807 m/s
max_pwm_val = 1.0 (gpiozero normalized)
min_pwm_val = 0.15
```

**GPIO pin assignments**:
- Left motor PWM: GPIO 13
- Right motor PWM: GPIO 12
- Left forward: GPIO 6, Left backward: GPIO 5
- Right forward: GPIO 16, Right backward: GPIO 20

**Differential class**:
- Subscribes to `cmd_vel` topic (Twist messages)
- Publishers: `lpwm`, `rpwm` (Int32), `ldir`, `rdir` (Bool)
- callback method implements inverse kinematics:
  ```
  VrplusVl = 2 * linear_vel
  VrminusVl = angular_vel * wheel_separation
  right_vel = (VrplusVl + VrminusVl) / 2
  left_vel = VrplusVl - right_vel
  ```
- Calls stop() or wheel_vel_executer() based on computed velocities

**stop function**:
- Sets both PWM values to 0
- Sets all direction pins HIGH (brake mode)
- Publishes zero PWM and direction True to diagnostic topics

**wheel_vel_executer function**:
- Normalizes velocity to PWM: `PWM = |velocity| / max_speed`
- Clamps PWM to [min_pwm_val, max_pwm_val]
- Sets direction pins based on sign of velocity
- Publishes PWM and direction values to diagnostic topics

### scripts/1ms.py

**Role**: Simple test script. Publishes a single forward velocity command (1.0 m/s) then stops.

### CMakeLists.txt

- Finds: ament_cmake, ament_cmake_python, rclcpp, rclpy
- Installs Python package: `ament_python_install_package(${PROJECT_NAME})`
- Installs differential.py as executable
- Note: 1ms.py is not installed (only used for local testing)

---

## Package 3: tortoisebot_control

**Build type**: ament_python
**Purpose**: Keyboard teleoperation

### tortoisebot_control/teleop_twist_keyboard.py

**Role**: Reads keyboard input and publishes Twist messages on /cmd_vel.

**Key bindings (normal mode)**:
```
u: forward + turn left   (1, 0, 0, 1)
i: forward               (1, 0, 0, 0)
o: forward + turn right  (1, 0, 0, -1)
j: turn left             (0, 0, 0, 1)
k: stop                  (not mapped, defaults to 0)
l: turn right            (0, 0, 0, -1)
m: backward + turn left  (-1, 0, 0, -1)
,: backward              (-1, 0, 0, 0)
.: backward + turn right (-1, 0, 0, 1)
t: up (+z)               (0, 0, 1, 0)
b: down (-z)             (0, 0, -1, 0)
```

**Key bindings (shift/holonomic mode)**:
```
U: forward + strafe left  (1, 1, 0, 0)
I: forward                (1, 0, 0, 0)
O: forward + strafe right (1, -1, 0, 0)
J: strafe left            (0, 1, 0, 0)
L: strafe right           (0, -1, 0, 0)
M: backward + strafe left (-1, 1, 0, 0)
<: backward               (-1, 0, 0, 0)
>: backward + strafe right(-1, -1, 0, 0)
```

**Speed modifiers**:
```
q: both * 1.1
z: both * 0.9
w: linear * 1.1
x: linear * 0.9
e: angular * 1.1
c: angular * 0.9
```

**Default speeds**: linear=0.5 m/s, angular=1.0 rad/s

**Output**: geometry_msgs/Twist on /cmd_vel at 10Hz (rate=1, but publishes on every keypress)

### setup.py

- Package name: tortoisebot_control
- Entry point: `teleop_twist_keyboard = tortoisebot_control.teleop_twist_keyboard:main`
- Uses ament_python build type

### test/test_copyright.py, test/test_flake8.py, test/test_pep257.py

Standard ament_python linter test stubs.

---

## Package 4: tortoisebot_description

**Build type**: ament_cmake
**Purpose**: Robot physical model definition, 3D meshes, RViz configuration

### models/urdf/tortoisebotreal.xacro

**Role**: URDF model for the real robot (no Gazebo plugins).

**Links** (8 total):
| Link | Mass (kg) | Visual Mesh | Collision Mesh | Position |
|------|-----------|-------------|----------------|----------|
| base_link | 1.129 | base_link.dae | base_link.dae | (0, 0, 0) |
| wheel_left | 0.044 | wheel_left.dae | wheel_left.dae | (0.000197, -0.0778, -0.032453) |
| wheel_right | 0.044 | wheel_right.dae | wheel_right.dae | (-0.0001, 0.0778, -0.032453) |
| lidar | 0.026 | lidar.dae | lidar.dae | (0.03275, 0.0, -0.167) |
| camera_link | 0.00004 | camera_link.dae | camera_link.dae | (-0.05025, -0.00001, -0.133907) |
| camera_holder | 0.0036 | camera_holder.dae | camera_holder.dae | (-0.03125, 0.0, -0.131063) |
| castor_wheel | 0.0034 | castor_wheel.dae | castor_wheel.dae | (0.0767, 0.0, -0.0049) |
| imu_link | 0 | N/A | N/A | N/A (empty link) |

**Joints** (7 total):
| Joint | Type | Parent | Child | Axis/Offset |
|-------|------|--------|-------|-------------|
| wheel_left_joint | continuous | base_link | wheel_left | Y axis |
| wheel_right_joint | continuous | base_link | wheel_right | Y axis |
| lidar_joint | fixed | base_link | lidar | xyz(-0.03275, 0.0, 0.167) |
| camera_sensor_joint | fixed | camera_holder | camera_link | xyz(0.019, 0.00001, 0.002844) |
| camera_tilt_joint | fixed | base_link | camera_holder | xyz(0.03125, 0.0, 0.131063) |
| castor_joint | fixed | base_link | castor_wheel | xyz(-0.0767, 0.0, 0.0049) |
| imu_joint | fixed | base_link | imu_link | xyz(0.0, 0.0, 0.11) |

All meshes use scale 0.001 (converts from millimeters in the DAE files to meters in URDF).

### models/urdf/tortoisebot_simple.xacro

**Role**: URDF model for Gazebo simulation.

**Differences from tortoisebotreal.xacro**:
- Includes Gazebo plugin files: tortoisebot_physics.gazebo, tortoisebot_plugins.gazebo
- Uses `file://$(find ...)` path format instead of `package://`
- Uses convex mesh variants for collision (computationally efficient for physics)
- Castor wheel uses `<sphere radius="0.005">` instead of mesh
- Inertial values for camera_holder and camera_link are zero (simplified)

### models/urdf/tortoisebot_simple.gazebo

**Role**: Gazebo-specific plugin configurations.

**Plugins**:
1. Differential drive: `libgazebo_ros_diff_drive.so`
   - left_joint: wheel_left_joint, right_joint: wheel_right_joint
   - wheel_separation: 0.17186m, wheel_diameter: 0.065m
   - max_wheel_torque: 20Nm, max_wheel_acceleration: 1.0
   - Publishes odometry and odom->base_link TF
   - odometry_frame: odom, robot_base_frame: base_link

2. LiDAR sensor: `libgazebo_ros_ray_sensor.so`
   - 720 horizontal samples, 360 degree FOV
   - 10Hz update rate
   - Range: 0.05m to 20.0m, resolution: 0.015m
   - Gaussian noise: mean=0, stddev=0.01
   - Output: sensor_msgs/LaserScan on /scan

3. Camera sensor: `libgazebo_ros_camera.so`
   - 410x308 resolution, 30Hz
   - FOV: 0.934 radians (53.5 degrees)
   - Format: RGB8
   - Publishes to /raspicam_node/image

**Friction coefficients**:
- base_link: mu=0.2
- wheels: mu=1.0, kp=500000, kd=10, minDepth=0.001
- lidar, camera, camera_holder: mu=0.2
- castor_wheel: mu=0.1

### models/meshes/converter.py

**Role**: Utility script to auto-generate URDF collision tags from DAE mesh files.

**Process**:
1. Loads each .dae file using trimesh
2. Determines if mesh is box-like or cylinder-like based on extents
3. Computes bounding box centroid for origin
4. Generates URDF `<collision>` XML with appropriate primitive geometry
5. Prints to stdout

### launch/state_publisher.launch.py

**Role**: Launches robot_state_publisher and joint_state_publisher.

**Behavior**:
- Uses `UnlessCondition(use_sim_time)` to load real robot model (tortoisebotreal.xacro)
- robot_state_publisher processes Xacro -> publishes /robot_description and TF tree
- joint_state_publisher publishes joint states for continuous joints (wheels)

### launch/display.launch.py

**Role**: Higher-level launcher for visualization.

**Includes**:
- state_publisher.launch.py (robot model + TF)
- rviz2 with tortoisebot_sensor_display.rviz config

### CMakeLists.txt

- Installs: launch/, models/, rviz/ directories

---

## Package 5: tortoisebot_bringup

**Build type**: ament_cmake
**Purpose**: Master launch orchestration, pre-built maps

### launch/autobringup.launch.py

**Role**: Single-command launch of the entire robot system.

**Launch arguments**:
| Argument | Default | Description |
|----------|---------|-------------|
| use_sim_time | False | Use simulation clock (True for Gazebo) |
| exploration | True | SLAM mode (True) vs navigation mode (False) |
| model | tortoisebotreal.xacro | Path to URDF file |
| map | room1.yaml | Path to map YAML file |
| rvizconfig | full.rviz | Path to RViz configuration |

**Nodes launched**:
1. RViz2 visualization
2. state_publisher.launch.py (robot state + TF)
3. robot_state_publisher (Xacro processing)
4. joint_state_publisher
5. ldlidar_ros2/ld19.launch.py (conditional: not use_sim_time)
6. differential.py (conditional: not use_sim_time)
7. navigation.launch.py (Nav2 stack)
8. cartographer.launch.py (SLAM engine)
9. nav2_map_server (conditional: not exploration)
10. nav2_lifecycle_manager for map_server (conditional: not exploration)

**Key logic**:
- When exploration=True: Cartographer builds map, no map_server needed
- When exploration=False: Cartographer localizes, map_server loads pre-built map
- When use_sim_time=True: LiDAR and firmware nodes are disabled (simulation handles these)
- Note: Line 25 has a bug -- both params_file_sim and params_file_robot reference nav2_params_simulation.yaml

### launch/bringup.launch.py

**Role**: Minimal launch -- sensors and visualization only.

**Difference from autobringup**: No Nav2, no Cartographer, no map_server. Used for teleoperation and sensor debugging.

### maps/room1.yaml

```yaml
image: room1.pgm
mode: trinary
resolution: 0.05
origin: [-2.25, -2.3, 0]
negate: 0
occupied_thresh: 0.65
free_thresh: 0.25
```

Map covers approximately 4.5m x 4.6m area. Resolution is 0.05 meters per pixel. Origin at (-2.25, -2.3) means the bottom-left corner of the image corresponds to map coordinates (-2.25, -2.3).

### maps/room2.yaml

```yaml
image: room2.pgm
resolution: 0.050000
origin: [-100.000000, -100.000000, 0.000000]
negate: 0
occupied_thresh: 0.65
free_thresh: 0.25
```

Larger map with origin at (-100, -100).

### CMakeLists.txt

- Installs: launch/, maps/ directories

---

## Package 6: tortoisebot_slam

**Build type**: ament_cmake
**Purpose**: Cartographer SLAM integration

### launch/cartographer.launch.py

**Role**: Launches Cartographer SLAM nodes.

**Launch arguments**:
| Argument | Default | Description |
|----------|---------|-------------|
| use_sim_time | False | Use simulation clock |
| exploration | True | SLAM mode toggle |
| resolution | 0.05 | Occupancy grid resolution in meters |
| publish_period_sec | 1.0 | Occupancy grid publish rate in seconds |
| configuration_directory | config/ | Path to .lua config files |
| slam_configuration_basename | slam.lua | Config file name |
| localization_configuration_basename | slam.lua | Config file name (same as SLAM) |

**Nodes launched**:
1. `cartographer_node` (package: cartographer_ros)
   - Name: as21_cartographer_node
   - Condition: Always runs (both exploration and non-exploration modes)
   - Subscribes to /scan, publishes /tf (map->odom) and /submap_list
2. `cartographer_occupancy_grid_node` (package: cartographer_ros)
   - Condition: IfCondition(exploration)
   - Converts submaps to 2D occupancy grid on /map topic
   - Resolution and publish period from launch arguments

### config/slam.lua

**Role**: Cartographer configuration. Controls SLAM behavior.

**Frame configuration**:
- map_frame: "map"
- tracking_frame: "base_link"
- published_frame: "base_link"
- odom_frame: "odom"
- provide_odom_frame: true
- publish_frame_projected_to_2d: true

**Sensor configuration**:
- num_laser_scans: 1
- use_odometry: false (relies on scan matching for odometry)
- use_nav_sat: false
- use_landmarks: false
- lookup_transform_timeout_sec: 0.2

**Publishing**:
- submap_publish_period_sec: 0.3
- pose_publish_period_sec: 0.005 (200 Hz)
- trajectory_publish_period_sec: 0.03

**Trajectory Builder 2D**:
- min_range: 0.05m (ignore very close readings)
- max_range: 8.0m (ignore very far readings)
- missing_data_ray_length: 8.5m
- use_imu_data: false
- use_online_correlative_scan_matching: true (real-time scan matching)
- real_time_correlative_scan_matcher.linear_search_window: 0.1m
- real_time_correlative_scan_matcher.translation_delta_cost_weight: 10.0
- real_time_correlative_scan_matcher.rotation_delta_cost_weight: 0.1
- motion_filter.max_angle_radians: 0.2 degrees (process scans only after 0.2 deg rotation)
- num_accumulated_range_data: 1 (single scan per step)

**Pose Graph**:
- constraint_builder.min_score: 0.65 (loop closure confidence threshold)
- constraint_builder.global_localization_min_score: 0.65
- optimization_problem.huber_scale: 100 (robust loss function scale)
- optimize_every_n_nodes: 35 (run optimization every 35 poses)

### config/ekf.yaml

**Role**: Extended Kalman Filter configuration for robot_localization package.

**Parameters**:
- frequency: 30.0 Hz
- two_d_mode: false (but practically 2D)
- publish_acceleration: true
- publish_tf: true
- Frames: map, odom, base_link, world=odom

**Input sources**:
- odom0: "odom" -- fuses position X, position Y, yaw velocity
- imu0: "/imu" -- fuses roll, pitch, yaw orientation

**Configuration matrix format** (5x3 = 15 elements):
```
[pose_x, pose_y, pose_z,
 roll, pitch, yaw,
 vel_x, vel_y, vel_z,
 vel_roll, vel_pitch, vel_yaw,
 acc_x, acc_y, acc_z]
true = fuse this value, false = ignore
```

### CMakeLists.txt

- Installs: launch/, config/ directories

---

## Package 7: tortoisebot_navigation

**Build type**: ament_cmake
**Purpose**: Nav2 navigation stack configuration and waypoint following

### launch/navigation.launch.py

**Role**: Minimal Nav2 wrapper. Launches nav2_bringup/bringup_launch.py.

**Parameters**:
- use_sim_time: true
- map: tortoisebot_bringup/maps/room.yaml (note: this file does not exist)
- params_file: nav2_params.yaml (note: this file does not exist, should be nav2_params_robot.yaml)
- use_localization: False (disables AMCL, relies on Cartographer for localization)

### launch/nav_launch.py

**Role**: Full Nav2 bringup with namespace support, conditional SLAM/localization.

**Launch arguments**:
| Argument | Default | Description |
|----------|---------|-------------|
| namespace | "" | Top-level ROS namespace |
| use_namespace | false | Whether to apply namespace |
| slam | False | Whether to run SLAM |
| map | "" | Path to map YAML |
| use_sim_time | false | Use simulation clock |
| params_file | nav2_params.yaml | Nav2 parameters file |
| autostart | true | Auto-start Nav2 stack |
| use_composition | True | Use component container |
| use_respawn | False | Respawn crashed nodes |
| log_level | info | Logging level |
| use_localization | True | Enable localization |

**Conditional logic**:
- If slam=True AND use_localization=True: launches slam_launch.py
- If slam=False AND use_localization=True: launches localization_launch.py (AMCL)
- Always launches navigation_launch.py (planning + control)

**Components**:
- rclcpp_components container (if use_composition=True)
- Parameter rewriting for namespace support via RewrittenYaml
- TF remappings: /tf -> tf, /tf_static -> tf_static

### scripts/waypoints.py

**Role**: Demonstrates autonomous waypoint navigation using Nav2 FollowWaypoints action.

**GoToGoal class**:
- ROS2 node name: waypoint_follower
- Action client: FollowWaypoints on 'follow_waypoints' action server

**Waypoint generation** (create_waypoints method):
- Creates 3 waypoints along X axis:
  - Waypoint 1: (0.0, 0.0, 0.0) orientation (0, 0, 0, 1)
  - Waypoint 2: (0.5, 0.0, 0.0) orientation (0, 0, 0, 1)
  - Waypoint 3: (1.0, 0.0, 0.0) orientation (0, 0, 0, 1)
- All waypoints use frame_id "map"
- All waypoints face forward (quaternion w=1.0 means no rotation)

**Action flow**:
1. Wait for action server
2. Send goal with all waypoints
3. Receive goal acceptance
4. Log feedback: current waypoint index (throttled to every 2 seconds)
5. Receive result: list of missed waypoints
6. Shutdown

### config/nav2_params_robot.yaml

**Controller server**: MPPI Controller
- controller_frequency: 20.0 Hz
- vx_max: 0.5 m/s, vx_min: -0.35 m/s
- wz_max: 1.9 rad/s
- Motion model: DiffDrive
- 8 critics with weights for trajectory evaluation

**Local costmap**:
- 3m x 3m rolling window, 0.05m resolution
- robot_radius: 0.22m
- Plugins: voxel_layer, inflation_layer
- Inflation radius: 0.70m, cost_scaling_factor: 3.0

**Global costmap**:
- Static map based, 0.05m resolution
- robot_radius: 0.22m
- Plugins: static_layer, obstacle_layer, inflation_layer
- Inflation radius: 0.7m

**Planner server**: NavfnPlanner, tolerance 0.5m, no A*

**Behavior server**: spin, backup, drive_on_heading, wait, assisted_teleop

**Velocity smoother**: max [0.5, 0.0, 2.0], smoothing at 20Hz

**Collision monitor**: footprint approach, 1.2s time before collision

### config/nav2_params_simulation.yaml

**Controller server**: DWB Local Planner
- max_vel_x: 0.26 m/s
- max_vel_theta: 3.0 rad/s
- sim_time: 1.7s
- Critics: RotateToGoal, Oscillation, BaseObstacle, GoalAlign, PathAlign, PathDist, GoalDist

**Local costmap**:
- 1m x 1m rolling window
- robot_radius: 0.1m
- Inflation radius: 0.2m, cost_scaling_factor: 0.8

**Global costmap**:
- robot_radius: 0.1m
- Inflation radius: 0.2m

### CMakeLists.txt

- Installs: launch/, config/ directories
