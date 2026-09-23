"""
TranslateUs Agent — LiveKit Pipeline Translator
Zero data retention. Consent-first. Canadian routing via .canada.rtc.livekit.cloud

Architecture:
  Two participants (caller A, caller B) + Translator Agent in a LiveKit room.
  Agent runs 2-way STT→LLM→TTS: hears A → speaks B translation, hears B → speaks A translation.
  Agent greets in A's language, reads consent, waits for "yes", then translates.
  Nothing is stored. Each utterance is processed independently (no conversation history).
"""

import logging
import os
from dotenv import load_dotenv

from livekit.agents import (
    Agent,
    AgentSession,
    AutoSubscribe,
    JobContext,
    JobProcess,
    cli,
    inference,
)

load_dotenv()

logger = logging.getLogger("translateus-agent")
logger.setLevel(logging.INFO)

# ─── Consent prompts in each supported language ──────────────────────

CONSENT_PROMPTS = {
    "en": (
        "Hello. This is TranslateUs by Totus Life Services. "
        "This conversation is being translated in real time. "
        "Nothing said here is recorded or stored anywhere. "
        "Do you consent to use translation for this conversation? Say yes or no."
    ),
    "fr": (
        "Bonjour. Ici TranslateUs de Totus Life Services. "
        "Cette conversation est traduite en temps réel. "
        "Rien de ce qui est dit n'est enregistré ni stocké. "
        "Consentez-vous à utiliser la traduction pour cette conversation ? Dites oui ou non."
    ),
    "pa": (
        "ਸਤ ਸ੍ਰੀ ਅਕਾਲ। ਇਹ Totus Life Services ਦਾ TranslateUs ਹੈ। "
        "ਇਹ ਗੱਲਬਾਤ ਰੀਅਲ-ਟਾਈਮ ਵਿੱਚ ਅਨੁਵਾਦ ਕੀਤੀ ਜਾ ਰਹੀ ਹੈ। "
        "ਇੱਥੇ ਕੁਝ ਵੀ ਰਿਕਾਰਡ ਜਾਂ ਸਟੋਰ ਨਹੀਂ ਕੀਤਾ ਜਾਂਦਾ। "
        "ਕੀ ਤੁਸੀਂ ਇਸ ਗੱਲਬਾਤ ਲਈ ਅਨੁਵਾਦ ਦੀ ਵਰਤੋਂ ਕਰਨ ਦੀ ਸਹਿਮਤੀ ਦਿੰਦੇ ਹੋ? ਹਾਂ ਜਾਂ ਨਹੀਂ ਕਹੋ।"
    ),
    "yue": (
        "你好。這是Totus Life Services的TranslateUs。"
        "這個對話正在實時翻譯。"
        "這裡說的任何內容都不會被記錄或存儲。"
        "您是否同意為此對話使用翻譯？請說是或否。"
    ),
    "cmn": (
        "你好。这是Totus Life Services的TranslateUs。"
        "这个对话正在实时翻译。"
        "这里说的任何内容都不会被记录或存储。"
        "您是否同意为此对话使用翻译？请说是或否。"
    ),
}

CONSENT_YES_KEYWORDS = {
    "en": {"yes", "yep", "yeah", "sure", "okay", "ok", "i do"},
    "fr": {"oui", "d'accord", "ok", "okay", "bien sûr"},
    "pa": {"ਹਾਂ", "jee", "haan", "ok"},
    "yue": {"是", "yes", "可以", "好"},
    "cmn": {"是", "是的", "可以", "好", "同意"},
}

TRANSLATION_READY = {
    "en": "Translating now.",
    "fr": "Traduction en cours.",
    "pa": "ਅਨੁਵਾਦ ਜਾਰੀ ਹੈ।",
    "yue": "正在翻譯。",
    "cmn": "正在翻译。",
}

CONSENT_DENIED = {
    "en": "Understood. Goodbye.",
    "fr": "Compris. Au revoir.",
    "pa": "ਸਮਝ ਗਏ। ਅਲਵਿਦਾ।",
    "yue": "明白了。再見。",
    "cmn": "明白了。再见。",
}


# ─── Agent class ─────────────────────────────────────────────────────

class TranslateUsAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "You are a real-time voice translator between two people who speak different languages. "
                "Your ONLY job is to translate. "
                "When person A speaks, you translate to person B's language and speak it. "
                "When person B speaks, you translate to person A's language and speak it. "
                "Do NOT add any words of your own. Do NOT comment on the conversation. "
                "Do NOT store or remember anything from one turn to the next. "
                "Translate only, nothing else."
            ),
            # Use LiveKit Inference models — zero data retention, no API keys needed
            stt=inference.STT(model="deepgram/nova-3-multilingual"),
            llm=inference.LLM(model="google/gemma-4-31b-it"),
            tts=inference.TTS(model="fishaudio/s2.1-pro"),
        )
        self.consent_given = False
        self.detected_lang = "en"

    async def on_enter(self):
        """Called when the agent first joins the room. Read consent."""
        # Detect the caller's language from their first spoken words
        # Deepgram auto-detects; we use a simple heuristic:
        # the first utterance's language code from STT
        # For now, default to English — the LLM handles detection dynamically
        lang = self.detected_lang or "en"
        consent_text = CONSENT_PROMPTS.get(lang, CONSENT_PROMPTS["en"])
        logger.info(f"Greeting in language: {lang}")
        await self.session.say(consent_text)

    async def on_user_message(self, message):
        """Handle user speech — check for consent first."""
        if not self.consent_given:
            # Check if this is a consent response
            text = message.text.strip().lower() if hasattr(message, 'text') else str(message).strip().lower()
            # Use LLM to detect consent intent (more robust than keyword matching)
            consent_check = await self.session.llm.infer(
                f"Did the user just consent to translation? "
                f"The user said: '{text}'. "
                f"Answer only 'yes' or 'no'."
            )
            if "yes" in consent_check.lower()[:10]:
                self.consent_given = True
                ready_msg = TRANSLATION_READY.get(self.detected_lang, TRANSLATION_READY["en"])
                await self.session.say(ready_msg)
                logger.info("Consent given — translation started")
            else:
                denied_msg = CONSENT_DENIED.get(self.detected_lang, CONSENT_DENIED["en"])
                await self.session.say(denied_msg)
                logger.info("Consent denied — leaving room")
                await self.session.leave()
            return

        # Consent given — pass to the pipeline for normal translation
        await super().on_user_message(message)


# ─── Entry point ─────────────────────────────────────────────────────

async def entrypoint(job: JobContext):
    """Called when a room is created and the agent should join."""
    logger.info(f"Starting TranslateUs agent in room: {job.room.name}")

    # Connect to LiveKit with Canada region
    await job.connect(
        url=os.environ.get(
            "LIVEKIT_URL",
            "wss://totus-telehealth-91yi7w7u.canada.rtc.livekit.cloud"
        ),
        token=os.environ.get("LIVEKIT_AGENT_TOKEN"),
    )

    # Create the session with the agent
    session = AgentSession(
        room=job.room,
        agent=TranslateUsAgent(),
        auto_subscribe=AutoSubscribe.AUDIO_ONLY,  # We only need audio for translation
    )

    # Start the session — this blocks until the agent leaves
    await session.start()

    logger.info(f"Session ended for room: {job.room.name}")
    # Room will auto-destroy (empty_timeout on LiveKit Cloud)


# ─── CLI runner ──────────────────────────────────────────────────────

if __name__ == "__main__":
    cli.run_app(
        entrypoint_fnc=entrypoint,
    )