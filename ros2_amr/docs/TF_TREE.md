# TF Tree Documentation

## Transform Tree Structure

```
                          map
                           |
                    (provided by Cartographer)
                    (scan matching + pose graph)
                           |
                           v
                          odom
                           |
              (provided by odometry source)
              (wheel encoders or Gazebo plugin)
                           |
                      base_link
                   (robot center)
                ____/    |    \____
               /         |         \
              v          v          v
          wheel_left  wheel_right  lidar
           (cont.)      (cont.)    (fixed)
              |            |
              v            v
        castor_wheel   imu_link
         (fixed)        (fixed)
                           |
                           v
                     camera_holder
                      (fixed)
                           |
                           v
                      camera_link
                      (fixed)
```

## Frame Definitions

### map

The world-fixed reference frame. Represents the origin of the occupancy grid map. This frame does not move. Provided by:
- Cartographer during SLAM (builds map and estimates pose)
- AMCL during localization (localizes robot in existing map)

Properties:
- Static origin at (0, 0, 0) of the map image
- Right-handed coordinate system
- Z-axis points up

### odom

The odometry reference frame. Provides continuous robot motion tracking. Provided by:
- Cartographer's pose estimation (when use_odometry=false)
- Wheel encoder integration (when encoders are available)
- Gazebo diff_drive plugin (in simulation)

Properties:
- Origin is where the robot was when localization started
- Continuous (no jumps) but accumulates drift over time
- Used as the world_frame for the EKF filter

### base_link

The robot body reference frame. Represents the center of the robot chassis.

Properties:
- Fixed to the robot body
- All sensor frames are defined relative to this frame
- Z=0 is the ground plane of the robot chassis

### lidar

The LiDAR sensor reference frame. Origin is at the center of the LiDAR scanning plane.

Position relative to base_link:
- x: 0.03275 m (forward)
- y: 0.0 m (centered)
- z: 0.167 m (above base)

### base_laser

Alternate LiDAR frame created by ld19.launch.py static_transform_publisher.

Position relative to base_link:
- x: 0.0 m
- y: 0.0 m
- z: 0.18 m

Note: This frame differs from the lidar frame defined in the URDF. Cartographer uses the lidar frame from /scan message header, which is set to base_laser by the LiDAR driver.

### camera_link

The camera sensor reference frame.

Position relative to base_link (via camera_holder):
- x: -0.05025 + 0.03125 + 0.019 = -0.0000 m (approximately at base_link center in X)
- y: approximately 0.0 m
- z: approximately 0.0 m

### imu_link

The IMU sensor reference frame.

Position relative to base_link:
- x: 0.0 m
- y: 0.0 m
- z: 0.11 m

### wheel_left, wheel_right

The left and right wheel reference frames. These are continuous joints that rotate as the robot moves.

Position relative to base_link:
- wheel_left: (0.000197, -0.0778, -0.032453)
- wheel_right: (-0.0001, 0.0778, -0.032453)

### castor_wheel

The rear castor wheel reference frame.

Position relative to base_link:
- x: 0.0767 m (rear)
- y: 0.0 m
- z: -0.0049 m

## TF Publishers

| Transform | Publishing Node | Update Rate |
|-----------|----------------|-------------|
| map -> odom | Cartographer cartographer_node | 200 Hz (pose_publish_period_sec: 0.005) |
| odom -> base_link | Gazebo diff_drive plugin (sim) or Cartographer | 20 Hz (controller_frequency) |
| base_link -> lidar | robot_state_publisher (from URDF) | Static |
| base_link -> camera_holder | robot_state_publisher (from URDF) | Static |
| camera_holder -> camera_link | robot_state_publisher (from URDF) | Static |
| base_link -> imu_link | robot_state_publisher (from URDF) | Static |
| base_link -> wheel_left | robot_state_publisher (from joint_state_publisher) | 10 Hz (default) |
| base_link -> wheel_right | robot_state_publisher (from joint_state_publisher) | 10 Hz (default) |
| base_link -> base_laser | static_transform_publisher | Static |
| base_link -> castor_wheel | robot_state_publisher (from URDF) | Static |

## Frame Hierarchy by Joint Type

### Fixed joints (static transforms)

These transforms never change and are computed once at startup:
- lidar_joint: base_link -> lidar
- camera_tilt_joint: base_link -> camera_holder
- camera_sensor_joint: camera_holder -> camera_link
- imu_joint: base_link -> imu_link
- castor_joint: base_link -> castor_wheel

### Continuous joints (dynamic transforms)

These transforms change as the robot moves:
- wheel_left_joint: base_link -> wheel_left (rotation around Y axis)
- wheel_right_joint: base_link -> wheel_right (rotation around Y axis)

## TF Debugging

### Check if a transform exists

```bash
ros2 run tf2_ros tf2_echo source_frame target_frame
```

Example:
```bash
ros2 run tf2_ros tf2_echo map base_link
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link lidar
```

### Generate TF tree visualization

```bash
ros2 run tf2_tools view_frames
```

Generates frames.pdf showing the complete TF tree.

### Monitor TF health

```bash
ros2 run tf2_ros tf2_monitor
```

Shows all publishers in the TF tree and their update rates.

### Common TF errors and fixes

**Error: "map" passed to lookupTransform argument target_frame does not exist**

Cause: Cartographer is not running or not publishing the map->odom transform.

Fix: Start Cartographer:
```bash
ros2 launch tortoisebot_slam cartographer.launch.py exploration:=True
```

**Error: "odom" passed to lookupTransform argument target_frame does not exist**

Cause: Odometry source is not running.

Fix: In simulation, ensure Gazebo diff_drive plugin is loaded. On real robot, ensure odometry is being published by encoders or scan matching.

**Error: TF tree has a loop**

Cause: Multiple nodes publishing the same transform.

Fix: Check for duplicate publishers. For example, both Cartographer and AMCL may try to publish map->odom. Set use_localization:=False to disable AMCL.

**Error: Extrapolation into the future**

Cause: TF timestamp is ahead of current time.

Fix: Check use_sim_time setting. All nodes must agree on whether to use simulation time or wall clock time.

**Error: Lookup would require extrapolation into the past**

Cause: TF data is stale or publisher has stopped.

Fix: Check that the publishing node is running and healthy. Use `ros2 topic hz /tf` to verify TF messages are being published.

## Frame Naming Consistency Issue

There is a potential frame mismatch between the LiDAR driver and the URDF:

- ld19.launch.py sets frame_id to `base_laser`
- URDF defines link as `lidar`
- Cartographer's slam.lua uses tracking_frame `base_link`

This works because:
1. The LiDAR driver publishes /scan with frame_id=base_laser
2. ld19.launch.py creates a static transform: base_link -> base_laser
3. Cartographer receives /scan with frame_id=base_laser, looks up base_laser -> base_link transform, and uses base_link as tracking_frame

For consistency, consider changing one of:
- ld19.launch.py frame_id from base_laser to lidar
- URDF link name from lidar to base_laser
