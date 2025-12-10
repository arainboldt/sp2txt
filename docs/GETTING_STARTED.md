# Getting Started with SP2TXT

Welcome! This guide will get you up and running with the wake word-enabled speech-to-text service in just a few minutes.

## Installation (3 minutes)

### Step 1: Verify Setup

First, check that everything is properly installed:

```bash
make verify
```

You should see all checks passing with ✓ marks.

### Step 2: Install Service

Install the systemd service:

```bash
./install-service.sh
```

This will:
- Copy service file to systemd
- Create transcription directory
- Configure environment variables
- Optionally start the service

### Step 3: Start Service

If you didn't start it during installation:

```bash
make start
```

Check that it's running:

```bash
make status
```

## First Use (2 minutes)

### Basic Workflow

1. **Look for the system tray icon** in your top bar
   - You should see a small red dot 🔴

2. **Press Alt+Z** to enable listening mode
   - Icon turns green 🟢
   - Service is now listening for wake words

3. **Say "computer"**
   - Recording starts
   - Microphone is active

4. **Speak your text**
   - Example: "This is a test of the speech to text service"

5. **Say "stop"**
   - Recording stops
   - Transcription begins
   - Text is typed into your active window
   - Text is saved to: `/mnt/motherload/arainboldt/transcriptions/transcription_YYYYMMDD_HHMMSS.txt`

6. **Press Alt+Z again** when done
   - Icon turns red 🔴
   - Service stops listening (saves CPU)

## Testing (5 minutes)

### Test Your Microphone

```bash
make test-audio
```

You'll hear a 3-second recording played back.

### Test Wake Word Detection

```bash
make test-wake-words
```

This will test both your START and STOP words.

## Common Tasks

### View Service Logs

```bash
make logs
```

Press Ctrl+C to stop following logs.

### Restart Service

After changing configuration:

```bash
make restart
```

### Stop Service

```bash
make stop
```

### Check Status

```bash
make status
```

## Customization

### Change Wake Words

Edit `sp2txt.service`:

```bash
nano ~/.config/systemd/user/sp2txt.service
```

Change these lines:

```ini
Environment="SP2TXT_START_WORD=hey assistant"
Environment="SP2TXT_STOP_WORD=done"
```

Then restart:

```bash
systemctl --user daemon-reload
make restart
```

### Change Output Directory

Edit the same file and change:

```ini
Environment="SP2TXT_OUTPUT_DIR=/path/to/your/directory"
```

### Change Whisper Model

For better accuracy (uses more CPU):

```ini
Environment="SP2TXT_MODEL_SIZE=base.en"
```

Options: `tiny.en`, `base.en`, `small.en`, `medium.en`

## Tips for Success

### 1. Choose Good Wake Words

- **Distinctive**: Not common words you say often
- **Clear**: Easy to pronounce consistently
- **Short**: 1-2 syllables work best for START
- **Different**: START and STOP should sound very different

Good examples:
- START: "computer", "jarvis", "assistant", "system"
- STOP: "stop", "done", "end", "finish"

Avoid:
- Common words: "okay", "yes", "the"
- Similar sounding: "start"/"stop" (too similar)
- Long phrases: "hey computer please"

### 2. Optimize Performance

- **Turn listening OFF when not needed** (Alt+Z)
  - Saves 1-3% CPU
  - Prevents accidental activations

- **Use tiny.en model** for fastest transcription
  - Good for English-only
  - Lower CPU usage

- **Close unnecessary apps** when transcribing
  - Gives more resources to Whisper

### 3. Improve Accuracy

- **Speak clearly** at normal volume
- **Reduce background noise**
- **Use good microphone**
- **Record custom wake word samples**: `make record-start-word`

### 4. Troubleshooting

If something doesn't work:

1. Check logs: `make logs`
2. Verify setup: `make verify`
3. Test audio: `make test-audio`
4. Test wake words: `make test-wake-words`
5. Restart service: `make restart`

## Quick Reference

### Hotkeys
- **Alt+Z**: Toggle listening mode

### Voice Commands  
- **"computer"**: Start recording
- **"stop"**: Stop recording

### Common Commands
```bash
make start          # Start service
make stop           # Stop service
make restart        # Restart service
make logs           # View logs
make status         # Check status
make verify         # Verify setup
```

### File Location
Transcriptions saved to:
```
/mnt/motherload/arainboldt/transcriptions/transcription_YYYYMMDD_HHMMSS.txt
```

## What's Next?

### Learn More

- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - One-page cheat sheet
- **[WAKE_WORD_GUIDE.md](WAKE_WORD_GUIDE.md)** - Comprehensive feature guide
- **[README.md](README.md)** - Full project documentation

### Advanced Features

1. **Record custom wake words**: `make record-start-word`
2. **Train custom models** (see WAKE_WORD_GUIDE.md)
3. **Adjust sensitivity** (SP2TXT_WAKE_THRESHOLD)
4. **Try different models** (tiny, base, small, medium)

## Getting Help

### Logs Show Errors?

```bash
# Restart service
make restart

# Still errors? Verify setup
make verify

# Audio issues?
make test-audio
```

### Wake Words Not Detected?

```bash
# Test detection
make test-wake-words

# Adjust sensitivity
# Edit sp2txt.service and change:
# Environment="SP2TXT_WAKE_THRESHOLD=0.3"  # More sensitive
# Then: make restart
```

### System Tray Icon Not Showing?

Check you're using X11:
```bash
echo $XDG_SESSION_TYPE
# Should show: x11
```

If Wayland, you'll need to switch to X11 session at login.

## Success Checklist

Before you finish setup, verify:

- ✅ `make verify` shows all checks passing
- ✅ `make status` shows service is running
- ✅ System tray icon is visible
- ✅ Icon turns green when you press Alt+Z
- ✅ `make test-wake-words` detects your words
- ✅ Transcriptions appear in your output directory

If all checked, you're ready to go! 🎉

---

**Need help?** Check the logs with `make logs` and see troubleshooting section above.

**Want more info?** Read [WAKE_WORD_GUIDE.md](WAKE_WORD_GUIDE.md) for the complete guide.

