"""
Story Generation Orchestrator.
Transforms input transcripts into scene-segmented scripts ready for media synthesis.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from config.settings import settings
from src.utils.logger import logger
from src.llm.client import LLMClient
from src.llm.prompts import (
    get_story_rewrite_prompt,
    get_cta_prompt,
    get_refinement_prompt,
    get_shorten_prompt,
    get_scene_json_prompt,
    get_json_fix_prompt
)


class StoryGenerator:
    """Pipelines story creation, CTA injection, shortening, and JSON scene decomposition."""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm = llm_client or LLMClient()

    def generate_story_scenes(self, seed_transcript: str) -> Optional[Dict[str, Any]]:
        """
        Executes the multi-stage prompt engineering workflow:
        1. Rewrite into viral short story
        2. Append Call To Action (CTA)
        3. Refine & clean narration rhythm
        4. Enforce strict word count (<150 words)
        5. Convert to sequential scene JSON
        """
        logger.info("Step 1/5: Rewriting story transcript...")
        rewrite_prompt = get_story_rewrite_prompt(seed_transcript)
        raw_story = self.llm.generate(rewrite_prompt)
        if not raw_story:
            logger.error("Failed to generate rewritten story.")
            return None

        logger.info("Step 2/5: Appending Call To Action (CTA)...")
        cta_prompt = get_cta_prompt(raw_story)
        story_with_cta = self.llm.generate(cta_prompt) or raw_story

        logger.info("Step 3/5: Refining spoken narration format...")
        refine_prompt = get_refinement_prompt(story_with_cta)
        refined_story = self.llm.generate(refine_prompt) or story_with_cta

        logger.info("Step 4/5: Enforcing concise length constraints...")
        shorten_prompt = get_shorten_prompt(refined_story)
        final_story = self.llm.generate(shorten_prompt) or refined_story

        logger.info("Step 5/5: Decomposing story into scene JSON...")
        scene_prompt = get_scene_json_prompt(final_story)
        scene_resp = self.llm.generate(scene_prompt)

        scenes_dict = self.llm.extract_json(scene_resp) if scene_resp else None

        # Retry mechanism if JSON parsing fails
        if not scenes_dict and scene_resp:
            logger.warning("Initial scene JSON parsing failed. Retrying with repair prompt...")
            fix_prompt = get_json_fix_prompt(scene_resp)
            fixed_resp = self.llm.generate(fix_prompt)
            if fixed_resp:
                scenes_dict = self.llm.extract_json(fixed_resp)

        if scenes_dict:
            output_file = settings.TEMP_DIR / "story_scenes.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(scenes_dict, f, indent=2)
            logger.info(f"Generated {len(scenes_dict)} scenes successfully. Saved to {output_file}.")
            return scenes_dict

        logger.error("Failed to extract valid scene JSON from LLM response.")
        return None
