"""
Google Drive download utilities.
"""

from pathlib import Path
from typing import Union
import gdown
import requests
from src.utils.logger import logger


def download_from_gdrive(file_id: str, destination: Union[str, Path], quiet: bool = False) -> bool:
    """
    Downloads a public or shared file from Google Drive using gdown or direct session requests.
    """
    dest_path = Path(destination)
    if dest_path.exists() and dest_path.stat().st_size > 0:
        logger.info(f"File already exists at '{dest_path}' — skipping download.")
        return True

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://drive.google.com/uc?id={file_id}"

    try:
        logger.info(f"Downloading from Google Drive (ID: {file_id}) to {dest_path}...")
        gdown.download(url, str(dest_path), quiet=quiet)
        if dest_path.exists():
            logger.info(f"Successfully downloaded: {dest_path}")
            return True
    except Exception as e:
        logger.warning(f"gdown failed ({e}), attempting fallback direct request...")

    try:
        session = requests.Session()
        download_url = "https://docs.google.com/uc?export=download"
        response = session.get(download_url, params={"id": file_id}, stream=True)

        token = None
        for key, value in response.cookies.items():
            if key.startswith("download_warning"):
                token = value
                break

        if token:
            response = session.get(download_url, params={"id": file_id, "confirm": token}, stream=True)

        with open(dest_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=32768):
                if chunk:
                    f.write(chunk)

        logger.info(f"Fallback download completed: {dest_path}")
        return True
    except Exception as err:
        logger.error(f"Failed to download file from Google Drive: {err}")
        return False
