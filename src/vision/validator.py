"""
Image Quality and Similarity Validator.
Uses Structural Similarity Index (SSIM) to identify default or corrupt placeholder frames.
"""

from pathlib import Path
from typing import Union
import cv2
from skimage.metrics import structural_similarity as ssim
from src.utils.logger import logger


class FrameValidator:
    """Validates generated frames using computer vision SSIM comparison."""

    @staticmethod
    def are_images_similar(
        image1_path: Union[str, Path],
        image2_path: Union[str, Path],
        threshold: float = 0.70
    ) -> bool:
        """
        Calculates SSIM score between two images.
        Returns True if similarity exceeds threshold.
        """
        img1 = cv2.imread(str(image1_path))
        img2 = cv2.imread(str(image2_path))

        if img1 is None or img2 is None:
            logger.warning(f"Could not read one of the images for SSIM comparison ({image1_path}, {image2_path}).")
            return False

        # Resize both to standard 300x300 for uniform comparison
        img1_resized = cv2.resize(img1, (300, 300))
        img2_resized = cv2.resize(img2, (300, 300))

        gray1 = cv2.cvtColor(img1_resized, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(img2_resized, cv2.COLOR_BGR2GRAY)

        score, _ = ssim(gray1, gray2, full=True)
        logger.debug(f"SSIM similarity score: {score:.2f} (Threshold: {threshold:.2f})")
        return bool(score >= threshold)
