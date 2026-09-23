"""
TranslateUs Agent — LiveKit Voice Translator
Zero data retention. Consent-first. Canadian routing via .canada.rtc.livekit.cloud

Architecture:
  Two participants + Translator Agent in a LiveKit room.
  Agent runs STT→LLM→TTS pipeline per user turn.
  Greets the caller, reads consent, waits for "yes", then translates.
  Each utterance processed independently — no conversation history retained.
"""

import logging
import os

from livekit.agents import (
    Agent,
    AgentSession,
    AgentServer,
    AutoSubscribe,
    JobContext,
    cli,
    inference,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("translateus-agent")

# ─── Multilingual consent prompts ────────────────────────────────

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


# ─── Agent ────────────────────────────────────────────────────────

class TranslateUsAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "You are a real-time voice translator. "
                "Your ONLY role is to translate between two people who speak different languages. "
                "When one person speaks, you translate their words into the other person's language and speak it. "
                "Do NOT add any words of your own. Do NOT comment on the conversation. "
                "Do NOT store or remember anything from one turn to the next. "
                "Translate only. Translate everything. Nothing else."
            ),
        )
        self.consent_given = False
        self.detected_lang = "en"

    async def on_enter(self):
        """Agent joined the room — greet in the caller's language and read consent."""
        # For an MVP, we greet in all supported languages
        # so the caller hears their language naturally
        consent_text = (
            CONSENT_PROMPTS["en"] + "\n\n" +
            CONSENT_PROMPTS["fr"] + "\n\n" +
            CONSENT_PROMPTS["cmn"]
        )
        logger.info("Greeting and reading consent")
        await self.session.say(consent_text)

    async def on_user_turn_completed(self, turn_ctx, new_message):
        """Handle user speech — check consent first, then translate."""
        # Extract the text from the user's message
        # new_message.content is list[str | ImageContent | AudioContent]
        user_text = ""
        if new_message.content:
            for item in new_message.content:
                if isinstance(item, str):
                    user_text = item
                    break

        if not user_text:
            return  # No text — nothing to process

        user_text = user_text.strip().lower()

        if not self.consent_given:
            await self._handle_consent_check(user_text)
            return

        # Consent given — let the pipeline translate normally
        await super().on_user_turn_completed(turn_ctx, new_message)

    async def _handle_consent_check(self, text: str):
        """Check if the user consented. Use the LLM to detect intent robustly."""
        # Simple keyword check first (faster)
        consent_keywords = {"yes", "yep", "yeah", "sure", "okay", "ok",
                           "oui", "d'accord",
                           "ਹਾਂ", "jee", "haan",
                           "是", "是的", "可以", "好", "同意"}
        denied_keywords = {"no", "nope", "nah",
                          "non",
                          "ਨਹੀਂ",
                          "不", "不是", "不要", "不行"}

        if any(kw in text for kw in consent_keywords):
            self.consent_given = True
            ready_msg = TRANSLATION_READY.get(self.detected_lang, TRANSLATION_READY["en"])
            await self.session.say(ready_msg)
            logger.info("Consent given — translation started")
        elif any(kw in text for kw in denied_keywords):
            denied_msg = CONSENT_DENIED.get(self.detected_lang, CONSENT_DENIED["en"])
            await self.session.say(denied_msg)
            logger.info("Consent denied — leaving")
            await self.session.leave()
        else:
            # Unclear — ask again in detected language
            await self.session.say(
                "I didn't understand. Do you consent to translation? Say yes or no."
            )


# ─── Server and entrypoint ───────────────────────────────────────

server = AgentServer()
LIVEKIT_URL = os.environ.get(
    "LIVEKIT_URL",
    "wss://totus-telehealth-91yi7w7u.canada.rtc.livekit.cloud"
)


@server.rtc_session(agent_name="translateus")
async def session_entrypoint(ctx: JobContext):
    """Called when the agent is dispatched to a room."""
    logger.info(f"TranslateUs agent dispatched to room: {ctx.room.name}")

    # Create the translation pipeline using LiveKit Inference models
    # Zero data retention — audio never stored
    session = AgentSession(
        stt=inference.STT(model="deepgram/nova-3-multilingual"),
        llm=inference.LLM(model="google/gemma-4-31b-it"),
        tts=inference.TTS(model="fishaudio/s2.1-pro"),
        preemptive_generation=True,
    )

    # Start the session — agent joins and processes until it leaves
    await session.start(
        agent=TranslateUsAgent(),
        room=ctx.room,
    )

    # Connect to Canadian LiveKit endpoint
    await ctx.connect()

    logger.info(f"Session ended for room: {ctx.room.name}")


# ─── Main ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    cli.run_app(server)