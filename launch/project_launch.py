# Plik launch uruchamiający wezly sterowania i dashboardu
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='robot_interface',
            executable='click_controller',
            name='click_controller',
            parameters=[{'robot_speed': 0.8}] # Tu ustawiamy parametr!
        ),
        Node(
            package='robot_interface',
            executable='dashboard_node',
            name='robot_dashboard',
            parameters=[{'history_length': 100}] # Tu drugi parametr!
        )
    ])
