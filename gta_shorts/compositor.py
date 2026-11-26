import os, subprocess, json
from .config import Config

def render_cut(source_path: str, start_time: float, duration: float, output_cut_path: str) -> str:
    """
    Renders an individual scene cut with 9:16 full-screen crop, 60fps supersampling.
    """
    filter_str = f"crop=1215:2160:(in_w-1215)/2:0,scale={Config.WIDTH}:{Config.HEIGHT},setsar=1,fps={Config.FPS}"
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start_time),
        "-i", source_path,
        "-t", str(duration),
        "-vf", filter_str,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-an",
        output_cut_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_cut_path

def concatenate_cuts(cut_paths: list, output_video_path: str) -> str:
    """
    Concatenates individual cuts into a seamless video timeline.
    """
    list_file = os.path.join(Config.DISCARD_DIR, "concat_list.txt")
    with open(list_file, "w") as f:
        for p in cut_paths:
            f.write(f"file '{os.path.abspath(p)}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        output_video_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_video_path

def render_final_master(
    visual_timeline_path: str,
    master_audio_path: str,
    subtitles_ass_path: str,
    output_mp4_path: str,
    seo_metadata: dict = None
) -> str:
    """
    Burns in kinetic subtitles, mixes master audio, and encodes production mp4.
    """
    cmd = [
        "ffmpeg", "-y",
        "-i", visual_timeline_path,
        "-i", master_audio_path,
        "-vf", f"ass={subtitles_ass_path}",
        "-c:v", "libx264",
        "-preset", Config.PRESET,
        "-crf", str(Config.VIDEO_CRF),
        "-pix_fmt", Config.PIX_FMT,
        "-c:a", "aac",
        "-b:a", Config.AUDIO_BITRATE,
        "-shortest",
        "-movflags", "+faststart",
        output_mp4_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if seo_metadata:
        json_path = os.path.splitext(output_mp4_path)[0] + ".json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(seo_metadata, f, indent=2)

    return output_mp4_path
