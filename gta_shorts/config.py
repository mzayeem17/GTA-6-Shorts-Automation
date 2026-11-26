import os
from datetime import datetime

class Config:
    # Video Specifications
    WIDTH = 1080
    HEIGHT = 1920
    FPS = 60
    VIDEO_CRF = 17
    PRESET = "slow"
    PIX_FMT = "yuv420p"

    # Audio Specifications
    AUDIO_SAMPLE_RATE = 44100
    AUDIO_BITRATE = "192k"
    DEFAULT_VOICE_EN = "en-US-ChristopherNeural"
    DEFAULT_VOICE_HI = "hi-IN-MadhurNeural"
    BGM_VOLUME = 0.18  # ~ -22dB ducking under voiceover
    VOX_VOLUME = 1.20

    # Subtitle Specifications (Kinetic ASS)
    FONT_NAME = "Impact"
    FONT_SIZE = 84
    FONT_COLOR_WHITE = "&H00FFFFFF&"
    FONT_COLOR_GOLD = "&H002BFFFC&"  # ASS BGR hex: R=FC, G=FF, B=2B
    FONT_OUTLINE_COLOR = "&H00000000&"
    FONT_OUTLINE_WIDTH = 6.0
    FONT_SHADOW_DEPTH = 2.5
    SUBTITLE_MARGIN_V = 360

    # Directories
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    DISCARD_DIR = os.path.join(BASE_DIR, "discard")
    
    @classmethod
    def get_dated_output_dir(cls):
        date_str = datetime.now().strftime("%Y-%m-%d")
        out_dir = os.path.join(cls.BASE_DIR, "outputs", date_str)
        os.makedirs(out_dir, exist_ok=True)
        return out_dir
