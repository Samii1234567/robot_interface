import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'robot_interface'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Ta linijka dodaje pliki launch do paczki:
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Twoje Imie',
    maintainer_email='twoj@email.com',
    description='Projekt zaliczeniowy ROS2 - sterowanie robotem',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'click_controller = robot_interface.click_controller:main',
            'dashboard_node = robot_interface.dashboard_node:main',
        ],
    },
)