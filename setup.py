# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

setup(
    name="PointCloudDisplay",
    version="0.1.0",
    description="Real-time point cloud web display library for Flask.",
    author="nayooooo",
    author_email="YEWANhup@outlook.com",
    url="https://github.com/nayooooo/PointCloudDisplay.git",
    python_requires=">=3.8",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "flask",
        "flask-socketio",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
)
