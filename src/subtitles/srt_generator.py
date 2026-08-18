"""
Stylish SRT Generator and Subtitle Burner.
Formats fast word chunks (1-2 words/line) into standard SRT files and burns
bold, bottom-middle viral subtitles into video using FFmpeg.
"""

from datetime import timedelta
from pathlib import Path
from typing import List, Dict, Any, Union, Optional
import ffmpeg
from config.settings import settings
from src.utils.logger import logger
from src.subtitles.transcriber import SpeechTranscriber


class SubtitleStyles:
    """Preset subtitle typography styles for Shorts & Reels."""

    VIRAL_WHITE = {
        "FontName": settings.SUBTITLE_FONT_NAME,
        "Bold": 1,
        "FontSize": settings.SUBTITLE_FONT_SIZE,
        "PrimaryColour": "&H00FFFFFF",  # Pure White
        "OutlineColour": "&H00000000",  # Jet Black Border
        "BorderStyle": 1,
        "Outline": settings.SUBTITLE_OUTLINE_WIDTH,
        "Shadow": settings.SUBTITLE_SHADOW_DEPTH,
        "Alignment": settings.SUBTITLE_ALIGNMENT,  # 2 = Bottom-Middle
        "MarginV": settings.SUBTITLE_MARGIN_V     # Safe Zone above UI
    }

    NEON_YELLOW = {
        "FontName": settings.SUBTITLE_FONT_NAME,
        "Bold": 1,
        "FontSize": settings.SUBTITLE_FONT_SIZE,
        "PrimaryColour": "&H0000FFFF",  # Neon Yellow
        "OutlineColour": "&H00000000",
        "BorderStyle": 1,
        "Outline": settings.SUBTITLE_OUTLINE_WIDTH,
        "Shadow": settings.SUBTITLE_SHADOW_DEPTH,
        "Alignment": settings.SUBTITLE_ALIGNMENT,
        "MarginV": settings.SUBTITLE_MARGIN_V
    }


class SubtitleManager:
    """Manages subtitle timing generation, word pacing, and FFmpeg video burning."""

    @staticmethod
    def format_timestamp(seconds: float) -> str:
        """Converts float seconds to standard SRT timestamp format (HH:MM:SS,mmm)."""
        td = timedelta(seconds=float(seconds))
        hours, remainder = divmod(td.seconds, 3600)
        minutes, secs = divmod(remainder, 60)
        millis = td.microseconds // 1000
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    @staticmethod
    def group_words(words: List[str], group_size: int = settings.SUBTITLE_WORDS_PER_GROUP) -> List[List[str]]:
        """Groups words into fast, punchy conversational chunks (1-2 words)."""
        groups = []
        current = []
        for word in words:
            current.append(word)
            if len(current) >= group_size:
                groups.append(current)
                current = []
        if current:
            groups.append(current)
        return groups

    @classmethod
    def generate_srt(cls, audio_path: Path, output_srt_path: Path) -> Path:
        """
        Runs Whisper transcription and produces dynamic, uppercase word-grouped SRT captions.
        """
        transcription = SpeechTranscriber.transcribe(audio_path)
        srt_entries = []
        entry_idx = 1

        for segment in transcription.get("segments", []):
            text = segment.get("text", "").strip()
            words = text.split()
            if not words:
                continue

            seg_start = float(segment.get("start", 0))
            seg_end = float(segment.get("end", 0))
            duration = seg_end - seg_start
            time_per_word = duration / len(words)

            groups = cls.group_words(words, settings.SUBTITLE_WORDS_PER_GROUP)
            for i, group in enumerate(groups):
                start_time = seg_start + (i * settings.SUBTITLE_WORDS_PER_GROUP * time_per_word)
                end_time = min(start_time + (len(group) * time_per_word), seg_end)

                t_start_str = cls.format_timestamp(start_time)
                t_end_str = cls.format_timestamp(end_time)
                # Uppercase for viral retention
                content = " ".join(group).upper()

                srt_entries.append(f"{entry_idx}\n{t_start_str} --> {t_end_str}\n{content}\n")
                entry_idx += 1

        output_srt_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_srt_path, "w", encoding="utf-8") as f:
            f.write("\n".join(srt_entries))

        logger.info(f"Generated stylish SRT with {entry_idx - 1} entries at {output_srt_path}.")
        return output_srt_path

    @classmethod
    def burn_subtitles(
        cls,
        video_path: Path,
        srt_path: Path,
        output_path: Path,
        style_preset: Optional[Dict[str, Any]] = None,
        use_gpu: bool = False
    ) -> Path:
        """
        Burns stylish, bottom-middle viral subtitles directly into the video stream via FFmpeg.
        """
        logger.info(f"Burning stylish bottom-middle subtitles from {srt_path.name} into {video_path.name}...")
        srt_filter_path = str(srt_path.resolve()).replace("\\", "/").replace(":", "\\:")
        
        style = style_preset or SubtitleStyles.VIRAL_WHITE
        style_elements = [f"{k}={v}" for k, v in style.items()]
        style_str = ",".join(style_elements)

        video_filter = f"subtitles='{srt_filter_path}':force_style='{style_str}'"
        vcodec = "h264_nvenc" if use_gpu else "libx264"

        try:
            stream = ffmpeg.input(str(video_path))
            stream = ffmpeg.output(
                stream,
                str(output_path),
                vf=video_filter,
                vcodec=vcodec,
                threads=settings.MAX_WORKERS
            )
            ffmpeg.run(stream, overwrite_output=True, capture_stdout=True, capture_stderr=True)
            logger.info(f"✅ Video with stylish bottom-middle captions generated at {output_path}.")
            return output_path
        except ffmpeg.Error as e:
            if use_gpu:
                logger.warning("GPU encoding failed. Falling back to CPU...")
                return cls.burn_subtitles(video_path, srt_path, output_path, style_preset=style, use_gpu=False)
            logger.error(f"FFmpeg subtitle burning failed: {e.stderr.decode('utf8', errors='ignore') if e.stderr else e}")
            return video_path
