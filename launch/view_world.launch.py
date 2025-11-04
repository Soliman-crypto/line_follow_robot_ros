import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    """Launch Gazebo with the predefined line-following world."""
    
    pkg_dir = get_package_share_directory('line_following_robot')
    world_file = os.path.join(pkg_dir, 'worlds', 'world_1.world')

    gazebo_world = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )
        ),
        launch_arguments={'world': world_file}.items()
    )

    return LaunchDescription([gazebo_world])
