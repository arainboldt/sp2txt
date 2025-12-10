.PHONY: help install start stop restart status logs test-audio record-start-word record-stop-word test-wake-words clean

# Default target
help:
	@echo "SP2TXT Service Management"
	@echo "========================="
	@echo ""
	@echo "Service Control:"
	@echo "  make install          - Install the systemd service"
	@echo "  make start            - Start the service"
	@echo "  make stop             - Stop the service"
	@echo "  make restart          - Restart the service"
	@echo "  make status           - Show service status"
	@echo "  make logs             - Follow service logs"
	@echo ""
	@echo "Wake Word Training:"
	@echo "  make record-start-word  - Record custom START wake word"
	@echo "  make record-stop-word   - Record custom STOP wake word"
	@echo "  make test-wake-words    - Test wake word detection"
	@echo ""
	@echo "Utilities:"
	@echo "  make verify           - Verify setup and dependencies"
	@echo "  make test-audio       - Test audio recording"
	@echo "  make clean            - Clean up temporary files"

# Service management targets
install:
	@./scripts/install-service.sh

start:
	@systemctl --user start sp2txt.service
	@echo "Service started"

stop:
	@systemctl --user stop sp2txt.service
	@echo "Service stopped"

restart:
	@systemctl --user restart sp2txt.service
	@echo "Service restarted"

status:
	@systemctl --user status sp2txt.service

logs:
	@journalctl --user -u sp2txt.service -f

# Utilities
verify:
	@echo "Verifying setup..."
	@uv run python scripts/verify_setup.py

# Audio testing
test-audio:
	@echo "Testing audio recording (3 seconds)..."
	@uv run python -c "import sounddevice as sd; import numpy as np; \
		print('Recording...'); \
		audio = sd.rec(int(3 * 16000), samplerate=16000, channels=1, dtype='float32'); \
		sd.wait(); \
		print('Playback...'); \
		sd.play(audio, 16000); \
		sd.wait(); \
		print('Audio test complete!')"

# Wake word training targets
record-start-word:
	@echo "Recording START wake word samples..."
	@echo "You will record 5 samples of your START word."
	@echo "Current START word: $${SP2TXT_START_WORD:-computer}"
	@echo ""
	@uv run python scripts/record_wake_word.py start

record-stop-word:
	@echo "Recording STOP wake word samples..."
	@echo "You will record 5 samples of your STOP word."
	@echo "Current STOP word: $${SP2TXT_STOP_WORD:-stop}"
	@echo ""
	@uv run python scripts/record_wake_word.py stop

test-wake-words:
	@echo "Testing wake word detection..."
	@echo "START word: $${SP2TXT_START_WORD:-computer}"
	@echo "STOP word: $${SP2TXT_STOP_WORD:-stop}"
	@echo ""
	@uv run python scripts/test_wake_words.py

# Cleanup
clean:
	@echo "Cleaning up temporary files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleanup complete"

