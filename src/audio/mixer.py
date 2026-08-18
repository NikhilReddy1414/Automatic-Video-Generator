"""
Audio Mixer module.
Handles background music acquisition, volume ducking, and multiplexing with video.
"""

import random
from pathlib import Path
from typing import Optional
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip
from config.settings import settings
from src.utils.logger import logger
from src.utils.gdrive import download_from_gdrive

# Curated background music Drive IDs (Royalty-free background tracks)
CURATED_MUSIC_IDS = [
    "1hDCSyK1IBAD-lWLUg6-dw5tgORdSsdUY",
    "1kOsvmPFwcUmPG8iKyCUjOxYLaJFZGH_d",
    "1WrikygIKzPm0Cocca_-lJ7b1Q6kx6xQS"
]


class AudioMixer:
    """Manages background music mixing and audio normalization."""

    @staticmethod
    def fetch_background_music(dest_path: Optional[Path] = None) -> Path:
        """Fetches background music track from asset library or cloud storage."""
        target_path = dest_path or (settings.TEMP_DIR / "background_music.mp3")
        if target_path.exists() and target_path.stat().st_size > 0:
            return target_path

        music_id = random.choice(CURATED_MUSIC_IDS)
        download_from_gdrive(file_id=music_id, destination=target_path)
        return target_path

    @staticmethod
    def mix_music_and_video(video_path: Path, output_path: Path, music_path: Optional[Path] = None) -> Path:
        """
        Blends voiceover video with lowered background music (audio ducking).
        """
        logger.info(f"Mixing background music into {video_path.name}...")
        bg_music_file = music_path or AudioMixer.fetch_background_music()

        video = VideoFileClip(str(video_path))
        original_audio = video.audio

        bg_music = AudioFileClip(str(bg_music_file))
        if bg_music.duration > video.duration:
            bg_music = bg_music.subclip(0, video.duration)

        # Apply volume ducking
        voice_track = original_audio.volumex(settings.VOICEOVER_VOLUME)
        music_track = bg_music.volumex(settings.MUSIC_VOLUME)

        final_composite_audio = CompositeAudioClip([voice_track, music_track])
        final_video = video.set_audio(final_composite_audio)

        final_video.write_videofile(
            str(output_path),
            codec="libx264",
            audio_codec="aac",
            preset="ultrafast",
            threads=settings.MAX_WORKERS,
            temp_audiofile=str(settings.TEMP_DIR / "temp_audio.m4a"),
            remove_temp=True,
            verbose=False,
            logger=None
        )

        video.close()
        bg_music.close()
        final_video.close()
        logger.info(f"Final mixed video created at {output_path}.")
        return output_path
