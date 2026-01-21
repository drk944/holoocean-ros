## Holocean launch file 
# Author: Braden Meyers

import launch
from launch import LaunchDescription
import launch_ros.actions
from ament_index_python.packages import get_package_share_directory
from launch.actions import IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import RegisterEventHandler, EmitEvent
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown

import os
from pathlib import Path

def generate_launch_description():
    print('Launching HoloOcean Vehicle Simulation')

    base = Path(get_package_share_directory('holoocean_examples'))
    params_file = base / 'config' / 'waypoint_config.yaml'
    print('Params file: ', params_file)
    holoocean_namespace = 'holoocean'

    # List contents of the directory to debug
    
    holoocean_main_node = launch_ros.actions.Node(
        name='holoocean_node',
        package='holoocean_main',
        executable='holoocean_node',
        namespace=holoocean_namespace,
        output='screen',
        emulate_tty=True,
        parameters=[params_file],
    )

    command = launch_ros.actions.Node(
        name='waypoint_follower_island',
        package='holoocean_examples',
        namespace=holoocean_namespace,
        executable='waypoint_follower_island',  
        output='screen',
        parameters=[params_file]  
    )

    # bag_node = launch.actions.ExecuteProcess( # <--- Change launch_ros to launch
    #     cmd=['ros2', 'bag', 'record', '-a', '-o', 'holoocean_island_recording', 
    #         '--max-bag-duration', 120  # Split bags every 2 minutes
    #     ],
    #     output='screen',
    # )

    bag_node = launch.actions.ExecuteProcess(
            cmd=[
                'ros2', 'bag', 'record', '-a', 
                '-o', 'holoocean_island_loop_no_waves',
                '--max-bag-duration', "120"  # Split bags every 2 minutes
            ],
            output='screen'
        )

    # Create the event handler
    shutdown_handler = RegisterEventHandler(
        OnProcessExit(
            target_action=holoocean_main_node,
            on_exit=[
                EmitEvent(event=Shutdown(reason='Window closed or waypoints finished'))
            ]
        )
    )

    return LaunchDescription([
        holoocean_main_node,
        command,
        bag_node,
        shutdown_handler
    ])


