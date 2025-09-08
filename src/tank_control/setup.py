from setuptools import setup

package_name = 'tank_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mathew Sefton',
    maintainer_email='matseft@gmail.com',
    description='Tank robot control package',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'twist_to_json = tank_control.twist_to_json:main',
        ],
    },
)
