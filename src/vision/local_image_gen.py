"""
Local Diffusion / Turbo Image Generation Engine.
Loads local models such as SDXL-Turbo, SD-Turbo, or SDXL-Lightning
using Hugging Face Diffusers for 1-4 step ultra-fast local image synthesis on GPU.
"""

from pathlib import Path
from typing import Optional
import torch
from config.settings import settings
from src.utils.logger import logger


class LocalDiffusionEngine:
    """Singleton caching engine for local text-to-image diffusion models."""

    _instance: Optional["LocalDiffusionEngine"] = None
    _pipeline = None

    def __init__(
        self,
        model_id: str = settings.LOCAL_IMAGE_MODEL,
        steps: int = settings.LOCAL_IMAGE_STEPS,
        guidance_scale: float = settings.LOCAL_IMAGE_GUIDANCE_SCALE
    ):
        self.model_id = model_id
        self.steps = steps
        self.guidance_scale = guidance_scale
        self._initialize_pipeline()

    def _initialize_pipeline(self) -> None:
        """Loads and optimizes the Diffusers pipeline into GPU memory."""
        if LocalDiffusionEngine._pipeline is not None:
            return

        from diffusers import AutoPipelineForText2Image, DiffusionPipeline

        device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if device == "cuda" else torch.float32

        logger.info(f"Loading local image model '{self.model_id}' on {device} ({dtype})...")

        try:
            pipe = AutoPipelineForText2Image.from_pretrained(
                self.model_id,
                torch_dtype=dtype,
                variant="fp16" if dtype == torch.float16 else None,
                token=settings.HUGGINGFACE_TOKEN or None
            )
        except Exception as e:
            logger.warning(f"AutoPipeline failed ({e}), loading standard DiffusionPipeline...")
            pipe = DiffusionPipeline.from_pretrained(
                self.model_id,
                torch_dtype=dtype,
                token=settings.HUGGINGFACE_TOKEN or None
            )

        pipe.to(device)

        # Enable VRAM memory efficiency optimizations if on CUDA
        if device == "cuda":
            try:
                pipe.enable_vae_slicing()
                pipe.enable_attention_slicing()
            except Exception:
                pass

        LocalDiffusionEngine._pipeline = pipe
        logger.info(f"Local diffusion model '{self.model_id}' loaded successfully!")

    def generate_image(
        self,
        prompt: str,
        output_path: Path,
        width: int = 512,
        height: int = 512
    ) -> bool:
        """
        Generates an image from prompt and writes to disk.
        """
        if LocalDiffusionEngine._pipeline is None:
            self._initialize_pipeline()

        try:
            logger.debug(f"Synthesizing image with local diffusion model: '{prompt[:50]}...'")
            pipe = LocalDiffusionEngine._pipeline

            image = pipe(
                prompt=prompt,
                num_inference_steps=self.steps,
                guidance_scale=self.guidance_scale,
                width=width,
                height=height
            ).images[0]

            output_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(output_path)
            logger.info(f"Local image successfully generated: {output_path.name}")
            return True
        except Exception as e:
            logger.error(f"Local diffusion generation failed: {e}")
            return False
