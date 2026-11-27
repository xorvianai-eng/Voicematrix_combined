"""Local stub for emergentintegrations.llm.openai.
Uses real OpenAI if OPENAI_API_KEY is set; returns empty bytes otherwise.
"""
import os
import logging

logger = logging.getLogger(__name__)


class OpenAITextToSpeech:
    def __init__(self, api_key):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")

    async def generate_speech(self, text, model="tts-1", voice="nova"):
        if not self.api_key or self.api_key == "sk_test_emergent":
            logger.warning(f"[TTS STUB] No OpenAI key - returning empty audio ({len(text)} chars)")
            return b""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            resp = client.audio.speech.create(model=model, voice=voice, input=text)
            return resp.content
        except Exception as e:
            logger.error(f"[TTS] failed: {e}")
            return b""
