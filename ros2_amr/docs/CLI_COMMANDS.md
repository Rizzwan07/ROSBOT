# CLI Command Reference

All commands for operating the TortoiseBot system.

---

## Initial Setup

### Build the workspace

```bash
cd ~/ros2_amr
colcon build --symlink-install
source install/setup.bash
```

### Source workspace (every new terminal)

```bash
source ~/ros2_amr/install/setup.bash
```

---

## Mode 1: Full Autonomous Bringup

### SLAM mode (build map while navigating)

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py
```

### Navigation mode (use pre-built map)

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False map:=~/ros2_amr/src/tortoisebot_bringup/maps/room1.yaml
```

### Simulation mode

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py use_sim_time:=True
```

### With custom RViz config

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py rvizconfig:=/path/to/custom.rviz
```

---

## Mode 2: Minimal Bringup (Sensors Only)

### Start sensors and visualization

```bash
ros2 launch tortoisebot_bringup bringup.launch.py
```

### With custom URDF

```bash
ros2 launch tortoisebot_bringup bringup.launch.py model:=/path/to/custom.xacro
```

---

## Mode 3: Teleoperation

### Terminal 1: Start sensors

```bash
ros2 launch tortoisebot_bringup bringup.launch.py
```

### Terminal 2: Start teleop

```bash
ros2 run tortoisebot_control teleop_twist_keyboard
```

### Keyboard controls

```
Movement:
  u  i  o    Forward + left / Forward / Forward + right
  j  k  l    Turn left / Stop / Turn right
  m  ,  .    Backward + left / Backward / Backward + right

Shift + key (holonomic strafing):
  U  I  O    Forward + strafe left / Forward / Forward + strafe right
  J  K  L    Strafe left / Stop / Strafe right
  M  <  >    Backward + strafe left / Backward / Backward + strafe right

Speed modifiers:
  q/z   Increase/decrease all speeds by 10%
  w/x   Increase/decrease linear speed by 10%
  e/c   Increase/decrease angular speed by 10%

Other:
  t     Up (+z)
  b     Down (-z)
  CTRL-C  Quit
```

Default speeds: linear 0.5 m/s, angular 1.0 rad/s.

---

## Mode 4: SLAM Only

### Terminal 1: Start sensors

```bash
ros2 launch tortoisebot_bringup bringup.launch.py
```

### Terminal 2: Start Cartographer

```bash
ros2 launch tortoisebot_slam cartographer.launch.py exploration:=True
```

### Terminal 3: Teleoperate to build map

```bash
ros2 run tortoisebot_control teleop_twist_keyboard
```

### Save the map

```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_map
```

Creates my_map.yaml and my_map.pgm.

---

## Mode 5: Navigation Only (with pre-built map)

### Option A: Single command

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False map:=~/ros2_amr/src/tortoisebot_bringup/maps/room1.yaml
```

### Option B: Separate components

Terminal 1: Start sensors

```bash
ros2 launch tortoisebot_bringup bringup.launch.py
```

Terminal 2: Start Nav2

```bash
ros2 launch tortoisebot_navigation navigation.launch.py
```

Terminal 3: Load map

```bash
ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=~/ros2_amr/src/tortoisebot_bringup/maps/room1.yaml
```

Terminal 4: Start localization

```bash
ros2 launch tortoisebot_slam cartographer.launch.py exploration:=False
```

### Send navigation goal via CLI

```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: map}, pose: {position: {x: 1.0, y: 0.5, z: 0.0}, orientation: {w: 1.0}}}}"
```

---

## Mode 6: Waypoint Following

### Start navigation

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False
```

### Run waypoint follower

```bash
ros2 run tortoisebot_navigation waypoints.py
```

Note: waypoints.py uses hardcoded waypoints. Edit the script to change coordinates.

---

## Mode 7: LiDAR Only

### Start LiDAR driver

```bash
ros2 launch ldlidar_ros2 ld19.launch.py
```

### View in RViz

```bash
rviz2
```

Add LaserScan display, set topic to /scan, fixed frame to base_laser.

### Check LiDAR data

```bash
ros2 topic echo /scan
ros2 topic hz /scan
```

---

## Mode 8: Robot Description / URDF

### Visualize robot model

```bash
ros2 launch tortoisebot_description display.launch.py
```

### State publisher only (no RViz)

```bash
ros2 launch tortoisebot_description state_publisher.launch.py
```

---

## Debugging Commands

### List all nodes

```bash
ros2 node list
```

### List all topics

```bash
ros2 topic list
```

### Topic information

```bash
ros2 topic info /scan
ros2 topic info /cmd_vel
ros2 topic info /map
ros2 topic info /odom
```

### Echo topic data

```bash
ros2 topic echo /scan --once
ros2 topic echo /cmd_vel
ros2 topic echo /odom --once
```

### Topic rate and bandwidth

```bash
ros2 topic hz /scan
ros2 topic bw /scan
ros2 topic hz /cmd_vel
```

### TF tree

```bash
# View full TF tree
ros2 run tf2_tools view_frames

# Check specific transform
ros2 run tf2_ros tf2_echo map odom
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link lidar

# Monitor all TFs
ros2 run tf2_ros tf2_monitor
```

### Node parameters

```bash
# List all params for a node
ros2 param list /controller_server
ros2 param list /planner_server
ros2 param list /bt_navigator

# Get specific param
ros2 param get /controller_server controller_frequency
ros2 param get /bt_navigator global_frame

# Set param at runtime
ros2 param set /controller_server controller_frequency 10.0
```

### Node information

```bash
ros2 node info /ldlidar_publisher_ld19
ros2 node info /differential
ros2 node info /cartographer_node
```

### Service calls

```bash
# List services
ros2 service list

# Call specific service (example: pause Nav2)
ros2 service call /bt_navigator/_action_server/... std_srvs/srv/Trigger
```

### Lifecycle management

```bash
# Check lifecycle state
ros2 lifecycle get /controller_server
ros2 lifecycle get /planner_server
ros2 lifecycle get /bt_navigator

# List available transitions
ros2 lifecycle list /controller_server

# Trigger transition
ros2 lifecycle set /controller_server configure
ros2 lifecycle set /controller_server activate
```

### Action servers

```bash
# List actions
ros2 action list

# Get action info
ros2 action info /navigate_to_pose
ros2 action info /follow_waypoints

# Send test goal
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "
pose:
  header:
    frame_id: map
  pose:
    position:
      x: 1.0
      y: 0.0
      z: 0.0
    orientation:
      x: 0.0
      y: 0.0
      z: 0.0
      w: 1.0"
```

### Map operations

```bash
# Save map during SLAM
ros2 run nav2_map_server map_saver_cli -f ~/saved_map

# Save with custom thresholds
ros2 run nav2_map_server map_saver_cli -f ~/saved_map --ros-args -p free_thresh:=0.3 -p occupied_thresh:=0.7

# View map topic
ros2 topic echo /map --once
```

### ROS2 system health

```bash
# Check ROS2 daemon
ros2 daemon status

# Stop and restart daemon
ros2 daemon stop
ros2 daemon start

# Clean ROS2 environment
rm -rf ~/.ros/log/*
```

### Process management

```bash
# Find all ROS2 processes
ps aux | grep ros2
ps aux | grep python3 | grep ros

# Kill all ROS2 nodes
killall -9 ros2
killall -9 python3  # careful: kills all python3 processes
```

---

## Map Management

### Create a new map

1. Start SLAM mode:

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py
```

2. Drive robot around the environment using teleop

3. Save the map:

```bash
ros2 run nav2_map_server map_saver_cli -f room3
```

4. Move files to maps directory:

```bash
mv room3.yaml ~/ros2_amr/src/tortoisebot_bringup/maps/
mv room3.pgm ~/ros2_amr/src/tortoisebot_bringup/maps/
```

### Use a new map

```bash
ros2 launch tortoisebot_bringup autobringup.launch.py exploration:=False map:=~/ros2_amr/src/tortoisebot_bringup/maps/room3.yaml
```

---

## Build Commands

### Full rebuild

```bash
cd ~/ros2_amr
colcon build --symlink-install
source install/setup.bash
```

### Build specific package

```bash
colcon build --packages-select tortoisebot_navigation
source install/setup.bash
```

### Build with debug info

```bash
colcon build --cmake-args -DCMAKE_BUILD_TYPE=Debug --symlink-install
source install/setup.bash
```

### Clean build

```bash
rm -rf build/ install/ log/
colcon build --symlink-install
source install/setup.bash
```

### Build only changed packages

```bash
colcon build --symlink-install --packages-up-to tortoisebot_bringup
source install/setup.bash
```

---

## Environment Variables

```bash
# Enable verbose ROS2 logging
export RCUTILS_LOGGING_SEVERITY_THRESHOLD=DEBUG

# Disable buffered logging
export RCUTILS_LOGGING_BUFFERED_STREAM=0

# Set ROS domain ID (for multi-robot setups)
export ROS_DOMAIN_ID=1

# Set localhost only (no network)
export ROS_LOCALHOST_ONLY=1
```
