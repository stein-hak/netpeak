#!/bin/bash
# Installation script for network-monitor service

set -e

echo "Installing Network Bandwidth Monitor..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Please run as root (use sudo)"
    exit 1
fi

# Create /opt/netpeak directory
echo "Creating /opt/netpeak directory..."
mkdir -p /opt/netpeak

# Copy files
echo "Copying files..."
cp network_monitor.py /opt/netpeak/
chmod +x /opt/netpeak/network_monitor.py

# Install systemd service
echo "Installing systemd service..."
cp network-monitor.service /etc/systemd/system/

# Reload systemd
echo "Reloading systemd..."
systemctl daemon-reload

# Enable service
echo "Enabling service..."
systemctl enable network-monitor.service

# Start service
echo "Starting service..."
systemctl start network-monitor.service

echo ""
echo "Installation complete!"
echo ""
echo "Useful commands:"
echo "  systemctl status network-monitor   - Check service status"
echo "  systemctl stop network-monitor     - Stop service"
echo "  systemctl start network-monitor    - Start service"
echo "  journalctl -u network-monitor -f   - View live logs"
echo "  cat /opt/netpeak/network_max.json  - View max bandwidth"
echo ""
