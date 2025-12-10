# SP2TXT Quick Reference Card

## 🚀 Quick Start

```bash
./install-service.sh   # Install
make start            # Start service
```

## 🎯 Basic Usage

| Action | How |
|--------|-----|
| Enable listening | Press **Alt+Z** |
| Start recording | Say **"computer"** |
| Stop recording | Say **"stop"** |
| Disable listening | Press **Alt+Z** again |

## 🔴🟢 System Tray Icons

- 🔴 **Red** = Not listening (inactive)
- 🟢 **Green** = Listening (waiting for wake words)

## ⌨️ Common Commands

```bash
# Service Control
make start          # Start service
make stop           # Stop service
make restart        # Restart service
make status         # Check status
make logs           # View logs

# Wake Word Testing
make test-wake-words      # Test detection
make record-start-word    # Record custom START word
make record-stop-word     # Record custom STOP word

# Utilities
make test-audio     # Test microphone
make clean          # Clean temp files
```

## ⚙️ Configuration

Edit `sp2txt.service` or use environment variables:

```bash
SP2TXT_START_WORD=computer       # Start recording word
SP2TXT_STOP_WORD=stop           # Stop recording word
SP2TXT_OUTPUT_DIR=/path/to/dir  # Where files are saved
SP2TXT_MODEL_SIZE=tiny.en       # Whisper model
SP2TXT_WAKE_THRESHOLD=0.5       # Sensitivity (0-1)
```

## 📁 File Output

**Location**: `/mnt/motherload/arainboldt/transcriptions/`

**Format**: `transcription_YYYYMMDD_HHMMSS.txt`

**Example**: `transcription_20231210_143052.txt`

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| Wake word not detected | `make test-wake-words` |
| No audio | `make test-audio` |
| Service won't start | `make logs` |
| Icon not showing | Check X11, verify DISPLAY var |
| High CPU | Disable listening when not needed |

## 📊 Performance

- **Idle**: < 1% CPU
- **Listening**: 1-3% CPU
- **Transcribing**: 20-40% CPU (brief)
- **Memory**: ~200-400 MB

## 💡 Pro Tips

1. **Keep listening OFF** when not needed → saves CPU
2. **Use distinctive wake words** → better detection
3. **Record custom samples** → improves accuracy
4. **Check logs regularly** → catch issues early
5. **Test after changes** → verify configuration

## 🎓 Example Workflow

1. Alt+Z (enable listening - icon turns green)
2. Say "computer"
3. "This is my meeting note about the project deadline"
4. Say "stop"
5. Text appears in active window + saved to file
6. Repeat from step 2, or Alt+Z to disable

## 📚 More Documentation

- **[WAKE_WORD_GUIDE.md](WAKE_WORD_GUIDE.md)** - Full feature guide
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Installation details
- **[README.md](README.md)** - Project overview

## 🆘 Getting Help

```bash
make logs          # Check service logs
make status        # Check service status
make test-audio    # Test microphone
make test-wake-words  # Test wake word detection
```

---

**Keep this handy!** Print or save for quick reference.

