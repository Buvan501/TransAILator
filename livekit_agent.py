# livekit_agent.py - LiveKit agent for real-time translation
import asyncio
import logging
from typing import Annotated
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import openai, silero
from livekit import rtc
import livekit.agents.stt as stt
import livekit.agents.tts as tts
from translator import Translator
from config import SOURCE_LANGUAGE, TARGET_LANGUAGE, OPENAI_API_KEY

logger = logging.getLogger("translation-agent")

class TranslationAgent:
    def __init__(self):
        self.translator = Translator()

        # Initialize STT (Speech-to-Text)
        if OPENAI_API_KEY:
            self.stt_engine = openai.STT()
        else:
            # Fallback to default STT
            self.stt_engine = None

        # Initialize TTS (Text-to-Speech)
        self.tts_engine = silero.TTS()

    async def create_assistant(self) -> VoiceAssistant:
        """Create a voice assistant with translation capabilities"""

        # Define the translation function
        @llm.ai_callable()
        def translate_text(
            text: Annotated[str, llm.TypeInfo(description="Text to translate")]
        ) -> str:
            """Translate text from source to target language"""
            try:
                translated = self.translator.translate(text, SOURCE_LANGUAGE, TARGET_LANGUAGE)
                return translated
            except Exception as e:
                logger.error(f"Translation error: {e}")
                return f"Translation failed: {e}"

        # Simple LLM for processing translation requests
        translation_llm = llm.LLM.with_groq(
            model="llama3-8b-8192",
            api_key="",  # Will use environment variable
        ) if OPENAI_API_KEY else None

        # Create voice assistant
        assistant = VoiceAssistant(
            vad=silero.VAD.load(),  # Voice Activity Detection
            stt=self.stt_engine or silero.STT(),
            llm=translation_llm,
            tts=self.tts_engine,
            fnc_ctx=llm.FunctionContext(),
        )

        # Add translation function
        assistant.fnc_ctx.ai_callable(translate_text)

        return assistant

async def entrypoint(ctx: JobContext):
    """Main entry point for the LiveKit agent"""
    logger.info("Starting TransAILator agent")

    # Wait for participant to join
    await ctx.wait_for_participant()

    # Create translation agent
    translation_agent = TranslationAgent()
    assistant = await translation_agent.create_assistant()

    # Start the voice assistant
    assistant.start(ctx.room)

    # Handle participant events
    @ctx.room.on("participant_connected")
    def on_participant_connected(participant: rtc.RemoteParticipant):
        logger.info(f"Participant {participant.identity} connected")

    @ctx.room.on("participant_disconnected")
    def on_participant_disconnected(participant: rtc.RemoteParticipant):
        logger.info(f"Participant {participant.identity} disconnected")

    # Keep the agent running
    await asyncio.sleep(1)
    logger.info("TransAILator agent started successfully")

if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            agent_name="TransAILator-Agent",
        )
    )
