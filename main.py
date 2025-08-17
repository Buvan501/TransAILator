# main.py - Simplified TransAILator with working TTS/STT
from config import SOURCE_LANGUAGE, TARGET_LANGUAGE, SUPPORTED_LANGUAGES

def main():
    try:
        from translator import Translator
        from voice import VoiceHandler

        translator = Translator()
        voice_handler = VoiceHandler()

        # Check audio availability
        audio_available = voice_handler.is_audio_available()

        if audio_available:
            print("🔊 Voice features available")
        else:
            print("⚠️ Audio features limited - text translation only")

        print("✅ TransAILator ready!")

    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("🔧 Run: pip install -r requirements.txt")
        return
    except Exception as e:
        print(f"❌ Initialization error: {e}")
        return

    while True:
        print(f"\n🌟 TransAILator ({SOURCE_LANGUAGE}→{TARGET_LANGUAGE})")
        print("1. Text translation")

        if audio_available:
            print("2. Voice translation (with TTS)")
            print("3. Voice settings")
            print("4. Exit")
            max_choice = 4
        else:
            print("2. Exit")
            max_choice = 2

        choice = input(f"\nSelect (1-{max_choice}): ").strip()

        if choice == "1":
            # Text translation with automatic TTS
            text = input(f"\nEnter text: ")
            if not text.strip():
                continue

            translated = translator.translate(text, SOURCE_LANGUAGE, TARGET_LANGUAGE)
            print(translated)  # Show the translation

            # Automatically speak the translation if TTS is available
            if audio_available:
                voice_handler.text_to_speech(translated)

        elif choice == "2" and audio_available:
            # Voice translation with automatic TTS
            print(f"\n🎤 Ready to listen...")
            input("Press Enter to start...")

            speech_text = voice_handler.speech_to_text()
            if speech_text:
                translated = translator.translate(speech_text, SOURCE_LANGUAGE, TARGET_LANGUAGE)
                print(translated)  # Show the translation

                # Automatically speak the translation
                voice_handler.text_to_speech(translated)
            else:
                print("❌ No speech detected")

        elif choice == "3" and audio_available:
            # Voice settings
            _show_voice_settings(voice_handler)

        elif choice == str(max_choice):
            print("👋 Goodbye!")
            break

        else:
            print(f"❌ Invalid option (1-{max_choice})")

def _show_voice_settings(voice_handler):
    """Show simplified voice settings menu with 10 voice models"""
    while True:
        print("\n🎵 Voice Settings")
        print("1. List all 10 voice models")
        print("2. Test a voice model")
        print("3. Set voice model")
        print("4. Test current voice")
        print("5. Back to main menu")

        sub_choice = input("Choose (1-5): ").strip()

        if sub_choice == "1":
            # List all 10 voice models
            voice_handler.list_voices()

        elif sub_choice == "2":
            # Test a specific voice model
            voice_handler.list_voices()
            try:
                voice_num = input("\nEnter voice number to test (0-9): ").strip()
                voice_index = int(voice_num)

                if 0 <= voice_index <= 9:
                    test_text = input("Enter test text (or press Enter for default): ").strip()
                    if not test_text:
                        voice_handler.test_voice(voice_index)
                    else:
                        voice_handler.test_voice(voice_index, test_text)
                else:
                    print("❌ Please enter a number between 0-9")
            except ValueError:
                print("❌ Please enter a valid number")

        elif sub_choice == "3":
            # Set active voice model
            voice_handler.list_voices()
            try:
                voice_num = input("\nEnter voice number to set as active (0-9): ").strip()
                voice_index = int(voice_num)

                if voice_handler.set_voice(voice_index):
                    # Test the newly set voice
                    current_voice = voice_handler.get_current_voice()
                    test_text = f"Voice successfully changed to {current_voice['name']}"
                    voice_handler.text_to_speech(test_text)
            except ValueError:
                print("❌ Please enter a valid number")

        elif sub_choice == "4":
            # Test current active voice
            current_voice = voice_handler.get_current_voice()
            print(f"\n🎵 Testing current voice: {current_voice['name']}")
            test_text = input("Enter test text (or press Enter for default): ").strip()

            if not test_text:
                test_text = f"This is the current active voice, {current_voice['name']}"

            voice_handler.text_to_speech(test_text)

        elif sub_choice == "5":
            # Back to main menu
            break

        else:
            print("❌ Invalid option. Please choose 1-5.")

if __name__ == "__main__":
    main()
