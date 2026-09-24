"""TranslateUs Agent — Real-time voice translation. Zero data retention."""
import logging
from livekit.agents import Agent, AgentSession, AgentServer, AutoSubscribe, JobContext, cli, inference

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger("translateus")

server = AgentServer()

@server.rtc_session(agent_name="translateus")
async def entrypoint(ctx: JobContext):
    logger.info(f"=== Dispatched to room: {ctx.room.name} ===")
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info("=== Connected to room ===")
    await ctx.room.local_participant.set_attributes({"lk.agent.state": "listening"})

    session = AgentSession(
        stt=inference.STT("deepgram/nova-3:multi"),
        llm=inference.LLM("openai/gpt-4o-mini"),
        tts=inference.TTS("cartesia/sonic-3"),
    )

    agent = Agent(
        instructions="You are a real-time voice translator. "
        "Your ONLY job is to translate between languages. "
        "Detect the language being spoken, translate each sentence "
        "into English, and respond ONLY with the translation. "
        "Never add your own words or commentary."
    )

    await session.start(agent=agent, room=ctx.room)
    await session.generate_reply(
        instructions="Greet the caller: 'TranslateUs. I will translate for you. What language do you speak?'"
    )

if __name__ == "__main__":
    cli.run_app(server)