# TranslateUs by Totus Life Services — Build Prompt

Use this prompt in a new session to build and deploy the full TranslateUs app.

---

**Account split (non-negotiable):**
- `totuslifeservices@gmail.com` (Totus Life Services) → paid accounts: **Telnyx, Stripe, Fly, LiveKit Cloud**
- `totuslife7-arch` on GitHub → **repo** (private, free, under totuslife7 org on GitHub)

**Credential source:** All existing keys/secrets in **Bitwarden vault** (`totuslifeservices@gmail.com`). Folders: `Telnyx`, `LiveKit`, `Stripe`, `Fly`, `Cloudflare`.

---

## Phase 1 — Foundation

### 1. Create the repo

**GitHub** → `totuslife7-arch/TranslateUs` (private):

```bash
gh repo create totuslife7-arch/TranslateUs --private --push
git init
git add -A
git commit -m "init: TranslateUs scaffold"
git remote add origin git@github.com:totuslife7-arch/TranslateUs.git
git push -u origin main
```

### 2. LiveKit Cloud — verify existing project

Project `totus-telehealth-91yi7w7u` with Canada region `.canada.rtc.livekit.cloud`. API key `APIfkeLxNArZVtE` / secret in Bitwarden ("LiveKit Cloud — totus-telehealth").

**Enable SIP:** LiveKit Console → SIP → enable. This creates your SIP endpoint: `sip.canada.rtc.livekit.cloud`.

### 3. Telnyx — account + Canadian DID

1. Create account at telnyx.com → use `totuslifeservices@gmail.com`
2. Buy a Canadian geographic DID (~$2/mo):
   - Area code: 604 (BC) preferred, or any Canadian area code
3. Create SIP Connection:
   - Name: `translateus-livekit`
   - Destination: `sip.canada.rtc.livekit.cloud` (the LiveKit SIP endpoint)
   - Transport: TLS
   - From: set to your Telnyx DID number
4. Save SIP credentials (username/password) — these go into the LiveKit SIP ingress config

**Telnyx SIP connection settings** (screenshot/JSON reference in LiveKit docs: https://docs.livekit.io/guides/sip/):
- Authentication Mode: IP
- Keep your SIP auth token handy for the LiveKit SIP ingress setup

### 4. User's SIM call-forwarding

User must enable call-forwarding on their existing SIM number → forward to the Telnyx DID. After that, anyone calling their SIM number hits Telnyx → LiveKit → translator agent. The agent answers "TranslateUs by Totus Life Services" in the caller's language.

---

## Phase 2 — Agent Code

### Structure

```
TranslateUs/
├── agent/
│   ├── translateus_agent.py      # Main agent
│   ├── requirements.txt          # Python deps
│   └── Dockerfile                # For Fly deploy
├── web/
│   ├── index.html                # Landing page (static)
│   ├── session.html              # Live translation room
│   └── proof.html                # "Session ended — nothing stored"
├── stripe/
│   └── webhook.py                # Stripe → room creation
├── fly-agent.toml                # Fly config for the agent
└── fly-web.toml                  # Fly config for the web frontend
```

### Agent Code (translateus_agent.py)

```python
"""
TranslateUs Agent — LiveKit Pipeline Translator
Zero data retention. Consent-first. Canadian routing.
"""

from livekit.agents import AgentSession, Agent, AutoSubscribe, JobContext, JobProcess
from livekit.agents.pipeline import VoicePipelineAgent, VoicePipelineAT, AgentCallContext
from livekit.plugins import deepgram, fish_audio, openai  # or use LiveKit Inference
import asyncio

CONSENT_PROMPTS = {
    "en": "Hello. This is TranslateUs by Totus Life Services. "
          "This conversation is being translated in real time. "
          "Nothing said here is recorded or stored anywhere. "
          "Do you consent to use translation for this conversation? Say yes or no.",
    "fr": "Bonjour. Ici TranslateUs de Totus Life Services. "
          "Cette conversation est traduite en temps réel. "
          "Rien de ce qui est dit n'est enregistré ni stocké. "
          "Consentez-vous à utiliser la traduction pour cette conversation ? Dites oui ou non.",
    "pa": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ। ਇਹ Totus Life Services ਦਾ TranslateUs ਹੈ। "
          "ਇਹ ਗੱਲਬਾਤ ਰੀਅਲ-ਟਾਈਮ ਵਿੱਚ ਅਨੁਵਾਦ ਕੀਤੀ ਜਾ ਰਹੀ ਹੈ। "
          "ਇੱਥੇ ਕੁਝ ਵੀ ਰਿਕਾਰਡ ਜਾਂ ਸਟੋਰ ਨਹੀਂ ਕੀਤਾ ਜਾਂਦਾ। "
          "ਕੀ ਤੁਸੀਂ ਇਸ ਗੱਲਬਾਤ ਲਈ ਅਨੁਵਾਦ ਦੀ ਵਰਤੋਂ ਕਰਨ ਦੀ ਸਹਿਮਤੀ ਦਿੰਦੇ ਹੋ? ਹਾਂ ਜਾਂ ਨਹੀਂ ਕਹੋ।",
    "yue": "你好。這是Totus Life Services的TranslateUs。"
           "這個對話正在實時翻譯。"
           "這裡說的任何內容都不會被記錄或存儲。"
           "您是否同意為此對話使用翻譯？請說是或否。",
    "cmn": "你好。这是Totus Life Services的TranslateUs。"
           "这个对话正在实时翻译。"
           "这里说的任何内容都不会被记录或存储。"
           "您是否同意为此对话使用翻译？请说是或否。",
}

class TranslateUsAgent(Agent):
    def __init__(self, ctx: AgentCallContext):
        super().__init__(ctx)
        self.consent_given = False
        self.source_lang = None
        self.target_lang = None

    async def on_enter(self):
        # Detect caller's language from first utterance
        # Deepgram Flux Multilingual auto-detects
        # Greet in detected language, read consent
        detected = self.ctx.user_identity or "en"
        lang = detected[:2]  # simple detection
        
        consent = CONSENT_PROMPTS.get(lang, CONSENT_PROMPTS["en"])
        await self.ctx.say(consent)
        
        # Wait for "yes" — this blocks until consent
        resp = await self.ctx.wait_for_user()
        if resp and resp.lower() in ["yes", "oui", "jee", "ho", "shì", "hai", "haanh"]:
            self.consent_given = True
            await self.ctx.say("Translating now. | Traduction en cours. | ਅਨੁਵਾਦ ਜਾਰੀ ਹੈ। | 正在翻译。")
        else:
            await self.ctx.say("Understood. Goodbye. | Compris. Au revoir. | ਸਮਝ ਗਏ। ਅਲਵਿਦਾ। | 明白了。再见。")
            await self.ctx.leave()

    async def on_user_message(self, message):
        if not self.consent_given:
            # Ignore messages until consent given
            return
        # Pass through to pipeline — bidirectional translation happens automatically
        await super().on_user_message(message)


async def entrypoint(job: JobContext):
    """Entry point when a call joins the room."""
    room = job.room
    
    # Create the bidirectional translation pipeline
    agent = VoicePipelineAgent(
        stt=deepgram.STT(
            model="nova-3-multilingual",
            language="multi",  # auto-detect
        ),
        llm=openai.LLM(
            model="gemma-4-31b-it",
            instructions="Translate between the two languages. Do not store or remember anything. Translate only, no conversation history.",
        ),
        tts=fish_audio.TTS(
            model="s2.1-pro",
        ),
        # Two-way: this handles both directions
        # Agent hears language A, translates to language B and vice versa
        agent=TranslateUsAgent,
    )
    
    # Join with Canada region endpoint
    session = AgentSession(
        room=room,
        agent=agent,
    )
    
    async with session:
        await session.start()


if __name__ == "__main__":
    asyncio.run(JobProcess(entrypoint=entrypoint))
```

**⚠️ NOTE:** The LiveKit Pipeline Translator recipe evolves. If `VoicePipelineAgent` API changed, check: https://docs.livekit.io/agents/pipeline/ for the latest class/method signatures. The core pattern (STT→LLM→TTS per direction, consent flow, zero state) remains the same regardless of API version.

**requirements.txt:**
```
livekit-agents>=1.0
livekit-plugins-deepgram>=1.0
livekit-plugins-fish-audio>=1.0
livekit-plugins-openai>=1.0
```

### Dockerfile (for Fly deployment)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY translateus_agent.py .
CMD ["python", "translateus_agent.py"]
```

---

## Phase 3 — Landing Page (Static, No Accounts)

### index.html (one page)

Minimal HTML page at `web/`:
- Two language dropdowns: "I speak" / "They speak"
- Languages: English, French, Punjabi, Cantonese, Mandarin
- Duration picker: 15 min ($3.99) or 30 min ($6.99)
- "Start Session" button → links to Stripe Payment Link (dynamic, generated per session)
- After payment redirect → `session.html?room=XYZ`
- Totus Life Services branding (leaf green #76BE41)
- Footer: "Brought to you by Totus Life Services. Nothing is stored."

No frameworks — plain HTML + CSS + JS. Deploy as static files.

### session.html (room page)

- Joins the LiveKit room via the LiveKit JS SDK
- Shows: "Connected. Translator ready."
- Disconnect button → redirects to proof.html?session=XYZ

### proof.html

- Reads room name from URL
- Shows: "Session ended."
- "Room destroyed at [timestamp]."
- "Audio: never stored. Transcript: never stored."
- "This session is over. Nothing was recorded."

---

## Phase 4 — Stripe Integration

### Products in Stripe Dashboard

Create two products under your Stripe account (Totus Life Services):

| Product | Price | Description |
|---------|-------|-------------|
| TranslateUs Session — 15 min | $3.99 | One-time 15-minute real-time voice translation session |
| TranslateUs Session — 30 min | $6.99 | One-time 30-minute real-time voice translation session |

Use **Stripe Dashboard → Products** to create these (no code needed). Copy the **Price IDs**.

### Stripe Webhook (stripe/webhook.py)

When `checkout.session.completed` fires:
1. Extract metadata (language pair, duration, session ID)
2. Create a LiveKit room via the LiveKit REST API
3. Dispatch the translator agent to that room
4. Return the room URL → user redirected to `session.html?room=XYZ`

Use Stripe Checkout Sessions (curated, hosted) — no server for payment handling beyond the webhook. Deploy this webhook as a minimal Fly app (or as a Cloudflare Worker for $0).

**Stripe Payment Links approach (simplest — no server needed at all for payments):**

Instead of dynamic Checkout Sessions, create **one Stripe Payment Link per product** (15 min / 30 min) in the Stripe Dashboard. The `after_completion` redirect on the Payment Link sends the user to a URL that includes the session token. This means NO webhook server needed for purchases — zero server cost for payments.

If you use Payment Links:
1. User clicks "Start 15 min session ($3.99)" →
2. Goes to Stripe-hosted checkout →
3. After payment, Stripe redirects to your `create-room.html` page with a `?session_id=...`
4. `create-room.html` calls a small agent-creation endpoint on Fly (or a simple Cloudflare Worker) to create the room + dispatch agent
5. Redirect to `session.html?room=XYZ`

**Even simpler — no backend at all for MVP:** Use Stripe Payment Links with redirect → a static page that calls the LiveKit **Server API** via a signed token embedded in the page. This only works if the LiveKit API secret is safe (it must not leak to client). So the webhook/worker approach is the right one for security.

---

## Phase 5 — Telnyx SIP Trunk → LiveKit

### LiveKit SIP Ingress

In LiveKit Console or via API, create a SIP Trunk pointing to your Telnyx connection:

```
SIP URI: sip:+1XXXYYYZZZZ@sip.canada.rtc.livekit.cloud
Rule: inbound → room name format "call-{random}"
Default agent: dispatch the translator agent on room creation
```

LiveKit SIP config docs: https://docs.livekit.io/guides/sip/

Key fields:
- **SIP number from Telnyx** — the DID you bought
- **LiveKit SIP endpoint** — `sip.canada.rtc.livekit.cloud`
- **Dispatch rule** — when a call comes in → create room `call-XXXX` → agent joins

### SIP Dispatch Rule (JSON, from LiveKit SIP docs):

```json
{
  "trunk_id": "your_telnyx_trunk_id",
  "numbers": ["+1XXXYYYZZZZ"],
  "ingress": {
    "room_name": "call-{random}",
    "dispatch_agent": "translateus_agent"
  },
  "metadata": {
    "purpose": "TranslateUs inbound call"
  }
}
```

---

## Phase 6 — Deploy

### Fly apps (2 separate apps)

**Agent (`fly-agent.toml`):**
```toml
app = "totus-translateus-agent"
primary_region = "yyz"

[build]
  dockerfile = "agent/Dockerfile"

[[services]]
  internal_port = 8080
  protocol = "tcp"
  [services.concurrency]
    type = "requests"
    hard_limit = 50
```

**Web (`fly-web.toml`):**
```toml
app = "totus-translateus-web"
primary_region = "yyz"

[http_service]
  internal_port = 80
  force_https = true

[[statics]]
  guest_path = "/app"
  url_prefix = "/"
```

```bash
# Deploy agent
cd agent && fly launch --config ../fly-agent.toml --copy-config --no-deploy
fly secrets set \
  LIVEKIT_API_KEY=APIfkeLxNArZVtE \
  LIVEKIT_API_SECRET="$(bw get password 'LiveKit Cloud — totus-telehealth')" \
  LIVEKIT_URL=wss://totus-telehealth-91yi7w7u.canada.rtc.livekit.cloud
fly deploy --config ../fly-agent.toml

# Deploy web — fly launch sets up the basic Fly app
cd web && fly launch --config ../fly-web.toml --copy-config --no-deploy
fly deploy --config ../fly-web.toml
```

### Domain (Cloudflare)

Cloudflare zone already exists for `totuslife.org`. Add:

```
CNAME translateus  totus-translateus-web.fly.dev  (Proxied: ON)
```

Then in Fly: `fly certs add translateus.totuslife.org`

---

## Phase 7 — Test

### Web app test

1. Open `https://translateus.totuslife.org`
2. Select English → Punjabi
3. Click "Start session" → pay $3.99 (Stripe test card: `4242 4242 4242 4242`)
4. After payment → redirected to session room
5. Agent greets in Punjabi: "ਸਤ ਸ੍ਰੀ ਅਕਾਲ..."
6. Say "yes" → translation begins
7. Test speaking English → hear Punjabi translation, and vice versa
8. End call → verify proof-of-deletion page

### Phone call test

1. Call the SIM number (which forwards to Telnyx DID)
2. Telnyx → LiveKit SIP trunk → room created
3. Agent joins, greets in caller's language
4. Say "yes" → translation starts
5. Hang up → verify room destroyed

### Verification

- **No data stored:** Room list should be empty after session ends. No call logs.
- **Proof page shows:** "Room destroyed. Audio: never stored. Transcript: never stored."
- **Stripe:** Payment received, email sent (Stripe receipt), no recurring charges.

---

## File tree (final)

```
TranslateUs/
├── agent/
│   ├── translateus_agent.py
│   ├── requirements.txt
│   └── Dockerfile
├── web/
│   ├── index.html
│   ├── session.html
│   ├── create-room.html       # After Stripe payment landing
│   └── proof.html
├── stripe/
│   └── webhook.py             # (optional — only if not using Payment Links)
├── fly-agent.toml
├── fly-web.toml
├── BUILD_PROMPT.md            # This file
└── README.md
```

---

## Pitfalls

- **LiveKit SIP region:** Must use `.canada.rtc.livekit.cloud` — the default `.us` or `.eu` endpoints would route calls out of Canada.
- **Deepgram Flux Multilingual:** Covers all 5 target languages (en, fr, pa, yue, cmn) — no separate per-language model needed. But Flux costs $0.0078/min vs Nova-3 at $0.0058. Flux has better accuracy for code-switching; Nova-3 is cheaper. Dealer's choice — start with Nova-3, upgrade if accuracy is insufficient.
- **Fly + SIP:** The agent must be running to accept calls. Use `fly deploy` and verify with `fly logs` that the agent connects to LiveKit. If the agent isn't running, the call will ring with no answer.
- **SIP dispatch matching:** When creating the SIP dispatch rule, the `room_name` must be dynamically generated per call. The `{random}` template is built into LiveKit SIP configuration — if it's absent, all calls route to the same room.
- **Consent recognition:** The "yes" keywords list (yes, oui, jee, ho, shì, hai, haanh) covers English, French, Punjabi, Cantonese, Mandarin. A simpler approach: use the LLM to detect intent instead of keyword matching — ask the LLM "did the user consent?" on the first utterance. This is more robust.
- **Stripe Payment Links vs Checkout Sessions:** Payment Links are 100% no-code — create in Dashboard, put link/price ID on your page. Checkout Sessions need a server endpoint to create them dynamically. For MVP: use Payment Links. The user pays → Stripe redirects → you need a tiny serverless fn (Cloudflare Worker + Fly agent endpoint) to create the room. Don't over-engineer this.
- **E2EE conflict:** The translator agent is a third participant who decrypts and re-encrypts. This is not E2EE in the traditional sense — the agent is a "trusted listener." Disclose this in the consent and Privacy Policy. For the phone call version (PSTN), there is no E2EE — PSTN can't do it. For the web version, the agent holds the room's encryption key. This is the (B) option from the architecture doc: acceptable with consent + disclosure.
- **Consent recording:** The "yes" response does not need to be recorded. The agent's state machine transitions on consent — nothing is written to disk. The consent event can be logged in-memory with a timestamp for the proof page, but this is optional.
- **LiveKit Inference pricing:** If you use LiveKit's Inference-hosted models (Deepgram, Gemma 4, Fish Audio), pricing is per-minute as documented. If you use your own API keys (e.g., your own Deepgram account), billing comes through those providers. The Inference pricing is bundled into agent minutes — check LiveKit Cloud billing for current rates. The doc above uses bundled pricing; if it's cheaper to bring your own keys, do that.

## Implementation order (recommended)

1. **Stripe Products + Payment Link** (Dashboard — 10 min) — immediately testable
2. **Agent code + Fly deploy** — the hardest part, get this working first
3. **Web landing page** — static HTML, deploy to Fly
4. **Stripe → room creation** — link payment to agent dispatch
5. **Telnyx SIP trunk** — phone calling
6. **SIM call-forwarding** — user configures their SIM
7. **Test end-to-end** — web + phone

**Total:** 2-3 days of focused work. Most complexity is in the LiveKit agent code and SIP trunk wiring.