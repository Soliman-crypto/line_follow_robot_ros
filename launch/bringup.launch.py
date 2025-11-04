import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    """Launch Gazebo with the robot and all control nodes for line following."""

    pkg_name = 'line_following_robot'
    pkg_path = get_package_share_directory(pkg_name)

    # Define resource file paths
    urdf_path = os.path.join(pkg_path, 'urdf', 'tb3_waffle.urdf')
    world_path = os.path.join(pkg_path, 'worlds', 'world_1.world')

    # Start Gazebo simulator
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )
        ),
        launch_arguments={'world': world_path}.items()
    )

    # Publish robot state using URDF
    state_pub_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='state_publisher',
        output='screen',
        arguments=[urdf_path],
    )

    # Spawn the robot entity inside Gazebo
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', 'line_follower_bot',
            '-file', urdf_path,
            '-x', '0.0', '-y', '0.0', '-z', '0.1'
        ],
        output='screen',
    )

    # Core logic nodes (vision, decision, and control)
    nodes = [
        Node(
            package=pkg_name,
            executable='vision_node.py',
            name='vision_processor',
            output='screen'
        ),
        Node(
            package=pkg_name,
            executable='decision_node.py',
            name='decision_logic',
            output='screen'
        ),
        Node(
            package=pkg_name,
            executable='controller_node.py',
            name='motion_controller',
            output='screen'
        )
    ]

    return LaunchDescription([gazebo_launch, state_pub_node, spawn_robot] + nodes)
