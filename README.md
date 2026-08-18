# 🎬 Auto Shorts: Autonomous AI Video Generation & Publishing Pipeline

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Architecture](https://img.shields.io/badge/Architecture-Modular%20Pipeline-brightgreen.svg)]()
[![AI Models](https://img.shields.io/badge/Models-Local%207B%2F8B%20%7C%20SDXL--Turbo%20%7C%20Whisper-orange.svg)]()

An end-to-end automated content creation and publishing engine that turns raw story premises into viral, production-ready 9:16 vertical videos (YouTube Shorts, Instagram Reels, TikTok) and automatically schedules them via the YouTube Data API v3.

Supports **both** Cloud APIs (Gemini 2.0, OpenRouter) and **Local Open-Source GPU Models** (Qwen2.5-7B, Llama-3.1-8B, SDXL-Turbo) with **zero API tokens required**.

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
         │ - +12% Pacing speed          │                │ - Full-bleed 9:16 crop-fill  │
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
                                   │ - Uppercase bold style  │
                                   │ - Safe-zone placement   │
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

## 🌟 Key Engineering Highlights

1. **Dual LLM Engine (Local Open-Source 7B/8B + Cloud Failover)**:
   - Run completely offline on GPU with **`Qwen/Qwen2.5-7B-Instruct`** or **`meta-llama/Meta-Llama-3.1-8B-Instruct`** using 4-bit / 8-bit quantization (`BitsAndBytesConfig`).
   - Cloud failover options: **Google Gemini 2.0 Flash** $\to$ **OpenRouter** $\to$ **Pollinations AI**.
   
2. **Local Ultra-Fast Diffusion Engine (`SDXL-Turbo` / `SD-Turbo`)**:
   - 1-4 step ultra-fast local image synthesis with Hugging Face `diffusers`, half-precision `torch.float16`, VAE slicing, and attention slicing.
   - Fallback to high-speed API endpoints and headless browser automation.

3. **Smart Dependency Manager (`src/utils/dependency_manager.py`)**:
   - Automatically checks for existing system binaries (`ffmpeg`) and Python packages.
   - Skips re-installations when packages are already present, reporting status in the console.

4. **Viral 9:16 Framing & Safe-Zone Subtitles**:
   - Full-bleed vertical framing (`ImageOps.fit`) eliminating black borders.
   - Dynamic uppercase bold subtitles positioned in the lower safe-zone (`MarginV=170`), never blocking characters' faces.

5. **Multi-Threaded Video Engine (`moviepy` & `ffmpeg`)**:
   - Dynamic **Ken Burns camera motion** (smooth zoom-in / zoom-out per scene).
   - Parallel segment rendering using `concurrent.futures.ThreadPoolExecutor`.

---

## 💻 1. How to Run Locally (Step-by-Step)

### Step 1: System Prerequisites
Make sure **Python 3.10+** and **FFmpeg** are installed on your machine.

- **macOS** (via Homebrew):
  ```bash
  brew install ffmpeg
  ```
- **Ubuntu / Debian Linux**:
  ```bash
  sudo apt update && sudo apt install -y ffmpeg
  ```
- **Windows**: Install via [ffmpeg.org](https://ffmpeg.org/download.html) or `winget install Gyan.FFmpeg`.

---

### Step 2: Clone Repository & Create Virtual Environment

```bash
# 1. Clone the repository
git clone https://github.com/NikhilReddy1414/Automatic-Video-Generator.git
cd Automatic-Video-Generator

# 2. Create a virtual environment
python3 -m venv venv

# 3. Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

---

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4: Configure Environment Variables (Optional)

If using Cloud APIs (Gemini / OpenRouter) or YouTube automated uploads, copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` with your API keys if needed:
```env
GOOGLE_API_KEY=your_gemini_api_key
OPENROUTER_API_KEY=your_openrouter_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```
*(Note: If running with `--local-models`, no API keys are required).*

---

### Step 5: Run the Generator

#### Option A: Run with Local 7B/8B LLM & Local SDXL-Turbo (Requires GPU)
```bash
python -m src.main --local-models --prompt "A lonely old watchmaker finds an antique pocket watch on his doorstep..."
```

#### Option B: Run with Cloud LLM & API Visuals (Lightweight / CPU friendly)
```bash
python -m src.main --prompt "A stray dog helps a lost child find their way home..."
```

#### Option C: Read from a Story Text File & Auto-Upload to YouTube
```bash
python -m src.main \
  --file path/to/my_story.txt \
  --upload \
  --schedule-date "2026-08-25" \
  --schedule-time "21:30" \
  --title "The Lost Clockwork Secret 😱 #Shorts"
```

The output video will be saved at `output/final_short_video.mp4`.

---

## ⚡ 2. How to Run in Google Colab / Jupyter Notebook (1-Click)

### Step 1: Open Google Colab
1. Go to [Google Colab](https://colab.research.google.com/).
2. Create a new notebook.
3. Switch the hardware accelerator to GPU:
   - Go to **Runtime** $\to$ **Change runtime type**.
   - Select **T4 GPU** (or A100/V100 if available) and click **Save**.

---

### Step 2: Paste and Run the 1-Click Code Cell

Paste the following code into a single cell and click **Run** ▶️:

```python
# ==============================================================================
# 🎬 AUTO SHORTS GENERATOR (Smart 1-Click Runner with Dependency Check)
# ==============================================================================

import os
import sys
import subprocess
from IPython.display import display, HTML
from base64 import b64encode

# ------------------------------------------------------------------------------
# ⚙️ CONFIGURATION
# ------------------------------------------------------------------------------
STORY_PROMPT = "A lonely old watchmaker finds an antique pocket watch on his doorstep with an engraving from his childhood. When he winds it up, memories flood back. He discovers it was restored and returned by the apprentice he secretly mentored twenty years ago, who is now a master horologist."
USE_LOCAL_MODELS = True   # True = Local 7B LLM + SDXL-Turbo on GPU (No Tokens Needed)

# ------------------------------------------------------------------------------
# 📦 STEP 1: CLONE OR UPDATE REPOSITORY
# ------------------------------------------------------------------------------
REPO_NAME = "Automatic-Video-Generator"
if not os.path.exists(REPO_NAME):
    print("📥 Cloning repository...")
    !git clone https://github.com/NikhilReddy1414/Automatic-Video-Generator.git {REPO_NAME}
    %cd {REPO_NAME}
else:
    %cd {REPO_NAME}
    !git pull

# ------------------------------------------------------------------------------
# 🔍 STEP 2: SMART DEPENDENCY CHECK (Skips if already installed)
# ------------------------------------------------------------------------------
from src.utils.dependency_manager import DependencyManager
DependencyManager.ensure_environment(auto_install=True)

# ------------------------------------------------------------------------------
# 🚀 STEP 3: RUN PIPELINE
# ------------------------------------------------------------------------------
print("="*70)
print("🚀 RUNNING VIDEO GENERATION PIPELINE")
print("="*70 + "\n")

cmd = ["python", "-m", "src.main", "--prompt", STORY_PROMPT]
if USE_LOCAL_MODELS:
    cmd.append("--local-models")

process = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1
)

for line in process.stdout:
    print(line, end="")

process.wait()

# ------------------------------------------------------------------------------
# 🎥 STEP 4: PREVIEW & DOWNLOAD
# ------------------------------------------------------------------------------
output_file = "output/final_short_video.mp4"
if os.path.exists(output_file):
    video_bytes = open(output_file, 'rb').read()
    video_b64 = b64encode(video_bytes).decode()
    display(HTML(f"""
    <div style="text-align: center; margin-top: 20px;">
        <h3 style="color: #4CAF50; font-family: sans-serif;">✅ Your Shorts Video is Ready!</h3>
        <video width="320" height="568" controls autoplay loop style="border-radius: 12px; box-shadow: 0px 4px 15px rgba(0,0,0,0.3);">
            <source src="data:video/mp4;base64,{video_b64}" type="video/mp4">
        </video>
        <br><br>
        <a href="data:video/mp4;base64,{video_b64}" download="final_shorts.mp4" 
           style="background-color: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 6px; font-family: sans-serif; font-weight: bold;">
           ⬇️ Download Final MP4
        </a>
    </div>
    """))
```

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
│   │   ├── tts.py                # Edge-TTS voice synthesis (+12% pacing)
│   │   └── mixer.py              # Background music ducking & mixing
│   ├── vision/
│   │   ├── __init__.py
│   │   ├── local_image_gen.py    # Local Diffusers / SDXL-Turbo generator
│   │   ├── validator.py          # SSIM image similarity checker
│   │   ├── formatter.py          # Full-bleed 9:16 vertical canvas formatter
│   │   ├── prompt_builder.py     # Pixar style-anchored visual prompts
│   │   └── image_generator.py    # Image generation engine
│   ├── video/
│   │   ├── __init__.py
│   │   ├── animator.py           # Ken Burns zoom motion
│   │   └── renderer.py           # Parallel video segment compiler
│   ├── subtitles/
│   │   ├── __init__.py
│   │   ├── transcriber.py        # Whisper speech-to-text
│   │   └── srt_generator.py      # Uppercase dynamic SRT & safe-zone burner
│   ├── uploader/
│   │   ├── __init__.py
│   │   └── youtube.py            # YouTube Data API v3 uploader & scheduler
│   └── utils/
│       ├── __init__.py
│       ├── logger.py             # Structured logging
│       ├── dependency_manager.py # Smart dependency scanner & installer
│       ├── validator.py          # Input validator
│       ├── gdrive.py             # Cloud storage helper
│       └── telegram.py           # Telegram notification bot
├── colab_1click_runner.ipynb     # 1-Click Google Colab Interactive Form
├── run_colab.sh                  # Colab/Linux runner bash script
├── examples/
│   └── sample_story.json         # Example scene breakdown fixture
├── .env.example                  # Environment configuration template
├── .gitignore                    # Production gitignore rules
└── requirements.txt              # Pinned dependencies
```

---

## 📄 License
This project is licensed under the MIT License.
