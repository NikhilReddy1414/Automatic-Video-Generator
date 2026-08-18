"""
Text-to-Speech (TTS) engine using Edge-TTS.
Generates realistic voice narration per scene with fast, punchy pacing for YouTube Shorts.
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, List, Tuple
import edge_tts
from pydub import AudioSegment
from config.settings import settings
from src.utils.logger import logger


class TTSEngine:
    """Async voice generation and audio assembly engine."""

    def __init__(self, voice: str = settings.VOICE_NAME, rate: str = "+12%"):
        self.voice = voice
        self.rate = rate

    async def _synthesize_clip(self, text: str, output_path: Path) -> None:
        """Synthesize single audio clip asynchronously with optimized pacing."""
        communicate = edge_tts.Communicate(text, self.voice, rate=self.rate)
        await communicate.save(str(output_path))

    def generate_scene_audio(self, scenes_dict: Dict[str, Any]) -> Tuple[Path, List[float]]:
        """
        Synthesizes individual voice files for all scenes and stitches them into a combined master track.
        Returns the path to the master audio file and the duration (in seconds) of each scene.
        """
        settings.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        sorted_keys = sorted(scenes_dict.keys(), key=lambda x: int(x.split("_")[1]) if "_" in x else 0)

        durations: List[float] = []
        temp_audio_files: List[Path] = []

        async def _batch_generate():
            for i, key in enumerate(sorted_keys, 1):
                script = scenes_dict[key].get("script", "")
                audio_file = settings.AUDIO_DIR / f"scene_{i}.mp3"
                logger.info(f"🎤 Voiceover Scene {i}/{len(sorted_keys)}: '{script[:40]}...'")
                await self._synthesize_clip(script, audio_file)

                # Read clip duration
                clip = AudioSegment.from_file(str(audio_file))
                duration_sec = round(len(clip) / 1000.0, 2)
                durations.append(duration_sec)
                temp_audio_files.append(audio_file)

        # Run async loop
        asyncio.run(_batch_generate())

        logger.info(f"Voice generation complete across {len(durations)} scenes. Total: {sum(durations):.2f}s.")

        # Stitch all scenes into master voice track
        combined_audio = AudioSegment.empty()
        for file_path in temp_audio_files:
            clip = AudioSegment.from_file(str(file_path))
            combined_audio += clip

        master_path = settings.TEMP_DIR / "master_voiceover.mp3"
        combined_audio.export(str(master_path), format="mp3")
        logger.info(f"Combined voice track saved to {master_path}.")

        # Cleanup scene audio files
        for f in temp_audio_files:
            try:
                f.unlink(missing_ok=True)
            except Exception:
                pass

        return master_path, durations
