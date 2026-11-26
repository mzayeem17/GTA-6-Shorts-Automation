import os, json
from faster_whisper import WhisperModel
from .config import Config

def extract_word_timestamps(audio_path: str, model_size: str = "base") -> list:
    """
    Transcribes audio and extracts millisecond word-level timestamps.
    """
    # Use CPU/MPS int8 for maximum compatibility and speed
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, word_timestamps=True)

    words_data = []
    for seg in segments:
        for w in seg.words:
            w_text = w.word.strip()
            if w_text:
                words_data.append({
                    "word": w_text,
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                    "probability": round(float(w.probability), 3)
                })
    return words_data
