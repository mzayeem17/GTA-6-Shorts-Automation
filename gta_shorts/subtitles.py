import re
from .config import Config

def format_ass_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def build_kinetic_subtitles(words_data: list, output_ass_path: str) -> str:
    """
    Builds word-level kinetic ASS subtitles:
    - Merges split currency and punctuation ($10,000)
    - Groups into 2-4 word phrases
    - Pop effect on the active spoken word with gold color & 12% scale
    """
    raw_words = []
    for w in words_data:
        word_txt = w["word"].strip()
        if word_txt:
            raw_words.append({
                "word": word_txt,
                "start": float(w["start"]),
                "end": float(w["end"])
            })

    # Clean & merge artifacts
    cleaned = []
    i = 0
    while i < len(raw_words):
        item = raw_words[i]
        w = item["word"]
        # Merge $10 and ,000
        if w.startswith("$") and i + 1 < len(raw_words) and raw_words[i+1]["word"].startswith(","):
            next_w = raw_words[i+1]["word"]
            cleaned.append({
                "word": w + next_w,
                "start": item["start"],
                "end": raw_words[i+1]["end"]
            })
            i += 2
            continue
        # Merge trailing lone punctuation
        if w in [",", ".", "!", "?"] and cleaned:
            cleaned[-1]["word"] += w
            cleaned[-1]["end"] = item["end"]
            i += 1
            continue
        cleaned.append(item)
        i += 1

    # Group into 2-4 word rhythmic chunks
    chunks = []
    curr = []
    for w in cleaned:
        curr.append(w)
        has_punc = any(p in w["word"] for p in [".", "!", "?", ","])
        if len(curr) >= 3 or has_punc or (len(curr) >= 2 and (w["end"] - curr[0]["start"] > 1.1)):
            chunks.append(curr)
            curr = []
    if curr:
        chunks.append(curr)

    # ASS Header
    ass_header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {Config.WIDTH}
PlayResY: {Config.HEIGHT}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{Config.FONT_NAME},{Config.FONT_SIZE},{Config.FONT_COLOR_WHITE},&H0000FFFF,{Config.FONT_OUTLINE_COLOR},&H80000000,-1,0,0,0,100,100,2,0,1,{Config.FONT_OUTLINE_WIDTH},{Config.FONT_SHADOW_DEPTH},2,80,80,{Config.SUBTITLE_MARGIN_V},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    events = []
    for chunk in chunks:
        chunk_start = chunk[0]["start"]
        chunk_end = max(chunk[-1]["end"], chunk_start + 0.6)

        for i, active_w in enumerate(chunk):
            w_start = active_w["start"]
            w_end = active_w["end"]
            if i == len(chunk) - 1:
                w_end = chunk_end

            line_parts = []
            for j, w in enumerate(chunk):
                raw_word = re.sub(r"[^\w\$,\.\!\?]", "", w["word"]).upper()
                if j == i:
                    line_parts.append(f"{{\\c{Config.FONT_COLOR_GOLD}\\t(0,90,\\fscx112\\fscy112)}}{raw_word}{{\\rDefault}}")
                else:
                    line_parts.append(f"{{\\c{Config.FONT_COLOR_WHITE}}}{raw_word}{{\\rDefault}}")

            line_text = " ".join(line_parts)
            t_start = format_ass_time(w_start)
            t_end = format_ass_time(w_end)
            events.append(f"Dialogue: 0,{t_start},{t_end},Default,,0,0,0,,{line_text}")

    with open(output_ass_path, "w", encoding="utf-8") as f:
        f.write(ass_header + "\n".join(events) + "\n")

    return output_ass_path
