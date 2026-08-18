"""
Image Formatter module.
Transforms landscape or square AI renders into 9:16 vertical canvas (1080x1920)
with elegant blurred background padding.
"""

from pathlib import Path
from typing import Tuple, Union
from PIL import Image, ImageFilter
from config.settings import settings
from src.utils.logger import logger


class ImageFormatter:
    """Standardizes image assets into vertical Reels/Shorts format."""

    @staticmethod
    def convert_to_vertical(
        image_path: Union[str, Path],
        output_path: Union[str, Path],
        target_size: Tuple[int, int] = (settings.VIDEO_WIDTH, settings.VIDEO_HEIGHT),
        blur_radius: int = 30
    ) -> Path:
        """
        Fits image into target canvas with centered foreground and blurred aspect-ratio-matched background.
        """
        img_p = Path(image_path)
        out_p = Path(output_path)

        with Image.open(img_p) as img:
            img_rgb = img.convert("RGB")

            # Create scaled foreground preserving aspect ratio
            fg = img_rgb.copy()
            fg.thumbnail(target_size, Image.Resampling.LANCZOS)

            # Create blurred background filling the canvas
            bg = img_rgb.copy().resize(target_size, Image.Resampling.LANCZOS)
            bg = bg.filter(ImageFilter.GaussianBlur(radius=blur_radius))

            # Paste foreground centered on blurred background
            bg_w, bg_h = bg.size
            fg_w, fg_h = fg.size
            offset = ((bg_w - fg_w) // 2, (bg_h - fg_h) // 2)
            bg.paste(fg, offset)

            bg.save(out_p, quality=95)
            logger.debug(f"Formatted image saved to {out_p} ({target_size[0]}x{target_size[1]}).")

        return out_p
