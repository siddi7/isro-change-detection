#!/usr/bin/env python
# -*- coding: utf-8 -*-

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README.md
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements from requirements.txt
with open("requirements.txt", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

# Define package metadata
setup(
    name="isro-change-detection",
    version="0.1.0",
    description="AI-powered multi-temporal change detection system using ISRO's Bhoonidhi API",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/isro-change-detection",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    package_data={
        "": ["*.yaml", "*.json"],
    },
    include_package_data=True,
    install_requires=requirements,
    python_requires=">=3.9",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: GIS",
        "Topic :: Scientific/Engineering :: Image Processing",
    ],
    keywords=[
        "remote sensing",
        "satellite imagery",
        "change detection",
        "ISRO",
        "Bhoonidhi",
        "machine learning",
        "deep learning",
    ],
    entry_points={
        "console_scripts": [
            "isro-cd=isro_change_detection.cli:main",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/yourusername/isro-change-detection/issues",
        "Source": "https://github.com/yourusername/isro-change-detection",
        "Documentation": "https://github.com/yourusername/isro-change-detection#readme",
    },
    license="MIT",
    zip_safe=False,
)
