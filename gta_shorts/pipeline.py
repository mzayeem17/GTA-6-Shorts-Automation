import os, time
from .config import Config
from .audio import generate_voiceover, generate_procedural_tension_bed, mix_voiceover_and_bgm
from .transcription import extract_word_timestamps
from .subtitles import build_kinetic_subtitles
from .compositor import render_cut, concatenate_cuts, render_final_master

def run_short_pipeline(
    script_text: str,
    cuts_plan: list,
    output_filename: str,
    voice: str = None,
    language: str = "en",
    seo_metadata: dict = None
) -> str:
    """
    Runs the end-to-end viral short generation pipeline.
    """
    os.makedirs(Config.DISCARD_DIR, exist_ok=True)
    out_dir = Config.get_dated_output_dir()
    final_output_path = os.path.join(out_dir, output_filename)

    if voice is None:
        voice = Config.DEFAULT_VOICE_HI if language.lower() in ["hi", "hinglish"] else Config.DEFAULT_VOICE_EN

    print(f"[1/6] 🎙️ Generating studio voiceover ({voice})...")
    voice_path = os.path.join(Config.DISCARD_DIR, "voiceover.mp3")
    generate_voiceover(script_text, voice=voice, output_path=voice_path)

    print("[2/6] 🧠 Transcribing word-level timestamps with Faster-Whisper...")
    words_data = extract_word_timestamps(voice_path)
    total_audio_duration = words_data[-1]["end"] if words_data else 40.0

    print("[3/6] 🎵 Synthesizing procedural tension sound bed and mixing audio...")
    tension_path = os.path.join(Config.DISCARD_DIR, "tension_bed.wav")
    generate_procedural_tension_bed(total_audio_duration, output_path=tension_path)

    master_audio_path = os.path.join(Config.DISCARD_DIR, "master_audio.m4a")
    mix_voiceover_and_bgm(voice_path, tension_path, master_audio_path, total_audio_duration)

    print("[4/6] ✍️ Building kinetic ASS subtitles (Impact 84pt, Gold Active Pop)...")
    subtitles_path = os.path.join(Config.DISCARD_DIR, "kinetic_subtitles.ass")
    build_kinetic_subtitles(words_data, subtitles_path)

    print(f"[5/6] 🎬 Rendering {len(cuts_plan)} dynamic 9:16 cuts and assembling timeline...")
    rendered_cuts = []
    for i, cut in enumerate(cuts_plan):
        cut_out = os.path.join(Config.DISCARD_DIR, f"cut_{i+1:02d}.mp4")
        render_cut(cut["src"], cut["ss"], cut["dur"], cut_out)
        rendered_cuts.append(cut_out)

    visual_timeline_path = os.path.join(Config.DISCARD_DIR, "visual_timeline.mp4")
    concatenate_cuts(rendered_cuts, visual_timeline_path)

    print(f"[6/6] 🚀 Burning subtitles and rendering final master ({Config.WIDTH}x{Config.HEIGHT} @ {Config.FPS}fps)...")
    render_final_master(
        visual_timeline_path=visual_timeline_path,
        master_audio_path=master_audio_path,
        subtitles_ass_path=subtitles_path,
        output_mp4_path=final_output_path,
        seo_metadata=seo_metadata
    )

    print(f"\n✅ Master video created successfully:\n-> {final_output_path}")
    return final_output_path
