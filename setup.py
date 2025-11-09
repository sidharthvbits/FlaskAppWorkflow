from setuptools import setup, find_packages
import os
import re

def get_version():
    """Extract version from git tags or use default"""
    version = os.environ.get('BUILD_VERSION', '0.0.0')
    return version

def get_build_number():
    """Get Jenkins build number"""
    return os.environ.get('BUILD_NUMBER', '0')

setup(
    name='flask-workout-app',
    version=get_version(),
    description='ACEestFitness and Gym Workout Tracker',
    author='Your Name',
    author_email='your.email@example.com',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'Flask>=2.3.0',
        'Werkzeug>=2.3.0',
    ],
    python_requires='>=3.8',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
    ],
)
