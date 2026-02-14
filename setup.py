"""Setup configuration for the dictionary parser package."""

from setuptools import setup, find_packages

setup(
    name="dicitonary-parser",
    version="1.0.0",
    description="Parser for dictionary PDFs into structured JSON data",
    author="Dictionary Parser Contributors",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "pypdf>=4.0.0",
    ],
    entry_points={
        "console_scripts": [
            "dicitonary-parser=dicitonary_parser.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
