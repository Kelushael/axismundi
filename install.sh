#!/bin/bash

REPO_URL="https://github.com/Kelushael/axismundi.git"
INSTALL_DIR="$HOME/axismundi_cli"

echo "⚡ Activating the Axis Mundi Sovereign CLI Installer ⚡"

# Check if git is installed
if ! command -v git &> /dev/null
then
    echo "Git is not installed. Please install Git first (e.g., sudo apt install git)."
    exit 1
fi

# Check if python3 and venv are available
if ! command -v python3 &> /dev/null
then
    echo "Python 3 is not installed. Please install Python 3 and ensure 'python3 -m venv' works."
    exit 1
fi

# Clone the repository
if [ -d "$INSTALL_DIR" ]; then
    echo "Existing installation found at $INSTALL_DIR. Pulling latest changes."
    cd "$INSTALL_DIR" && git pull
else
    echo "Cloning Axis Mundi repository into $INSTALL_DIR..."
    git clone "$REPO_URL" "$INSTALL_DIR"
    if [ $? -ne 0 ]; then
        echo "Error: Failed to clone the repository. Check REPO_URL and network." >&2
        exit 1
    fi
    cd "$INSTALL_DIR"
fi

# Create a virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment. Ensure python3-venv is installed." >&2
        exit 1
    fi
fi

# Activate and install
source venv/bin/activate

echo "Installing Axis Mundi dependencies..."
pip install -e .
if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies." >&2
    exit 1
fi

echo "\n✨ Axis Mundi Sovereign CLI is ready! ✨"
echo "To activate: source $INSTALL_DIR/venv/bin/activate"
echo "Then run: accessmundi"

# Optionally launch after install
# echo "Launching accessmundi..."
# accessmundi
