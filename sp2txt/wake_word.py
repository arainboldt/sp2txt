"""
Wake word detection module using openWakeWord.
Provides efficient continuous listening for activation words.
"""
import numpy as np
import sounddevice as sd
from openwakeword.model import Model
from sp2txt.config import SAMPLE_RATE, WAKE_WORD_THRESHOLD, START_WORD, STOP_WORD
import threading
import time


class WakeWordDetector:
    """
    Wake word detector using openWakeWord library.
    Efficiently detects custom wake words with low CPU usage.
    """
    
    def __init__(self, model_path=None):
        """
        Initialize the wake word detector.
        
        Args:
            model_path: Optional path to custom wake word models directory
        """
        self.model = None
        self.model_path = model_path
        self.stream = None
        self.running = False
        self.detected_word = None
        self.detection_lock = threading.Lock()
        
        # Audio buffer for processing
        self.chunk_size = 1280  # 80ms at 16kHz (optimal for openWakeWord)
        self.audio_buffer = []
        
    def load_models(self):
        """Load openWakeWord models."""
        try:
            print("Loading wake word detection models...")
            
            # Load pre-trained models (includes common wake words)
            if self.model_path:
                self.model = Model(wakeword_models=[self.model_path])
            else:
                # Use default pre-trained models
                self.model = Model()
            
            print(f"Available wake words: {list(self.model.models.keys())}")
            print("Wake word models loaded successfully")
            return True
            
        except Exception as e:
            print(f"Error loading wake word models: {e}")
            return False
    
    def _audio_callback(self, indata, frames, time_info, status):
        """Callback for audio stream."""
        if status:
            print(f"Audio callback status: {status}")
        
        if self.running:
            # Convert to the format expected by openWakeWord
            audio_data = np.frombuffer(indata, dtype=np.int16)
            self.audio_buffer.append(audio_data)
    
    def listen_for_word(self, target_word: str, timeout: float = None) -> bool:
        """
        Listen for a specific wake word.
        
        Args:
            target_word: The wake word to detect (e.g., 'computer', 'stop')
            timeout: Optional timeout in seconds (None = wait indefinitely)
        
        Returns:
            True if word detected, False if timeout
        """
        self.running = True
        self.detected_word = None
        self.audio_buffer = []
        
        # Start audio stream
        try:
            self.stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype='int16',
                blocksize=self.chunk_size,
                callback=self._audio_callback
            )
            self.stream.start()
        except Exception as e:
            print(f"Error starting audio stream: {e}")
            self.running = False
            return False
        
        start_time = time.time()
        
        try:
            while self.running:
                # Check timeout
                if timeout and (time.time() - start_time) > timeout:
                    print(f"Timeout waiting for wake word: {target_word}")
                    return False
                
                # Process audio buffer if we have enough data
                if len(self.audio_buffer) > 0:
                    # Get audio chunk
                    audio_chunk = self.audio_buffer.pop(0)
                    
                    # Get predictions from model
                    predictions = self.model.predict(audio_chunk)
                    
                    # Check all model predictions
                    for model_name, score in predictions.items():
                        # Check if this model matches our target word
                        # Models might have different naming (e.g., "hey_jarvis_v0.1")
                        if target_word.lower() in model_name.lower():
                            if score >= WAKE_WORD_THRESHOLD:
                                print(f"Wake word detected: {model_name} (score: {score:.3f})")
                                with self.detection_lock:
                                    self.detected_word = target_word
                                return True
                
                # Small sleep to prevent busy waiting
                time.sleep(0.01)
        
        except Exception as e:
            print(f"Error during wake word detection: {e}")
            return False
        
        finally:
            self.stop_listening()
        
        return False
    
    def stop_listening(self):
        """Stop listening for wake words."""
        self.running = False
        
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except:
                pass
            self.stream = None
        
        self.audio_buffer = []
    
    def cleanup(self):
        """Clean up resources."""
        self.stop_listening()
        self.model = None


class SimpleWakeWordDetector:
    """
    Simplified wake word detector using Whisper for detection.
    Falls back to this if openWakeWord models aren't available.
    """
    
    def __init__(self, whisper_model):
        """
        Initialize simple detector.
        
        Args:
            whisper_model: Loaded Whisper model to use for detection
        """
        self.whisper_model = whisper_model
        self.stream = None
        self.running = False
        self.audio_buffer = []
        
    def listen_for_word(self, target_word: str, timeout: float = None) -> bool:
        """
        Listen for a specific word using continuous Whisper transcription.
        
        Args:
            target_word: The word to detect
            timeout: Optional timeout in seconds
        
        Returns:
            True if word detected, False if timeout
        """
        print(f"Listening for wake word: '{target_word}' (using Whisper fallback)")
        
        self.running = True
        self.audio_buffer = []
        
        # Start audio stream
        def callback(indata, frames, time, status):
            if status:
                print(status)
            if self.running:
                self.audio_buffer.append(indata.copy())
        
        try:
            self.stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype='float32',
                callback=callback,
                blocksize=1024
            )
            self.stream.start()
        except Exception as e:
            print(f"Error starting audio stream: {e}")
            self.running = False
            return False
        
        start_time = time.time()
        last_transcribe_time = start_time
        
        try:
            while self.running:
                # Check timeout
                if timeout and (time.time() - start_time) > timeout:
                    return False
                
                # Transcribe every 2 seconds
                current_time = time.time()
                if current_time - last_transcribe_time >= 2.0 and len(self.audio_buffer) > 0:
                    # Get audio for transcription
                    audio_data = np.concatenate(self.audio_buffer, axis=0)
                    self.audio_buffer = []
                    last_transcribe_time = current_time
                    
                    # Transcribe
                    try:
                        segments, _ = self.whisper_model.transcribe(
                            audio_data,
                            beam_size=1,
                            language="en"
                        )
                        
                        text = " ".join(segment.text.strip().lower() for segment in segments)
                        
                        # Check if target word is in transcription
                        if target_word.lower() in text:
                            print(f"Wake word detected in: '{text}'")
                            return True
                            
                    except Exception as e:
                        print(f"Error transcribing for wake word: {e}")
                
                time.sleep(0.1)
        
        finally:
            self.stop_listening()
        
        return False
    
    def stop_listening(self):
        """Stop listening."""
        self.running = False
        
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except:
                pass
            self.stream = None
        
        self.audio_buffer = []
    
    def cleanup(self):
        """Clean up resources."""
        self.stop_listening()

