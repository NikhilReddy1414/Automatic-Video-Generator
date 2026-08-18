"""
End-to-End Shorts Generation & Publishing Pipeline Orchestrator.
Coordinates LLM -> TTS -> Vision -> Video -> Subtitles -> Music -> Upload.
Supports both Cloud API and Local Open-Source GPU AI models.
"""

from pathlib import Path
from typing import Dict, Any, Optional
from config.settings import settings
from src.utils.logger import logger
from src.llm.client import LLMClient
from src.llm.story_generator import StoryGenerator
from src.audio.tts import TTSEngine
from src.audio.mixer import AudioMixer
from src.vision.prompt_builder import VisualPromptBuilder
from src.vision.image_generator import ImageGenerator
from src.video.renderer import VideoRenderer
from src.subtitles.srt_generator import SubtitleManager
from src.uploader.youtube import YouTubeUploader


class ShortsPipeline:
    """End-to-end automated video generation and publishing pipeline."""

    def __init__(
        self,
        use_local_llm: Optional[bool] = None,
        use_local_image: Optional[bool] = None
    ):
        self.llm_client = LLMClient(use_local=use_local_llm)
        self.story_gen = StoryGenerator(self.llm_client)
        self.tts = TTSEngine()
        self.prompt_builder = VisualPromptBuilder(self.llm_client)
        self.image_gen = ImageGenerator(use_local=use_local_image)
        self.uploader = YouTubeUploader()

    def run(
        self,
        seed_transcript: str,
        schedule_date: Optional[str] = None,
        schedule_time: Optional[str] = None,
        upload_to_youtube: bool = False,
        custom_title: Optional[str] = None
    ) -> Optional[Path]:
        """
        Executes complete production workflow:
        1. LLM Story Transformation & Scene Breakdown (Local 7B/8B or Gemini)
        2. Audio Voiceover Synthesis & Timing Calculation
        3. Visual Prompting & AI Image Generation (Local SDXL Turbo or Cloud)
        4. Animated Video Segment Compilation with Ken Burns Zoom
        5. Speech Recognition & Subtitle Hard-burning
        6. Background Music Ducking & Mixing
        7. Automated YouTube Upload & Scheduling (Optional)
        """
        logger.info("=" * 60)
        logger.info("🚀 STARTING AUTO SHORTS GENERATION PIPELINE")
        logger.info("=" * 60)

        # 1. Generate Story and Scenes
        scenes_dict = self.story_gen.generate_story_scenes(seed_transcript)
        if not scenes_dict:
            logger.error("Pipeline aborted: Story generation failed.")
            return None

        # 2. Synthesize Scene Voiceovers
        master_audio_path, scene_durations = self.tts.generate_scene_audio(scenes_dict)

        # 3. Generate Scene Images
        logger.info("Generating scene prompts and AI images...")
        visual_prompts = self.prompt_builder.build_scene_prompts(scenes_dict)
        image_paths = self.image_gen.generate_all_images(visual_prompts)

        # 4. Render Video from Images with Zoom Effects
        raw_video_path = settings.TEMP_DIR / "raw_animated_video.mp4"
        VideoRenderer.render_video(
            image_paths=image_paths,
            audio_path=master_audio_path,
            durations=scene_durations,
            output_path=raw_video_path
        )

        # 5. Transcribe and Burn Subtitles
        srt_path = settings.TEMP_DIR / "subtitles.srt"
        SubtitleManager.generate_srt(audio_path=master_audio_path, output_srt_path=srt_path)

        subtitled_video_path = settings.TEMP_DIR / "subtitled_video.mp4"
        SubtitleManager.burn_subtitles(
            video_path=raw_video_path,
            srt_path=srt_path,
            output_path=subtitled_video_path
        )

        # 6. Mix Background Music (Final Video)
        final_output_path = settings.OUTPUT_DIR / "final_short_video.mp4"
        AudioMixer.mix_music_and_video(
            video_path=subtitled_video_path,
            output_path=final_output_path
        )

        logger.info(f"🎉 Pipeline Completed Successfully! Final output: {final_output_path}")

        # 7. Upload to YouTube if requested
        if upload_to_youtube and schedule_date:
            try:
                title = custom_title or "Unexpected Twist That Changed Everything 😱 | Heart Touching Story"
                self.uploader.upload_scheduled_video(
                    video_path=final_output_path,
                    schedule_date=schedule_date,
                    schedule_time=schedule_time or settings.YOUTUBE_DEFAULT_UPLOAD_TIME,
                    title=title
                )
            except Exception as e:
                logger.error(f"YouTube upload failed: {e}")

        return final_output_path
