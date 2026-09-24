# TranslateUs — Remaining Tasks & AI Handoff Prompt
**Version:** 2026-09-24  
**Git:** main@9c68b73 — Privacy Policy + Terms of Service deployed  
**Web live at:** https://totus-translateus-web.fly.dev/ (pending DNS for translateus.totuslife.org)

---

## Use this prompt in a NEW chat to continue:

```
Continue building TranslateUs — pick up after main@9c68b73. The web app is deployed at https://totus-translateus-web.fly.dev/ with privacy.html and terms.html live. The agent is deployed at https://totus-translateus-agent.fly.dev/ (2 machines in yyz). I need the following done:

### 1. SET UP CLOUDFLARE DNS + FLY CERT
- Cloudflare zone: totuslife.org (admin via Bitwarden vault totuslifeservices@gmail.com → Cloudflare folder)
- Add CNAME record: translateus.totuslife.org → totus-translateus-web.fly.dev
- Then run: `fly certs add translateus.totuslife.org --app totus-translateus-web`
- Run: `fly certs add translateus.totuslife.org --app totus-translateus-agent` (agent API/webhook)

### 2. FIX THE TELNYX — CALL NOT CONNECTING ISSUE
The user dials 236-509-4844 → hears silence → call ends. Root cause is almost certainly one of these broken links in the chain:
  a. **Telnyx account:** Check if account is created at telnyx.com (email totuslifeservices@gmail.com, creds in Bitwarden Telnyx folder). If not, create it.
  b. **Telnyx DID:** Buy a Canadian DID in the Telnyx portal (~$2/mo). The code references a Telnyx phone number.
  c. **Telnyx SIP Connection:** Create SIP connection called "translateus-livekit" → destination sip.canada.rtc.livekit.cloud → TLS. Save SIP credentials.
  d. **LiveKit SIP Feature:** In LiveKit Console → SIP tab → enable SIP feature.
  e. **LiveKit SIP Ingress Rule:** Create SIP ingress that maps the Telnyx SIP trunk to a room that dispatches the translateus agent.
  f. **SIM Call-Forwarding:** The user must enable call forwarding on their SIM (236-509-4844) to forward calls to the Telnyx DID number. This is done on their phone settings or through their mobile carrier.
  g. **Telnyx Account Credit:** Add credit to Telnyx account so it can route calls.
  h. **Test:** Call the SIM number → should forward to Telnyx → Telnyx → LiveKit → agent answers "TranslateUs..."

### 3. SET UP STRIPE PAYMENT LINKS (real ones)
- In Stripe Dashboard (totuslifeservices@gmail.com), create 9 Payment Link products:
  5 min → $1.99, 10 min → $2.99, 15 min → $3.99, 20 min → $4.99, 
  25 min → $5.99, 30 min → $6.99, 45 min → $9.99, 60 min → $12.99, 120 min → $24.99
- Also create 4 extension links: +5 min ($1.99), +10 min ($2.99), +15 min ($3.99), +30 min ($6.99)
- Copy each Payment Link URL into web/index.html STRIPE_LINKS object and web/session.html extendLinks object
- Configure Stripe webhook endpoint → POST to https://totus-translateus-agent.fly.dev/
- Set STRIPE_WEBHOOK_SECRET and STRIPE_SECRET_KEY on the agent: `fly secrets set --app totus-translateus-agent`

### 4. VERIFY AGENT HELATH
- Check agent logs: `fly logs --app totus-translateus-agent`
- Confirm agent can connect to LiveKit and dispatch rooms
- Check LiveKit Cloud Console for the project at canada.rtc.livekit.cloud

### 5. REGRESSION TEST THE WEB APP
- https://totus-translateus-web.fly.dev/ — all pricing visible, languages selectable, swap works, footer has totuslife.org + Privacy + Terms links
- https://totus-translateus-web.fly.dev/privacy.html — full policy, all 8 vendors listed, consent section, liability disclaimer
- https://totus-translateus-web.fly.dev/terms.html — full ToS, liability capped for Totus Life Services Inc., no medical/legal use warning
- https://totus-translateus-web.fly.dev/session.html — loads with timer, extension modal
- https://totus-translateus-web.fly.dev/confirmation.html — payment confirmation page
- https://totus-translateus-web.fly.dev/proof.html — session complete proof of deletion

### 6. UPDATE README
- Add live URLs for privacy policy and terms
- Update deploy steps with current Fly secrets and any new commands

### 7. NEXT FEATURE CONSIDERATIONS
- Add audible consent prompt in agent code (BUILD_PROMPT.md has draft consent text)
- Canadian dollar (CAD) pricing option in addition to USD
- Add more languages (Arabic, Spanish, Tagalog are high-demand in Canada)
- Mobile-responsive improvements for session.html timer
- Add 403/404 error pages
```

---

## Project Status Summary

### ✅ Done
- **Web app deployed:** Static HTML landing + session + confirmation + proof pages live at totus-translateus-web.fly.dev (Nginx, yyz region)
- **Privacy Policy:** Comprehensive, covers all 8 service providers (LiveKit, Deepgram, OpenAI, Cartesia, Stripe, Telnyx, Fly.io, Cloudflare). Zero-data-retention by design. Consent-first. PIPEDA compliant.
- **Terms of Service:** Complete with explicit limitation of liability for Totus Life Services Inc., no medical/legal/emergency use warning, payment terms, refund policy.
- **Agent deployed:** translateus_agent.py running on Fly (2 machines, yyz region) with LiveKit API credentials
- **Stripe webhook code:** Written and ready (stripe/webhook.py) but needs secret keys set and Stripe Dashboard configured
- **totuslife.org links:** Added to all web pages footer
- **Policy links:** Added to index.html, session.html, confirmation.html, proof.html footers
- **Git:** main@9c68b73 pushed to github.com/totuslife7-arch/TranslateUs

### ❌ Remaining (user-action or credential-heavy)
1. **Stripe Payment Links** — create real products/links in Stripe Dashboard
2. **Telnyx** — sign up/SIP trunk/SIM forwarding — the core "call not connecting" fix
3. **LiveKit SIP** — enable in Console + configure ingress
4. **Cloudflare DNS** — translateus.totuslife.org CNAME records
5. **Fly certs** — SSL certificates for the domain

### File Map
```
web/index.html        → Landing page (languages, pricing grid, Stripe Payment Links)
web/session.html      → Live translation room (countdown timer, extension modal)
web/confirmation.html → Post-payment redirect (stores extension confirmation)
web/proof.html        → "Session complete — nothing stored" verification
web/privacy.html      → Privacy Policy (NEW — live at /privacy.html)
web/terms.html        → Terms of Service (NEW — live at /terms.html)
web/Dockerfile        → Nginx serving static files (NEW)
agent/translateus_agent.py → LiveKit translator agent
agent/requirements.txt    → Python deps (livekit-agents)
agent/Dockerfile          → Agent Dockerfile
stripe/webhook.py         → Stripe webhook server
fly-web.toml              → Fly config for web app
fly-agent.toml            → Fly config for agent
README.md                 → Project docs
BUILD_PROMPT.md           → Full build spec
market-research/          → Pricing model, testing plan, comp analysis
```

## Telnyx Call Architecture — Why Two Numbers

The chain is: **Caller → 236-509-4844 → SIM forwarding → Telnyx DID → LiveKit → AI translator**

**Why your number needs to forward to Telnyx's DID:**

1. **Your SIM number (236-509-4844)** is what people call — it's the number you give out
2. **A regular SIM can't route to the internet** — it only connects through cellular/PSTN
3. **Telnyx DID** is a phone number on the internet (VoIP) that CAN route to LiveKit's SIP endpoint
4. **Call-forwarding bridges them:** When someone calls your SIM, your phone forwards to Telnyx, which hands it to LiveKit
5. **Why both?** You keep your number (people know it) while Telnyx handles the SIP-to-LiveKit connection that makes the AI translation possible

**Why the call went silent:** At least one link in the chain above isn't connected. Most likely: Telnyx account not yet created/funded, Telnyx SIP not configured, LiveKit SIP not enabled, or forwarding not turned on. When any link is broken, the call reaches a dead end on the PSTN and drops.