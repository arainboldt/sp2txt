"""
Configuration module for sp2txt service.
Centralizes all configuration parameters with environment variable overrides.
"""
import os
from pathlib import Path

# --- HOTKEY CONFIGURATION ---
# Hotkey to toggle listening mode on/off
TOGGLE_HOTKEY = ['<alt>', 'z']

# --- WAKE WORD CONFIGURATION ---
# Start and stop code words for transcription control
START_WORD = os.getenv('SP2TXT_START_WORD', 'computer')
STOP_WORD = os.getenv('SP2TXT_STOP_WORD', 'stop')

# Wake word detection sensitivity (0.0 to 1.0)
# Higher = more strict, fewer false positives
WAKE_WORD_THRESHOLD = float(os.getenv('SP2TXT_WAKE_THRESHOLD', '0.5'))

# --- WHISPER MODEL SETTINGS ---
# Model options: 'tiny', 'base', 'small', 'medium', 'large'
# Add .en for English-only (faster). Example: 'small.en'
MODEL_SIZE = os.getenv('SP2TXT_MODEL_SIZE', 'tiny.en')
DEVICE = os.getenv('SP2TXT_DEVICE', 'cpu')
COMPUTE_TYPE = os.getenv('SP2TXT_COMPUTE_TYPE', 'int8')

# --- AUDIO SETTINGS ---
SAMPLE_RATE = 16000  # Required for Whisper
CHANNELS = 1
BLOCK_SIZE = 1024

# --- FILE OUTPUT SETTINGS ---
OUTPUT_DIR = os.getenv('SP2TXT_OUTPUT_DIR', '/mnt/motherload/arainboldt/transcriptions')

# Ensure output directory exists
def ensure_output_dir():
    """Create output directory if it doesn't exist."""
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path

# --- LOGGING SETTINGS ---
LOG_LEVEL = os.getenv('SP2TXT_LOG_LEVEL', 'INFO')

# --- SYSTEM TRAY SETTINGS ---
TRAY_ICON_SIZE = 22  # Icon size in pixels

