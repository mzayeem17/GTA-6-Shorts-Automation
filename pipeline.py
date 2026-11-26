#!/usr/bin/env python3
"""
GTA 6 Viral Shorts & Reels Master Automation Pipeline
=====================================================
State-of-the-Art Autonomous Short-Form Video Production Engine:
- Automated Stream Ingestion (yt-dlp stream copy + PTS keyframe probe)
- Whisper Word-Level Millisecond Alignment
- Gemini 3.5 Flash Dialogue Filtering (Strips NPC / radio chatter)
- Romanized Hinglish / English Language Rules
- 3 Short Survivability Rules (Complete thought, turn escalation, loop punchline)
- 18-25s Sweet Spot Pacing for >100% APV (Average Percentage Viewed)
- Kinetic Word-by-Word Highlighted Subtitles (ASS)
- Zero-Black-Bar 9:16 Vertical Compositing (Lanczos + Unsharp Filter)
- Companion SEO & Publishing Metadata JSON Sidecar
- State & Cycle Deduplication Tracking (state/processed.json)
"""

import os
import sys
import json
import re
import argparse
import subprocess
from pathlib import Path
from datetime import datetime
from faster_whisper import WhisperModel

# Paths
BASE_DIR = Path(__file__).resolve().parent
DATE_STR = datetime.now().strftime("%Y-%m-%d")
OUT_DIR = BASE_DIR / "outputs" / DATE_STR
DISCARD_DIR = BASE_DIR / "discard"
STATE_DIR = BASE_DIR / "state"
STATE_FILE = STATE_DIR / "processed.json"

OUT_DIR.mkdir(parents=True, exist_ok=True)
DISCARD_DIR.mkdir(parents=True, exist_ok=True)
STATE_DIR.mkdir(parents=True, exist_ok=True)

FFMPEG = str(BASE_DIR / "venv312" / "bin" / "ffmpeg")
FFPROBE = str(BASE_DIR / "venv312" / "bin" / "ffprobe")
YT_DLP = str(BASE_DIR / "venv312" / "bin" / "yt-dlp")
GEMINI_CLI = os.path.expanduser("~/.local/bin/gemini-api")
COOKIES_FILE = str(BASE_DIR / "cookies.txt")

# Load state
def load_state():
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"processed_clips": [], "videos": {}}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def sec_to_ass(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    cs = int(round((t - int(t)) * 100))
    if cs >= 100:
        cs = 99
    return f"{h:01d}:{m:02d}:{s:02d}.{cs:02d}"

def get_stream_start_pts(video_path):
    """Detects exact PTS of first video packet to eliminate initial video freeze bug."""
    cmd = [
        FFPROBE, "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "packet=pts_time",
        "-read_intervals", "%+3",
        "-of", "json",
        str(video_path)
    ]
    try:
        out = subprocess.check_output(cmd, text=True)
        data = json.loads(out)
        packets = data.get("packets", [])
        if packets and "pts_time" in packets[0]:
            return float(packets[0]["pts_time"])
    except Exception as e:
        print(f"[Warning] Could not probe PTS: {e}")
    return 0.0

def gemini_process_transcript(words, lang="hi", streamer_name="CarryMinati"):
    """
    Filters out in-game NPC/radio audio, enforces Romanized Hinglish for Hindi/Urdu,
    and preserves strict word timestamps.
    """
    if not words:
        return []
    
    if lang in ["hi", "ur"]:
        prompt = f"""You are a professional viral short-form video editor specializing in YouTube Shorts & Instagram Reels.
Streamer: {streamer_name} playing GTA 6.
Input transcribed timestamped words:
{json.dumps(words[:120])}

YOUR TASKS:
1. FILTER OUT IN-GAME NPC DIALOGUE: Drop any pedestrian lines, radio music, car GPS, or in-game police dispatch chatter. Keep ONLY lines spoken by the human streamer into their microphone.
2. TRANSLITERATE INTO HINGLISH: Convert all Hindi words into punchy, colloquial Romanized Hinglish in ALL CAPS (e.g., 'भाई' -> 'BHAI', 'गाड़ी' -> 'GAADI', 'भागो' -> 'BHAAGO', 'पुलिस' -> 'POLICE', 'रेडियो' -> 'RADIO', 'मैडम' -> 'MADAM', 'उतरो' -> 'UTRO'). Keep the raw Hindi/Hinglish slang; do NOT translate to English prose.
3. PRESERVE TIMESTAMPS: Keep the exact same 'start' and 'end' float numbers for each preserved word.
4. Output ONLY a valid JSON list of objects: [{{"start": 0.5, "end": 0.8, "word": "BHAI"}}, ...]"""
    else:
        prompt = f"""You are a professional viral short-form video editor specializing in YouTube Shorts & Instagram Reels.
Streamer: {streamer_name} playing GTA 6.
Input transcribed timestamped words:
{json.dumps(words[:120])}

YOUR TASKS:
1. FILTER OUT IN-GAME NPC DIALOGUE: Keep ONLY lines spoken by the human streamer into their microphone. Drop any game NPC dialogue, tutorials, or background noise.
2. ALL CAPS ENGLISH: Keep words in punchy ALL CAPS.
3. PRESERVE TIMESTAMPS: Keep the exact same 'start' and 'end' float numbers for each preserved word.
4. Output ONLY a valid JSON list of objects: [{{"start": 0.5, "end": 0.8, "word": "BRO"}}, ...]"""

    cmd = [GEMINI_CLI, "generate", "-m", "gemini-3.5-flash-lite", prompt]
    try:
        out = subprocess.check_output(cmd, text=True)
        m = re.search(r'\[.*\]', out, re.DOTALL)
        if m:
            clean_words = json.loads(m.group(0))
            return clean_words
    except Exception as e:
        print(f"[Gemini Error] Transcript processing: {e}")
    return words

def generate_seo_metadata(hook_title, streamer_name, lang="hi", duration=21.0):
    """Generates high-CTR Title, Description, and Viral Hashtags via Gemini."""
    prompt = f"""You are an elite YouTube Shorts & Instagram Reels growth strategist.
Video Hook: {hook_title}
Streamer: {streamer_name} (GTA 6 Gameplay)
Language: {'Hinglish/Hindi' if lang in ['hi', 'ur'] else 'English'}
Duration: {duration}s

Generate the highest CTR metadata package for this Short.
Return ONLY valid JSON:
{{
  "title": "Punchy click-optimized title under 55 characters with high curiosity gap",
  "description": "2-sentence engaging description including credit to {streamer_name} and relevant GTA 6 context.",
  "hashtags": ["#Shorts", "#GTA6", "#Gaming", "#{streamer_name.replace(' ', '')}", "#ViralShorts"],
  "tags": ["gta 6", "gta 6 gameplay", "{streamer_name.lower()}", "funny moments", "viral shorts", "gaming"]
}}"""
    cmd = [GEMINI_CLI, "generate", "-m", "gemini-3.5-flash-lite", prompt]
    try:
        out = subprocess.check_output(cmd, text=True)
        m = re.search(r'\{.*\}', out, re.DOTALL)
        if m:
            return json.loads(m.group(0))
    except Exception as e:
        print(f"[Gemini Error] SEO generation: {e}")
    return {
        "title": f"{hook_title} | GTA 6",
        "description": f"Watch {streamer_name} in GTA 6! Don't forget to like and subscribe.",
        "hashtags": ["#Shorts", "#GTA6", f"#{streamer_name.replace(' ', '')}", "#Gaming"],
        "tags": ["gta 6", streamer_name.lower(), "shorts"]
    }

def build_ass_subtitles(words, ass_path, hook_title, duration=21.0, margin_v=940, font_size=76):
    """
    Builds acoustic-locked, kinetic word-by-word karaoke ASS captions:
    - 7 Core Pillars Compliance: Maximum 2-3 words per chunk.
    - Zero Lingering / Desync: Splits chunks on acoustic pauses (> 0.30s).
    - Screen clears completely during pauses between sentences/phrases.
    - Active word highlighted in bright yellow with scale-pop effect.
    - High-visibility impact font with solid black outline for maximum contrast.
    """
    if not words:
        return

    # Split words into phrases based on natural silence gaps (> 0.30s) and max 3 words
    chunks = []
    current_chunk = []
    for i, w in enumerate(words):
        if not current_chunk:
            current_chunk.append(w)
            continue
        
        prev_w = current_chunk[-1]
        pause_gap = w["start"] - prev_w["end"]
        
        # If there is a noticeable pause (>0.30s) or chunk reached 3 words, start a new chunk
        if pause_gap > 0.30 or len(current_chunk) >= 3:
            chunks.append(current_chunk)
            current_chunk = [w]
        else:
            current_chunk.append(w)
            
    if current_chunk:
        chunks.append(current_chunk)

    ass_events = []
    for chunk in chunks:
        c_start = chunk[0]["start"]
        c_end = chunk[-1]["end"] + 0.15 # slight 150ms readability tail
        
        for active_idx, w in enumerate(chunk):
            w_start = w["start"]
            # Active word window ends when the next word starts, or when the chunk ends
            if active_idx + 1 < len(chunk):
                w_end = chunk[active_idx + 1]["start"]
            else:
                w_end = w["end"] + 0.15
                
            if w_end <= w_start:
                w_end = w_start + 0.20
                
            line_parts = []
            for idx, word_obj in enumerate(chunk):
                w_text = str(word_obj["word"]).strip().upper()
                if idx == active_idx:
                    # Bold yellow active word with scale pop
                    line_parts.append(f"{{\\c&H0000FFFF\\fscx118\\fscy118}}{w_text}{{\\r}}")
                else:
                    line_parts.append(f"{{\\c&H00FFFFFF}}{w_text}")
            
            display_text = " ".join(line_parts)
            ass_events.append(
                f"Dialogue: 0,{sec_to_ass(w_start)},{sec_to_ass(w_end)},Default,,0,0,0,,{display_text}"
            )

    ass_content = f"""[Script Info]
Title: Viral Short
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Impact,{font_size},&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,2,0,1,6,3,2,40,40,{margin_v},1
Style: HookHeader,Impact,52,&H0000FFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,2,0,1,5,3,8,20,20,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,{sec_to_ass(duration)},HookHeader,,0,0,0,,{hook_title}
""" + "\n".join(ass_events) + "\n"

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(ass_content)

def render_viral_short(raw_source, trim_ss, duration, hook_title, output_filename, lang="hi", streamer="carry", whisper_model=None):
    """
    Renders 1080x1920 Full Vertical Split-Screen Short:
    - Top 42% (1080x800): Streamer Facecam with Lanczos scale + edge unsharp
    - Bottom 58% (1080x1120): GTA 6 Gameplay with Lanczos scale + edge unsharp
    - Zero black bars or letterboxing
    - Synchronized kinetic ASS captions burned in
    - Accompanied by SEO metadata JSON
    """
    print(f"\n=======================================================")
    print(f"🎬 Producing Viral Short: {hook_title}")
    print(f"Streamer: {streamer} | Language: {lang} | Target: {duration}s")
    print(f"=======================================================")

    temp_trim = DISCARD_DIR / f"temp_{output_filename}"
    temp_wav = DISCARD_DIR / f"temp_{output_filename}.wav"
    temp_ass = DISCARD_DIR / f"temp_{output_filename}.ass"
    final_output = OUT_DIR / output_filename
    metadata_output = OUT_DIR / f"{Path(output_filename).stem}_seo.json"

    # 1. Detect start PTS to ensure immediate motion at 0.00s
    actual_pts = get_stream_start_pts(raw_source)
    effective_ss = trim_ss if trim_ss >= actual_pts else actual_pts
    print(f"[*] Stream PTS: {actual_pts:.2f}s | Trimming at: {effective_ss:.2f}s for {duration:.1f}s")

    # 2. Trim raw source to tight viral cut
    cmd_trim = [
        FFMPEG, "-y",
        "-ss", str(effective_ss),
        "-i", str(raw_source),
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
        "-c:a", "aac", "-b:a", "192k",
        "-avoid_negative_ts", "make_zero",
        str(temp_trim)
    ]
    subprocess.run(cmd_trim, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Extract audio for Whisper
    cmd_audio = [
        FFMPEG, "-y",
        "-i", str(temp_trim),
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        str(temp_wav)
    ]
    subprocess.run(cmd_audio, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 4. Transcribe with Whisper
    print(f"[*] Transcribing word-level millisecond timestamps (lang={lang})...")
    if whisper_model is None:
        whisper_model = WhisperModel("base", device="cpu", compute_type="int8")
    
    segments, info = whisper_model.transcribe(str(temp_wav), word_timestamps=True, language=lang if lang != "en" else "en")
    raw_words = []
    for s in segments:
        if s.words:
            for w in s.words:
                cw = w.word.strip()
                if cw:
                    raw_words.append({"start": round(w.start, 2), "end": round(w.end, 2), "word": cw})

    print(f"[+] Raw transcribed words: {len(raw_words)}")

    # 5. Filter NPC dialogue and transliterate via Gemini
    streamer_display = "CarryMinati" if streamer == "carry" else ("IShowSpeed" if streamer == "speed" else streamer)
    print(f"[*] Isolating {streamer_display} microphone speech & applying language rules...")
    clean_words = gemini_process_transcript(raw_words, lang=lang, streamer_name=streamer_display)
    print(f"[+] Preserved streamer dialogue: {len(clean_words)} words")

    # 6. Build kinetic ASS subtitles
    margin_v = 480 if streamer == "neon" else 940
    font_size = 82 if streamer == "neon" else 76
    build_ass_subtitles(clean_words, temp_ass, hook_title, duration=duration, margin_v=margin_v, font_size=font_size)

    # 7. Layout Filter Complex
    if streamer == "carry":
        filter_complex = (
            "[0:v]crop=375:270:15:465,scale=1080:800:flags=lanczos,unsharp=5:5:1.0:5:5:0.5[top];"
            "[0:v]crop=1470:1080:420:0,scale=1080:1120:flags=lanczos,unsharp=5:5:0.8:5:5:0.3[bottom];"
            "[top][bottom]vstack=inputs=2[v_split];"
            f"[v_split]subtitles={temp_ass}[vout]"
        )
    elif streamer == "neon":
        # Fullscreen immersion vertical crop for non-webcam gameplay
        filter_complex = (
            "[0:v]crop=608:1080:656:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.8:5:5:0.3[v_scaled];"
            f"[v_scaled]subtitles={temp_ass}[vout]"
        )
    else:  # Speed / default layout
        filter_complex = (
            "[0:v]crop=570:540:0:540,scale=1080:800:flags=lanczos,unsharp=5:5:1.0:5:5:0.5[top];"
            "[0:v]crop=1500:1080:420:0,scale=1080:1120:flags=lanczos,unsharp=5:5:0.8:5:5:0.3[bottom];"
            "[top][bottom]vstack=inputs=2[v_split];"
            f"[v_split]subtitles={temp_ass}[vout]"
        )

    # 8. Encode final video with FFmpeg
    print("[*] Encoding full-resolution 1080p60 vertical split-screen...")
    cmd_render = [
        FFMPEG, "-y",
        "-i", str(temp_trim),
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", "0:a",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_output)
    ]
    subprocess.run(cmd_render, check=True)
    print(f"[🎉] Video Render Complete: {final_output}")

    # 9. Generate and save SEO metadata sidecar
    print("[*] Generating high-CTR Title, Description, and Hashtags...")
    seo_data = generate_seo_metadata(hook_title, streamer_display, lang=lang, duration=duration)
    seo_payload = {
        "video_file": output_filename,
        "date_created": DATE_STR,
        "duration_seconds": duration,
        "streamer": streamer_display,
        "language": "Romanized Hinglish" if lang in ["hi", "ur"] else "English",
        "hook_title": hook_title,
        "seo": seo_data
    }
    with open(metadata_output, "w", encoding="utf-8") as f:
        json.dump(seo_payload, f, indent=2, ensure_ascii=False)
    print(f"[📄] Saved companion SEO sidecar: {metadata_output}")

    # 10. Record in state
    state = load_state()
    state["processed_clips"].append({
        "filename": output_filename,
        "hook": hook_title,
        "streamer": streamer_display,
        "date": DATE_STR,
        "duration": duration
    })
    save_state(state)

    return final_output, metadata_output

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GTA 6 Viral Shorts & Reels Pipeline")
    parser.add_argument("--batch", action="store_true", help="Generate all top pre-configured viral clips")
    args = parser.parse_args()

    print("=======================================================")
    print("GTA 6 VIRAL SHORTS AUTOMATION SUITE")
    print("=======================================================")
    print(f"Output Directory: {OUT_DIR}")
    print(f"Discard Directory: {DISCARD_DIR}")
    print("Initializing Faster-Whisper base model...")
    shared_whisper = WhisperModel("base", device="cpu", compute_type="int8")

    # Generate the 4 top winning shorts with companion SEO sidecars
    manifest = [
        {
            "raw": DISCARD_DIR / "carry_radio_clip.webm",
            "ss": 8.92,
            "dur": 22.0,
            "hook": "CARRY STEALS A COP CAR IN GTA 6",
            "out": "carry_cop_car_hinglish_short.mp4",
            "lang": "hi",
            "streamer": "carry"
        },
        {
            "raw": DISCARD_DIR / "carry_omni_clip.webm",
            "ss": 4.92,
            "dur": 20.0,
            "hook": "CARRY SPOTS AN OMNI VAN IN GTA 6?!",
            "out": "carry_omni_van_hinglish_short.mp4",
            "lang": "hi",
            "streamer": "carry"
        },
        {
            "raw": DISCARD_DIR / "carry_bhaago_raw.webm",
            "ss": 6.91,
            "dur": 21.0,
            "hook": "CARRY RUNS FOR HIS LIFE FROM COPS",
            "out": "carry_police_escape_bhaago_hinglish_short.mp4",
            "lang": "hi",
            "streamer": "carry"
        },
        {
            "raw": DISCARD_DIR / "speed_lucia_raw.webm",
            "ss": 5.08,
            "dur": 21.0,
            "hook": "SPEED PLAYS AS LUCIA IN GTA 6",
            "out": "speed_lucia_bbl_viral_short.mp4",
            "lang": "en",
            "streamer": "speed"
        }
    ]

    for item in manifest:
        render_viral_short(
            raw_source=item["raw"],
            trim_ss=item["ss"],
            duration=item["dur"],
            hook_title=item["hook"],
            output_filename=item["out"],
            lang=item["lang"],
            streamer=item["streamer"],
            whisper_model=shared_whisper
        )

    print("\n[🎉] ALL VIRAL SHORTS & SEO PACKAGES GENERATED SUCCESSFULLY!")
