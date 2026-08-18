"""
Speech-to-Text Transcriber using OpenAI Whisper.
Generates word-level timestamps for animated, high-retention subtitles.
"""

from pathlib import Path
from typing import Dict, Any, Optional
import torch
import whisper
from config.settings import settings
from src.utils.logger import logger


class SpeechTranscriber:
    """Singleton model cache and Whisper transcription engine."""

    _cached_model: Optional[whisper.Whisper] = None

    @classmethod
    def get_model(cls, model_size: str = settings.WHISPER_MODEL_SIZE) -> whisper.Whisper:
        """Loads and caches Whisper model in GPU memory (CUDA) or CPU."""
        if cls._cached_model is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Loading Whisper model '{model_size}' on device: {device}...")
            cls._cached_model = whisper.load_model(model_size, device=device)
            logger.info("Whisper model loaded successfully.")
        return cls._cached_model

    @classmethod
    def transcribe(cls, audio_path: Path, language: str = "en") -> Dict[str, Any]:
        """Transcribes audio file with timestamps."""
        model = cls.get_model()
        logger.info(f"Transcribing {audio_path.name} with Whisper...")
        result = model.transcribe(
            str(audio_path),
            language=language,
            task="transcribe",
            word_timestamps=True if hasattr(model, "transcribe") else False
        )
        return result
