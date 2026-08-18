"""
Video Animation module.
Produces dynamic Ken Burns zoom-in / zoom-out camera motion effects on still images.
"""

from pathlib import Path
from typing import Dict, Any, Optional
import moviepy.editor as mp
from config.settings import settings
from src.utils.logger import logger


class VideoAnimator:
    """Generates animated video clips from static images with smooth zoom interpolations."""

    @staticmethod
    def create_animated_segment(params: Dict[str, Any]) -> Optional[mp.CompositeVideoClip]:
        """
        Creates a single animated clip from an image with zoom effects.
        Expected keys in params:
            image_path: Path
            segment_duration: float
            output_width: int
            output_height: int
            max_zoom: float
            is_zoom_in: bool
            index: int
        """
        image_path = str(params["image_path"])
        duration = float(params["segment_duration"])
        width = int(params.get("output_width", settings.VIDEO_WIDTH))
        height = int(params.get("output_height", settings.VIDEO_HEIGHT))
        max_zoom = float(params.get("max_zoom", settings.MAX_ZOOM))
        is_zoom_in = bool(params.get("is_zoom_in", True))
        index = int(params.get("index", 0))

        try:
            orig_clip = mp.ImageClip(image_path)
            img_w, img_h = orig_clip.size

            aspect_ratio_img = img_w / img_h
            aspect_ratio_out = width / height

            if aspect_ratio_img > aspect_ratio_out:
                scale_factor = height / img_h
            else:
                scale_factor = width / img_w

            base_clip = orig_clip.resize(height=img_h * scale_factor)
            orig_clip.close()

            # Dynamic Ken Burns Zoom function
            if is_zoom_in:
                zoom_func = lambda t: 1.0 + (max_zoom - 1.0) * (t / max(duration, 0.1))
            else:
                zoom_func = lambda t: max_zoom - (max_zoom - 1.0) * (t / max(duration, 0.1))

            zoomed_clip = base_clip.resize(zoom_func)
            base_clip.close()

            canvas = mp.ColorClip(size=(width, height), color=settings.BACKGROUND_COLOR, ismask=False, duration=duration)
            final_segment = mp.CompositeVideoClip(
                [canvas, zoomed_clip.set_position("center")],
                size=(width, height)
            ).set_duration(duration)

            logger.debug(f"Rendered animated segment {index + 1} ({duration:.2f}s).")
            return final_segment

        except Exception as e:
            logger.error(f"Error creating animated segment {index + 1} ({image_path}): {e}")
            return None
