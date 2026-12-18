import os
from glob import glob

from setuptools import setup

package_name = 'process_cloud_deskewed'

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
        'Accumulate the Unitree Go2 /utlidar/cloud_deskewed point cloud '
        'and republish it as a standard ROS 2 PointCloud2 on /go2_cloud.'
    ),
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'process_cloud_deskewed = process_cloud_deskewed.process_cloud_deskewed_node:main',
        ],
    },
)
