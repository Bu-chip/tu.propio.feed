from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="deriva",
    version="0.1.0",
    author="Deriva Project",
    author_email="deriva@example.com",
    description="Break algorithmic filter bubbles through controlled semantic drift",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/deriva",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research",
        "Topic :: Internet :: WWW/HTTP :: Browsers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "deriva=deriva.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "deriva": ["config/*.json"],
    },
)
