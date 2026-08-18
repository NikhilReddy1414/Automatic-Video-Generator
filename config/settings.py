"""
Configuration settings module.
Loads environment variables and provides structured app settings.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Base Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")


@dataclass
class Settings:
    """Global configuration for the Video Generation & Upload pipeline."""

    # Project Directories
    BASE_DIR: Path = PROJECT_ROOT
    OUTPUT_DIR: Path = field(default_factory=lambda: PROJECT_ROOT / "output")
    TEMP_DIR: Path = field(default_factory=lambda: PROJECT_ROOT / "temp")
    AUDIO_DIR: Path = field(default_factory=lambda: PROJECT_ROOT / "temp" / "audio")
    IMAGES_DIR: Path = field(default_factory=lambda: PROJECT_ROOT / "temp" / "images")

    # API Keys
    GOOGLE_API_KEY: str = field(default_factory=lambda: os.getenv("GOOGLE_API_KEY", ""))
    OPENROUTER_API_KEY: str = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY", ""))
    HUGGINGFACE_TOKEN: str = field(default_factory=lambda: os.getenv("HF_TOKEN", os.getenv("HUGGINGFACE_TOKEN", "")))
    TELEGRAM_BOT_TOKEN: str = field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    TELEGRAM_CHAT_ID: str = field(default_factory=lambda: os.getenv("TELEGRAM_CHAT_ID", ""))

    # LLM Settings (Cloud & Local)
    DEFAULT_GEMINI_MODEL: str = os.getenv("DEFAULT_GEMINI_MODEL", "gemini-2.0-flash")
    DEFAULT_OPENROUTER_MODEL: str = os.getenv("DEFAULT_OPENROUTER_MODEL", "mistralai/mistral-7b-instruct")
    
    # Local Open-Source 7B / 8B LLM Settings (Qwen-2.5-7B, Llama-3.1-8B, Mistral-7B)
    USE_LOCAL_LLM: bool = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
    LOCAL_LLM_MODEL: str = os.getenv("LOCAL_LLM_MODEL", "Qwen/Qwen2.5-7B-Instruct")
    LOCAL_LLM_QUANTIZATION: str = os.getenv("LOCAL_LLM_QUANTIZATION", "4bit")
    LOCAL_LLM_MAX_NEW_TOKENS: int = 1024

    # Local Diffusion / Turbo Image Model Settings (SDXL Turbo, SD-Turbo)
    USE_LOCAL_IMAGE_MODEL: bool = os.getenv("USE_LOCAL_IMAGE_MODEL", "false").lower() == "true"
    LOCAL_IMAGE_MODEL: str = os.getenv("LOCAL_IMAGE_MODEL", "stabilityai/sdxl-turbo")
    LOCAL_IMAGE_STEPS: int = int(os.getenv("LOCAL_IMAGE_STEPS", 2))
    LOCAL_IMAGE_GUIDANCE_SCALE: float = float(os.getenv("LOCAL_IMAGE_GUIDANCE_SCALE", 0.0))

    # Voice / Audio Settings
    VOICE_NAME: str = os.getenv("VOICE_NAME", "en-US-ChristopherNeural")
    MUSIC_VOLUME: float = 0.4
    VOICEOVER_VOLUME: float = 1.0

    # Video Settings (9:16 Vertical for YouTube Shorts / Reels / TikTok)
    VIDEO_WIDTH: int = int(os.getenv("VIDEO_WIDTH", 1080))
    VIDEO_HEIGHT: int = int(os.getenv("VIDEO_HEIGHT", 1920))
    VIDEO_FPS: int = int(os.getenv("VIDEO_FPS", 25))
    MAX_ZOOM: float = float(os.getenv("VIDEO_MAX_ZOOM", 1.2))
    BACKGROUND_COLOR: tuple = (0, 0, 0)
    MAX_WORKERS: int = 4

    # Stylish Subtitles Settings (Bottom-Middle Safe Zone & Fast Word Pacing)
    WHISPER_MODEL_SIZE: str = os.getenv("WHISPER_MODEL_SIZE", "base")
    SUBTITLE_WORDS_PER_GROUP: int = int(os.getenv("SUBTITLE_WORDS_PER_GROUP", 2))  # 1-2 words per line
    SUBTITLE_FONT_NAME: str = os.getenv("SUBTITLE_FONT_NAME", "Arial Black")
    SUBTITLE_FONT_SIZE: int = int(os.getenv("SUBTITLE_FONT_SIZE", 18))
    SUBTITLE_ALIGNMENT: int = 2  # 2 = Bottom-Middle
    SUBTITLE_MARGIN_V: int = int(os.getenv("SUBTITLE_MARGIN_V", 150))
    SUBTITLE_PRIMARY_COLOR: str = "&H00FFFFFF"  # White
    SUBTITLE_OUTLINE_COLOR: str = "&H00000000"  # Thick Black Border
    SUBTITLE_OUTLINE_WIDTH: float = 3.5
    SUBTITLE_SHADOW_DEPTH: float = 2.0

    # YouTube Upload Settings
    YOUTUBE_CLIENT_SECRETS_FILE: Path = field(
        default_factory=lambda: Path(os.getenv("YOUTUBE_CLIENT_SECRET_FILE", PROJECT_ROOT / "client_secret.json"))
    )
    YOUTUBE_TOKEN_FILE: Path = field(
        default_factory=lambda: Path(os.getenv("YOUTUBE_TOKEN_FILE", PROJECT_ROOT / "token.pickle"))
    )
    YOUTUBE_TIMEZONE: str = os.getenv("YOUTUBE_TIMEZONE", "Asia/Kolkata")
    YOUTUBE_DEFAULT_UPLOAD_TIME: str = os.getenv("YOUTUBE_DEFAULT_UPLOAD_TIME", "21:30")
    YOUTUBE_DEFAULT_TAGS: List[str] = field(default_factory=lambda: [
        "emotional story", "true love story", "heart touching short film",
        "unexpected plot twist", "relationship drama", "emotional reel",
        "romantic surprise", "viral short film", "life-changing moment"
    ])

    def create_directories(self) -> None:
        """Ensure all runtime working directories exist."""
        for path in [self.OUTPUT_DIR, self.TEMP_DIR, self.AUDIO_DIR, self.IMAGES_DIR]:
            path.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.create_directories()
