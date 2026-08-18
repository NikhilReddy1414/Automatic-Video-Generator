"""
YouTube Data API v3 Auto-Uploader & Video Scheduler.
Handles OAuth2 credentials, token refresh, ISO 8601 schedule formatting, and chunked uploads.
"""

import datetime
from pathlib import Path
import pickle
from typing import List, Optional, Dict, Any
import pytz
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from config.settings import settings
from src.utils.logger import logger
from src.utils.telegram import send_telegram_notification

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


class YouTubeUploader:
    """Authenticates and uploads scheduled videos to YouTube."""

    def __init__(
        self,
        token_path: Path = settings.YOUTUBE_TOKEN_FILE,
        secrets_path: Path = settings.YOUTUBE_CLIENT_SECRETS_FILE
    ):
        self.token_path = token_path
        self.secrets_path = secrets_path

    def get_service(self):
        """Authenticates the client and builds the YouTube API v3 service."""
        credentials = None

        if self.token_path.exists():
            with open(self.token_path, "rb") as token:
                try:
                    credentials = pickle.load(token)
                    logger.info("Loaded YouTube OAuth credentials from token file.")
                except Exception as e:
                    logger.warning(f"Could not load token file: {e}")

        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                logger.info("Refreshing expired YouTube OAuth credentials...")
                credentials.refresh(Request())
            else:
                if not self.secrets_path.exists():
                    raise FileNotFoundError(
                        f"Missing OAuth client secret file: {self.secrets_path}. "
                        "Download 'client_secret.json' from Google Cloud Console."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(str(self.secrets_path), SCOPES)
                credentials = flow.run_local_server(port=0)

            with open(self.token_path, "wb") as token:
                pickle.dump(credentials, token)
            logger.info("Saved refreshed OAuth credentials to token file.")

        return build("youtube", "v3", credentials=credentials)

    @staticmethod
    def format_schedule_time(date_str: str, time_str: str, tz_str: str) -> str:
        """Converts local date and time into ISO 8601 UTC timestamp required by YouTube API."""
        naive_dt = datetime.datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
        local_tz = pytz.timezone(tz_str)
        local_dt = local_tz.localize(naive_dt, is_dst=None)
        utc_dt = local_dt.astimezone(pytz.utc)
        return utc_dt.isoformat()

    def upload_scheduled_video(
        self,
        video_path: Path,
        schedule_date: str,
        schedule_time: str = settings.YOUTUBE_DEFAULT_UPLOAD_TIME,
        timezone: str = settings.YOUTUBE_TIMEZONE,
        title: str = "Refresh your mind with emotional short stories",
        description: str = "Subscribe for daily heartwarming animated stories! #Shorts #Story",
        tags: Optional[List[str]] = None,
        category_id: str = "22"  # People & Blogs
    ) -> Optional[Dict[str, Any]]:
        """
        Uploads and schedules a video file to YouTube.
        """
        if not video_path.exists():
            raise FileNotFoundError(f"Video file does not exist: {video_path}")

        schedule_iso = self.format_schedule_time(schedule_date, schedule_time, timezone)
        keywords = tags or settings.YOUTUBE_DEFAULT_TAGS

        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": keywords,
                "categoryId": category_id
            },
            "status": {
                "privacyStatus": "private",  # Scheduled videos must start as private
                "publishAt": schedule_iso
            }
        }

        logger.info(f"Starting YouTube upload for {video_path.name}...")
        logger.info(f"Title: {title}")
        logger.info(f"Scheduled Release: {schedule_iso} UTC")

        youtube = self.get_service()
        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True)
        request = youtube.videos().insert(
            part=",".join(body.keys()),
            body=body,
            media_body=media
        )

        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                logger.info(f"Upload progress: {progress}%")

        video_id = response.get("id")
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        logger.info(f"Upload Complete! Video ID: {video_id}")
        logger.info(f"Video URL: {video_url}")

        # Send Telegram notification
        msg = f"🎉 *New Video Scheduled on YouTube!*\n\n*Title:* {title}\n*Scheduled:* {schedule_date} {schedule_time} ({timezone})\n*URL:* {video_url}"
        send_telegram_notification(msg)

        return response
