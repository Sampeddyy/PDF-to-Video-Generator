# config.py (in root folder)
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get API Keys with defaults
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "")
FREESOUND_API_KEY = os.getenv("FREESOUND_API_KEY", "")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")

# Optional settings with defaults
VIDEO_QUERY = os.getenv("VIDEO_QUERY", "people")
MUSIC_MOOD = os.getenv("MUSIC_MOOD", "uplifting")
MIN_VIDEO_DURATION = int(os.getenv("MIN_VIDEO_DURATION", "15"))
BGM_VOLUME = float(os.getenv("BGM_VOLUME", "0.3"))
TTS_PROVIDER = os.getenv("TTS_PROVIDER", "gtts")
VOICE_GENDER = os.getenv("VOICE_GENDER", "female")

# Print debug info (optional)
if __name__ == "__main__":
    print("Configuration loaded:")
    print(f"PIXABAY_API_KEY: {'✓ Set' if PIXABAY_API_KEY else '✗ Missing'}")
    print(f"FREESOUND_API_KEY: {'✓ Set' if FREESOUND_API_KEY else '✗ Missing'}")