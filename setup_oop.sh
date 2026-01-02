#!/bin/bash
# Quick Setup Script for Robot Car OOP Project
# Run this after basic Pi4 setup is complete

echo "=================================================="
echo "  Robot Car OOP - Quick Setup"
echo "=================================================="
echo ""

# Update system
echo "📦 Updating system packages..."
sudo apt update

# Install Python dependencies
echo "🐍 Installing Python packages..."
sudo apt install -y python3-pip python3-dev
sudo apt install -y python3-picamera2 python3-opencv python3-numpy
sudo apt install -y i2c-tools python3-smbus

# Install pip packages
echo "📦 Installing additional Python libraries..."
pip3 install --user RPi.GPIO
pip3 install --user adafruit-circuitpython-dht
pip3 install --user smbus2

# Enable I2C
echo "🔧 Enabling I2C interface..."
sudo raspi-config nonint do_i2c 0

# Enable legacy camera support (if needed)
echo "📷 Checking camera support..."
if ! command -v libcamera-hello &> /dev/null; then
    echo "⚠️  libcamera not found, installing..."
    sudo apt install -y libcamera-apps
fi

# Set Python path
echo "🔧 Setting up Python path..."
PYTHONPATH_LINE="export PYTHONPATH=/home/$USER/makerobo_code:\$PYTHONPATH"
if ! grep -q "makerobo_code" ~/.bashrc; then
    echo "$PYTHONPATH_LINE" >> ~/.bashrc
    echo "✅ Python path added to .bashrc"
fi

# Make scripts executable
echo "🔧 Making scripts executable..."
chmod +x examples/*.py 2>/dev/null || true
chmod +x robot_car_oop.py
chmod +x robot_car.py

# Test I2C
echo ""
echo "🔍 Scanning for I2C devices..."
sudo i2cdetect -y 1

echo ""
echo "=================================================="
echo "  ✅ Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Connect your hardware components"
echo "2. Run: python3 robot_car_oop.py"
echo "3. Or try examples: python3 examples/01_simple_movement.py"
echo ""
echo "For camera test: libcamera-hello"
echo "For I2C scan: sudo i2cdetect -y 1"
echo ""
echo "Refer to README_OOP.md for detailed usage"
echo ""
