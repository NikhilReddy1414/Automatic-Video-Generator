"""
Video Renderer Engine.
Compiles image segments and synchronizes them with master voiceover track.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Optional
import moviepy.editor as mp
from config.settings import settings
from src.utils.logger import logger
from src.video.animator import VideoAnimator


class VideoRenderer:
    """Multi-threaded video compiler and assembler."""

    @staticmethod
    def render_video(
        image_paths: List[Path],
        audio_path: Path,
        durations: List[float],
        output_path: Path
    ) -> Optional[Path]:
        """
        Renders animated segments in parallel and combines them with the master audio track.
        """
        if len(image_paths) == 0:
            logger.error("No images provided for video rendering.")
            return None

        logger.info(f"Rendering {len(image_paths)} video segments in parallel...")

        segment_params = []
        for i, img in enumerate(image_paths):
            seg_duration = durations[i] if i < len(durations) else (durations[-1] if durations else 4.0)
            segment_params.append({
                "image_path": img,
                "segment_duration": seg_duration,
                "output_width": settings.VIDEO_WIDTH,
                "output_height": settings.VIDEO_HEIGHT,
                "max_zoom": settings.MAX_ZOOM,
                "is_zoom_in": (i % 2 == 0),
                "index": i
            })

        clips_dict = {}
        with ThreadPoolExecutor(max_workers=settings.MAX_WORKERS) as executor:
            future_to_idx = {
                executor.submit(VideoAnimator.create_animated_segment, params): params["index"]
                for params in segment_params
            }
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    clip = future.result()
                    if clip:
                        clips_dict[idx] = clip
                except Exception as e:
                    logger.error(f"Segment {idx} rendering error: {e}")

        sorted_clips = [clips_dict[i] for i in sorted(clips_dict.keys())]
        if not sorted_clips:
            logger.error("Failed to render any video segments.")
            return None

        logger.info("Concatenating video segments...")
        video_track = mp.concatenate_videoclips(sorted_clips, method="compose")

        logger.info(f"Binding master audio from {audio_path}...")
        audio_clip = mp.AudioFileClip(str(audio_path))
        final_video = video_track.set_audio(audio_clip.set_duration(video_track.duration))

        output_path.parent.mkdir(parents=True, exist_ok=True)
        final_video.write_videofile(
            str(output_path),
            fps=settings.VIDEO_FPS,
            codec="libx264",
            audio_codec="aac",
            threads=settings.MAX_WORKERS,
            preset="ultrafast",
            ffmpeg_params=["-crf", "26"],
            verbose=False,
            logger=None
        )

        final_video.close()
        audio_clip.close()
        for c in sorted_clips:
            c.close()

        logger.info(f"Video rendering complete: {output_path}")
        return output_path
