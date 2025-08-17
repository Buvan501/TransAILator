# translator.py - Translation functionality
from googletrans import Translator as GoogleTranslator
import requests
import time

class Translator:
    def __init__(self):
        self.translator = GoogleTranslator()

    def translate(self, text, source_lang="auto", target_lang="en"):
        """
        Translate text from source language to target language
        Returns only the translated text
        """
        try:
            # Clean the input text
            text = text.strip()
            if not text:
                return ""

            # Perform translation
            result = self.translator.translate(text, src=source_lang, dest=target_lang)
            return result.text

        except Exception as e:
            print(f"Translation error: {e}")
            # Fallback: return original text if translation fails
            return text

    def detect_language(self, text):
        """Detect the language of the input text"""
        try:
            detection = self.translator.detect(text)
            return detection.lang
        except Exception:
            return "unknown"

    def is_supported_language(self, lang_code):
        """Check if language is supported"""
        try:
            # Test translation to check if language is supported
            self.translator.translate("test", dest=lang_code)
            return True
        except Exception:
            return False
