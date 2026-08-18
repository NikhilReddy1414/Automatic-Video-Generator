#!/usr/bin/env bash
# ==============================================================================
# 🚀 1-Click Execution Script for Google Colab / Linux GPU Environments
# ==============================================================================

set -e

echo "=== 1. Updating system and installing FFmpeg ==="
apt-get update -qq && apt-get install -y ffmpeg -qq

echo "=== 2. Installing Python Requirements ==="
pip install -q -r requirements.txt

echo "=== 3. Running Auto Shorts Pipeline ==="
# Default: runs with cloud LLM/image fallback, or pass --local-models for local 7B & SDXL Turbo
python -m src.main "$@"
