from setuptools import setup, find_packages

setup(
    name="accessmundi",
    version="1.0.0",
    description="Sovereign AI Terminal Launcher // Axis Mundi",
    author="Marcus",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "accessmundi=accessmundi.core:main",
            "accessmundi_gui=accessmundi.gui:main_gui",
        ],
    },
    install_requires=[
        "requests>=2.28.0",
        "colorama>=0.4.6",  # For cross-platform colors (Windows/Linux)
        "dearpygui>=1.11.1", # For the GPU-accelerated UI
    ],
    python_requires=">=3.8",
)