#!/bin/bash
# Simple Phase Monitor Service Installer

echo "Installing Simple Phase Monitor Service..."

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -r simple_requirements.txt

# Create systemd service file
sudo tee /etc/systemd/system/simple-phase-monitor.service > /dev/null <<EOF
[Unit]
Description=Simple 3-Phase Load Monitor Service
After=network.target

[Service]
Type=simple
User=pi
Group=pi
WorkingDirectory=/home/pi/raspiserver2/raspberry_pi_code
ExecStart=/usr/bin/python3 /home/pi/raspiserver2/raspberry_pi_code/simple_phase_monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start the service
sudo systemctl daemon-reload
sudo systemctl enable simple-phase-monitor.service
sudo systemctl start simple-phase-monitor.service

echo "Simple phase monitor service installed and started!"
echo "Check status with: sudo systemctl status simple-phase-monitor"
echo "View logs with: sudo journalctl -u simple-phase-monitor -f"