# 🤖 Autonomous Mobile Robot — ROS 2 Humble

A fully autonomous differential-drive mobile robot built from scratch in **ROS 2 Humble** on Ubuntu 22.04. The robot uses LiDAR-based SLAM for mapping, AMCL for localization, and the Nav2 stack for autonomous path planning with dynamic obstacle avoidance — all running in Gazebo simulation.

> 🎓 Project by **Tanishk Singhal** | Mobile Robotics

---

## ✨ Features

- 🦾 Custom URDF differential-drive robot (built with Xacro)
- 🌍 Gazebo Classic simulation with custom world + obstacles
- 📡 360° simulated LiDAR sensor
- 🗺️ SLAM mapping with `slam_toolbox`
- 📍 Localization with AMCL (Adaptive Monte Carlo Localization)
- 🧭 Autonomous navigation with Nav2 (NavFn global planner + DWB local planner)
- 🚧 Dynamic obstacle avoidance via local + global costmaps
- 🚀 Single-command launch — entire stack starts with one ROS 2 command

---

## 🎬 Demo

> 📺 **Demo video:** _Coming soon — link will be added after recording_

### Project Highlights

| What | How it looks |
|------|--------------|
| Robot in URDF/RViz | White chassis, blue wheels, red LiDAR on top |
| Gazebo simulation | Robot inside a 10×10 m room with 3 obstacles |
| SLAM | Live 2D occupancy grid built as the robot drives |
| Autonomous nav | Click a goal → robot plans path → avoids obstacles → arrives |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| OS | Ubuntu 22.04 LTS |
| Robotics framework | ROS 2 Humble Hawksbill |
| Simulator | Gazebo Classic 11 |
| Robot description | URDF + Xacro |
| SLAM | slam_toolbox (Karto-based) |
| Localization | nav2_amcl (particle filter) |
| Navigation | Nav2 (BT navigator + NavFn + DWB) |
| Visualization | RViz2 |

---

## 📦 System Requirements

- Ubuntu 22.04 LTS
- ROS 2 Humble Hawksbill (`desktop-full`)
- Gazebo Classic 11
- Python 3.10+

### Required ROS 2 packages

```bash
sudo apt install -y \
  ros-humble-desktop-full \
  ros-humble-xacro \
  ros-humble-joint-state-publisher \
  ros-humble-joint-state-publisher-gui \
  ros-humble-robot-state-publisher \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-rviz2 \
  ros-humble-tf2-tools \
  ros-humble-slam-toolbox \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup \
  ros-humble-twist-mux \
  ros-humble-teleop-twist-keyboard
```

---

## 🚀 Quick Start

### 1. Clone & build

```bash
mkdir -p ~/autonomous_bot_ws/src
cd ~/autonomous_bot_ws/src
git clone https://github.com/Tanishk756/autonomous_bot.git
cd ~/autonomous_bot_ws
colcon build --symlink-install
source install/setup.bash
```

### 2. Update the map path (one-time)

The map file uses an absolute path. Edit `src/autonomous_bot/maps/my_map.yaml` and update the first line to match your machine's path:

```yaml
image: /home/YOUR_USERNAME/autonomous_bot_ws/src/autonomous_bot/maps/my_map.pgm
```

Then rebuild:

```bash
cd ~/autonomous_bot_ws
colcon build --symlink-install
source install/setup.bash
```

### 3. Run the full autonomous demo (one command!)

```bash
ros2 launch autonomous_bot master.launch.py
```

⏳ Wait ~25 seconds for Gazebo, Nav2 stack, and RViz to fully load.

### 4. Send a navigation goal

In RViz:
1. Click **"Nav2 Goal"** in the toolbar
2. Click anywhere on the map (free space)
3. Drag in the direction you want the robot to face, then release
4. 🎉 Watch the robot navigate autonomously!

---

## 🗺️ Build Your Own Map (SLAM Mode)

Want to map a new world? Run these in **4 separate terminals**:

```bash
# Terminal 1 — simulation
ros2 launch autonomous_bot launch_sim.launch.py

# Terminal 2 — SLAM
ros2 launch autonomous_bot online_async_launch.py

# Terminal 3 — RViz
rviz2

# Terminal 4 — drive the robot manually
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Drive around to build the map, then save it:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/autonomous_bot_ws/src/autonomous_bot/maps/my_map
```

---

## 🎮 Just Drive (No Autonomy)

```bash
# Terminal 1
ros2 launch autonomous_bot launch_sim.launch.py

# Terminal 2
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Use `i / j / k / l / ,` keys to drive.

---

## 🏗️ System Architecture

### TF Frame Tree
map
└── odom
└── base_footprint
└── base_link
├── chassis
│    └── caster_wheel
├── left_wheel
├── right_wheel
└── laser_frame

| Transform | Published by |
|-----------|-------------|
| `map → odom` | AMCL (corrects odometry drift) |
| `odom → base_link` | `gazebo_ros_diff_drive` plugin (wheel odometry) |
| `base_link → joints` | `robot_state_publisher` (from URDF) |

### Node Graph (key nodes)
[gazebo] ──/scan──> [amcl] ──map→odom TF──> [planner_server]
│                                         [controller_server]
└──/odom──> [robot_state_publisher]              │
↓
/cmd_vel
│
↓
[gazebo diff_drive]

---

## 📁 Project Structure
autonomous_bot/

├── urdf/                              # Robot description (Xacro)

│   ├── robot.urdf.xacro               # Top-level — includes everything

│   ├── robot_core.xacro               # Chassis + wheels + caster

│   ├── inertial_macros.xacro          # Reusable inertia macros

│   ├── gazebo_control.xacro           # Gazebo materials + diff drive plugin

│   └── lidar.xacro                    # Simulated LiDAR sensor

├── launch/

│   ├── master.launch.py               # ⭐ One-command full demo

│   ├── launch_sim.launch.py           # Gazebo + robot + world

│   ├── rsp.launch.py                  # Robot state publisher only

│   ├── display.launch.py              # RViz visualization (URDF)

│   ├── online_async_launch.py         # SLAM (slam_toolbox)

│   └── navigation_launch.py           # Nav2 only

├── config/

│   ├── mapper_params_online_async.yaml   # SLAM parameters

│   └── nav2_params.yaml                  # Nav2 parameters (AMCL, planner, controller, costmaps)

├── worlds/

│   └── obstacles.world                # Custom Gazebo world (room + 3 obstacles)

├── maps/

│   ├── my_map.pgm                     # Saved map (image)

│   └── my_map.yaml                    # Saved map (metadata)

├── rviz/

│   └── view_bot.rviz                  # RViz preset

├── CMakeLists.txt

├── package.xml

└── README.md                          # You are here!


---

## 🧪 Verifying It Works

While `master.launch.py` is running, in a new terminal:

```bash
# All required nodes should be running
ros2 node list

# Map → odom transform should be published
ros2 run tf2_ros tf2_echo map odom

# All key topics should be active
ros2 topic list | grep -E "scan|odom|cmd_vel|map|tf"

# Generate TF tree diagram (creates frames.pdf)
ros2 run tf2_tools view_frames
```

---

## 🐞 Troubleshooting

| Problem | Solution |
|---------|----------|
| Map doesn't appear in RViz | Set Fixed Frame to `map`. Wait ~20s after launch for AMCL to publish `map → odom` |
| `Frame [map] does not exist` | Set initial pose: click "2D Pose Estimate" in RViz, then click on the map |
| Robot doesn't move on Nav2 Goal | Check Navigation 2 panel — both Localization and Navigation should say "active" |
| Map loading error | Verify absolute path in `maps/my_map.yaml` matches your username |
| Gazebo doesn't open | Run `killall -9 gzserver gzclient` and try again |
| `bt_navigator` XML error | Make sure `nav2_params.yaml` does **not** specify `default_nav_to_pose_bt_xml` (let Nav2 use its defaults) |

---

## 🎓 What I Learned

This project covered the full mobile robotics pipeline:

- **URDF/Xacro** — modeling a robot with proper inertias, joints, and Gazebo plugins
- **TF coordinate frames** — the `map → odom → base_link` chain that anchors all robotics
- **ROS 2 launch system** — including delayed actions, parameter passing, and includes
- **Lifecycle nodes** — Nav2's lifecycle pattern for managed startup/shutdown
- **SLAM** — building maps from LiDAR scans using occupancy grids
- **AMCL particle filter** — probabilistic localization on a known map
- **Nav2 stack** — global/local planners, costmaps, behavior trees
- **Dynamic obstacle avoidance** — how local costmaps detect runtime changes

---

## 🔮 Future Work

- [ ] Add an RGB camera + computer vision (object detection, person following)
- [ ] Multi-robot coordination
- [ ] Port to real hardware (TurtleBot3 / custom Raspberry Pi robot)
- [ ] Replace AMCL with Nav2's new SmacPlanner for better path quality
- [ ] Custom behavior tree for task-specific autonomy

---

## 📝 License

MIT License — feel free to use this for learning and reference.

---

## 🙏 Acknowledgments

- ROS 2 Humble & Nav2 community
- Open Robotics for Gazebo
- Steve Macenski (slam_toolbox author)
- Articulated Robotics tutorials for URDF inspiration

---

## 📬 Contact

**Tanishk Singhal**  
📧 tanishksinghal6285@gmail.com  
🐙 [@Tanishk756](https://github.com/Tanishk756)

---

⭐ **If you found this helpful, give it a star!** ⭐
