# SP2TXT - Speech-to-Text Service for Ubuntu

A lightweight, hotkey-activated speech-to-text service with wake word detection that runs as a systemd service on Ubuntu.

## Features

- 🎤 **Voice-Activated Recording** - Use wake words to control recording
- ⌨️ **Automatic Typing** - Transcribed text typed directly into active window
- 💾 **Auto-Save Transcriptions** - All transcriptions saved with timestamps
- 🔴🟢 **System Tray Indicator** - Visual feedback of listening state
- ⚡ **Efficient Wake Word Detection** - Low CPU usage (~1-3%)
- 🔒 **100% Local** - All processing on-device, no cloud required
- 🎯 **Customizable** - Configure wake words, output directory, and more

## Quick Start

### Installation

```bash
# Install the service
./install-service.sh

# Start the service
make start
```

### Basic Usage

1. **Press Alt+Z** to enable listening mode (green icon appears)
2. **Say "computer"** to start recording
3. **Speak your text**
4. **Say "stop"** to finish and transcribe
5. Text is typed AND saved to file automatically

## How It Works

```
Service Starts (Red Icon - Not Listening)
         ↓
    Press Alt+Z
         ↓
Listening Mode ON (Green Icon)
         ↓
    Say "computer"
         ↓
Recording Starts
         ↓
     Say "stop"
         ↓
Transcribe → Save to File → Type Text
         ↓
Loop back to listening for "computer"
```

## Configuration

Configure via environment variables in `sp2txt.service`:

```ini
Environment="SP2TXT_OUTPUT_DIR=/mnt/motherload/arainboldt/transcriptions"
Environment="SP2TXT_START_WORD=computer"
Environment="SP2TXT_STOP_WORD=stop"
Environment="SP2TXT_MODEL_SIZE=tiny.en"
```

## Makefile Commands

```bash
# Service Control
make start          # Start the service
make stop           # Stop the service
make restart        # Restart the service
make status         # Show service status
make logs           # Follow service logs

# Wake Word Training
make record-start-word   # Record custom START word samples
make record-stop-word    # Record custom STOP word samples
make test-wake-words     # Test wake word detection

# Utilities
make test-audio     # Test your microphone
make clean          # Clean up temporary files
```

## Documentation

- **[WAKE_WORD_GUIDE.md](WAKE_WORD_GUIDE.md)** - Comprehensive guide to wake word features
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Service deployment and management

## Requirements

- Ubuntu Linux (or compatible)
- Python 3.11+
- UV package manager
- X11 display server
- Working microphone

## Dependencies

Core dependencies (automatically installed by UV):
- faster-whisper - Speech transcription
- openwakeword - Wake word detection
- PyQt6 - System tray icon
- sounddevice - Audio capture
- pynput - Hotkey detection
- pyautogui - Text typing

## Architecture

```
sp2txt/
├── main.py              # Main service coordinator
├── config.py            # Configuration management
├── tray_icon.py         # System tray UI
├── wake_word.py         # Wake word detection
├── transcription.py     # File saving logic
├── scripts/             # Utility scripts
│   ├── record_wake_word.py
│   └── test_wake_words.py
├── models/              # Custom wake word models
├── Makefile             # Convenient commands
└── sp2txt.service       # Systemd service file
```

## Performance

- **CPU Usage (Idle)**: < 1%
- **CPU Usage (Listening)**: 1-3%
- **CPU Usage (Transcribing)**: 20-40% (brief)
- **Memory Usage**: ~200-400 MB
- **Transcription Speed**: ~2-5 seconds for 30s audio

## Use Cases

- 📝 **Note Taking** - Hands-free note capture
- ✉️ **Email Dictation** - Quick email composition
- 💻 **Coding Comments** - Voice-activated code documentation
- 🍳 **Cooking** - Recipe notes while hands are busy
- 🚗 **Voice Memos** - Safe voice recording while driving
- ♿ **Accessibility** - Hands-free text entry

## Troubleshooting

### Wake words not detected?
```bash
make test-wake-words
```

### Microphone not working?
```bash
make test-audio
```

### Service not starting?
```bash
make status
make logs
```

See [WAKE_WORD_GUIDE.md](WAKE_WORD_GUIDE.md) for detailed troubleshooting.

## Privacy & Security

- ✅ All processing happens locally on your machine
- ✅ No internet connection required
- ✅ No data sent to cloud services
- ✅ Transcription files saved with user permissions only
- ✅ Complete control over your voice data

## Development

Built with:
- Python 3.11
- UV for dependency management
- faster-whisper for transcription
- openWakeWord for wake word detection
- PyQt6 for system tray UI

## License

[Add your license here]

## Contributing

Contributions welcome! Please ensure:
- Code follows existing style
- New features include documentation
- Tests pass (when available)

## Acknowledgments

- OpenAI Whisper for transcription model
- openWakeWord project for efficient wake word detection
- faster-whisper for optimized inference

## Support

For issues, questions, or feature requests, please check:
1. [WAKE_WORD_GUIDE.md](WAKE_WORD_GUIDE.md) - Comprehensive usage guide
2. [DEPLOYMENT.md](DEPLOYMENT.md) - Installation and service management
3. `make logs` - Check service logs for errors

---

**Status**: ✅ Production Ready

**Version**: 2.0.0 (with wake word detection)

