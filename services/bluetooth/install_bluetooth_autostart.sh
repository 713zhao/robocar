#!/bin/bash
# Install and enable Bluetooth speaker auto-connect service

echo "🔵 Installing Bluetooth Speaker Auto-Connect Service"
echo "===================================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
    echo "❌ Please run without sudo"
    exit 1
fi

SERVICE_FILE="bluetooth-speaker.service"
SERVICE_PATH="/etc/systemd/system/bluetooth-speaker.service"

# Copy service file to systemd directory
echo "📋 Installing service file..."
sudo cp "$SERVICE_FILE" "$SERVICE_PATH"

# Reload systemd daemon
echo "🔄 Reloading systemd daemon..."
sudo systemctl daemon-reload

# Enable service to start on boot
echo "✅ Enabling auto-start on boot..."
sudo systemctl enable bluetooth-speaker.service

# Show status
echo ""
echo "===================================================="
echo "✅ Installation complete!"
echo ""
echo "📋 Service Commands:"
echo "   Start:    sudo systemctl start bluetooth-speaker"
echo "   Stop:     sudo systemctl stop bluetooth-speaker"
echo "   Restart:  sudo systemctl restart bluetooth-speaker"
echo "   Status:   sudo systemctl status bluetooth-speaker"
echo "   Logs:     sudo journalctl -u bluetooth-speaker -f"
echo "   Disable:  sudo systemctl disable bluetooth-speaker"
echo ""
echo "🔵 The Bluetooth speaker will now auto-connect on boot!"
echo "   To connect now: sudo systemctl start bluetooth-speaker"
echo "===================================================="
