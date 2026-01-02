#!/bin/bash
# Quick Setup Script for Raspberry Pi 4 Robot Car
# Run this on your Raspberry Pi 4 to install everything needed

echo "=========================================="
echo "Raspberry Pi 4 Robot Car Setup"
echo "=========================================="
echo ""

# Check if running on Pi
if [ ! -f /proc/device-tree/model ]; then
    echo "⚠ Warning: This script is designed for Raspberry Pi"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Update system
echo "Step 1/6: Updating system..."
sudo apt update
sudo apt upgrade -y

# Install camera tools (camera is enabled by default on newer OS)
echo "Step 2/6: Installing camera tools..."
sudo apt install -y rpicam-apps

# Install Python packages
echo "Step 3/6: Installing Python packages..."
sudo apt install -y \
    python3-pip \
    python3-venv \
    python3-picamera2 \
    python3-libcamera \
    python3-opencv \
    python3-numpy \
    python3-matplotlib \
    python3-scipy \
    libatlas-base-dev

# Install Jupyter
echo "Step 4/6: Installing Jupyter Notebook..."
pip3 install jupyter notebook ipywidgets
sudo jupyter nbextension enable --py widgetsnbextension

# Install AI libraries
echo "Step 5/6: Installing AI libraries..."
pip3 install mediapipe imutils

# Install GPIO libraries
echo "Step 6/6: Installing robot control libraries..."
sudo apt install -y \
    python3-gpiozero \
    python3-pigpio \
    i2c-tools \
    python3-smbus

# Enable I2C
sudo raspi-config nonint do_i2c 0

echo ""
echo "=========================================="
echo "✅ Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Reboot: sudo reboot"
echo "2. Test camera: rpicam-hello --list-cameras"
echo "3. Start Jupyter: cd ~/Projects/makerobo_code && jupyter notebook --ip=0.0.0.0 --no-browser"
echo ""
echo "See INSTALL_GUIDE_PI4.md for detailed instructions."
echo ""

read -p "Reboot now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    sudo reboot
fi
