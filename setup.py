from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="py-pushover",
    version="0.1",
    author="Matthew G. Son",
    author_email="gsist156@gmail.com",
    description="A simple Python package for sending Pushover notifications",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/matthewgson/py-pushover",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Communications",
        "Topic :: Internet",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.25.0",
    ],
    keywords="pushover notifications push mobile api",
    project_urls={
        "Bug Tracker": "https://github.com/matthewgson/py-pushover/issues",
        "Documentation": "https://github.com/matthewgson/py-pushover#readme",
        "Source Code": "https://github.com/matthewgson/py-pushover",
    },
)
