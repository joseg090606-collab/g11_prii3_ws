import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'g11_prii3_eurobot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lubuh',
    maintainer_email='sgomram1@upv.edu.es',
    description='Paquete ROS 2 Sprint 4 Eurobot',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'navegacion_odom = g11_prii3_eurobot.navegacion_odom:main',
            'overhead_aruco_detector = g11_prii3_eurobot.overhead_aruco_detector:main',
            'navegacion_vision = g11_prii3_eurobot.navegacion_vision:main',
        ],
    },
)