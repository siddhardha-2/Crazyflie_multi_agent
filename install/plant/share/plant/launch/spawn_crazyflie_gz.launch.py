import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.actions import SetEnvironmentVariable

from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterFile


def generate_launch_description():

    # Your package
    pkg_crazy_sim = get_package_share_directory('plant')

    # World file
    world_file = os.path.join(
        pkg_crazy_sim,
        'worlds',
        'single_crazy_world.sdf'
    )

    # Models folder
    models_path = os.path.join(
        pkg_crazy_sim,
        'models'
    )

    # Gazebo launch
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                FindPackageShare('ros_gz_sim').find('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': world_file + ' -r'
        }.items(),
    )
        # ROS <-> Gazebo bridge
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'config_file': os.path.join(
                pkg_crazy_sim,
                'config',
                'ros_gz_bridge.yaml'
            ),
        }],
        output='screen',
    )
    
    takeoff_node = Node(
        package='plant',
        executable='takeoff.py',
        output='screen',
    )
    
    # Load URDF
    urdf_file = os.path.join(
        pkg_crazy_sim,
        'urdf',
        'cf0.urdf'
    )
    
    with open(urdf_file, 'r') as f:
        robot_description = f.read()
    
    # RViz configuration
    rviz_config = os.path.join(
        pkg_crazy_sim,
        'rviz',
        'cf0_visualization.rviz'
    )
    
    # Odom to TF publisher
    odom_to_tf = Node(
        package='plant',
        executable='odom_to_tf.py',
        output='screen',
    )
    
    # RViz
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        output='screen',
    )

    return LaunchDescription([

        # Tell Gazebo where models are
        SetEnvironmentVariable(
            'GZ_SIM_RESOURCE_PATH',
            models_path
        ),

        gz_sim,
        # ROS-GZ bridge
        bridge,
        takeoff_node,
        
        # RViz visualization
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
            output='screen',
        ),
        odom_to_tf,
        rviz,
    ])