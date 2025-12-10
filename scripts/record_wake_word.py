"""
Wake word recording script.
Records multiple samples of a wake word for training custom models.
"""
import sys
import os
import sounddevice as sd
import numpy as np
from pathlib import Path
import wave
import time

# Add parent directory to path to import config
sys.path.insert(0, str(Path(__file__).parent.parent))
from sp2txt import config

SAMPLE_RATE = config.SAMPLE_RATE
RECORDING_DURATION = 2  # seconds
NUM_SAMPLES = 5


def record_sample(sample_num: int, word: str) -> np.ndarray:
    """
    Record a single audio sample.
    
    Args:
        sample_num: Sample number (for display)
        word: The word being recorded
    
    Returns:
        Audio data as numpy array
    """
    print(f"\nSample {sample_num}/{NUM_SAMPLES}")
    print(f"Get ready to say: '{word}'")
    
    # Countdown
    for i in range(3, 0, -1):
        print(f"  {i}...")
        time.sleep(1)
    
    print(f"  🎤 Recording... Say '{word}' NOW!")
    
    # Record audio
    audio = sd.rec(
        int(RECORDING_DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype='float32'
    )
    sd.wait()
    
    print(f"  ✓ Recording complete")
    
    # Play back
    print(f"  Playing back...")
    sd.play(audio, SAMPLE_RATE)
    sd.wait()
    
    return audio


def save_sample(audio: np.ndarray, filepath: Path):
    """
    Save audio sample to WAV file.
    
    Args:
        audio: Audio data
        filepath: Output file path
    """
    # Convert float32 to int16 for WAV file
    audio_int16 = np.int16(audio * 32767)
    
    with wave.open(str(filepath), 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)  # 2 bytes for int16
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(audio_int16.tobytes())


def main():
    """Main function to record wake word samples."""
    if len(sys.argv) < 2:
        print("Usage: python record_wake_word.py <start|stop>")
        sys.exit(1)
    
    word_type = sys.argv[1].lower()
    
    if word_type == 'start':
        word = config.START_WORD
    elif word_type == 'stop':
        word = config.STOP_WORD
    else:
        print(f"Invalid word type: {word_type}")
        print("Must be 'start' or 'stop'")
        sys.exit(1)
    
    print("="*60)
    print(f"Wake Word Recording - {word_type.upper()} Word")
    print("="*60)
    print(f"Word: '{word}'")
    print(f"Samples to record: {NUM_SAMPLES}")
    print(f"Duration: {RECORDING_DURATION} seconds each")
    print("="*60)
    
    # Create output directory
    output_dir = Path(__file__).parent.parent / "models" / f"custom_{word_type}_word"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nSamples will be saved to: {output_dir}")
    print("\nTips:")
    print("  • Speak clearly and naturally")
    print("  • Say the word at a normal volume")
    print("  • Try varying your tone slightly between samples")
    print("  • Make sure you're in a quiet environment")
    
    input("\nPress Enter when ready to start recording...")
    
    # Record samples
    samples = []
    for i in range(1, NUM_SAMPLES + 1):
        audio = record_sample(i, word)
        samples.append(audio)
        
        # Save sample
        filename = f"sample_{i:02d}.wav"
        filepath = output_dir / filename
        save_sample(audio, filepath)
        print(f"  💾 Saved: {filename}")
        
        if i < NUM_SAMPLES:
            print("\nPress Enter for next sample (or Ctrl+C to quit)...")
            try:
                input()
            except KeyboardInterrupt:
                print("\n\nRecording cancelled")
                sys.exit(0)
    
    print("\n" + "="*60)
    print("✓ Recording Complete!")
    print("="*60)
    print(f"Recorded {NUM_SAMPLES} samples of '{word}'")
    print(f"Saved to: {output_dir}")
    print("\nNext steps:")
    print("  1. Review the samples (play them back)")
    print("  2. Train a custom model using openWakeWord tools")
    print("  3. Update service configuration to use custom model")
    print("\nNote: Custom model training requires additional setup.")
    print("For now, the service will use pre-trained models or Whisper fallback.")


if __name__ == "__main__":
    main()

