"""
Speech-to-Text Service with Wake Word Detection
Main service that coordinates hotkey listening, wake word detection, 
transcription, and system tray UI.
"""
import threading
import time
import signal
import sys
import numpy as np
import sounddevice as sd
import pyautogui
from pynput import keyboard
from faster_whisper import WhisperModel
from PyQt6.QtCore import QTimer

# Import our modules
from sp2txt import config
from sp2txt.tray_icon import TrayIconController
from sp2txt.wake_word import WakeWordDetector, SimpleWakeWordDetector
from sp2txt.transcription import save_transcription

# --- GLOBAL STATE ---
listening_mode = False  # Whether we're in active listening mode
recording = False
audio_buffer = []
whisper_model = None
wake_word_detector = None
listener = None
stream = None
tray = None
qt_app = None


def load_whisper_model():
    """Load the Whisper model for transcription."""
    global whisper_model
    try:
        print(f"Loading Whisper model: {config.MODEL_SIZE}...")
        whisper_model = WhisperModel(
            config.MODEL_SIZE,
            device=config.DEVICE,
            compute_type=config.COMPUTE_TYPE
        )
        print("Whisper model loaded successfully")
        return True
    except Exception as e:
        print(f"Error loading Whisper model: {e}")
        return False


def load_wake_word_detector():
    """Load the wake word detection model."""
    global wake_word_detector
    try:
        detector = WakeWordDetector()
        if detector.load_models():
            wake_word_detector = detector
            return True
        else:
            print("Failed to load openWakeWord models, using Whisper fallback")
            wake_word_detector = SimpleWakeWordDetector(whisper_model)
            return True
    except Exception as e:
        print(f"Error loading wake word detector: {e}")
        print("Using Whisper fallback for wake word detection")
        wake_word_detector = SimpleWakeWordDetector(whisper_model)
        return True


def audio_callback(indata, frames, time_info, status):
    """Audio callback for recording."""
    if status:
        print(status)
    if recording:
        audio_buffer.append(indata.copy())


def transcribe_and_process():
    """Transcribe recorded audio, save to file, and type the result."""
    global recording, audio_buffer, stream
    
    # Stop the audio stream
    if stream:
        stream.stop()
        stream.close()
        stream = None
    
    print("\n--- Transcription Started ---")
    
    # Concatenate audio blocks
    if not audio_buffer:
        print("No audio recorded")
        return
    
    full_audio = np.concatenate(audio_buffer, axis=0)
    audio_buffer = []
    
    try:
        # Transcribe the audio
        segments, info = whisper_model.transcribe(
            full_audio,
            beam_size=5,
            language="en"
        )
        
        full_transcript = " ".join(segment.text.strip() for segment in segments)
        
        if full_transcript:
            print(f"Transcript: {full_transcript}")
            
            # Save transcription to file
            try:
                filepath = save_transcription(full_transcript)
                print(f"✓ Saved to: {filepath}")
            except Exception as e:
                print(f"✗ Error saving transcription: {e}")
            
            # Type the transcription
            time.sleep(0.1)
            pyautogui.write(full_transcript, interval=0.01)
            
            # Show notification
            if tray:
                tray.show_message(
                    "Transcription Complete",
                    f"Transcribed: {full_transcript[:50]}..."
                )
        else:
            print("Transcription returned empty text")
    
    except Exception as e:
        print(f"Transcription error: {e}")
    finally:
        print("--- Transcription Finished ---")


def start_recording():
    """Start recording audio."""
    global recording, audio_buffer, stream
    
    print("\n[🎙️ Recording... Speak now. Say STOP word when done.]")
    
    audio_buffer = []
    
    stream = sd.InputStream(
        samplerate=config.SAMPLE_RATE,
        channels=config.CHANNELS,
        dtype='float32',
        callback=audio_callback,
        blocksize=config.BLOCK_SIZE
    )
    stream.start()
    recording = True


def listening_loop():
    """
    Main listening loop - detects START word, records, detects STOP word, transcribes.
    Runs in a separate thread when listening mode is active.
    """
    global listening_mode, recording
    
    print(f"\n[👂 Listening mode ACTIVE - Say '{config.START_WORD}' to start recording]")
    
    while listening_mode:
        try:
            # Listen for START word
            print(f"Waiting for START word: '{config.START_WORD}'...")
            detected = wake_word_detector.listen_for_word(
                config.START_WORD,
                timeout=1.0  # Check every second to allow for mode toggle
            )
            
            if detected and listening_mode:
                print(f"✓ START word detected!")
                
                # Start recording
                start_recording()
                
                # Listen for STOP word
                print(f"Waiting for STOP word: '{config.STOP_WORD}'...")
                stop_detected = wake_word_detector.listen_for_word(
                    config.STOP_WORD,
                    timeout=30.0  # 30 second max recording
                )
                
                if stop_detected:
                    print(f"✓ STOP word detected!")
                else:
                    print("Recording timeout - processing audio")
                
                # Stop recording and transcribe
                recording = False
                transcribe_and_process()
        
        except Exception as e:
            print(f"Error in listening loop: {e}")
            time.sleep(1)
    
    print("[👂 Listening mode DISABLED]")


def toggle_listening_mode():
    """Toggle listening mode on/off."""
    global listening_mode
    
    listening_mode = not listening_mode
    
    # Update tray icon
    if tray:
        tray.update_icon(listening_mode)
    
    if listening_mode:
        print("\n=== LISTENING MODE ENABLED ===")
        if tray:
            tray.show_message(
                "Listening Enabled",
                f"Say '{config.START_WORD}' to begin recording"
            )
        # Start listening loop in separate thread
        threading.Thread(target=listening_loop, daemon=True).start()
    else:
        print("\n=== LISTENING MODE DISABLED ===")
        if tray:
            tray.show_message(
                "Listening Disabled",
                "Press Alt+Z to re-enable"
            )
        # Stop any ongoing detection
        if wake_word_detector:
            wake_word_detector.stop_listening()


def on_hotkey_pressed():
    """Handle hotkey press to toggle listening mode."""
    toggle_listening_mode()


def setup_hotkey_listener():
    """Set up the global hotkey listener."""
    global listener
    
    hotkey_str = '+'.join(config.TOGGLE_HOTKEY)
    
    listener = keyboard.GlobalHotKeys({hotkey_str: on_hotkey_pressed})
    print(f"Hotkey set to: {hotkey_str.upper()} (toggles listening mode)")
    listener.start()


def setup_tray_icon():
    """Set up the system tray icon."""
    global tray, qt_app
    
    tray = TrayIconController()
    tray.setup()
    
    # Connect signals
    tray.toggle_listening_requested.connect(toggle_listening_mode)
    tray.quit_requested.connect(lambda: cleanup_and_exit(0))
    
    # Set initial state (not listening)
    tray.update_icon(listening=False)
    
    print("System tray icon ready")


def cleanup_and_exit(exit_code=0):
    """Clean up all resources and exit."""
    global listener, stream, recording, listening_mode, wake_word_detector, tray
    
    print("\nCleaning up resources...")
    
    # Stop listening mode
    listening_mode = False
    recording = False
    
    # Clean up wake word detector
    if wake_word_detector:
        wake_word_detector.cleanup()
    
    # Clean up audio stream
    if stream:
        try:
            stream.stop()
            stream.close()
        except:
            pass
        stream = None
    
    # Clean up hotkey listener
    if listener:
        try:
            listener.stop()
        except:
            pass
        listener = None
    
    # Clean up tray icon
    if tray:
        tray.cleanup()
    
    print("Cleanup complete")
    sys.exit(exit_code)


def signal_handler(signum, frame):
    """Handle system signals for graceful shutdown."""
    print(f"\nReceived signal {signum}, shutting down gracefully...")
    cleanup_and_exit(0)


def main():
    """Main function to initialize and run the service."""
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    print("="*60)
    print("Starting Speech-to-Text Service with Wake Word Detection")
    print("="*60)
    
    # Ensure output directory exists
    config.ensure_output_dir()
    print(f"Transcriptions will be saved to: {config.OUTPUT_DIR}")
    
    # Load Whisper model
    if not load_whisper_model():
        print("Failed to load Whisper model. Exiting.")
        sys.exit(1)
    
    # Load wake word detector
    if not load_wake_word_detector():
        print("Failed to load wake word detector. Exiting.")
        sys.exit(1)
    
    # Set up system tray icon (must be done before hotkey listener)
    setup_tray_icon()
    
    # Set up hotkey listener
    setup_hotkey_listener()
    
    print("\n" + "="*60)
    print("SERVICE READY")
    print("="*60)
    print(f"• Press Alt+Z to toggle listening mode")
    print(f"• When listening: Say '{config.START_WORD}' to start recording")
    print(f"• While recording: Say '{config.STOP_WORD}' to finish")
    print(f"• Transcriptions saved to: {config.OUTPUT_DIR}")
    print(f"• System tray icon shows current state")
    print("="*60 + "\n")
    
    # Start Qt event loop (blocks until quit)
    try:
        if tray and tray.app:
            sys.exit(tray.app.exec())
    except KeyboardInterrupt:
        print("Service stopped by user")
    finally:
        cleanup_and_exit()


if __name__ == "__main__":
    main()
