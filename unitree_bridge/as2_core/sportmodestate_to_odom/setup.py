import os
from glob import glob

from setuptools import setup

package_name = 'sportmodestate_to_odom'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='magicgravel',
    maintainer_email='magicgravel@todo.todo',
    description=(
        'Convert the Unitree Go2 /sportmodestate (SportModeState) topic '
        'into a standard ROS 2 nav_msgs/Odometry on /odom.'
    ),
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'sportmodestate_to_odom = sportmodestate_to_odom.sportmodestate_to_odom_node:main',
        ],
    },
)
