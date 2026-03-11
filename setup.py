"""Setup script for Data Pipeline Automation."""

from setuptools import setup, find_packages
from pathlib import Path

# Read long description from README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements
requirements = []
with open("requirements.txt", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#"):
            # Remove inline comments and version specifiers for base package name
            requirements.append(line.split("#")[0].strip())

setup(
    name="data-pipeline-automation",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A robust Python data processing pipeline for cleaning, merging, and transforming datasets",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/Data-Pipeline-Automation",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/Data-Pipeline-Automation/issues",
        "Documentation": "https://github.com/yourusername/Data-Pipeline-Automation#readme",
        "Source Code": "https://github.com/yourusername/Data-Pipeline-Automation",
    },
    packages=find_packages(exclude=["tests", "tests.*"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Data Scientists",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-mock>=3.11.0",
            "black>=23.7.0",
            "flake8>=6.1.0",
            "pylint>=2.17.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "data-pipeline=src.pipeline:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords=[
        "data pipeline",
        "data processing",
        "etl",
        "pandas",
        "data cleaning",
        "data transformation",
        "automation",
        "reporting",
    ],
)
