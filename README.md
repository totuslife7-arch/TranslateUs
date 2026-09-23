# TranslateUs by Totus Life Services

**Real-time voice translation. Nothing is stored.**

A pay-per-session, privacy-first, real-time voice translation service. Two people who speak different languages can have a natural conversation — the agent translates live. Consent-first, zero data retention, Canadian routing.

## Product

- **Web app:** translateus.totuslife.org
- **Pricing:** $3.99 (15 min) / $6.99 (30 min)
- **Languages (initial):** English, French, Punjabi, Cantonese, Mandarin
- **Privacy:** Zero data retention, no accounts, consent-first, Canadian servers

## Architecture

```
web/          → Static HTML (index.html, session.html, proof.html)
agent/        → Python LiveKit translator agent (translateus_agent.py)
stripe/       → Stripe webhook → LiveKit room creation
fly-agent.toml → Fly config for agent
fly-web.toml  → Fly config for web frontend
```

## Deploy

```bash
# Agent
fly launch --config fly-agent.toml --copy-config --no-deploy
fly secrets set LIVEKIT_API_KEY=... LIVEKIT_API_SECRET=... --config fly-agent.toml
fly deploy --config fly-agent.toml

# Web
fly launch --config fly-web.toml --copy-config --no-deploy
fly deploy --config fly-web.toml

# Domain (Cloudflare)
CNAME translateus  totus-translateus-web.fly.dev
fly certs add translateus.totuslife.org
```

## Privacy

- Every utterance is processed independently and immediately discarded
- AI models: zero data retention (LiveKit Inference)
- Audio: never stored
- Transcripts: never stored
- Sessions auto-destroy after 60 seconds empty

## License

Proprietary — Totus Life Services Inc.