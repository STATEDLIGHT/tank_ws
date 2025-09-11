from setuptools import setup
from glob import glob
import os

package_name = 'tank_control'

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
        (os.path.join('share', package_name, 'config'), 
            glob('config/*.yaml')),
        (os.path.join('share', package_name, 'urdf'), 
            glob('urdf/*.urdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mathew Sefton',
    maintainer_email='matseft@gmail.com',
    description='Tank robot control package',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'twist_to_json = tank_control.twist_to_json:main',
            'odometry = tank_control.wheel_encoder_odometry:main',
            'lidar_socat_bridge = tank_control.lidar_socat_bridge:main',
        ],
    },
)