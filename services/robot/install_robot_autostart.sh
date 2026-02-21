#!/bin/bash
# Install and enable robot-car autostart service

echo "🤖 Installing Robot Car Auto-Start Service"
echo "==========================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
    echo "❌ Please run without sudo"
    exit 1
fi

SERVICE_FILE="robot-car.service"
SERVICE_PATH="/etc/systemd/system/robot-car.service"

# Copy service file to systemd directory
echo "📋 Installing service file..."
sudo cp "$SERVICE_FILE" "$SERVICE_PATH"

# Reload systemd daemon
echo "🔄 Reloading systemd daemon..."
sudo systemctl daemon-reload

# Enable service to start on boot
echo "✅ Enabling auto-start on boot..."
sudo systemctl enable robot-car.service

# Show status
echo ""
echo "==========================================="
echo "✅ Installation complete!"
echo ""
echo "📋 Service Commands:"
echo "   Start:    sudo systemctl start robot-car"
echo "   Stop:     sudo systemctl stop robot-car"
echo "   Restart:  sudo systemctl restart robot-car"
echo "   Status:   sudo systemctl status robot-car"
echo "   Logs:     sudo journalctl -u robot-car -f"
echo "   Disable:  sudo systemctl disable robot-car"
echo ""
echo "🚀 The robot will now start automatically on boot!"
echo "   To start now: sudo systemctl start robot-car"
echo "==========================================="
