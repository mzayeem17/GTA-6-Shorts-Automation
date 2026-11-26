# AGENTS.md — AI Agent Operating Instructions

This file guides AI agents (Codex, Cursor, Copilot, Windsurf, Gemini) operating on this repository.

## Capabilities & Tool Expectations
- **Environment**: Python 3.10+ with FFmpeg 7.0 installed on the system PATH.
- **Entrypoint**: `python -m gta_shorts [options]`
- **Subtitles**: Subtitles are generated as `.ass` (Advanced SubStation Alpha) with custom inline styling tags (`\c&H002BFFFC&`, `\fscx112`, `\t`) and burned into the video via FFmpeg's `ass=` filter.

## Workflow Execution Steps
When instructed to create a short:
1. Formulate a 38–45 second script with an immediate hook (0–3s).
2. Segment source footage into 5–9 cuts (each 2.5–5s long).
3. Generate cuts JSON definition.
4. Execute `python -m gta_shorts --script script.txt --cuts cuts.json --out output.mp4`.
5. Check `outputs/YYYY-MM-DD/output.mp4` with `ffprobe` to verify streams, resolution, and audio.

## Do Not Modify
- Do not commit files inside `discard/` or `outputs/`.
- Do not remove audio ducking (-22 dB), as it keeps voiceover distinct and crisp over background music.
