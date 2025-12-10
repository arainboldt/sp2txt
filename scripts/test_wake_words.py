"""
Wake word detection testing script.
Tests the wake word detection system with current configuration.
"""
import sys
from pathlib import Path
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sp2txt import config
from sp2txt.wake_word import WakeWordDetector, SimpleWakeWordDetector
from faster_whisper import WhisperModel


def test_detector(detector, word_type: str, word: str):
    """
    Test detection of a specific word.
    
    Args:
        detector: Wake word detector instance
        word_type: 'START' or 'STOP'
        word: The actual word to detect
    """
    print(f"\n{'='*60}")
    print(f"Testing {word_type} Word: '{word}'")
    print(f"{'='*60}")
    print("Instructions:")
    print(f"  • Say '{word}' clearly into your microphone")
    print(f"  • You have 10 seconds")
    print(f"  • The test will automatically end when detected")
    print()
    
    input("Press Enter when ready to start...")
    
    print(f"\n🎤 Listening for '{word}'...")
    start_time = time.time()
    
    detected = detector.listen_for_word(word, timeout=10.0)
    
    elapsed = time.time() - start_time
    
    if detected:
        print(f"✓ SUCCESS! Detected '{word}' in {elapsed:.2f} seconds")
        return True
    else:
        print(f"✗ TIMEOUT: Did not detect '{word}' within 10 seconds")
        return False


def main():
    """Main test function."""
    print("="*60)
    print("Wake Word Detection Test")
    print("="*60)
    print(f"START word: '{config.START_WORD}'")
    print(f"STOP word: '{config.STOP_WORD}'")
    print(f"Detection threshold: {config.WAKE_WORD_THRESHOLD}")
    print("="*60)
    
    # Load Whisper model (needed for fallback)
    print("\nLoading Whisper model...")
    try:
        whisper_model = WhisperModel(
            config.MODEL_SIZE,
            device=config.DEVICE,
            compute_type=config.COMPUTE_TYPE
        )
        print("✓ Whisper model loaded")
    except Exception as e:
        print(f"✗ Error loading Whisper model: {e}")
        sys.exit(1)
    
    # Try loading wake word detector
    print("\nLoading wake word detector...")
    detector = None
    using_fallback = False
    
    try:
        detector = WakeWordDetector()
        if detector.load_models():
            print("✓ openWakeWord models loaded")
            print(f"  Available models: {list(detector.model.models.keys())}")
        else:
            print("⚠ openWakeWord models not available, using Whisper fallback")
            detector = SimpleWakeWordDetector(whisper_model)
            using_fallback = True
    except Exception as e:
        print(f"⚠ Error loading openWakeWord: {e}")
        print("  Using Whisper fallback")
        detector = SimpleWakeWordDetector(whisper_model)
        using_fallback = True
    
    if using_fallback:
        print("\n" + "⚠"*30)
        print("NOTE: Using Whisper-based fallback detection")
        print("This is less efficient but will still work.")
        print("For better performance, ensure openWakeWord models are available.")
        print("⚠"*30)
    
    # Test START word
    try:
        start_result = test_detector(detector, "START", config.START_WORD)
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user")
        detector.cleanup()
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error testing START word: {e}")
        start_result = False
    
    # Test STOP word
    try:
        stop_result = test_detector(detector, "STOP", config.STOP_WORD)
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user")
        detector.cleanup()
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error testing STOP word: {e}")
        stop_result = False
    
    # Cleanup
    detector.cleanup()
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"START word ('{config.START_WORD}'): {'✓ PASS' if start_result else '✗ FAIL'}")
    print(f"STOP word ('{config.STOP_WORD}'): {'✓ PASS' if stop_result else '✗ FAIL'}")
    
    if start_result and stop_result:
        print("\n✓ All tests passed!")
        print("Your wake word detection is working correctly.")
    else:
        print("\n⚠ Some tests failed")
        print("\nTroubleshooting:")
        print("  • Check your microphone is working")
        print("  • Ensure you're speaking clearly")
        print("  • Try adjusting SP2TXT_WAKE_THRESHOLD (current: {})".format(config.WAKE_WORD_THRESHOLD))
        print("  • Record custom wake word samples with 'make record-start-word'")
    
    print("="*60)


if __name__ == "__main__":
    main()

