# TranslateUs — How to Test This Thing

**Goal:** Validate that real-time AI interpretation works well enough to build a business around — fast, accurate, and people will pay $0.35/min for it.

**No mobile app needed to start.** You can test the core concept today with a web browser.

---

## Phase 1: Immediate — Try Existing AI Interpreter (1 hour)

Before building anything, experience what works and what doesn't.

### Try Opalite Health (closest competitor)
- Go to **opalitehealth.com** → Book a demo
- They'll show you their AI medical interpreter in action
- See: latency, accuracy, UI, language options
- Know: they charge $0.30–$0.90/min — your target to beat

### Try Deepgram Voice Agent Playground
- Go to **deepgram.com** → Sign up (free $200 credit, no card needed)
- Open their Voice Agent playground
- Test: speak in English, hear it translated back in another language
- Free to test — $200 credit covers hours of testing

### Try Google's real-time interpreter
- **Google Translate** app → Conversation mode
- Free. Understands the baseline quality users are used to.
- Note where it fails (medical terms, accents, latency)

---

## Phase 2: Quick Prototype — Web App (1–2 days)

Build a browser-based prototype that does the real thing — no mobile app required.

### What it does
1. User picks two languages (A → B)
2. User speaks into browser microphone
3. Whisper API transcribes (STT)
4. DeepSeek API translates (LLM)
5. OpenAI TTS speaks it back (TTS)
6. Reverse direction when the other person speaks

### Tech needed (all free-tier starts)
| Piece | Service | Cost to test |
|-------|---------|-------------|
| Frontend | Simple HTML/JS page | $0 |
| STT | OpenAI Whisper API | ~$0.006/min |
| LLM | DeepSeek API | ~$0.0002/min |
| TTS | OpenAI TTS | ~$0.015/min |
| **Total per minute** | | **~$0.021** |

### Test the prototype with:
- **Bilingual friends** — give them a specific scenario (hospital visit, pharmacy, 911 call)
- **Record the sessions** — assess latency and accuracy
- **Compare to Google Translate** — are you better or worse?
- **Try different languages** — Spanish, Mandarin, Punjabi, Arabic, French, Tagalog
- **Try accented speech** — real users don't speak studio-clear

### Key things to measure
| Metric | Good | Great | Non-negotiable |
|--------|------|-------|----------------|
| End-to-end latency | <3 seconds | <1.5 seconds | <5 seconds |
| Translation accuracy | 90%+ | 95%+ | Meaning preserved |
| Dropped words | <5% | <2% | None on critical info |
| User effort to repeat | Once | Never | Twice = fail |

---

## Phase 3: Phone Call Test — Make It Feel Real (2–3 days)

The web prototype proves the AI works. Now test how real people would actually use it.

### Build a phone number people can call
- **Twilio** + our web backend
- User dials a number → hears "press 1 for Spanish, 2 for Mandarin..."
- AI interprets the call in real time
- Works on any phone (flip phones too — important for community use)

### Cost to run the phone test
| Resource | Cost |
|----------|------|
| Twilio phone number | ~$1/month |
| Twilio per minute (inbound) | ~$0.013/min |
| AI pipeline | ~$0.021/min |
| **Total per test call** | **~$0.034/min** |

You could run 100 test calls for under $10.

### Who to hand the phone to
| User type | What to test |
|-----------|-------------|
| **Someone who doesn't speak English** | Can they complete a simple task? |
| **A nurse/doctor** | Would they use this with a patient? |
| **A 911 dispatcher** | Is it fast enough for emergency? |
| **A settlement worker** | Works in a community centre setting? |
| **A friend in a hurry** | Does the Apple Pay flow feel right? |

---

## Phase 4: Apple Pay / Google Pay Flow (3–5 days)

Add the payment layer to the web prototype.

### What to build
- Stripe Payment Element with Apple Pay / Google Pay
- A "Call" button that triggers the payment sheet
- $1.75 authorization → call connects → capture on end

### Cost to test
- Stripe test mode is free
- Use test card numbers — never charge real cards during testing
- Once it works, run one real transaction with your own card to validate the flow

### Test the full cycle
1. See the Apple Pay sheet pop up ✅
2. Pay with Face ID ✅
3. AI connects ✅
4. Have a 5-minute conversation ✅
5. Call ends, Stripe captures $1.75 ✅
6. Receipt arrives ✅

---

## Phase 5: Validate the Market (do this alongside technical testing)

### Interview potential users — ask:
- "Do you currently use any translation service?"
- "What's the worst experience you've had trying to communicate?"
- "Would you pay $1.75 for a 5-minute call with a real-time interpreter?"
- "Who would need this in your family/community?"

### Target interviewees
- Community health centre workers
- ER nurses (they handle LEP patients daily)
- Newcomer settlement organizations
- Pharmacists
- 911 dispatch supervisors
- Social workers

---

## What Success Looks Like After Testing

### Technical Go / No-Go
| Criterion | Pass | Fail |
|-----------|------|------|
| Latency under 3 seconds end-to-end | ✅ Go | ❌ Fix or pivot |
| Translation accurate enough to understand | ✅ Go | ❌ Try different LLM |
| Apple Pay flow works without friction | ✅ Go | ❌ Simplify flow |
| Works on a mid-range phone + poor connection | ✅ Go | ❌ Optimize or note limits |

### Market Go / No-Go
| Criterion | Pass | Fail |
|-----------|------|------|
| >5 people say "I would use this" | ✅ Go | ❌ Wrong problem |
| >3 say they'd pay $1.75 for it | ✅ Go | ❌ Wrong price |
| No existing service does this for them | ✅ Go | ❌ Too crowded |

---

## Tools You Need to Start (Free or Cheap)

| Tool | Purpose | Cost |
|------|---------|------|
| **Deepgram** (playground) | Hear AI interpreter immediately | Free ($200 credit) |
| **OpenAI API** | Whisper STT + TTS | ~$0.021/min |
| **DeepSeek API** | Translation LLM | ~$0.0002/min |
| **Stripe** | Apple Pay / Google Pay | Free to test |
| **GitHub** | Host a simple web page | Free |
| **Twilio** | Phone number for call-in testing | ~$1/month + usage |
| **Expo / React Native** | Mobile app when ready | Free (open source) |

---

## Fastest Route to Testing — Step by Step

**Week 1:**
1. ✅ Spend 1 hour in Deepgram Voice Agent playground
2. ✅ Build a web prototype (local HTML/JS page)
3. ✅ Test with a bilingual friend on video call

**Week 2:**
4. Test with 5 people from target audiences
5. Add Stripe payment flow
6. Decide: Go build the real app or pivot

Total cost to get to a decision: **under $50 and about 10 hours of work.**

---

*The question isn't "is AI translation good enough?" — it's "is our specific pipeline good enough for our users?" Testing answers that.*