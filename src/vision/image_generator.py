"""
Automated Image Generation Engine.
Supports local Diffusion / Turbo models (SDXL-Turbo / SD-Turbo), browser automation,
and direct API endpoints with verification retries and format normalization.
"""

import os
import shutil
import time
import urllib.parse
from pathlib import Path
from typing import List, Optional
import requests
from config.settings import settings
from src.utils.logger import logger
from src.vision.validator import FrameValidator
from src.vision.formatter import ImageFormatter


class ImageGenerator:
    """Orchestrates image synthesis with support for local models, APIs, and headless browser automation."""

    def __init__(self, download_dir: Optional[Path] = None, use_local: Optional[bool] = None):
        self.download_dir = download_dir or (settings.TEMP_DIR / "browser_downloads")
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.ref_image_path = settings.TEMP_DIR / "ref_placeholder.jpeg"
        self.use_local = settings.USE_LOCAL_IMAGE_MODEL if use_local is None else use_local
        self._local_diffusion_engine = None

        if self.use_local:
            self._init_local_diffusion()

    def _init_local_diffusion(self) -> None:
        """Initializes the local diffusers Turbo model engine."""
        try:
            from src.vision.local_image_gen import LocalDiffusionEngine
            self._local_diffusion_engine = LocalDiffusionEngine()
            logger.info("Local Diffusion engine initialized successfully.")
        except Exception as e:
            logger.warning(f"Could not load local diffusion model: {e}. Falling back to API/crawler.")
            self.use_local = False

    def generate_all_images(self, prompts: List[str]) -> List[Path]:
        """
        Generates and formats an image for every prompt.
        Returns the ordered list of formatted image paths.
        """
        settings.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        image_paths: List[Path] = []

        for i, prompt in enumerate(prompts, 1):
            out_file = settings.IMAGES_DIR / f"{i}.jpg"
            logger.info(f"Generating image {i}/{len(prompts)} for prompt: '{prompt[:60]}...'")

            success = self._fetch_image_with_fallback(prompt, out_file)
            if not success or not out_file.exists():
                logger.warning(f"Generation failed for scene {i}. Generating color backdrop placeholder.")
                self._generate_fallback_canvas(out_file, i)

            # Apply 9:16 vertical formatting
            ImageFormatter.convert_to_vertical(out_file, out_file)
            image_paths.append(out_file)

        return image_paths

    def _fetch_image_with_fallback(self, prompt: str, target_path: Path) -> bool:
        """Tries Local Diffusion model first if enabled, then API, then Browser Crawler."""
        # 1. Try Local Diffusion / Turbo Model
        if self.use_local and self._local_diffusion_engine:
            try:
                logger.debug("Generating image with local Turbo diffusion model...")
                if self._local_diffusion_engine.generate_image(prompt, target_path):
                    return True
            except Exception as e:
                logger.warning(f"Local diffusion generation failed: {e}. Falling back to API.")

        # 2. Try Pollinations AI Image Endpoint (Fast & Free API fallback)
        try:
            encoded_prompt = urllib.parse.quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1080&height=1920&nologo=true&seed={int(time.time())}"
            resp = requests.get(url, timeout=30)
            if resp.status_code == 200 and len(resp.content) > 5000:
                with open(target_path, "wb") as f:
                    f.write(resp.content)
                logger.info(f"Image fetched successfully via API: {target_path.name}")
                return True
        except Exception as e:
            logger.warning(f"Pollinations image API failed ({e}). Attempting browser automation if configured...")

        # 3. Try Selenium Headless Crawler (if Chrome / chromedriver is present)
        try:
            return self._generate_via_selenium(prompt, target_path)
        except Exception as err:
            logger.error(f"Selenium generation encountered error: {err}")

        return False

    def _generate_via_selenium(self, prompt: str, target_path: Path, max_attempts: int = 2) -> bool:
        """Browser crawler for Fooocus / WebUI playgrounds."""
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.common.action_chains import ActionChains

        chrome_opts = Options()
        chrome_opts.add_argument("--headless=new")
        chrome_opts.add_argument("--no-sandbox")
        chrome_opts.add_argument("--disable-dev-shm-usage")
        chrome_opts.add_argument("--disable-gpu")
        chrome_opts.add_experimental_option("prefs", {
            "download.default_directory": str(self.download_dir.resolve()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        })

        for attempt in range(1, max_attempts + 1):
            driver = None
            try:
                driver = webdriver.Chrome(options=chrome_opts)
                driver.get("https://fooocus.one/playground")

                wait = WebDriverWait(driver, 20)
                textarea = wait.until(EC.presence_of_element_located(
                    (By.XPATH, '//textarea[@placeholder="Describe the image you want to generate..."]')
                ))
                textarea.clear()
                textarea.send_keys(prompt)

                btn = wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(@class, 'bg-gradient-to-r') and contains(text(), 'Generate Image')]")
                ))
                btn.click()

                time.sleep(15)

                group = wait.until(EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "div.relative.group.h-full")
                ))
                ActionChains(driver).move_to_element(group).perform()

                dl_btn = wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(@class, 'w-full') and contains(@class, 'bg-white/90')]")
                ))
                dl_btn.click()
                time.sleep(6)

                files = [f for f in self.download_dir.glob("*") if f.suffix.lower() in [".png", ".jpg", ".jpeg"]]
                if files:
                    latest = max(files, key=os.path.getctime)
                    if self.ref_image_path.exists() and FrameValidator.are_images_similar(latest, self.ref_image_path):
                        latest.unlink()
                        continue

                    shutil.move(str(latest), str(target_path))
                    return True
            except Exception as e:
                logger.debug(f"Selenium attempt {attempt} failed: {e}")
            finally:
                if driver:
                    driver.quit()

        return False

    @staticmethod
    def _generate_fallback_canvas(target_path: Path, scene_num: int) -> None:
        """Creates an aesthetic gradient backdrop if image generators are unavailable."""
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (settings.VIDEO_WIDTH, settings.VIDEO_HEIGHT), color=(15, 23, 42))
        draw = ImageDraw.Draw(img)
        # Decorative accents
        draw.rectangle([50, 50, settings.VIDEO_WIDTH - 50, settings.VIDEO_HEIGHT - 50], outline=(59, 130, 246), width=4)
        img.save(target_path)
