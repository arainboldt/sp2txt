# Wake Word Detection Guide

This guide explains the wake word detection and transcription file saving features added to sp2txt.

## Overview

The service now supports:

1. **System Tray Icon** - Visual indicator of listening state
2. **Wake Word Detection** - Voice-activated recording without hotkeys
3. **Automatic File Saving** - All transcriptions saved with timestamps
4. **Configurable Wake Words** - Customize start/stop phrases

## How It Works

```
┌─────────────────────────────────────────────────────────────┐
│  Service Flow                                                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Service starts with listening mode OFF (red icon)       │
│  2. Press Alt+Z to toggle listening mode ON (green icon)    │
│  3. Say START word (default: "computer")                    │
│  4. Service begins recording                                │
│  5. Say STOP word (default: "stop")                         │
│  6. Service transcribes, saves to file, and types text      │
│  7. Loop back to step 3                                     │
│  8. Press Alt+Z again to turn listening mode OFF            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## System Tray Icon

A colored dot appears in your Ubuntu top bar:

- 🔴 **Red** = Not listening (wake word detection inactive)
- 🟢 **Green** = Listening (waiting for wake words)

### Icon Menu

Right-click the icon for options:
- **Enable/Disable Listening** - Toggle listening mode
- **Quit** - Exit the service

## Wake Words

### Default Wake Words

- **START**: "computer" - Begins recording
- **STOP**: "stop" - Ends recording and processes transcription

### Customizing Wake Words

Set wake words via environment variables:

```bash
export SP2TXT_START_WORD="hey assistant"
export SP2TXT_STOP_WORD="done"
```

Or update the service file (`sp2txt.service`):

```ini
Environment="SP2TXT_START_WORD=hey assistant"
Environment="SP2TXT_STOP_WORD=done"
```

Then restart the service:

```bash
make restart
```

## File Saving

All transcriptions are automatically saved to timestamped files.

### Output Directory

Default: `/mnt/motherload/arainboldt/transcriptions`

Configure via environment variable:

```bash
export SP2TXT_OUTPUT_DIR="/path/to/your/transcriptions"
```

### File Format

Files are named: `transcription_YYYYMMDD_HHMMSS.txt`

Example: `transcription_20231210_143052.txt`

Contents: Plain text transcription

### Example Workflow

1. Enable listening mode (Alt+Z)
2. Say "computer"
3. Speak: "This is my important note about the project"
4. Say "stop"
5. Text is typed AND saved to: `transcription_20231210_143052.txt`

## Wake Word Detection Modes

The service uses two detection methods:

### 1. openWakeWord (Preferred)

- **CPU Usage**: ~1-3%
- **Accuracy**: High for trained words
- **Pros**: Very efficient, designed for wake word detection
- **Cons**: Requires models for specific words

### 2. Whisper Fallback

- **CPU Usage**: ~5-10% during speech
- **Accuracy**: Good for any phrase
- **Pros**: Works with any word/phrase
- **Cons**: Higher CPU usage

The service automatically uses openWakeWord if available, otherwise falls back to Whisper.

## Configuration

All configuration is in `config.py` with environment variable overrides:

| Variable | Default | Description |
|----------|---------|-------------|
| `SP2TXT_START_WORD` | `computer` | Word to start recording |
| `SP2TXT_STOP_WORD` | `stop` | Word to stop recording |
| `SP2TXT_OUTPUT_DIR` | `/mnt/motherload/arainboldt/transcriptions` | Where to save files |
| `SP2TXT_MODEL_SIZE` | `tiny.en` | Whisper model size |
| `SP2TXT_WAKE_THRESHOLD` | `0.5` | Wake word sensitivity (0-1) |
| `SP2TXT_DEVICE` | `cpu` | Processing device |
| `SP2TXT_COMPUTE_TYPE` | `int8` | Computation type |

## Makefile Commands

Convenient commands for managing the service:

### Service Management

```bash
make install     # Install the systemd service
make start       # Start the service
make stop        # Stop the service
make restart     # Restart the service
make status      # Show service status
make logs        # Follow service logs
```

### Wake Word Training

```bash
make record-start-word  # Record custom START word samples
make record-stop-word   # Record custom STOP word samples
make test-wake-words    # Test wake word detection
```

### Utilities

```bash
make test-audio  # Test your microphone
make clean      # Clean up temporary files
```

## Recording Custom Wake Words

To improve wake word detection for your voice:

### 1. Record Samples

```bash
make record-start-word
```

This will:
- Record 5 samples of you saying the START word
- Save them to `models/custom_start_word/`
- Each sample is 2 seconds long

### 2. Record Stop Word

```bash
make record-stop-word
```

Similar to above, for the STOP word.

### 3. Test Detection

```bash
make test-wake-words
```

This will test both wake words and report if detection is working.

### Tips for Better Detection

- Record in a quiet environment
- Speak clearly and naturally
- Use consistent volume
- Vary your tone slightly between samples
- Choose distinctive words (avoid common words like "the", "okay")

## Troubleshooting

### Wake Words Not Detected

**Check microphone:**
```bash
make test-audio
```

**Adjust sensitivity:**

Lower threshold = more sensitive (more false positives)
```bash
export SP2TXT_WAKE_THRESHOLD=0.3
```

Higher threshold = less sensitive (fewer false positives)
```bash
export SP2TXT_WAKE_THRESHOLD=0.7
```

**Test detection:**
```bash
make test-wake-words
```

### System Tray Icon Not Showing

1. Ensure you're using X11 (not Wayland)
2. Check service logs:
   ```bash
   make logs
   ```
3. Verify DISPLAY environment variable is set

### Files Not Saving

1. Check output directory exists and is writable:
   ```bash
   ls -ld /mnt/motherload/arainboldt/transcriptions
   ```

2. Verify permissions:
   ```bash
   touch /mnt/motherload/arainboldt/transcriptions/test.txt
   ```

3. Check service logs for errors

### High CPU Usage

If CPU usage is high:

1. Disable listening mode when not needed (Alt+Z)
2. Use smaller Whisper model:
   ```bash
   export SP2TXT_MODEL_SIZE=tiny.en
   ```
3. Check which detection method is being used (logs will show)

## Usage Examples

### Example 1: Taking Quick Notes

1. `Alt+Z` - Enable listening
2. Say "computer"
3. "Meeting notes for December 10th. Discussed project timeline and budget."
4. Say "stop"
5. Text appears in your editor AND saved to file

### Example 2: Dictating Email

1. `Alt+Z` - Enable listening
2. Open your email client
3. Say "computer"
4. "Hi John, thanks for your email. I'll review the proposal and get back to you by Friday."
5. Say "stop"
6. Email text appears AND backed up to file

### Example 3: Hands-Free Operation

Perfect for:
- Cooking while taking recipe notes
- Driving (be safe!) and taking voice memos
- Exercising while recording thoughts
- Any situation where typing is inconvenient

## Advanced Configuration

### Using Different Models

For better accuracy (higher CPU usage):
```bash
export SP2TXT_MODEL_SIZE=base.en
```

For multilingual support:
```bash
export SP2TXT_MODEL_SIZE=small
```

### Custom Model Paths

To use custom wake word models:

```python
# In config.py
CUSTOM_MODEL_PATH = "/path/to/your/custom/model.onnx"
```

## Performance Tips

1. **Keep listening mode OFF when not needed** - Saves CPU
2. **Use tiny.en model** - Fastest transcription
3. **Close unnecessary applications** - More resources for service
4. **Use wired microphone** - Better quality, less processing needed

## Security Considerations

- All processing is **local** - no data sent to cloud
- Files are saved with user permissions only
- Wake word detection runs in user space
- No network access required

## Getting Help

If you encounter issues:

1. Check the logs: `make logs`
2. Test your setup: `make test-wake-words`
3. Verify audio: `make test-audio`
4. Review configuration in `config.py`
5. Check service status: `make status`

## Lessons Learned

This section documents important findings during development:

- openWakeWord requires specific model files - falls back to Whisper if unavailable
- PyQt6 system tray works best with X11 display server
- Wake word detection threshold of 0.5 provides good balance
- Whisper fallback uses ~5-10% CPU during active speech detection
- File saving happens automatically - no user interaction needed

