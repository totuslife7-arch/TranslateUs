# TranslateUs by Totus Life Services

**Real-time voice translation. Nothing is stored.**

A pay-as-you-go, privacy-first, real-time voice translation service. Two people who speak different languages can have a natural conversation — the agent translates live. **Consent-first, zero data retention, Canadian routing. Add time mid-call without disconnecting.**

## Product

- **Web app:** translateus.totuslife.org
- **Phone access:** Canadian DID call-in (SIM → Telnyx → LiveKit room)
- **Languages:** English, French, Punjabi, Cantonese, Mandarin
- **Privacy:** Zero data retention (ZDR), no accounts, consent-first, Canada servers

## Pricing

| Duration | Price | Best for |
|----------|-------|----------|
| 5 min    | $1.99 | Quick check-in |
| 10 min   | $2.99 | Brief conversation |
| 15 min   | $3.99 | Standard visit |
| 20 min   | $4.99 | Extended visit |
| 25 min   | $5.99 | Full session |
| 30 min   | $6.99 | Deep conversation |
| 45 min   | $9.99 | Comprehensive |
| 60 min   | $12.99 | Extended care |
| 120 min  | $24.99 | Full coverage |

**Mid-session extension:** When 60 seconds remain, a popup offers quick-buy options. Pay opens in a new tab — session stays live. Return to the session tab and the timer extends automatically.

| Add time | Price |
|----------|-------|
| +5 min   | $1.99 |
| +10 min  | $2.99 |
| +15 min  | $3.99 |
| +30 min  | $6.99 |

## Architecture

```
web/                  → Static HTML
  index.html          → Landing with all 9 pricing options
  session.html        → Room with countdown timer + extension popup modal
  confirmation.html   → Post-payment landing (redirects back to session, stores extension)
  proof.html          → "Session complete — nothing stored"

agent/                → Python LiveKit translator agent
  translateus_agent.py → AgentServer + rtc_session, consent-first, ZDR models
  requirements.txt
  Dockerfile

stripe/
  webhook.py          → Webhook server
    POST /               Stripe webhook (checkout.session.completed)
    POST /create-checkout  Creates dynamic Checkout Session (new or extension)
    GET  /session-status   Poll room extension status
    GET  /health

fly-agent.toml         → Fly config for agent (yyz)
fly-web.toml           → Fly config for static web (yyz)
```

## What's left to deploy (user steps)

1. **Stripe Dashboard** → Products → Create **9 products** (5/10/15/20/25/30/45/60/120 min) → Create Payment Links → paste URLs into `web/index.html`
2. **Telnyx** → Sign up (totuslifeservices@gmail.com) → Buy Canadian DID → Create SIP trunk → LiveKit
3. **SIM call-forwarding** → Forward existing number → Telnyx DID
4. **Bitwarden unlock** → Cloudflare API token (DNS) + LiveKit API secret (agent Fly secrets)

## Deploy

```bash
# Agent Fly secrets
fly secrets set \
  LIVEKIT_API_KEY=APIfkeLxNArZVtE \
  LIVEKIT_API_SECRET="(from Bitwarden)" \
  LIVEKIT_URL=wss://totus-telehealth-91yi7w7u.canada.rtc.livekit.cloud \
  STRIPE_SECRET_KEY="(from Stripe)" \
  STRIPE_WEBHOOK_SECRET="(from Stripe)" \
  WEB_DOMAIN=https://translateus.totuslife.org \
  --config fly-agent.toml

# Deploy agent
fly deploy --config fly-agent.toml

# Deploy web frontend (static HTML)
fly deploy --config fly-web.toml

# Domain (Cloudflare CNAME)
# translateus.totuslife.org → totus-translateus-web.fly.dev
fly certs add translateus.totuslife.org
```

## Privacy

- Every utterance processed independently, immediately discarded
- AI models: zero data retention (LiveKit Inference ZDR)
- Audio: never stored
- Transcripts: never stored
- Sessions auto-destroy after 60s empty
- Agent has no database, no storage
- **[Privacy Policy](/web/privacy.html) at https://translateus.totuslife.org/privacy.html**
- **[Terms of Service](/web/terms.html) at https://translateus.totuslife.org/terms.html**

## License

Proprietary — Totus Life Services Inc.