"""
Setup script for onboarding-engine package.
For backward compatibility with older pip versions.
"""

from setuptools import setup, find_packages

# Read version from package
version = {}
with open("onboarding_engine/__init__.py") as f:
    for line in f:
        if line.startswith("__version__"):
            exec(line, version)
            break

setup(
    name="onboarding-engine",
    version=version.get("__version__", "1.0.0"),
    description="Generic automated employee onboarding workflow orchestrator",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Onboarding Engine Contributors",
    author_email="support@onboarding-engine.dev",
    url="https://github.com/onboarding-engine/onboarding-engine",
    packages=find_packages(exclude=["tests", "tests.*"]),
    include_package_data=True,
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.2.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
            "black>=22.10.0",
            "flake8>=6.0.0",
            "mypy>=0.991",
        ],
    },
    entry_points={
        "console_scripts": [
            "onboarding-engine=onboarding_engine.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Topic :: Office/Business",
        "Topic :: System :: Systems Administration",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    keywords="onboarding automation workflow gsuite jira calendar slack",
)
