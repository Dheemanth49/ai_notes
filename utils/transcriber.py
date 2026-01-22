from faster_whisper import WhisperModel
import os

def transcribe_audio_stream(file_path, model_name="base"):
    """
    Transcribes audio file using Faster-Whisper model, yielding segments for progress.
    
    Args:
        file_path (str): Path to the audio file.
        model_name (str): Whisper model size.
        
    Yields:
        tuple: (current_time_seconds, total_duration_seconds, text_segment)
    """
    try:
        # Load the model (Run on CPU with INT8 by default for compatibility)
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        
        # Get info first to know duration
        segments, info = model.transcribe(file_path, beam_size=5)
        total_duration = info.duration
        
        for segment in segments:
            yield (segment.end, total_duration, segment.text)
            
    except Exception as e:
        raise Exception(f"Transcription failed: {str(e)}")
