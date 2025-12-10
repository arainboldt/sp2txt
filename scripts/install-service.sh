#!/bin/bash
# Installation script for sp2txt systemd user service

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_NAME="sp2txt.service"
SYSTEMD_USER_DIR="$HOME/.config/systemd/user"
SERVICE_FILE="$SCRIPT_DIR/$SERVICE_NAME"
TARGET_SERVICE_FILE="$SYSTEMD_USER_DIR/$SERVICE_NAME"

echo "Installing sp2txt systemd user service..."

# Create systemd user directory if it doesn't exist
mkdir -p "$SYSTEMD_USER_DIR"

# Create transcriptions output directory
OUTPUT_DIR="/mnt/motherload/arainboldt/transcriptions"
if [ ! -d "$OUTPUT_DIR" ]; then
    echo "Creating transcriptions directory: $OUTPUT_DIR"
    mkdir -p "$OUTPUT_DIR"
    echo "✓ Transcriptions directory created"
else
    echo "✓ Transcriptions directory exists: $OUTPUT_DIR"
fi

# Copy service file to systemd user directory
if [ -f "$SERVICE_FILE" ]; then
    cp "$SERVICE_FILE" "$TARGET_SERVICE_FILE"
    echo "✓ Service file copied to $TARGET_SERVICE_FILE"
else
    echo "✗ Error: Service file not found at $SERVICE_FILE"
    exit 1
fi

# Update WorkingDirectory in service file to use absolute path
sed -i "s|WorkingDirectory=%h/projects/sp2txt|WorkingDirectory=$SCRIPT_DIR|g" "$TARGET_SERVICE_FILE"

# Update ExecStart to use correct uv path
UV_PATH=$(which uv)
if [ -n "$UV_PATH" ]; then
    sed -i "s|ExecStart=.*|ExecStart=$UV_PATH run python main.py|g" "$TARGET_SERVICE_FILE"
fi

# Update DISPLAY and XAUTHORITY from current environment
if [ -n "$DISPLAY" ]; then
    sed -i "s|Environment=\"DISPLAY=.*|Environment=\"DISPLAY=$DISPLAY\"|g" "$TARGET_SERVICE_FILE"
fi

if [ -n "$XAUTHORITY" ]; then
    sed -i "s|Environment=\"XAUTHORITY=.*|Environment=\"XAUTHORITY=$XAUTHORITY\"|g" "$TARGET_SERVICE_FILE"
else
    # Try to find XAUTHORITY if not set
    XAUTH_FILE="$HOME/.Xauthority"
    if [ -f "$XAUTH_FILE" ]; then
        sed -i "s|Environment=\"XAUTHORITY=.*|Environment=\"XAUTHORITY=$XAUTH_FILE\"|g" "$TARGET_SERVICE_FILE"
    fi
fi

# Reload systemd user daemon
systemctl --user daemon-reload
echo "✓ Systemd user daemon reloaded"

# Enable the service
systemctl --user enable "$SERVICE_NAME"
echo "✓ Service enabled (will start on login)"

# Check if user wants to start the service now
read -p "Do you want to start the service now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    systemctl --user start "$SERVICE_NAME"
    echo "✓ Service started"
    echo ""
    echo "Check service status with: systemctl --user status $SERVICE_NAME"
    echo "View logs with: journalctl --user -u $SERVICE_NAME -f"
fi

echo ""
echo "Installation complete!"
echo ""
echo "Useful commands:"
echo "  Start:   systemctl --user start $SERVICE_NAME"
echo "  Stop:    systemctl --user stop $SERVICE_NAME"
echo "  Status:  systemctl --user status $SERVICE_NAME"
echo "  Logs:    journalctl --user -u $SERVICE_NAME -f"
echo "  Restart: systemctl --user restart $SERVICE_NAME"

