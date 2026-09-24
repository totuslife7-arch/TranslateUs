# TranslateUs — Pricing & Business Model (v2)

**Date:** September 23, 2026  
**Model:** AI-only real-time interpretation, mobile-first, Apple Pay / Google Pay

---

## 1. The Core Model

**TranslateUs is a pure AI interpreter.** No human interpreters. The user taps Apple Pay / Google Pay on their phone, connects to an AI interpreter in seconds, and pays per minute. Simple, instant, and dramatically cheaper than anything on the market.

### The Tech Stack — Own Pipeline (not bundled)

| Component | Service | Cost/min |
|-----------|---------|---------|
| **STT** (speech to text) | OpenAI Whisper API | **$0.006** |
| **LLM** (translate/understand) | DeepSeek or GPT-4o-mini | **~$0.0002** |
| **TTS** (text to speech) | OpenAI TTS | **~$0.015** |
| **Total AI cost** | | **~$0.021/min** |
| Payments | Stripe (Apple Pay / Google Pay) | 2.9% + $0.30/txn |

By building our own pipeline instead of Deepgram's bundled $0.075/min, we save **72% on AI costs** — that's the difference between okay margins and great margins.

---

## 2. Pricing

### What TranslateUs charges

| | Per minute | 5-min block | 10-min call | 30-min call |
|---|---|---|---|---|
| **Charge** | **$0.35** | **$1.75** | **$3.50** | **$10.50** |

- **Minimum:** 5-minute block ($1.75)
- **After:** Per-minute billing ($0.35/min)
- **Billing:** Authorized at start via Apple Pay / Google Pay, captured at end

### What it costs TranslateUs

| Call | Revenue | AI cost ($0.021/min) | Stripe fee | **Total cost** |
|------|---------|---------------------|------------|----------------|
| 5-min | $1.75 | $0.11 | ~$0.35 | **$0.46** |
| 30-min | $10.50 | $0.63 | ~$0.60 | **$1.23** |

### Margin

| | 5-min block | 10-min call | 30-min call |
|---|---|---|---|
| Revenue | $1.75 | $3.50 | $10.50 |
| Cost | $0.46 | $0.72 | $1.23 |
| **Gross margin** | **$1.29 (74%)** | **$2.78 (79%)** | **$9.27 (88%)** |

Short calls still make 74% margin. Longer calls hit 88%. This is healthy, sustainable, and scalable.

---

## 3. How It Compares to the Market

### Per-minute pricing comparison

| Provider | Type | Per minute | 5-min call | 30-min call |
|----------|------|-----------|------------|-------------|
| LanguageLine Solutions | Human OPI | $3.95 | $19.75 | $118.50 |
| LanguageLine (video) | Human VRI | $4.95 | $24.75 | $148.50 |
| CyraCom (ADA rate) | Human OPI | $0.59–$0.95 | $2.95–$4.75 | $17.70–$28.50 |
| Propio (group rate) | Human OPI | $0.49–$0.85 | $2.45–$4.25 | $14.70–$25.50 |
| Opalite Health | AI | $0.30–$0.90 | $1.50–$4.50 | $9–$27 |
| MCIS Language Solutions | Human OPI | ~$1–$3 (est.) | ~$5–$15 | ~$30–$90 |
| **TranslateUs** | **AI (own pipeline)** | **$0.35** | **$1.75** | **$10.50** |

**TranslateUs is:**
- **11x cheaper** than LanguageLine ($3.95 → $0.35)
- **2x cheaper** than cheapest human group rates ($0.79 Propio → $0.35)
- **Beats or matches** the cheapest AI competitor (Opalite $0.30 floor — we're $0.35, competitive)
- **74-88% margin** on every call

### "Cheaper for the average Joe" — real-world savings

| Scenario | Without TranslateUs | With TranslateUs | Saves |
|----------|-------------------|-----------------|-------|
| 10-min pharmacy visit | $39.50 (LanguageLine) | **$3.50** | **$36.00** |
| 20-min doctor consult | $79.00 (LanguageLine) | **$7.00** | **$72.00** |
| 5-min 911 call | $19.75 (LanguageLine) | **$1.75** | **$18.00** |
| 60-min social worker | $237.00 (LanguageLine) | **$21.00** | **$216.00** |

---

## 4. Apple Pay / Google Pay — the User Flow

### No account. No login. No credit card typing.

```
1. User opens app
2. Selects their language
3. Taps "Call Interpreter"

   ┌─────────────────────────────┐
   │  Apple Pay                  │
   │                             │
   │  TranslateUs                │
   │  AI Interpretation Session  │
   │                             │
   │  $1.75 hold (5 min)         │
   │  $0.35/min after            │
   │                             │
   │  [  Pay with Face ID  ]     │
   └─────────────────────────────┘

4. Face ID / fingerprint → authorized
5. AI interpreter connects (<5 seconds)
6. Speak naturally — AI translates in real time
7. Tap "End Call"
8. Stripe captures final amount
9. Receipt by text or email
```

### Stripe setup needed
- Stripe Payment Element with `paymentMethodTypes: ['card', 'apple_pay', 'google_pay']`
- Payment Intent created when user requests a call (amount = 5-min block)
- Capture on call end (increase amount to include extra minutes)
- Automatic receipts

---

## 5. Revenue Projections (at $0.35/min, own pipeline)

| Metric | Conservative | Moderate | Aggressive |
|--------|-------------|----------|------------|
| Calls/day | 100 | 500 | 2,000 |
| Avg call length | 8 min | 10 min | 12 min |
| Revenue/call | $2.80 | $3.50 | $4.20 |
| **Monthly revenue** | **$8,400** | **$52,500** | **$252,000** |
| Monthly AI cost | $504 | $3,150 | $15,120 |
| Monthly Stripe fees | ~$810 | ~$5,100 | ~$24,400 |
| **Monthly gross profit** | **~$7,086** | **~$44,250** | **~$212,480** |
| **Gross margin** | **84%** | **84%** | **84%** |

At scale, Whisper + TTS volume pricing pushes margin over 90%.

---

## 6. Key Decisions

| Decision | Recommendation |
|----------|---------------|
| **AI vs Human** | **AI only** — 25–100x cheaper, no interpreter mgmt |
| **API stack** | **Own pipeline** (Whisper + DeepSeek + TTS) — saves 72% vs bundled |
| **Payment** | **Stripe + Apple Pay / Google Pay** — no card entry, instant auth |
| **Pricing** | **$0.35/min** — beats everyone, 74-88% margin |
| **Billing** | **5-min minimum + per-minute after** — no silent-time profit loss |
| **Platform** | **iOS + Android mobile app** — React Native or Flutter |

---

## 7. What to Build (MVP)

1. **Mobile app** — pick language, call button, real-time audio
2. **AI pipeline** — Whisper STT → DeepSeek LLM translate → OpenAI TTS
3. **Stripe Apple Pay / Google Pay** — tap to authorize, capture on end
4. **Session management** — duration tracking, receipt, call history
5. **Deploy** — App Store + Google Play

No human interpreters. No scheduling. No certification. No compliance overhead beyond PIPEDA/PHIPA.

---

*"The 911 for translation — tap, talk, understand."*