"""TranslateUs Agent — Direct STT/LLM with your API keys, TTS via LiveKit Inference."""
import logging, os
from livekit.agents import Agent, AgentSession, AgentServer, AutoSubscribe, JobContext, cli, inference
from livekit.plugins import deepgram, openai

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger("translateus")

server = AgentServer()
DG_KEY = os.environ.get("DEEPGRAM_API_KEY", "")
OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "")


@server.rtc_session(agent_name="translateus")
async def entrypoint(ctx: JobContext):
    logger.info(f"=== Dispatched to room: {ctx.room.name} ===")
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info("=== Connected to room ===")
    await ctx.room.local_participant.set_attributes({"lk.agent.state": "listening"})

    # Use your own API keys instead of LiveKit managed inference
    stt = deepgram.STT(model="nova-3-multilingual", api_key=DG_KEY) if DG_KEY else inference.STT("deepgram/nova-3:multi")
    llm = openai.LLM(model="gpt-4o-mini", api_key=OPENAI_KEY) if OPENAI_KEY else inference.LLM("openai/gpt-4o-mini")
    tts = inference.TTS("cartesia/sonic-3")  # TTS still via LiveKit Cloud

    session = AgentSession(stt=stt, llm=llm, tts=tts)

    agent = Agent(
        instructions="You are a real-time voice translator. "
        "Your ONLY job is to translate between languages. "
        "Detect the language being spoken, translate each sentence "
        "into English, and respond ONLY with the translation. "
        "Never add your own words or commentary."
    )

    await session.start(agent=agent, room=ctx.room)
    logger.info("=== Saying greeting ===")
    await session.say("TranslateUs. I will translate for you. What language do you speak?")


if __name__ == "__main__":
    cli.run_app(server)