---
name: gta-shorts-automation
description: Automated engine for creating viral 9:16 vertical shorts and reels from GTA 6 gameplay footage. Use when generating, editing, or automating high-retention gaming discovery guides, secret weapon unlocks, and mission walkthroughs.
---

# GTA 6 Shorts & Reels Automation Skill

This skill provides autonomous agents with the tools and guidelines to generate high-retention vertical (9:16) video shorts and Instagram reels from GTA 6 gameplay footage.

## The 7 Core Pillars of 0.1% Viral Shorts

1. **Extreme High-Utility Value Hook (0–3s)**: Never start with generic shouting or slow introductions. Start immediately with high-value curiosity (e.g., "$10,000 cash and a secret weapon before Mission 1").
2. **100% Full-Screen 9:16 Vertical Immersion**: Zero split-screen facecam overlays that consume 40% of the screen. Keep the viewer immersed in edge-to-edge 60FPS gameplay.
3. **Rapid Pacing (Scene Changes Every 2.5–4.5s)**: Transition between distinct visual angles (Map Zoom -> Vehicle Travel -> Secret Switch -> Clue / Easter Egg -> Safe Unlock -> Reward).
4. **Studio Neural Voiceover**: Use authoritative, clear neural narration (`en-US-ChristopherNeural` or `hi-IN-MadhurNeural`).
5. **Ducked Tension Audio Bed**: Layer a low-volume ambient tension drone / heartbeat (-22 dB) under the voiceover to sustain psychological momentum.
6. **Word-Level Kinetic Captions**: Impact or Montserrat font (84pt), solid 6px black outline, with the active spoken word highlighted in bright gold (`&H002BFFFC&`).
7. **The Golden Duration Window (38–48s)**: Maximizes algorithmic watch-time and repeat completions.

## How to Run the Pipeline

Execute the pipeline using the modular CLI:

```bash
python -m gta_shorts \
  --script "path/to/script.txt" \
  --cuts "path/to/cuts.json" \
  --out "gta6_secret_vault.mp4" \
  --lang en
```

### Cuts Definition Schema (`cuts.json`)
```json
[
  {"src": "raw_footage.mp4", "ss": 7.0, "dur": 3.5},
  {"src": "raw_footage.mp4", "ss": 18.0, "dur": 5.0}
]
```

## Output Conventions
- All master videos are stored in `outputs/YYYY-MM-DD/`.
- All intermediate temporary render files are placed in `discard/`.
- Each video deliverable includes a companion `.json` metadata file containing title, description, and hashtags.
