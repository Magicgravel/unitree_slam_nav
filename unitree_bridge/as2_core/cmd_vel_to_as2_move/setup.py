import os
from glob import glob

from setuptools import setup

package_name = 'cmd_vel_to_go2_move'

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
        'Subscribe to /cmd_vel and forward the velocity command '
        'to the Go2 SportClient::Move API.'
    ),
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'cmd_vel_to_go2_move = cmd_vel_to_go2_move.cmd_vel_to_go2_move_node:main',
        ],
    },
)
