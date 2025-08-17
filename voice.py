# voice.py - Simplified voice handling with 10 predefined voice models
import speech_recognition as sr
import pyttsx3
import threading
import os
from config import DEFAULT_VOICE_RATE, DEFAULT_VOICE_VOLUME

class VoiceHandler:
    def __init__(self):
        self.recognizer = None
        self.microphone = None
        self.tts_engine = None
        self.audio_available = False
        self.current_voice_index = 0  # Default voice

        # Predefined 10 voice models
        self.voice_models = [
            {"id": 0, "name": "Default System Voice", "type": "system", "gender": "Neutral", "language": "en"},
            {"id": 1, "name": "English Female Voice", "type": "system", "gender": "Female", "language": "en"},
            {"id": 2, "name": "English Male Voice", "type": "system", "gender": "Male", "language": "en"},
            {"id": 3, "name": "Neural Voice AI", "type": "enhanced", "gender": "Neutral", "language": "en"},
            {"id": 4, "name": "Professional Female", "type": "enhanced", "gender": "Female", "language": "en"},
            {"id": 5, "name": "Professional Male", "type": "enhanced", "gender": "Male", "language": "en"},
            {"id": 6, "name": "Natural Voice", "type": "natural", "gender": "Neutral", "language": "en"},
            {"id": 7, "name": "Expressive Female", "type": "natural", "gender": "Female", "language": "en"},
            {"id": 8, "name": "Deep Male Voice", "type": "natural", "gender": "Male", "language": "en"},
            {"id": 9, "name": "Multilingual Voice", "type": "multilingual", "gender": "Neutral", "language": "multi"}
        ]

        # Initialize components
        self._init_speech_recognition()
        self._init_text_to_speech()

    def _init_speech_recognition(self):
        """Initialize speech recognition with error handling"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()

            print("🎤 Calibrating microphone...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

            self.audio_available = True
            print("✅ Speech recognition ready")

        except Exception as e:
            print(f"⚠️ Speech recognition error: {e}")
            self.audio_available = False

    def _init_text_to_speech(self):
        """Initialize text-to-speech with error handling"""
        try:
            os.environ['ALSA_PCM_CARD'] = '0'
            os.environ['ALSA_PCM_DEVICE'] = '0'

            self.tts_engine = pyttsx3.init()
            self._setup_tts()
            print("✅ Text-to-speech ready")

        except Exception as e:
            print(f"⚠️ Text-to-speech error: {e}")
            self.tts_engine = None

    def _setup_tts(self):
        """Configure text-to-speech engine"""
        if not self.tts_engine:
            return

        try:
            self.tts_engine.setProperty('rate', DEFAULT_VOICE_RATE)
            self.tts_engine.setProperty('volume', DEFAULT_VOICE_VOLUME)
        except Exception as e:
            print(f"TTS setup warning: {e}")

    def speech_to_text(self, timeout=5, phrase_time_limit=10):
        """Convert speech to text"""
        if not self.audio_available or not self.recognizer or not self.microphone:
            print("❌ Speech recognition not available")
            return None

        try:
            with self.microphone as source:
                print("🎤 Listening...")

                # Listen for audio with timeout
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

                print("🔄 Processing speech...")

                # Convert speech to text using Google Speech Recognition
                text = self.recognizer.recognize_google(audio)
                print(f"📝 Heard: {text}")
                return text.strip()

        except sr.WaitTimeoutError:
            print("⏰ No speech detected")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Speech service error: {e}")
            return None
        except Exception as e:
            print(f"❌ Speech error: {e}")
            return None

    def _system_text_to_speech(self, text: str, voice_model=None):
        """Use system TTS as fallback"""
        if not self.tts_engine:
            print("❌ System TTS not available")
            return

        try:
            # Configure voice based on model if provided
            if voice_model:
                system_voices = self.tts_engine.getProperty('voices') or []
                if system_voices:
                    if voice_model["gender"] == "Female":
                        for voice in system_voices:
                            if "female" in getattr(voice, 'name', '').lower():
                                self.tts_engine.setProperty('voice', voice.id)
                                break
                    elif voice_model["gender"] == "Male":
                        for voice in system_voices:
                            if "male" in getattr(voice, 'name', '').lower():
                                self.tts_engine.setProperty('voice', voice.id)
                                break

            self.tts_engine.say(text)
            self.tts_engine.runAndWait()

        except Exception as e:
            print(f"❌ System TTS error: {e}")

    def text_to_speech(self, text, voice_index=None):
        """Convert text to speech using selected voice model"""
        if not text or not text.strip():
            return

        if not self.tts_engine:
            print("❌ Text-to-speech not available")
            return

        # Use specified voice or current voice
        active_voice_index = voice_index if voice_index is not None else self.current_voice_index
        voice_model = self.voice_models[active_voice_index]

        try:
            # Get system voices and try to match with our voice model
            system_voices = self.tts_engine.getProperty('voices') or []

            if system_voices:
                # Smart voice selection based on voice model type
                selected_voice = None

                if voice_model["gender"] == "Female":
                    # Try to find female voice
                    for voice in system_voices:
                        if "female" in getattr(voice, 'name', '').lower():
                            selected_voice = voice
                            break
                elif voice_model["gender"] == "Male":
                    # Try to find male voice
                    for voice in system_voices:
                        if "male" in getattr(voice, 'name', '').lower():
                            selected_voice = voice
                            break

                # Fallback to available voices
                if not selected_voice and system_voices:
                    voice_idx = active_voice_index % len(system_voices)
                    selected_voice = system_voices[voice_idx]

                if selected_voice:
                    self.tts_engine.setProperty('voice', selected_voice.id)

            # Adjust speech properties based on voice model type
            if voice_model["type"] == "enhanced":
                self.tts_engine.setProperty('rate', DEFAULT_VOICE_RATE + 10)
            elif voice_model["type"] == "natural":
                self.tts_engine.setProperty('rate', DEFAULT_VOICE_RATE - 10)
            elif voice_model["name"] == "Deep Male Voice":
                self.tts_engine.setProperty('rate', DEFAULT_VOICE_RATE - 20)
            else:
                self.tts_engine.setProperty('rate', DEFAULT_VOICE_RATE)

            print(f"🔊 Using: {voice_model['name']}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()

        except Exception as e:
            print(f"❌ TTS error: {e}")

    def list_voices(self):
        """List the 10 available voice models"""
        print("\n🎵 Available Voice Models:")
        print("=" * 60)

        for voice in self.voice_models:
            status = "🔊 ACTIVE" if voice["id"] == self.current_voice_index else "     "
            print(f"{status} {voice['id']}: {voice['name']}")
            print(f"      Type: {voice['type'].title()} | Gender: {voice['gender']} | Language: {voice['language']}")
            print("-" * 60)

        print(f"\n📍 Currently using: Voice {self.current_voice_index} - {self.voice_models[self.current_voice_index]['name']}")

    def set_voice(self, voice_index: int) -> bool:
        """Set the active voice model"""
        if 0 <= voice_index <= 9:
            self.current_voice_index = voice_index
            voice_model = self.voice_models[voice_index]
            print(f"✅ Voice set to: {voice_model['name']} ({voice_model['gender']}, {voice_model['type']})")
            return True
        else:
            print("❌ Invalid voice number. Please choose 0-9.")
            return False

    def test_voice(self, voice_index: int, test_text: str = None):
        """Test a specific voice model"""
        if not (0 <= voice_index <= 9):
            print("❌ Invalid voice number. Please choose 0-9.")
            return

        if not test_text:
            test_text = f"Hello, this is voice model {voice_index}, {self.voice_models[voice_index]['name']}"

        voice_model = self.voice_models[voice_index]
        print(f"🎵 Testing: {voice_model['name']}")

        # Temporarily set voice for testing
        old_voice = self.current_voice_index
        self.current_voice_index = voice_index
        self.text_to_speech(test_text)
        self.current_voice_index = old_voice

    def get_current_voice(self):
        """Get current voice model information"""
        return self.voice_models[self.current_voice_index]

    def test_microphone(self):
        """Test microphone functionality"""
        if not self.audio_available:
            print("❌ Microphone not available")
            return False

        try:
            with self.microphone as source:
                print("🎤 Testing microphone... Say something!")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                text = self.recognizer.recognize_google(audio)
                print(f"✅ Microphone working! You said: '{text}'")
                return True
        except Exception as e:
            print(f"❌ Microphone test failed: {e}")
            return False

    def is_audio_available(self):
        """Check if audio functionality is available"""
        return self.audio_available and self.tts_engine is not None

