# 🎬 Auto Shorts: Autonomous AI Video Generation & Publishing Pipeline

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Architecture](https://img.shields.io/badge/Architecture-Modular%20Pipeline-brightgreen.svg)]()
[![AI Models](https://img.shields.io/badge/Models-Local%207B%2F8B%20%7C%20SDXL--Turbo%20%7C%20Whisper-orange.svg)]()

An end-to-end automated content creation and publishing engine that turns raw story premises into viral, production-ready 9:16 vertical videos (YouTube Shorts, Instagram Reels, TikTok) and automatically schedules them via the YouTube Data API v3.

Supports **both** Cloud APIs (Gemini 2.0, OpenRouter) and **Local Open-Source GPU Models** (Qwen2.5-7B, Llama-3.1-8B, SDXL-Turbo).

---

## 🏗️ System Architecture

```
                                  [ Input Prompt / Transcript ]
                                                │
                                                ▼
                                   ┌─────────────────────────┐
                                   │  1. LLM Story Engine    │
                                   │  - Local 7B/8B (Qwen)   │
                                   │  - Or Gemini 2.0 Flash  │
                                   └────────────┬────────────┘
                                                │ Scene JSON
                                                ▼
                        ┌───────────────────────────────────────────────┐
                        │                                               │
                        ▼                                               ▼
         ┌──────────────────────────────┐                ┌──────────────────────────────┐
         │ 2. Edge-TTS & Audio Engine   │                │ 3. Vision & Image Engine     │
         │ - Scene voice synthesis      │                │ - Local SDXL-Turbo / Diffuser│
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

1. **Dual LLM Engine (Local Open-Source 7B/8B + Cloud Failover)**:
   - Run completely offline on GPU with **`Qwen/Qwen2.5-7B-Instruct`** or **`meta-llama/Meta-Llama-3.1-8B-Instruct`** using 4-bit / 8-bit quantization (`BitsAndBytesConfig`).
   - Cloud failover options: **Google Gemini 2.0 Flash** $\to$ **OpenRouter** $\to$ **Pollinations AI**.
   
2. **Local Ultra-Fast Diffusion Engine (`SDXL-Turbo` / `SD-Turbo`)**:
   - 1-4 step ultra-fast local image synthesis with Hugging Face `diffusers`, half-precision `torch.float16`, VAE slicing, and attention slicing.
   - Fallback to high-speed API endpoints and headless browser automation.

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
│   │   ├── local_llm.py          # Local open-source 7B/8B Hugging Face engine
│   │   ├── prompts.py            # Prompt engineering templates
│   │   └── story_generator.py    # Story & scene decomposition logic
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── tts.py                # Edge-TTS voice synthesis
│   │   └── mixer.py              # Background music ducking & mixing
│   ├── vision/
│   │   ├── __init__.py
│   │   ├── local_image_gen.py    # Local Diffusers / SDXL-Turbo generator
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
├── colab_1click_runner.ipynb     # 1-Click Google Colab Runner
├── run_colab.sh                  # Colab/Linux runner bash script
├── examples/
│   └── sample_story.json         # Example scene breakdown fixture
├── .env.example                  # Environment configuration template
├── .gitignore                    # Production gitignore rules
└── requirements.txt              # Pinned dependencies
```

---

## ⚡ Google Colab 1-Click Execution

Open a new Google Colab notebook and run this single cell:

```python
# 1. Clone repo
!git clone https://github.com/NikhilReddy1414/Automatic-Video-Generator.git
%cd Automatic-Video-Generator

# 2. Install dependencies & FFmpeg
!apt-get -y update -qq && apt-get -y install ffmpeg -qq
!pip install -q -r requirements.txt

# 3. Run Pipeline with Local 7B LLM and SDXL-Turbo on GPU
!python -m src.main --local-models --prompt "A lonely watchmaker discovers an antique clock on his doorstep..."
```

---

## 💻 Local CLI Usage

### 1. Run with Local 7B/8B Open-Source LLM + Local SDXL-Turbo
```bash
python -m src.main --local-models --prompt "A mysterious radio signal is heard from deep space..."
```

### 2. Run with Cloud LLM (Gemini) + API Visuals
```bash
python -m src.main --prompt "A stray dog helps a lost child in a stormy forest..."
```

### 3. Generate and Schedule YouTube Upload
```bash
python -m src.main \
  --prompt "An unexpected twist that changed everything..." \
  --upload \
  --schedule-date "2026-08-25" \
  --schedule-time "21:30" \
  --title "The Secret In The Attic 😱 #Shorts"
```

---

## 📄 License
This project is licensed under the MIT License.
