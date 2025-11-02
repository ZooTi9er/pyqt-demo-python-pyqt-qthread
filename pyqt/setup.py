from setuptools import setup, find_packages

setup(
    name="pyqt-demo",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "PyQt6==6.5.0",
        "pytest==7.4.0",
        "numpy>=1.23",
        "pillow>=8",
        "fonttools>=4.22.0",
        "matplotlib==3.9.0",
    ],
    python_requires=">=3.10",
    entry_points={
        'console_scripts': [
            'pyqt-demo=app.main:main',
        ],
    },
)