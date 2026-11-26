# CLAUDE.md — GTA 6 Shorts Automation Guidelines

Welcome Claude! This file outlines key architectural decisions, development practices, and CLI commands for this project.

## Project Summary
This repository automates the generation of high-retention 9:16 vertical shorts and reels from GTA 6 gameplay footage. It supersamples 4K 60FPS gameplay into 1080x1920 mobile format, mixes neural narration with ducked procedural suspense music, and renders kinetic word-synced ASS captions.

## Quick Commands
- Run Demo: `python -m gta_shorts --demo`
- Run Pipeline: `python -m gta_shorts --script "path/to/script.txt" --cuts "path/to/cuts.json" --out "video.mp4"`
- Install Dependencies: `pip install -r requirements.txt`
- Run Tests: `pytest tests/`

## Key Architecture & Code Conventions
- `gta_shorts/config.py`: Central configuration for video resolution (1080x1920 @ 60fps), audio ducking levels, and subtitle styling.
- `gta_shorts/audio.py`: Edge-TTS neural voiceover generator and procedural tension bed synthesizer.
- `gta_shorts/subtitles.py`: ASS kinetic subtitle generator that highlights the active spoken word in gold.
- `gta_shorts/compositor.py`: FFmpeg 7.0 assembly, 9:16 cropping, and subtitle burning.
- `gta_shorts/pipeline.py`: Orchestrator for the 6-stage video rendering pipeline.

## File Organization Rules
1. Final videos MUST be stored in `outputs/YYYY-MM-DD/`.
2. Temporary and intermediate render files MUST be written to `discard/` and never committed.
3. Every final video must have a companion `.json` sidecar for SEO metadata.
