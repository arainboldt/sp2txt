# Deployment Guide for Speech-to-Text Service

This guide explains how to deploy the speech-to-text service as a systemd user service that runs in the background and responds to hotkeys.

## Prerequisites

- Ubuntu Linux (or compatible distribution)
- UV package manager installed
- Python 3.11 or higher
- X11 display server (for GUI interaction)
- Audio device access

## Installation

### 1. Install the Service

Run the installation script:

```bash
./install-service.sh
```

This script will:
- Copy the service file to `~/.config/systemd/user/`
- Configure environment variables (DISPLAY, XAUTHORITY)
- Reload systemd user daemon
- Enable the service to start on login

### 2. Start the Service

The installation script will ask if you want to start the service immediately. You can also start it manually:

```bash
systemctl --user start sp2txt.service
```

Or use the management helper:

```bash
./manage-service.sh start
```

## Service Management

### Using systemctl (Recommended)

```bash
# Start the service
systemctl --user start sp2txt.service

# Stop the service
systemctl --user stop sp2txt.service

# Restart the service
systemctl --user restart sp2txt.service

# Check service status
systemctl --user status sp2txt.service

# View logs
journalctl --user -u sp2txt.service -f

# Enable service to start on login
systemctl --user enable sp2txt.service

# Disable service from starting on login
systemctl --user disable sp2txt.service
```

### Using Management Helper Script

```bash
# Install/uninstall
./manage-service.sh install
./manage-service.sh uninstall

# Control service
./manage-service.sh start
./manage-service.sh stop
./manage-service.sh restart
./manage-service.sh status
./manage-service.sh logs

# Enable/disable
./manage-service.sh enable
./manage-service.sh disable
```

## Usage

Once the service is running:

1. **Press Ctrl+F12** to start recording
2. Speak into your microphone
3. **Press Ctrl+F12 again** to stop recording and transcribe
4. The transcribed text will be automatically typed into the currently focused window

## Configuration

### Changing the Hotkey

Edit `main.py` and modify the `HOTKEY_COMBO` variable:

```python
HOTKEY_COMBO = ['<ctrl>', '<f12>']  # Change to your preferred combination
```

After changing the hotkey, restart the service:

```bash
systemctl --user restart sp2txt.service
```

### Changing Whisper Model

Edit `main.py` and modify the `MODEL_SIZE` variable:

```python
MODEL_SIZE = "tiny.en"  # Options: 'tiny', 'base', 'small', 'medium', 'large'
```

Larger models are more accurate but slower. Add `.en` for English-only models (faster).

### Audio Settings

Edit `main.py` to adjust audio settings:

```python
SAMPLE_RATE = 16000  # Required for Whisper
CHANNELS = 1
BLOCK_SIZE = 1024
```

## Troubleshooting

### Service Won't Start

1. Check service status:
   ```bash
   systemctl --user status sp2txt.service
   ```

2. View logs for errors:
   ```bash
   journalctl --user -u sp2txt.service -n 50
   ```

3. Verify environment variables:
   - DISPLAY should be set (e.g., `:1`)
   - XAUTHORITY should point to your X authority file

### Hotkey Not Working

1. Ensure the service is running:
   ```bash
   systemctl --user status sp2txt.service
   ```

2. Check if the hotkey conflicts with system shortcuts
3. Verify you have the necessary permissions for keyboard access

### Audio Not Recording

1. Check audio device access:
   ```bash
   arecord -l  # List audio devices
   ```

2. Ensure your user is in the `audio` group:
   ```bash
   groups
   ```

3. Test audio recording manually:
   ```bash
   python -c "import sounddevice as sd; print(sd.query_devices())"
   ```

### Transcription Not Typing

1. Verify X11 access - the service needs access to your display
2. Check that a window is focused when transcription completes
3. Review logs for errors:
   ```bash
   journalctl --user -u sp2txt.service -f
   ```

## Uninstallation

To remove the service:

```bash
./manage-service.sh uninstall
```

Or manually:

```bash
systemctl --user stop sp2txt.service
systemctl --user disable sp2txt.service
rm ~/.config/systemd/user/sp2txt.service
systemctl --user daemon-reload
```

## Notes

- The service runs as a user service, so it only runs when you're logged in
- The service automatically restarts on failure (with a 5-second delay)
- Logs are available through systemd journal
- The first run will download the Whisper model (stored in cache for future runs)

