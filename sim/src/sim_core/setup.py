from setuptools import setup

package_name = 'sim_core'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='UBFalcons Simulation team',
    maintainer_email='todo@example.com',
    description='Pure-Python core of the UBFalcons simulation loop.',
    license='TODO',
    tests_require=['pytest'],
)
