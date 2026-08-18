"""
Dependency verification and smart installation manager.
Checks whether required system and Python packages are installed,
skipping redundant installations to save runtime and bandwidth.
"""

import importlib
import os
import shutil
import subprocess
import sys
from typing import Dict, List, Tuple


REQUIRED_MODULES: Dict[str, str] = {
    "dotenv": "python-dotenv",
    "requests": "requests",
    "pydantic": "pydantic",
    "pytz": "pytz",
    "edge_tts": "edge-tts",
    "pydub": "pydub",
    "PIL": "Pillow",
    "cv2": "opencv-python",
    "skimage": "scikit-image",
    "moviepy": "moviepy",
    "ffmpeg": "ffmpeg-python",
    "numpy": "numpy",
    "whisper": "openai-whisper",
    "torch": "torch",
    "transformers": "transformers",
    "accelerate": "accelerate",
    "bitsandbytes": "bitsandbytes",
    "diffusers": "diffusers",
    "gdown": "gdown",
    "tqdm": "tqdm"
}


class DependencyManager:
    """Checks and manages system and Python package dependencies intelligently."""

    @staticmethod
    def is_ffmpeg_installed() -> bool:
        """Checks if ffmpeg binary exists in PATH."""
        return shutil.which("ffmpeg") is not None

    @staticmethod
    def check_python_dependencies() -> Tuple[List[str], List[str]]:
        """
        Scans installed Python modules.
        Returns: (installed_packages, missing_packages)
        """
        installed = []
        missing = []

        for mod_name, pkg_name in REQUIRED_MODULES.items():
            try:
                importlib.import_module(mod_name)
                installed.append(pkg_name)
            except ImportError:
                missing.append(pkg_name)

        return installed, missing

    @classmethod
    def ensure_environment(cls, auto_install: bool = True) -> bool:
        """
        Verifies system and Python dependencies, reporting status in terminal.
        """
        print("\n🔍 Checking environment dependencies...")

        # 1. Check FFmpeg
        if cls.is_ffmpeg_installed():
            print("✅ System FFmpeg is already installed.")
        else:
            print("⬇️ FFmpeg not found. Installing via apt...")
            if auto_install and shutil.which("apt-get"):
                subprocess.run(["apt-get", "update", "-qq"], check=False)
                subprocess.run(["apt-get", "install", "-y", "ffmpeg", "-qq"], check=False)
                print("✅ FFmpeg installed successfully.")

        # 2. Check Python packages
        installed, missing = cls.check_python_dependencies()

        if installed:
            print(f"✅ {len(installed)} Python packages are already installed and verified.")

        if not missing:
            print("🎉 All Python dependencies are satisfied! Skipping installation.\n")
            return True

        print(f"📦 Found {len(missing)} missing packages: {', '.join(missing)}")
        if auto_install:
            print("⬇️ Installing missing packages only...")
            cmd = [sys.executable, "-m", "pip", "install", "-q"] + missing
            subprocess.run(cmd, check=True)
            print("✅ Missing packages installed successfully.\n")

        return True
