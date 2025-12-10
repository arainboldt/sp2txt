"""
Setup verification script.
Checks that all dependencies and components are properly installed.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def check_imports():
    """Check that all required modules can be imported."""
    print("Checking module imports...")
    
    modules = [
        ('numpy', 'NumPy'),
        ('sounddevice', 'SoundDevice'),
        ('pyautogui', 'PyAutoGUI'),
        ('pynput', 'Pynput'),
        ('faster_whisper', 'Faster Whisper'),
        ('openwakeword', 'openWakeWord'),
        ('PyQt6', 'PyQt6'),
    ]
    
    results = []
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"  ✓ {display_name}")
            results.append(True)
        except ImportError as e:
            print(f"  ✗ {display_name} - {e}")
            results.append(False)
    
    return all(results)


def check_config():
    """Check configuration module."""
    print("\nChecking configuration...")
    
    try:
        from sp2txt import config
        print(f"  ✓ Config module loaded")
        print(f"    - START_WORD: '{config.START_WORD}'")
        print(f"    - STOP_WORD: '{config.STOP_WORD}'")
        print(f"    - OUTPUT_DIR: {config.OUTPUT_DIR}")
        print(f"    - MODEL_SIZE: {config.MODEL_SIZE}")
        return True
    except Exception as e:
        print(f"  ✗ Config error: {e}")
        return False


def check_output_dir():
    """Check that output directory exists or can be created."""
    print("\nChecking output directory...")
    
    try:
        from sp2txt import config
        from pathlib import Path
        
        output_path = Path(config.OUTPUT_DIR)
        if output_path.exists():
            print(f"  ✓ Directory exists: {config.OUTPUT_DIR}")
            
            # Check if writable
            test_file = output_path / ".test_write"
            try:
                test_file.touch()
                test_file.unlink()
                print(f"  ✓ Directory is writable")
                return True
            except Exception as e:
                print(f"  ✗ Directory not writable: {e}")
                return False
        else:
            print(f"  ⚠ Directory does not exist: {config.OUTPUT_DIR}")
            print(f"    Will be created on first run")
            return True
            
    except Exception as e:
        print(f"  ✗ Error checking directory: {e}")
        return False


def check_audio():
    """Check audio devices."""
    print("\nChecking audio devices...")
    
    try:
        import sounddevice as sd
        
        devices = sd.query_devices()
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        
        if input_devices:
            print(f"  ✓ Found {len(input_devices)} input device(s)")
            default = sd.query_devices(kind='input')
            print(f"    Default: {default['name']}")
            return True
        else:
            print(f"  ✗ No input devices found")
            return False
            
    except Exception as e:
        print(f"  ✗ Audio error: {e}")
        return False


def check_display():
    """Check X11 display."""
    print("\nChecking X11 display...")
    
    import os
    
    display = os.getenv('DISPLAY')
    if display:
        print(f"  ✓ DISPLAY set: {display}")
        return True
    else:
        print(f"  ✗ DISPLAY not set")
        print(f"    System tray icon may not work")
        return False


def check_modules():
    """Check custom modules."""
    print("\nChecking custom modules...")
    
    modules = [
        ('sp2txt.config', 'Configuration'),
        ('sp2txt.tray_icon', 'System Tray Icon'),
        ('sp2txt.wake_word', 'Wake Word Detection'),
        ('sp2txt.transcription', 'Transcription'),
    ]
    
    results = []
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"  ✓ {display_name}")
            results.append(True)
        except Exception as e:
            print(f"  ✗ {display_name} - {e}")
            results.append(False)
    
    return all(results)


def main():
    """Run all verification checks."""
    print("="*60)
    print("SP2TXT Setup Verification")
    print("="*60)
    
    checks = [
        ("Module Imports", check_imports),
        ("Configuration", check_config),
        ("Output Directory", check_output_dir),
        ("Audio Devices", check_audio),
        ("X11 Display", check_display),
        ("Custom Modules", check_modules),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n✗ {name} check failed with error: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "="*60)
    print("Summary")
    print("="*60)
    
    for name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {name}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*60)
    if all_passed:
        print("✓ ALL CHECKS PASSED")
        print("="*60)
        print("\nYour setup is ready!")
        print("\nNext steps:")
        print("  1. Install service: ./install-service.sh")
        print("  2. Start service: make start")
        print("  3. Test wake words: make test-wake-words")
        return 0
    else:
        print("✗ SOME CHECKS FAILED")
        print("="*60)
        print("\nPlease fix the issues above before running the service.")
        print("\nCommon fixes:")
        print("  • Missing modules: uv sync")
        print("  • No audio: Check microphone connection")
        print("  • No DISPLAY: Ensure you're in X11 session")
        return 1


if __name__ == "__main__":
    sys.exit(main())

