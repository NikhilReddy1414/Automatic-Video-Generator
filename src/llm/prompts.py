"""
Prompt templates for LLM story transformation, CTA injection, refinement, and scene splitting.
"""

def get_story_rewrite_prompt(original_story: str) -> str:
    """Prompt to rewrite seed transcript into an engaging short story."""
    return f"""You are an expert scriptwriter specializing in high-retention viral YouTube Shorts and Reels.
Your task is to take the following story premise/transcript and transform it into a completely new, emotionally gripping story script.

Requirements:
1. Fresh Narrative: Plot, characters, and twist must be engaging and original.
2. Short Format: 60-75 seconds spoken length (~140-160 words).
3. Hook & Twist: Immediate dramatic hook in the first sentence; powerful unexpected twist at the end.
4. Simplicity: Use simple, relatable language (5th grade reading level).
5. Clean Spoken Narration: Pure third-person storytelling with NO scene headings, stage directions, or character labels.

Original Story Premise:
---
{original_story}
---

Output only the clean story script:"""


def get_cta_prompt(story_script: str) -> str:
    """Prompt to append a brief, natural call-to-action."""
    return f"""You are a YouTube Shorts conversion specialist.
Add an ultra-short (under 15 words) engaging Call To Action (CTA) at the very end of this story that flows naturally.
Do NOT change or shorten the main story. Return the full story with the appended CTA.

Story:
---
{story_script}
---

Refined Version:"""


def get_refinement_prompt(story_script: str) -> str:
    """Prompt to clean up narration style."""
    return f"""You are a YouTube Shorts narration editor.
Clean and refine the following story into polished, dramatic third-person spoken audio:
1. Ensure spoken rhythm flows naturally.
2. Remove any leftover formatting, screenplay notes, or dialogue tags.
3. Keep the emotional core and twist intact.

Story:
---
{story_script}
---

Clean Spoken Narration:"""


def get_shorten_prompt(story_script: str, max_words: int = 150) -> str:
    """Prompt to enforce strict word count constraints."""
    return f"""You are a script editor.
Condense the following story strictly within {max_words} words while preserving the emotional hook, story arc, and twist.
Return ONLY the refined narration text.

Story:
---
{story_script}
---"""


def get_scene_json_prompt(story_script: str) -> str:
    """Prompt to segment the story into 8-12 sequential scenes formatted as JSON."""
    return f"""Take the following story and convert it into sequential scene-by-scene JSON for video production.

Rules:
- Break the narrative into 8 to 12 concise sequential scenes.
- Each scene must have 10-15 words that correspond to ~4-6 seconds of voice narration.
- Return ONLY valid JSON format:
{{
  "scene_1": {{"script": "..."}},
  "scene_2": {{"script": "..."}}
}}

Story:
---
{story_script}
---

JSON:"""


def get_json_fix_prompt(invalid_json_text: str) -> str:
    """Prompt to repair malformed JSON strings."""
    return f"""Your previous output was not valid JSON. Convert the following text into strictly valid JSON format with keys "scene_1", "scene_2", etc., where each value is an object with a "script" key.

Text to fix:
---
{invalid_json_text}
---

Valid JSON:"""


def get_character_extraction_prompt(full_story: str) -> str:
    """Prompt to identify main characters and visual traits for image consistency."""
    return f"""Extract main characters from this story with concise visual traits for consistent AI image generation:

Story: {full_story}

Return JSON with character definitions (under 15 words per character describing age, hair, attire):
{{
    "character_1": {{
        "name": "character name",
        "description": "age, gender, hair color/style, clothing style"
    }}
}}"""


def get_scene_image_prompt(scene_script: str, characters_summary: str) -> str:
    """Prompt to create a Pixar-styled vivid visual scene prompt."""
    return f"""Create a vivid, detailed image prompt (under 80 words) for this scene:

Scene: {scene_script}
Characters in scene: {characters_summary}

Style: Pixar 3D animation style, volumetric lighting, expressive facial emotions, cinematic composition, 8k render, octane render.
Output ONLY the final image generation prompt text."""
