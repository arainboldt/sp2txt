"""
Transcription file management module.
Handles saving transcriptions to timestamped files.
"""
import os
from datetime import datetime
from pathlib import Path
from sp2txt.config import OUTPUT_DIR, ensure_output_dir


def save_transcription(text: str, output_dir: str = None) -> str:
    """
    Save transcription text to a timestamped file.
    
    Args:
        text: The transcription text to save
        output_dir: Optional directory override (uses config default if None)
    
    Returns:
        The full path to the saved file
    
    Raises:
        IOError: If unable to write file
    """
    if output_dir is None:
        output_dir = OUTPUT_DIR
    
    # Ensure directory exists
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Generate timestamp-based filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"transcription_{timestamp}.txt"
    filepath = output_path / filename
    
    # Save the transcription
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Transcription saved to: {filepath}")
        return str(filepath)
    except IOError as e:
        print(f"Error saving transcription to {filepath}: {e}")
        raise


def list_transcriptions(output_dir: str = None, limit: int = None) -> list:
    """
    List saved transcription files, sorted by most recent first.
    
    Args:
        output_dir: Optional directory override (uses config default if None)
        limit: Optional limit on number of files to return
    
    Returns:
        List of file paths
    """
    if output_dir is None:
        output_dir = OUTPUT_DIR
    
    output_path = Path(output_dir)
    if not output_path.exists():
        return []
    
    # Find all transcription files
    files = sorted(
        output_path.glob("transcription_*.txt"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )
    
    if limit:
        files = files[:limit]
    
    return [str(f) for f in files]


def read_transcription(filepath: str) -> str:
    """
    Read a transcription file.
    
    Args:
        filepath: Path to the transcription file
    
    Returns:
        The transcription text
    
    Raises:
        IOError: If unable to read file
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

