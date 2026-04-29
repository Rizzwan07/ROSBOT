# Known Issues and Recommendations

## Critical Bugs

### 1. Wrong parameter file referenced in autobringup.launch.py

Location: `tortoisebot_bringup/launch/autobringup.launch.py`, lines 24-25

```python
params_file_sim = os.path.join(prefix_address, 'config', 'nav2_params_simulation.yaml')
params_file_robot = os.path.join(prefix_address, 'config', 'nav2_params_simulation.yaml')
```

Both variables point to nav2_params_simulation.yaml. The robot config should reference nav2_params_robot.yaml.

Impact: When running on real hardware, the robot uses simulation parameters which have different controller settings (DWB instead of MPPI), smaller robot radius (0.1m vs 0.22m), and different costmap sizes.

Fix:
```python
params_file_robot = os.path.join(prefix_address, 'config', 'nav2_params_robot.yaml')
```

---

### 2. Non-existent parameter file in navigation.launch.py

Location: `tortoisebot_navigation/launch/navigation.launch.py`, line 13

```python
params_file= os.path.join(prefix_address, 'config', 'nav2_params.yaml')
```

File nav2_params.yaml does not exist. The available files are nav2_params_robot.yaml and nav2_params_simulation.yaml.

Impact: Nav2 will fail to load parameters and may crash or use defaults.

Fix:
```python
params_file= os.path.join(prefix_address, 'config', 'nav2_params_robot.yaml')
```

---

### 3. Non-existent map file in navigation.launch.py

Location: `tortoisebot_navigation/launch/navigation.launch.py`, lines 18-21

```python
map_dir = LaunchConfiguration(
    'map',
    default=os.path.join(
        get_package_share_directory('tortoisebot_bringup'),
        'maps',
        'room.yaml'))
```

File room.yaml does not exist. Available maps are room1.yaml and room2.yaml.

Impact: Map server will fail to load the map.

Fix:
```python
'room1.yaml'))
```

---

### 4. Parameter file not passed correctly in navigation.launch.py

Location: `tortoisebot_navigation/launch/navigation.launch.py`, lines 31-38

```python
navigation_launch_cmd = IncludeLaunchDescription(
    PythonLaunchDescriptionSource([nav2_launch_dir, '/bringup_launch.py']),
    launch_arguments={
        'use_sim_time': use_sim_time,
        'params_file': param_dir,
        'use_localization': 'False'
    }.items(),
)
```

The variable param_dir is defined but the launch argument is params_file. This is correct, but the variable params_file is never used (it references the non-existent file). The actual file used is param_dir which comes from the launch argument default.

---

## Configuration Issues

### 5. Cartographer does not use odometry

Location: `tortoisebot_slam/config/slam.lua`, line 27

```lua
use_odometry = false
```

Cartographer relies purely on scan matching for odometry estimation. This can lead to drift in featureless environments or during fast rotations.

The EKF configuration exists in ekf.yaml but is not wired into Cartographer.

Recommendation: Either set use_odometry = true and provide odometry from wheel encoders, or accept scan-matching-only odometry and tune the scan matching parameters for robustness.

---

### 6. EKF configuration not used anywhere

Location: `tortoisebot_slam/config/ekf.yaml`

The ekf.yaml file configures robot_localization but no launch file starts the ekf_filter_node. The file exists but is never referenced in any launch file.

Impact: No sensor fusion between odometry and IMU. The robot relies on raw odometry or Cartographer pose estimation.

Recommendation: Add the EKF node to the launch files if IMU data is available:

```python
ekf_node = Node(
    package='robot_localization',
    executable='ekf_node',
    name='ekf_filter_node',
    output='screen',
    parameters=[os.path.join(get_package_share_directory('tortoisebot_slam'), 'config', 'ekf.yaml')],
)
```

---

### 7. LiDAR frame name mismatch

The LiDAR driver (ld19.launch.py) uses frame_id `base_laser`, while the URDF defines the LiDAR link as `lidar`.

ld19.launch.py creates: `base_link -> base_laser` at z=0.18
URDF defines: `base_link -> lidar` at (0.03275, 0, 0.167)

These are slightly different transforms (different Z height, and the URDF has an X offset).

Impact: May cause slight misalignment between the LiDAR data position in RViz and the actual physical position.

Recommendation: Unify the frame names. Change ld19.launch.py frame_id to `lidar` or change the URDF link name to `base_laser`.

---

### 8. No IMU driver

The URDF defines an imu_link at z=0.11, and the EKF config expects /imu topic. However, no IMU driver package exists in the workspace.

Impact: IMU data is not available. Cartographer uses scan-matching-only odometry. EKF cannot fuse IMU data.

Recommendation: Add an IMU driver package or remove the IMU references from the URDF and EKF config.

---

### 9. No camera driver

The URDF defines camera_link and camera_holder links. The Gazebo config includes a camera plugin. However, no real camera driver package exists.

Impact: Camera functionality works only in simulation.

Recommendation: Add a camera driver (e.g., usb_cam or raspicam_node) if using a physical camera.

---

### 10. Missing full.rviz file

autobringup.launch.py references `full.rviz` as the default RViz config:

```python
default_rviz_config_path = os.path.join(get_package_share_directory('tortoisebot_description'), 'rviz/full.rviz')
```

The only RViz config in the description package is `tortoisebot_sensor_display.rviz`.

Impact: RViz may fail to load or use default configuration when running autobringup.

Recommendation: Either create full.rviz or change the default reference to the existing config.

---

## Safety Recommendations

### 11. No emergency stop mechanism

The system has no emergency stop node or safety watchdog.

Recommendation: Implement a watchdog node that:
- Monitors /cmd_vel frequency and stops the robot if no command received within a timeout
- Monitors system health and stops the robot if critical nodes die
- Provides a software E-stop via a dedicated topic

---

### 12. Minimum PWM value may cause unintended motion

In differential.py, min_pwm_val is set to 0.15. This means any non-zero velocity command results in at least 15% PWM.

```python
min_pwm_val = 0.15
```

Impact: The robot may creep at very low commanded velocities instead of staying stationary.

Recommendation: Add a deadband threshold below which the robot is commanded to stop.

---

### 13. No velocity bounds checking in firmware

The firmware node does not clamp input velocities to the robot's physical limits.

```python
def callback(self, data):
    linear_vel = data.linear.x
    angular_vel = data.angular.z
```

If Nav2 or teleop sends velocities exceeding max_speed (0.68 m/s), the PWM will be clamped but the kinematic calculations may produce unexpected behavior.

Recommendation: Add input validation:

```python
linear_vel = max(min(data.linear.x, max_speed), -max_speed)
angular_vel = max(min(data.angular.z, max_angular), -max_angular)
```

---

## Performance Recommendations

### 14. Cartographer optimization frequency

Cartographer optimizes every 35 nodes. In large environments, this may cause periodic lag spikes.

```lua
POSE_GRAPH.optimize_every_n_nodes = 35
```

Recommendation: Increase to 50-100 for large environments, or decrease to 20 for high-accuracy mapping.

---

### 15. Nav2 local costmap size

The robot config uses a 3m x 3m local costmap at 0.05m resolution, which is 3600 cells.

```yaml
width: 3
height: 3
resolution: 0.05
```

For a robot with 0.22m radius, this provides about 6.8 robot radii of visibility in each direction. This is adequate for most scenarios but may be tight at high speeds.

Recommendation: Increase to 4m x 4m if the robot will operate at speeds above 0.3 m/s.

---

### 16. No loop closure visualization

Cartographer performs loop closure but there is no easy way to visualize detected loops.

Recommendation: Add RViz display of /trajectory_node_list and /submap_list to visualize loop closures in real-time.

---

## Code Quality Recommendations

### 17. Global variables in differential.py

The differential.py module uses global variables for GPIO devices and message objects:

```python
pwmL = PWMOutputDevice(leftEn)
pwmR = PWMOutputDevice(rightEn)
lPWM = Int32()
rPWM = Int32()
```

These are initialized at module level, before the ROS2 node is created. This means GPIO is initialized even if the node is never run.

Recommendation: Move GPIO initialization into the Differential class __init__ method.

---

### 18. No exception handling in firmware

The differential.py node does not handle GPIO initialization errors. If the GPIO pins are unavailable (wrong board, permissions issue), the node will crash silently.

Recommendation: Add try/except blocks around GPIO initialization and provide meaningful error messages.

---

### 19. Hardcoded waypoints in waypoints.py

The waypoints are hardcoded:

```python
for x in range(0, 3):
    goal.pose.position.x = 0.5 * x
    goal.pose.position.y = 0.0
```

Recommendation: Load waypoints from a YAML file or accept them as ROS2 parameters.

---

### 20. Missing package descriptions

All package.xml files have placeholder descriptions:

```xml
<description>TODO: Package description</description>
```

Recommendation: Fill in proper descriptions for documentation and ros2 pkg list-xml output.
