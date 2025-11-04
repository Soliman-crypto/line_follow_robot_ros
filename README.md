# Turtlebot3 ROS2 Humble Line Following Robot
This project demonstrates a line-following TurtleBot3 in ROS 2.  
The robot is equipped with a downward-facing monocular camera that detects a path on the ground and follows it autonomously.

## Setup instructions (ROS/Gazebo dependencies).

### 1. Install ROS 2 Humble
Follow the official [ROS 2 Humble installation guide](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debians.html).

Make sure to source ROS 2 in your .bashrc:

```bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 2. Install Gazebo Classic

```bash
sudo apt update
sudo apt install gazebo ros-humble-gazebo-ros-pkgs ros-humble-gazebo-ros
```

### 3. Install TurtleBot3 Dependencies

```bash
sudo apt install ros-humble-turtlebot3* \
                 ros-humble-gazebo-ros-pkgs \
                 ros-humble-gazebo-ros2-control
```

Set TurtleBot3 model in .bashrc:

```bash
echo "export TURTLEBOT3_MODEL=waffle" >> ~/.bashrc
```

## How to launch the simulation.

### 1.Clone and Build Workspace

Source ROS2

```bash
source /opt/ros/humble/setup.bash
```

Create your workspace

```bash
mkdir -p ~/your_workspace/src
cd ~/ros2_ws/src
```

Clone This repository

```bash
git clone https://github.com/Erfanniazi39/line_following_robot_ROS2.git
```

Build the workspace

```bash
cd ~/ros2_ws
colcon build
```

Source the workspace

```bash
cd ~/your_workspace
source install/setup.bash
```

### 2.Launching the programm 

```bash
ros2 launch line_following_robot bringup.launch.py
```

## How the Program Works

The project uses a TurtleBot3 equipped with a downward-facing camera.  
The camera captures images of the floor and publishes them to the `/downward_camera/image_raw` topic.  

### Vision Node
The **vision node** (`vision_node.py`) subscribes to this topic and processes the images using the **OpenCVProcessor** class (`opencv_processor.py`).

### Image Processing (OpenCVProcessor)
The processor performs several key tasks:

- **Line detection**  
  - Detects the contour of the red line and builds a mask for it.  
  - Calculates the deviation between the line’s center and the image center, which helps the robot stay aligned on the line.  

- **Adaptive speed control**  
  - Confidence is calculated based on how well the line is detected.  
  - The image is divided into 3 fixed regions of interest (ROI).  
  - The overlap between the mask and each ROI is measured:  
    - Less overlap → lower speed.  
    - More overlap → higher speed.  
  - This allows the robot to slow down on sharp turns and maintain stability.

- **Intersection detection**  
  - If multiple contours are detected, intersections are identified.  
  - The robot follows a priority order when choosing a path:  
    1. **Left**  
    2. **Forward**  
    3. **Right**

- **Dead-end detection**  
  - If no valid path (left, right, or forward) is found, the robot stops, turns **180°**, and searches for a new path.

### Publishing Processed Data
After processing, the vision node packages the results (deviation, confidence, intersection, dead-end status) into a custom `Vision.msg` message.  
This message is then published to the `/line_follower/vision` topic for use by the control logic.

### Decision Node (`decision_node.py`)
The **decision node** subscribes to the `/line_follower/vision` topic and publishes the robot’s **state** to the `/line_follower/state` topic.

- Inputs:  
  - **Intersection** (from vision topic)  
  - **Dead end** (from vision topic)

- Logic:  
  - If `intersection = true` → set state to **TURN_LEFT**.  
  - If `dead_end = true` → set state to **TURN_BACK**.  
  - Otherwise → keep the state as **FOLLOW_LINE**.  

This ensures that higher-level navigation decisions are based only on path structure (intersection or dead end).

---

### Control Node (`control_node.py`)
The **control node** is the main controller for the robot.  
It subscribes to two topics:  

- `/line_follower/vision` → receives **deviation** and **confidence**  
- `/line_follower/state` → receives the current **state** of the robot  

#### Logic and Control:
- **Deviation (from vision)**  
  - Used by a PID controller to keep the robot aligned with the line.  

- **Confidence (from vision)**  
  - Used for adaptive speed control.  
  - Formula:  
    ```python
    adaptive_speed = MIN_SPEED + (MAX_SPEED - MIN_SPEED) * confidence
    ```
  - Higher confidence → faster speed.  
  - Lower confidence → slower speed (e.g., at sharp turns).  

- **State (from decision node)**  
  - If state = **TURN_LEFT** → robot executes a fixed-speed left turn.  
  - If state = **TURN_BACK** → robot executes a fixed-speed 180° turn.  
  - If state = **FOLLOW_LINE** → robot continues line-following using deviation + PID control.  

---

### Final Command
The control node combines **adaptive speed** and **PID-based rotation** to generate velocity commands.  
These commands are published as `Twist` messages to the `/cmd_vel` topic, making the robot move and turn accordingly.










