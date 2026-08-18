# 🎬 Auto Shorts: Autonomous AI Video Generation & Publishing Pipeline

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Architecture](https://img.shields.io/badge/Architecture-Modular%20Pipeline-brightgreen.svg)]()
[![AI Powered](https://img.shields.io/badge/AI-Gemini%20%7C%20Whisper%20%7C%20Edge--TTS-orange.svg)]()

An end-to-end automated content creation and publishing engine that turns raw story premises into viral, production-ready 9:16 vertical videos (YouTube Shorts, Instagram Reels, TikTok) and automatically schedules them via the YouTube Data API v3.

---

## 🏗️ System Architecture

```
                                  [ Input Prompt / Transcript ]
                                                │
                                                ▼
                                   ┌─────────────────────────┐
                                   │  1. LLM Story Engine    │
                                   │  (Gemini / OpenRouter)  │
                                   └────────────┬────────────┘
                                                │ Scene JSON
                                                ▼
                        ┌───────────────────────────────────────────────┐
                        │                                               │
                        ▼                                               ▼
         ┌──────────────────────────────┐                ┌──────────────────────────────┐
         │ 2. Edge-TTS & Audio Engine   │                │ 3. Vision & Image Engine     │
         │ - Scene voice synthesis      │                │ - Character consistency      │
         │ - Timestamp measurement      │                │ - 9:16 blur-padded canvas    │
         │ - Master track compilation   │                │ - SSIM similarity validation │
         └──────────────┬───────────────┘                └──────────────┬───────────────┘
                        │ Master Voiceover                              │ Formatted Visuals
                        └───────────────────────┬───────────────────────┘
                                                │
                                                ▼
                                   ┌─────────────────────────┐
                                   │ 4. Video Animator       │
                                   │ - Parallel rendering    │
                                   │ - Ken Burns zoom motion │
                                   └────────────┬────────────┘
                                                │ Raw Video
                                                ▼
                                   ┌─────────────────────────┐
                                   │ 5. Whisper Subtitles    │
                                   │ - Word-level timestamps │
                                   │ - FFmpeg hard-burning   │
                                   └────────────┬────────────┘
                                                │ Subtitled Video
                                                ▼
                                   ┌─────────────────────────┐
                                   │ 6. Audio Mixer          │
                                   │ - Background music duck │
                                   │ - Composite rendering   │
                                   └────────────┬────────────┘
                                                │ Final MP4
                                                ▼
                                   ┌─────────────────────────┐
                                   │ 7. YouTube Data API v3  │
                                   │ - OAuth2 authentication │
                                   │ - Auto video scheduler  │
                                   │ - Telegram push alerts  │
                                   └─────────────────────────┘
```

---

## 🌟 Key Engineering Features

1. **Multi-Stage LLM Prompt Chaining & Fallback**:
   - Sequential refinement: Story rewrite $\to$ Call To Action (CTA) injection $\to$ Spoken narration polish $\to$ Word count enforcement ($<150$ words) $\to$ Structured scene JSON.
   - Built-in multi-provider failover: **Google Gemini 2.0 Flash** $\to$ **OpenRouter (Mistral)** $\to$ **Pollinations AI**.
   
2. **Asynchronous Edge Text-to-Speech (`edge-tts`)**:
   - Generates natural, studio-quality speech per scene and dynamically calculates duration for frame synchronization.

3. **Computer Vision & Image Pipeline (`OpenCV`, `scikit-image`, `Pillow`)**:
   - **SSIM Quality Assurance**: Structural Similarity Index (SSIM) compares frames to detect and discard generic placeholders.
   - **9:16 Vertical Canvas Formatter**: Automatically centers foreground visuals over Gaussian-blurred backdrop padding.

4. **Multi-Threaded Video Engine (`moviepy` & `ffmpeg`)**:
   - Dynamic **Ken Burns camera motion** (alternating smooth zoom-in / zoom-out per scene).
   - Parallel segment rendering using `concurrent.futures.ThreadPoolExecutor`.

5. **Word-Level Subtitle Synchronization (`OpenAI Whisper`)**:
   - Transcribes audio into high-retention 3–4 word dynamic SRT blocks.
   - Hardsub burning with custom typography directly in FFmpeg.

6. **YouTube Data API v3 & Telegram Webhook**:
   - Automated OAuth2 refresh flow.
   - Converts local publication schedules into ISO 8601 UTC timestamps for automated publishing.
   - Instant push notification to Telegram upon successful upload.

---

## 📁 Repository Structure

```
auto-youtube-shorts-generator/
├── config/
│   ├── __init__.py
│   └── settings.py               # Centralized configuration & environment loader
├── src/
│   ├── __init__.py
│   ├── main.py                   # CLI entrypoint
│   ├── pipeline.py               # Pipeline orchestrator
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── client.py             # Multi-provider LLM client with fallback
│   │   ├── prompts.py            # Prompt engineering templates
│   │   └── story_generator.py    # Story & scene decomposition logic
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── tts.py                # Edge-TTS voice synthesis
│   │   └── mixer.py              # Background music ducking & mixing
│   ├── vision/
│   │   ├── __init__.py
│   │   ├── validator.py          # SSIM image similarity checker
│   │   ├── formatter.py          # 9:16 vertical canvas formatter
│   │   ├── prompt_builder.py     # Character-consistent visual prompts
│   │   └── image_generator.py    # Image generation engine
│   ├── video/
│   │   ├── __init__.py
│   │   ├── animator.py           # Ken Burns zoom effects
│   │   └── renderer.py           # Parallel video segment compiler
│   ├── subtitles/
│   │   ├── __init__.py
│   │   ├── transcriber.py        # Whisper speech-to-text
│   │   └── srt_generator.py      # Dynamic SRT creation & FFmpeg burner
│   ├── uploader/
│   │   ├── __init__.py
│   │   └── youtube.py            # YouTube Data API v3 uploader & scheduler
│   └── utils/
│       ├── __init__.py
│       ├── logger.py             # Structured logging
│       ├── gdrive.py             # Cloud storage helper
│       └── telegram.py           # Telegram notification bot
├── examples/
│   └── sample_story.json         # Example scene breakdown fixture
├── .env.example                  # Environment configuration template
├── .gitignore                    # Production gitignore rules
└── requirements.txt              # Pinned dependencies
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- FFmpeg installed (`brew install ffmpeg` on macOS or `sudo apt install ffmpeg` on Ubuntu)

### 2. Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/auto-youtube-shorts-generator.git
cd auto-youtube-shorts-generator

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Setup

Copy `.env.example` to `.env` and fill in your API credentials:

```bash
cp .env.example .env
```

```env
# Required for Gemini LLM
GOOGLE_API_KEY=your_gemini_api_key

# Optional for fallbacks and notifications
OPENROUTER_API_KEY=your_openrouter_api_key
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

---

## 💻 CLI Usage

### Generate Video Locally (Without Upload)
```bash
python -m src.main --prompt "A hardworking baker receives an anonymous letter containing a secret recipe..."
```

### Generate From Text File
```bash
python -m src.main --file path/to/story.txt
```

### Generate and Schedule YouTube Upload
```bash
python -m src.main \
  --prompt "An astronaut receives a radio signal from a satellite thought lost 50 years ago..." \
  --upload \
  --schedule-date "2026-08-25" \
  --schedule-time "21:30" \
  --title "The Signal From Nowhere 🛰️ #Shorts"
```

---

## 🧪 Testing and Verification

To verify that the modular components run properly:

```bash
# Test story generation & scene parsing
python -c "from src.llm import StoryGenerator; print(StoryGenerator().generate_story_scenes('A stray dog saves a lost child in the mountains.'))"

# Test TTS audio generation
python -c "import json; from src.audio import TTSEngine; scenes=json.load(open('examples/sample_story.json')); TTSEngine().generate_scene_audio(scenes)"
```

---

## 📄 License
This project is licensed under the MIT License.
