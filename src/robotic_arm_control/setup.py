from setuptools import find_packages, setup

package_name = 'robotic_arm_control'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Student',
    maintainer_email='student@example.com',
    description='Trajectory publisher, GUI slider tool, and serial hardware bridge',
    license='MIT',
    entry_points={
        'console_scripts': [
            'trajectory_publisher = robotic_arm_control.trajectory_publisher:main',
            'hardware_bridge = robotic_arm_control.hardware_bridge:main',
            'slider_gui = robotic_arm_control.slider_gui:main',
        ],
    },
)
