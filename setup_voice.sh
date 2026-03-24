#!/bin/bash
# Setup script for Voice Control Dependencies

echo "Installing system dependencies..."
sudo apt-get update
sudo apt-get install -y portaudio19-dev flac

echo "Installing Python dependencies..."
# Use break-system-packages for Debian 13/Pi OS if needed
pip install -r requirements.txt --break-system-packages

echo "Voice control dependencies installed successfully."