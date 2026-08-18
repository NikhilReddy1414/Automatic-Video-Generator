"""
Prompt Builder for Visual Generation.
Extracts character descriptors and builds tailored, Pixar 3D animated scene prompts
with strong global style anchoring for consistency across all scenes.
"""

from typing import Dict, Any, List
from src.utils.logger import logger
from src.llm.client import LLMClient
from src.llm.prompts import get_character_extraction_prompt, get_scene_image_prompt

STYLE_ANCHOR = "Pixar 3D animation style, Disney character design, expressive emotions, vibrant warm volumetric lighting, cinematic 8k render, octane render"


class VisualPromptBuilder:
    """Constructs prompt context ensuring character and stylistic consistency."""

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def extract_characters(self, full_story: str) -> Dict[str, Any]:
        """Extracts character descriptions from story text."""
        prompt = get_character_extraction_prompt(full_story)
        resp = self.llm.generate(prompt)
        characters = self.llm.extract_json(resp) if resp else None

        if not characters:
            characters = {
                "character_1": {
                    "name": "protagonist",
                    "description": "expressive animated eyes, Pixar character styling"
                }
            }
        return characters

    def build_scene_prompts(self, scenes_dict: Dict[str, Any]) -> List[str]:
        """Generates image prompts for each scene in sequential order with anchored style."""
        sorted_keys = sorted(scenes_dict.keys(), key=lambda x: int(x.split("_")[1]) if "_" in x else 0)
        full_story = " ".join([scenes_dict[k].get("script", "") for k in sorted_keys])

        characters = self.extract_characters(full_story)
        char_summary = ", ".join([f"{v.get('name', '')} ({v.get('description', '')})" for v in characters.values()][:2])

        prompts: List[str] = []
        for i, key in enumerate(sorted_keys, 1):
            script = scenes_dict[key].get("script", "")
            gen_prompt = get_scene_image_prompt(script, char_summary)
            prompt_text = self.llm.generate(gen_prompt)

            if not prompt_text or len(prompt_text) < 10:
                prompt_text = f"{script[:70]}, {STYLE_ANCHOR}"
            else:
                # Ensure the global style anchor is appended to maintain visual coherence
                if "pixar" not in prompt_text.lower():
                    prompt_text = f"{prompt_text}, {STYLE_ANCHOR}"

            prompts.append(prompt_text.strip())
            logger.info(f"Visual prompt {i}/{len(sorted_keys)} anchored.")

        return prompts
