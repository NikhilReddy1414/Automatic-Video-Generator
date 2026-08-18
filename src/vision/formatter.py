"""
Image Formatter module.
Transforms images into crisp, full-screen 9:16 vertical canvas (1080x1920)
using smart crop-filling for maximum immersion on mobile screens.
"""

from pathlib import Path
from typing import Tuple, Union
from PIL import Image, ImageOps
from config.settings import settings
from src.utils.logger import logger


class ImageFormatter:
    """Standardizes image assets into full-bleed vertical Reels/Shorts format."""

    @staticmethod
    def convert_to_vertical(
        image_path: Union[str, Path],
        output_path: Union[str, Path],
        target_size: Tuple[int, int] = (settings.VIDEO_WIDTH, settings.VIDEO_HEIGHT)
    ) -> Path:
        """
        Crop-fills image to completely cover the 9:16 vertical canvas without borders or letterboxing.
        """
        img_p = Path(image_path)
        out_p = Path(output_path)

        with Image.open(img_p) as img:
            img_rgb = img.convert("RGB")
            # Smart center-crop fill to 9:16 ratio
            fitted_img = ImageOps.fit(
                img_rgb,
                target_size,
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.45)  # Slight bias towards top-center where faces/subjects are
            )
            fitted_img.save(out_p, quality=95)
            logger.debug(f"Full-bleed 9:16 image saved to {out_p} ({target_size[0]}x{target_size[1]}).")

        return out_p
