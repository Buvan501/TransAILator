# config.py - Configuration settings for TransAILator
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Language settings
SOURCE_LANGUAGE = "en"  # English
TARGET_LANGUAGE = "es"  # Spanish

# Voice settings
DEFAULT_VOICE_RATE = 150
DEFAULT_VOICE_VOLUME = 0.9

# LiveKit settings for real-time voice processing
LIVEKIT_URL = os.getenv("LIVEKIT_URL", "wss://translator.livekit.cloud")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY", "")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET", "")

# OpenAI settings for enhanced speech recognition (optional)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# LiveKit Agent settings
AGENT_NAME = "TransAILator-Agent"
ROOM_NAME_PREFIX = "translation-room"

# Supported languages
SUPPORTED_LANGUAGES = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
    "ja": "Japanese",
    "ko": "Korean",
    "zh": "Chinese"
}
