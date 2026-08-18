"""
CLI Entrypoint for Auto Shorts Generator.
Usage:
    # Run fully local on Colab GPU with 7B/8B Open-Source LLM and SDXL-Turbo (No tokens required)
    python -m src.main --local-models --prompt "A mysterious letter arrives..."
    
    # Run with default cloud APIs
    python -m src.main --prompt "A boy helps a stray dog..."
"""

import os
import sys
import warnings

# Suppress headless environment / audio driver warnings
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["AUDIODEV"] = "null"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
warnings.filterwarnings("ignore")

import argparse
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.logger import logger
from src.pipeline import ShortsPipeline

DEFAULT_SEED_STORY = (
    "A lonely old watchmaker finds an antique pocket watch on his doorstep with an engraving from his childhood. "
    "When he winds it up, memories of a lost promise flood back. He discovers it was repaired and returned by the boy "
    "he secretly mentored twenty years ago, who is now a master watchmaker himself."
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Auto Video Generator & Uploader - Automated AI YouTube Shorts / Reels Creator",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--prompt", "-p",
        type=str,
        default=DEFAULT_SEED_STORY,
        help="Input seed transcript or storyline prompt."
    )
    parser.add_argument(
        "--file", "-f",
        type=str,
        default=None,
        help="Path to a text file containing the input story."
    )
    parser.add_argument(
        "--local-models",
        action="store_true",
        help="Enable both Local Open-Source 7B/8B LLM and Local Turbo Diffusion model (No Tokens Required)."
    )
    parser.add_argument(
        "--local-llm",
        action="store_true",
        help="Use Local Open-Source 7B/8B LLM (e.g. Qwen2.5-7B, Llama-3.1-8B) instead of cloud APIs."
    )
    parser.add_argument(
        "--local-image",
        action="store_true",
        help="Use Local Diffusion / SDXL-Turbo model instead of API endpoints."
    )
    parser.add_argument(
        "--upload", "-u",
        action="store_true",
        help="Whether to upload the generated video to YouTube."
    )
    parser.add_argument(
        "--schedule-date", "-d",
        type=str,
        default=None,
        help="Date to schedule publication (Format: YYYY-MM-DD)."
    )
    parser.add_argument(
        "--schedule-time", "-t",
        type=str,
        default="21:30",
        help="Time to schedule publication (Format: HH:MM)."
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Custom title for YouTube upload."
    )
    return parser.parse_args()


def main():
    args = parse_args()

    seed_story = args.prompt
    if args.file:
        story_file = Path(args.file)
        if story_file.exists():
            seed_story = story_file.read_text(encoding="utf-8").strip()
            logger.info(f"Loaded story from {story_file}.")
        else:
            logger.error(f"Specified story file not found: {story_file}")
            sys.exit(1)

    use_local_llm = args.local_models or args.local_llm
    use_local_image = args.local_models or args.local_image

    if use_local_llm or use_local_image:
        logger.info(f"🚀 Running with Local Models: [LLM: {use_local_llm}] [Image: {use_local_image}]")

    pipeline = ShortsPipeline(
        use_local_llm=use_local_llm,
        use_local_image=use_local_image
    )
    output_video = pipeline.run(
        seed_transcript=seed_story,
        schedule_date=args.schedule_date,
        schedule_time=args.schedule_time,
        upload_to_youtube=args.upload,
        custom_title=args.title
    )

    if output_video and output_video.exists():
        logger.info(f"🎉 SUCCESS! Final Video generated at: {output_video}")
    else:
        logger.error("❌ Pipeline failed to produce final video.")
        sys.exit(1)


if __name__ == "__main__":
    main()
