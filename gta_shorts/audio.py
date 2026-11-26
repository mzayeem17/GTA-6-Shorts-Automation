import os, subprocess, asyncio, wave, numpy as np
import edge_tts
from .config import Config

async def generate_voiceover_async(text: str, voice: str, output_path: str, rate: str = "+6%"):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(output_path)
    return output_path

def generate_voiceover(text: str, voice: str = Config.DEFAULT_VOICE_EN, output_path: str = None) -> str:
    if output_path is None:
        output_path = os.path.join(Config.DISCARD_DIR, "voiceover.mp3")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    asyncio.run(generate_voiceover_async(text, voice, output_path))
    return output_path

def generate_procedural_tension_bed(duration_seconds: float, output_path: str = None) -> str:
    """
    Synthesizes a royalty-free cinematic tension sound bed:
    - 55Hz sub-bass dark rumble
    - 75 BPM cinematic heartbeat pulses
    - Eerie high harmonic shimmer
    """
    if output_path is None:
        output_path = os.path.join(Config.DISCARD_DIR, "tension_bed.wav")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    sr = Config.AUDIO_SAMPLE_RATE
    t = np.linspace(0, duration_seconds + 1.0, int(sr * (duration_seconds + 1.0)), False)

    # 1. Sub-bass drone (55Hz / 110Hz harmonic)
    drone = 0.35 * np.sin(2 * np.pi * 55 * t) + 0.15 * np.sin(2 * np.pi * 110 * t)

    # 2. Heartbeat pulse at 75 BPM (every 0.8s)
    pulse_period = 0.8
    t_mod = t % pulse_period
    pulse_envelope = np.exp(-t_mod * 8.0) * (t_mod < 0.4)
    kick = 0.5 * np.sin(2 * np.pi * (60 - 30 * t_mod) * t) * pulse_envelope

    # 3. High eerie tension shimmer with slow LFO
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t)
    shimmer = 0.08 * np.sin(2 * np.pi * 329.63 * t) * lfo

    music = drone + kick + shimmer
    max_val = np.max(np.abs(music))
    if max_val > 0:
        music = (music / max_val) * 0.35

    audio_int16 = (music * 32767).astype(np.int16)
    with wave.open(output_path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sr)
        f.writeframes(audio_int16.tobytes())

    return output_path

def mix_voiceover_and_bgm(voice_path: str, bgm_path: str, output_path: str, duration: float) -> str:
    """
    Mixes voiceover with ducked tension BGM and smooth outro fade.
    """
    fade_start = max(0.0, duration - 1.5)
    filter_complex = (
        f"[1:a]volume={Config.BGM_VOLUME},afade=t=out:st={fade_start}:d=1.5[bgm];"
        f"[0:a]volume={Config.VOX_VOLUME}[vox];"
        f"[vox][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", voice_path,
        "-i", bgm_path,
        "-filter_complex", filter_complex,
        "-map", "[aout]",
        "-c:a", "aac",
        "-b:a", Config.AUDIO_BITRATE,
        output_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_path
