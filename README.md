# 🎮 GTA 6 Shorts & Reels Automation

> **Automated engine for generating viral 9:16 vertical shorts and Instagram reels from GTA 6 and open-world gameplay.**  
> Built for creators, developers, and AI agents (**Antigravity**, **Claude Code**, **Codex**, **Cursor**).

---

## 🌟 Why This Exists

Most automated gaming shorts fail because they rely on low-retention formats: split-screens with webcam yelling and static clips.

This repository implements the **0.1% Viral Retention Architecture** observed across top gaming discovery channels:

| Dimension | ❌ Typical Boring Automation | ✅ This Pipeline (Viral Standard) |
| :--- | :--- | :--- |
| **Topic** | Random stream shouting | **High-utility secrets, $10K cash locations, weapon unlocks** |
| **Framing** | Split-screen (facecam eats 40% of screen) | **100% Edge-to-Edge Full-Screen 9:16 Immersion** |
| **Pacing** | 15–20s without a cut | **Rapid dynamic angle shifts every 2.5–4.5 seconds** |
| **Voiceover** | Distorted stream audio | **Studio Neural Narration** (`en-US-ChristopherNeural` / `hi-IN-MadhurNeural`) |
| **Audio Bed** | Raw game noise | **Procedural sub-bass tension heartbeat** ducked at **-22 dB** |
| **Subtitles** | Unsynced plain text blocks | **Kinetic Word-Level Pop** (Impact 84pt, Gold active-word pulse, 6px black border) |
| **Duration** | Random length | **38–46 seconds** (Golden algorithmic watch-time window) |

---

## 🚀 Quickstart (Zero to Short in 3 Minutes)

### 1. Prerequisites
- **Python 3.10+**
- **FFmpeg 7.0+** (with `libass` support for burned subtitles)
  ```bash
  # macOS (Homebrew)
  brew install ffmpeg

  # Ubuntu / Debian
  sudo apt update && sudo apt install -y ffmpeg
  ```

### 2. Clone & Install
```bash
git clone https://github.com/your-username/gta6-shorts-automation.git
cd gta6-shorts-automation
pip install -r requirements.txt
```

### 3. Generate a Short
Create a short using your script and gameplay footage:
```bash
python -m gta_shorts \
  --script "scripts/secret_vault.txt" \
  --cuts "scripts/cuts.json" \
  --out "gta6_secret_money_vault.mp4" \
  --lang en
```

Your rendered video and companion SEO metadata will be ready in `outputs/YYYY-MM-DD/`!

---

## 🤖 Use in Your Favorite AI Agent

This repository is built from the ground up to be operated natively by AI coding agents:

### 1. Google Antigravity
This repository is packaged as an official Antigravity Plugin!
- **Plugin Manifest**: `plugin.json`
- **Native Skill**: `skills/gta-shorts-automation/SKILL.md`
- **Prompt**: *"Create a 40-second GTA 6 secret money vault short from this footage."*

### 2. Claude Code
Native project configuration included in [`CLAUDE.md`](./CLAUDE.md). Claude will automatically follow output naming conventions, audio ducking standards, and execution commands.

### 3. OpenAI Codex / Cursor / Windsurf
Operating guidelines included in [`AGENTS.md`](./AGENTS.md) and [`.cursorrules`](./.cursorrules).

---

## 🎬 How It Works (Pipeline Architecture)

```mermaid
flowchart TD
    A["Raw Gameplay Footage (4K 60FPS)"] --> B["Smart Scene Slicing (2.5s-4.5s Cuts)"]
    C["Narration Script"] --> D["Edge-TTS Neural Voiceover"]
    D --> E["Faster-Whisper Word-Level Timestamps"]
    E --> F["Kinetic ASS Subtitle Generator"]
    D --> G["Procedural Tension Sound Bed (-22dB)"]
    G --> H["Master Audio Mix (AAC 192k)"]
    B --> I["9:16 Full-Screen Crop & 60fps Concat"]
    I & H & F --> J["FFmpeg Master Render (CRF 17, FastStart)"]
    J --> K["Dated Output (outputs/YYYY-MM-DD/)"]
    J --> L["Companion SEO Metadata JSON"]
```

---

## 🛠️ CLI Reference

```text
usage: python -m gta_shorts [-h] [--script SCRIPT] [--cuts CUTS] [--out OUT]
                            [--lang {en,hi,hinglish}] [--voice VOICE] [--demo]

Options:
  --script SCRIPT       Path to text file containing narration script, or inline string.
  --cuts CUTS           Path to JSON file containing cut list.
  --out OUT             Output filename inside outputs/YYYY-MM-DD/ (default: gta6_master_short.mp4).
  --lang {en,hi}        Narration language (default: en).
  --voice VOICE         Specific edge-tts voice override.
  --demo                Run a verification demo using sample footage.
```

### Cuts Definition Format (`cuts.json`)
```json
[
  {
    "src": "gameplay_footage.mp4",
    "ss": 7.0,
    "dur": 3.5
  },
  {
    "src": "gameplay_footage.mp4",
    "ss": 18.0,
    "dur": 5.0
  }
]
```

---

## 📁 Repository Structure

```text
gta6-shorts-automation/
├── gta_shorts/                # Core Python Engine
│   ├── __init__.py
│   ├── __main__.py            # python -m gta_shorts entrypoint
│   ├── cli.py                 # CLI argument parsing
│   ├── config.py              # Video & subtitle styling settings
│   ├── audio.py               # Neural TTS & procedural tension synthesizer
│   ├── transcription.py       # Faster-Whisper word timestamp extractor
│   ├── subtitles.py           # Kinetic ASS subtitle generator
│   ├── compositor.py          # 9:16 cropping & final master rendering
│   └── pipeline.py            # End-to-end pipeline coordinator
├── skills/                    # Antigravity native skill bundle
│   └── gta-shorts-automation/
│       └── SKILL.md
├── plugin.json                # Antigravity Plugin specification
├── CLAUDE.md                  # Claude Code integration instructions
├── AGENTS.md                  # Codex / Cursor / General AI agent instructions
├── .cursorrules               # Cursor editor configuration
├── .env.example               # Environment template (zero secrets)
├── requirements.txt           # Python dependencies
└── README.md                  # Documentation
```

---

## 🔒 Privacy & Safety Notice
- No personal user paths, credentials, tokens, or session cookies are committed to this repository.
- All temporary scratch files, raw video footage, and virtual environments are quarantined via `.gitignore`.

---

## 📄 License
MIT License. Free for personal, commercial, and creator use.
