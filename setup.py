"""Setup script for SDLC Framework."""

from setuptools import setup, find_packages

setup(
    name="sdlc-framework",
    version="1.0.0",
    description="Autonomous SDLC Framework with Web Interface",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=[
        "anthropic>=0.18.0",
        "flask>=3.0.0",
        "flask-cors>=4.0.0",
        "psutil>=5.9.0",
        "pyyaml>=6.0",
        "python-dotenv>=1.0.0",
        "gitpython>=3.1.40",
    ],
    extras_require={
        "test": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-mock>=3.12.0",
        ],
    },
)
