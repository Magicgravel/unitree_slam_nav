import os
from glob import glob

from setuptools import setup

package_name = 'go2_core'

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
        (os.path.join('share', package_name, 'rviz'),
            glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='magicgravel',
    maintainer_email='magicgravel@todo.todo',
    description='Unitree Go2 core nodes (video stream) and top-level startup launch.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'video_stream_node = go2_core.video_stream_node:main',
        ],
    },
)
