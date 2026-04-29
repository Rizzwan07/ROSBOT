# Configuration Reference

All parameter files and their explanations.

---

## Nav2 Parameters (Robot)

File: `tortoisebot_navigation/config/nav2_params_robot.yaml`

### bt_navigator

| Parameter | Value | Description |
|-----------|-------|-------------|
| global_frame | map | Reference frame for global planning |
| robot_base_frame | base_link | Robot body frame |
| odom_topic | /odom | Odometry topic |
| bt_loop_duration | 10 | Behavior tree loop duration in milliseconds |
| default_server_timeout | 20 | Default timeout for server calls in seconds |
| wait_for_service_timeout | 1000 | Wait time for service availability in ms |
| action_server_result_timeout | 900.0 | Action result timeout in seconds (15 min) |
| navigators | [navigate_to_pose, navigate_through_poses] | Available navigation modes |
| error_code_names | [compute_path_error_code, follow_path_error_code] | Error tracking |

### controller_server

| Parameter | Value | Description |
|-----------|-------|-------------|
| controller_frequency | 20.0 Hz | How often the controller runs |
| costmap_update_timeout | 0.30 s | Max time for costmap update |
| min_x_velocity_threshold | 0.001 m/s | Minimum X velocity to consider |
| min_y_velocity_threshold | 0.5 m/s | Minimum Y velocity (not used for diff drive) |
| min_theta_velocity_threshold | 0.001 rad/s | Minimum angular velocity |
| failure_tolerance | 0.3 s | Time before declaring failure |
| progress_checker_plugins | [progress_checker] | Progress monitoring plugin |
| goal_checker_plugins | [general_goal_checker] | Goal achievement checker |
| controller_plugins | [FollowPath] | Controller plugin list |

#### progress_checker

| Parameter | Value | Description |
|-----------|-------|-------------|
| plugin | nav2_controller::SimpleProgressChecker | Plugin type |
| required_movement_radius | 0.5 m | Minimum movement to count as progress |
| movement_time_allowance | 10.0 s | Time allowed without progress |

#### general_goal_checker

| Parameter | Value | Description |
|-----------|-------|-------------|
| plugin | nav2_controller::SimpleGoalChecker | Plugin type |
| stateful | True | Remember previous state |
| xy_goal_tolerance | 0.25 m | Distance tolerance for goal |
| yaw_goal_tolerance | 0.25 rad | Orientation tolerance for goal |

#### FollowPath (MPPI Controller)

| Parameter | Value | Description |
|-----------|-------|-------------|
| plugin | nav2_mppi_controller::MPPIController | Model Predictive Path Integral |
| time_steps | 56 | Number of time steps in prediction horizon |
| model_dt | 0.05 s | Time step duration |
| batch_size | 2000 | Number of sampled trajectories |
| ax_max | 3.0 m/s^2 | Max forward acceleration |
| ax_min | -3.0 m/s^2 | Max deceleration |
| ay_max | 3.0 m/s^2 | Max lateral acceleration |
| az_max | 3.5 rad/s^2 | Max angular acceleration |
| vx_std | 0.2 | Velocity noise std dev (X) |
| vy_std | 0.2 | Velocity noise std dev (Y) |
| wz_std | 0.4 | Angular velocity noise std dev |
| vx_max | 0.5 m/s | Max forward speed |
| vx_min | -0.35 m/s | Max reverse speed |
| vy_max | 0.5 m/s | Max lateral speed |
| wz_max | 1.9 rad/s | Max angular speed |
| iteration_count | 1 | Optimization iterations per step |
| prune_distance | 1.7 m | Distance to prune old trajectory |
| transform_tolerance | 0.1 s | TF lookup tolerance |
| temperature | 0.3 | Sampling temperature (higher = more exploration) |
| gamma | 0.015 | Discount factor for future costs |
| motion_model | DiffDrive | Robot kinematics model |
| visualize | true | Show trajectory visualization |
| regenerate_noises | true | Regenerate noise each iteration |

**MPPI Critics** (trajectory evaluators):

| Critic | Weight | Description |
|--------|--------|-------------|
| ConstraintCritic | 4.0 | Penalizes constraint violations |
| CostCritic | 3.81 | Penalizes proximity to obstacles |
| GoalCritic | 5.0 | Penalizes distance to goal |
| GoalAngleCritic | 3.0 | Penalizes orientation error at goal |
| PathAlignCritic | 14.0 | Penalizes deviation from global path |
| PathFollowCritic | 5.0 | Penalizes falling behind on path |
| PathAngleCritic | 2.0 | Penalizes heading deviation from path |
| PreferForwardCritic | 5.0 | Penalizes backward movement |

### local_costmap

| Parameter | Value | Description |
|-----------|-------|-------------|
| update_frequency | 5.0 Hz | How often to update costmap |
| publish_frequency | 2.0 Hz | How often to publish costmap |
| global_frame | odom | Reference frame (odometry) |
| robot_base_frame | base_link | Robot frame |
| rolling_window | true | Moves with robot |
| width | 3 m | Costmap width |
| height | 3 m | Costmap height |
| resolution | 0.05 m | Cell size |
| robot_radius | 0.22 m | Robot footprint radius |

**inflation_layer**:
- cost_scaling_factor: 3.0 (how fast cost decreases with distance)
- inflation_radius: 0.70 m (max distance for inflation)

**voxel_layer**:
- origin_z: 0.0 m
- z_resolution: 0.05 m
- z_voxels: 16 (layers of 3D voxel grid)
- max_obstacle_height: 2.0 m
- observation_sources: scan
- scan topic: /scan
- raytrace_max_range: 3.0 m
- obstacle_max_range: 2.5 m

### global_costmap

| Parameter | Value | Description |
|-----------|-------|-------------|
| update_frequency | 1.0 Hz | Update rate (slower than local) |
| publish_frequency | 1.0 Hz | Publish rate |
| global_frame | map | Reference frame (global) |
| robot_base_frame | base_link | Robot frame |
| robot_radius | 0.22 m | Robot footprint radius |
| resolution | 0.05 m | Cell size |
| track_unknown_space | true | Distinguish unknown from free space |

**inflation_layer**:
- cost_scaling_factor: 3.0
- inflation_radius: 0.7 m

**obstacle_layer**:
- scan topic: /scan
- raytrace_max_range: 3.0 m
- obstacle_max_range: 2.5 m

### planner_server

| Parameter | Value | Description |
|-----------|-------|-------------|
| expected_planner_frequency | 20.0 Hz | Expected planning rate |
| costmap_update_timeout | 1.0 s | Max costmap update time |
| planner_plugins | [GridBased] | Planner plugin list |

**GridBased (NavfnPlanner)**:
- plugin: nav2_navfn_planner::NavfnPlanner
- tolerance: 0.5 m (acceptable distance from exact goal)
- use_astar: false (use Dijkstra instead)
- allow_unknown: true (plan through unknown space)

### behavior_server

| Parameter | Value | Description |
|-----------|-------|-------------|
| cycle_frequency | 10.0 Hz | Behavior execution rate |
| behavior_plugins | [spin, backup, drive_on_heading, assisted_teleop, wait] | Available behaviors |
| local_frame | odom | Local reference frame |
| global_frame | map | Global reference frame |
| robot_base_frame | base_link | Robot frame |
| transform_tolerance | 0.1 s | TF lookup tolerance |
| simulate_ahead_time | 2.0 s | How far ahead to simulate |
| max_rotational_vel | 1.0 rad/s | Max spin speed |
| min_rotational_vel | 0.4 rad/s | Min spin speed |
| rotational_acc_lim | 3.2 rad/s^2 | Max rotational acceleration |

### waypoint_follower

| Parameter | Value | Description |
|-----------|-------|-------------|
| loop_rate | 20 Hz | Waypoint processing rate |
| stop_on_failure | false | Continue on waypoint failure |
| action_server_result_timeout | 900.0 s | Result timeout |
| waypoint_task_executor_plugin | wait_at_waypoint | Plugin for waypoint actions |

**wait_at_waypoint**:
- enabled: True
- waypoint_pause_duration: 200 (time to wait at each waypoint)

### velocity_smoother

| Parameter | Value | Description |
|-----------|-------|-------------|
| smoothing_frequency | 20.0 Hz | Smoothing rate |
| scale_velocities | False | Don't scale down velocities |
| feedback | OPEN_LOOP | No feedback from robot |
| max_velocity | [0.5, 0.0, 2.0] | Max [vx, vy, wz] |
| min_velocity | [-0.5, 0.0, -2.0] | Min [vx, vy, wz] |
| max_accel | [2.5, 0.0, 3.2] | Max [ax, ay, az] |
| max_decel | [-2.5, 0.0, -3.2] | Max deceleration |
| odom_topic | odom | Odometry source |
| deadband_velocity | [0.0, 0.0, 0.0] | Deadband threshold |
| velocity_timeout | 1.0 s | Timeout without velocity input |

### collision_monitor

| Parameter | Value | Description |
|-----------|-------|-------------|
| base_frame_id | base_link | Robot frame |
| odom_frame_id | odom | Odometry frame |
| cmd_vel_in_topic | cmd_vel_smoothed | Input velocity topic |
| cmd_vel_out_topic | cmd_vel | Output velocity topic |
| transform_tolerance | 0.2 s | TF tolerance |
| source_timeout | 1.0 s | Sensor data timeout |
| base_shift_correction | True | Compensate for robot movement |

**FootprintApproach polygon**:
- type: polygon
- action_type: approach
- time_before_collision: 1.2 s
- simulation_time_step: 0.1 s
- min_points: 6

**scan observation**:
- type: scan
- topic: scan
- min_height: 0.15 m
- max_height: 2.0 m

---

## Nav2 Parameters (Simulation)

File: `tortoisebot_navigation/config/nav2_params_simulation.yaml`

Key differences from robot params:

| Parameter | Robot | Simulation | Reason |
|-----------|-------|------------|--------|
| Controller | MPPI | DWB | DWB is more stable in simulation |
| max_vel_x | 0.5 m/s | 0.26 m/s | Simulation has lower speed limits |
| robot_radius | 0.22 m | 0.1 m | Different robot model in simulation |
| local costmap size | 3x3 m | 1x1 m | Smaller window in simulation |
| inflation_radius | 0.70 m | 0.2 m | Tighter inflation for smaller robot |
| cost_scaling_factor | 3.0 | 0.8 | Different cost scaling |
| use_sim_time | (default false) | True | Simulation uses Gazebo clock |

---

## Cartographer Configuration

File: `tortoisebot_slam/config/slam.lua`

### Frame Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| map_frame | map | Global map frame name |
| tracking_frame | base_link | Frame being tracked (robot body) |
| published_frame | base_link | Frame to publish pose for |
| odom_frame | odom | Odometry frame name |
| provide_odom_frame | true | Cartographer publishes map->odom |
| publish_frame_projected_to_2d | true | Flatten to 2D (ignore Z) |

### Sensor Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| use_odometry | false | Do not use wheel encoder odometry |
| use_nav_sat | false | No GPS |
| use_landmarks | false | No landmark observations |
| num_laser_scans | 1 | One 2D laser scan input |
| num_point_clouds | 0 | No 3D point cloud input |
| lookup_transform_timeout_sec | 0.2 | TF lookup timeout |

### Publishing Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| submap_publish_period_sec | 0.3 | Submap publish rate |
| pose_publish_period_sec | 0.005 | Pose publish rate (200 Hz) |
| trajectory_publish_period_sec | 0.03 | Trajectory publish rate |

### Sampling Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| rangefinder_sampling_ratio | 1.0 | Use all laser scans |
| odometry_sampling_ratio | 1.0 | Use all odometry data |
| imu_sampling_ratio | 1.0 | Use all IMU data |

### Trajectory Builder 2D

| Parameter | Value | Description |
|-----------|-------|-------------|
| min_range | 0.05 m | Ignore readings closer than 5 cm |
| max_range | 8.0 m | Ignore readings farther than 8 m |
| missing_data_ray_length | 8.5 m | Length for rays with no return |
| use_imu_data | false | No IMU input |
| use_online_correlative_scan_matching | true | Real-time scan matching |
| linear_search_window | 0.1 m | Max translation for scan matching |
| translation_delta_cost_weight | 10.0 | Cost weight for translation |
| rotation_delta_cost_weight | 0.1 | Cost weight for rotation |
| motion_filter.max_angle_radians | 0.2 deg | Min rotation to process new scan |
| num_accumulated_range_data | 1 | Single scan per step |

### Pose Graph

| Parameter | Value | Description |
|-----------|-------|-------------|
| constraint_builder.min_score | 0.65 | Loop closure confidence threshold |
| global_localization_min_score | 0.65 | Global localization threshold |
| optimization_problem.huber_scale | 100 | Robust loss function scale |
| optimize_every_n_nodes | 35 | Run optimization every 35 poses |

---

## EKF Configuration

File: `tortoisebot_slam/config/ekf.yaml`

### General Settings

| Parameter | Value | Description |
|-----------|-------|-------------|
| frequency | 30.0 Hz | Filter output rate |
| two_d_mode | false | 3D mode (but practically 2D) |
| publish_acceleration | true | Publish acceleration estimates |
| publish_tf | true | Publish odom->base_link transform |

### Frame Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| map_frame | map | Map frame name |
| odom_frame | odom | Odometry frame name |
| base_link_frame | base_link | Robot frame name |
| world_frame | odom | World frame (determines filter mode) |

### Input Sources

**odom0: odom**
Configuration: `[true, true, true, false, false, false, false, false, false, false, false, true, false, false, false]`

Fused values:
- Position X: true
- Position Y: true
- Position Z: true
- Yaw velocity: true

**imu0: /imu**
Configuration: `[false, false, false, true, true, true, false, false, false, false, false, false, false, false, false]`

Fused values:
- Roll: true
- Pitch: true
- Yaw: true

---

## LiDAR Configuration

File: `ldlidar_ros2/launch/ld19.launch.py`

### Node Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| product_name | LDLiDAR_LD19 | LiDAR model identifier |
| laser_scan_topic_name | scan | Output topic for LaserScan |
| point_cloud_2d_topic_name | pointcloud2d | Output topic for PointCloud |
| frame_id | base_laser | TF frame for sensor data |
| port_name | /dev/ttyUSB0 | Serial port |
| serial_baudrate | 230400 | Serial communication speed |
| laser_scan_dir | True | Counterclockwise scanning |
| enable_angle_crop_func | False | Angle cropping disabled |
| angle_crop_min | 135.0 deg | Crop start angle |
| angle_crop_max | 225.0 deg | Crop end angle |
| range_min | 0.02 m | Minimum valid range |
| range_max | 12.0 m | Maximum valid range |

### Static Transform

Arguments: `0 0 0.18 0 0 0 base_link base_laser`

Translation: (0, 0, 0.18) meters
Rotation: (0, 0, 0) radians
Parent: base_link
Child: base_laser

---

## Motor Parameters

Defined in: `tortoisebot_firmware/scripts/differential.py`

| Parameter | Value | Unit | Description |
|-----------|-------|------|-------------|
| motor_rpm | 200 | RPM | Motor maximum speed |
| wheel_diameter | 0.065 | m | Wheel diameter |
| wheel_separation | 0.17 | m | Distance between wheels |
| wheel_radius | 0.0325 | m | Calculated from diameter |
| circumference | 0.2042 | m | Wheel circumference |
| max_speed | 0.6807 | m/s | Maximum robot linear speed |
| max_pwm_val | 1.0 | normalized | Maximum PWM (gpiozero scale) |
| min_pwm_val | 0.15 | normalized | Minimum PWM to overcome static friction |

### GPIO Pin Mapping

| Signal | GPIO Pin | Direction |
|--------|----------|-----------|
| leftEn (PWM) | 13 | Output |
| rightEn (PWM) | 12 | Output |
| leftForward | 6 | Output |
| leftBackward | 5 | Output |
| rightForward | 16 | Output |
| rightBackward | 20 | Output |
