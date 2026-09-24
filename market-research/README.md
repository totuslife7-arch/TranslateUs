# TranslateUs — Market Research

**Date:** September 23, 2026  
**Prepared for:** TranslateUs initial planning  
**Goal:** Map the live-translation landscape in Canadian healthcare and community settings — competitive landscape, compliance requirements, pricing, and usage patterns — to inform building "the 911 for translation."

---

## Summary

There is **no single, nationwide, community-accessible instant translation service in Canada** that works across healthcare and everyday settings. The market is fragmented between:

1. **Enterprise provider-purchased services** (LanguageLine, MCIS, Propio, CanTalk) — hospitals/clinics buy per-minute interpretation, usually phone or video.
2. **Provincial government programs** (BC PLS, some Manitoba refugee services, territorial Indigenous programs) — free but limited to specific regions/populations.
3. **AI medical interpretation tools** (Opalite, Mabel, Care to Translate) — newer, cheaper, but mostly US-focused and health-system-billed.

**The gap TranslateUs fills:** A community-first, dial-or-tap, 24/7 live interpretation service — works in healthcare, community centres, 911 dispatch, social services, or everyday conversation. Available to *anyone* regardless of which hospital or province they're in.

---

## 1. Canadian Healthcare Interpretation — the Legal & Compliance Landscape

### No national right to spoken-language interpretation

- The Supreme Court's **Eldridge v. BC (1997)** established a right to **sign-language** interpretation in publicly funded healthcare. No equivalent ruling exists for spoken languages.
- **Result:** Each province and hospital handles it differently. Some fund it centrally (BC), others leave it to individual institutions (Ontario, Quebec).

### Privacy / Data Compliance Requirements

| Regulation | Where it applies | Key for TranslateUs |
|-----------|-----------------|---------------------|
| **PIPEDA** | Federal — all health info across Canada | Baseline; consent, limited collection, safeguards |
| **PHIPA** | Ontario health info custodian | Required if Ontario health data flows through TranslateUs |
| **PIPA (BC/AB)** | BC and Alberta private sector | Relevant if BC/AB hospitals use it |
| **Quebec Law 25** | Quebec | Stricter consent, data residency |
| **HIPAA (US)** | US-based vendors serving Canadian healthcare | Applies to US companies; Canadian providers should prefer PIPEDA if data stays in Canada |
| **SOC 2 Type II** | Industry standard | All major vendors (Boostlingo, Opalite, LanguageLine) hold this |

**Key takeaway for TranslateUs:**  
If targeting Canadian healthcare, you need **PIPEDA + PHIPA** compliance, and data hosting in Canada. Opting for Canadian data residency is a competitive differentiator vs US-based competitors.

### Interpreter certification in Canada

- **CTTIC** (Canadian Translators, Terminologists and Interpreters Council) — national certification body, with provincial members (ATIO in Ontario, STIBC in BC, etc.)
- **CILISAT / ILSAT** — language skills assessments used by MCIS and others
- **NSGCIS** (National Standard Guide for Community Interpreting Services) — AILIA-certified standard that MCIS holds
- **CHIA** — standards for healthcare interpreters, but no formal Canadian equivalent to CCHI (US)

---

## 2. Competitive Landscape

### 2A. Canadian Companies (Enterprise-Focused)

| Company | HQ | Services | Languages | Connect Time | Pricing (est.) | Compliance |
|--------|-----|----------|-----------|-------------|---------------|------------|
| **MCIS Language Solutions** | Toronto (non-profit) | OPI, VRI, on-site, conference, ASL, LSQ | 300+ | ~60 seconds | Not public (non-profit; quotes based on volume) | NSGCIS, PHIPA-ready, 24/7/365 |
| **CanTalk** | Winnipeg (25+ yrs) | OPI, VRI, on-site, white-label | 200+ incl Indigenous | 15-75 seconds | Not public (contract-based) | Criminal checks, drug testing |
| **UN Language Services** | Canada (national) | Medical OPI/VRI, legal, conference | 100+ | Scheduled & on-demand | Not public | CTTIC-certified interpreters |
| **Languages in Motion** | Calgary | OPI, 911 translation, document translation | Multiple | On-demand | Not public | Works with 911 dispatch |
| **Provincial Language Service (BC)** | BC (gov-funded) | OPI, VRI, on-site | 200+ | On-demand | **Free to patients** (government-funded) | PHSA-compliant |

### 2B. US-Based Companies Serving Canada

| Company | Services | Languages | Avg Connect | Pricing (2026) | Compliance/Notes |
|--------|----------|-----------|-------------|---------------|------------------|
| **LanguageLine Solutions** | OPI, VRI, on-site | 240+ | Varies by language | **$3.95/min audio, $4.95/min video** (pay-as-you-go) | HIPAA, Canadian operations; used by Toronto 911 |
| **CyraCom** | OPI, VRI | 200+ | Fast for common langs | **$0.59-$0.95/min** (ADA member pricing); $25/mo subscription | HIPAA BAA available |
| **Propio Language Services** | OPI, VRI | 250+ | On-demand | **$0.49/min Spanish phone, $0.79 non-Spanish, $0.85 video** | HIPAA, some Canadian clients |
| **Boostlingo** | OPI, VRI, AI, ASL | 300+ | **~13 sec avg** (99.5% fill rate) | Subscription model (not public); ~20% below LanguageLine | SOC 2 Type II, HIPAA, EHR integrations |
| **GLOBO Language Solutions** | OPI, VRI, AI | 430+ | On-demand | Subscription-based | HIPAA, US-based |
| **TransPerfect** | OPI, VRI, translation | 200+ | On-demand | Enterprise pricing | Large enterprise, complex setup |
| **Lionbridge** | OPI, VRI | 300+ | On-demand (99% fill) | Enterprise, per-minute platform | Focused on pharma/life sciences |

### 2C. AI Medical Interpretation (Newer, Disruptive)

| Company | Approach | Languages | Pricing (2026) | Compliance | Notes |
|--------|---------|-----------|---------------|------------|-------|
| **Opalite Health** | AI real-time speech (app/EHR-integrated) | 150+ | **$0.30-$0.90/min** (no silence billing) | HIPAA, SOC 2, Johns Hopkins validated | Y Combinator; 50% below traditional OPI; US-focused |
| **Mabel AI** | On-premise AI (no cloud) | 80+ | Flat fee (per physician or clinic) | HIPAA, GDPR, SOC 2 | Data never leaves hospital network; no Canadian support yet |
| **Care to Translate** | Medical phrase app (pre-built phrases + AI) | 130+ | **$21.99-$799/mo** (per user/enterprise) | GDPR, medically validated | Swedish company; phrase-first not free-form; used in ambulances |
| **Diya Health** | AI + EHR integration | 130+ | Not public | HIPAA, EPIC integrated | No human rollover; rare dialects uncovered |
| **Pocketalk** | Hardware handheld device | 100+ | **$200-400 device** (one-time) | HIPAA (first certified handheld) | No subscription option; used in EDs |

### 2D. Event/Meeting AI Translation (Less Relevant)

- **Wordly** — AI translation for meetings/events ($0.08-0.30/word range)
- **KUDO** — Human + AI simultaneous for events
- **Interprefy** — Simultaneous interpretation platform

Not well suited for healthcare or on-demand community use.

---

## 3. Pricing Landscape — Detailed

### Human Interpreter (OPI/VRI)

| Tier | Rate | Typical Provider |
|------|------|------------------|
| Common language OPI (Spanish) | **$0.49-$0.80/min** | Propio, CyraCom (group rates) |
| Non-Spanish OPI (common) | **$0.79-$2.50/min** | Most providers |
| Rare language OPI | **$2.50-$5+/min** | Long wait times |
| Certified medical/legal OPI | **$3.00-$7+/min** | Specialized providers |
| VRI (video) | **$0.85-$4.95/min** | Propio (low end), LanguageLine (high) |
| On-site (in-person) | **$45-$150+/hour** | With 2-hour minimums, travel fees |
| Pay-as-you-go (no contract) | **$3.95/min audio, $4.95/min video** | LanguageLine |

### Hidden Costs in Human OPI
- **Connection fees** per call
- **Minimum billing increments** (15-min floor = $45 for a 5-min call)
- **Silent time billing** (you pay during exam pauses)
- **Rare-language premiums**
- **After-hours surcharges**

### AI Interpretation

| Provider | Rate | Billing Model |
|---------|------|---------------|
| Opalite Health | **$0.30-$0.90/min** | Per-minute / per-encounter; no silence charge |
| Mabel AI | Flat fee (per physician) | Monthly subscription |
| Care to Translate | **$21.99-$799/mo** | Per-user / enterprise subscription |

---

## 4. Who Uses What — by Setting

### Hospitals (ED, Inpatient, ICU)
- **Primary:** LanguageLine, CyraCom, Propio, MCIS (OPI/VRI)
- **AI pilot:** Opalite, Pocketalk device (some EDs)
- **In-house:** On-site interpreters for scheduled high-acuity
- **Free:** BC PLS (BC hospitals only)
- **Pain point:** 2 AM rare-language queue — no coverage for Karen, Pashto, Tigrinya

### Community Health Centres (CHCs)
- **Primary:** MCIS (Ontario, non-profit aligned), volunteer-based services
- **Free:** MIIC (Winnipeg refugees only)
- **Pain point:** No budget — CHCs often rely on ad hoc family/staff

### Private Clinics (GP, Dental, Specialist)
- **Primary:** LanguageLine pay-as-you-go (credit card per call)
- **Pain point:** Cost prohibitive — most just use Google Translate or family

### 911 / Emergency Dispatch
- **Currently:** Toronto 911 uses LanguageLine on-demand interpreting
- **Languages in Motion** provides 911 translation for some Canadian PSAPs
- **Pain point:** Seconds matter; current solution is enterprise-contracted, not universal

### Social Services / Settlement
- **IRB (Immigration and Refugee Board):** Free interpreters for refugee hearings
- **IRCC-funded settlement agencies:** Some provide free interpretation for newcomers
- **Pain point:** Patchwork — tied to specific programs, not accessible on demand

### Indigenous Communities / Territories
- **NWT:** Stanton Territorial Hospital — 7 Indigenous languages via Indigenous Wellness Program
- **Nunavut:** Inuit Language Protection Act guarantees health services in Inuktitut
- **Pain point:** Limited interpreter pool; no mobile/remote solution for small communities

### Everyday / Consumer
- **Current options:** Google Translate, Apple Translate, AI Call (1aicall.com)
- **Pain point:** Not healthcare-safe; no human fallback; no privacy guarantees

---

## 5. Provincial Government-Funded Services (Free to Patients)

| Province | Program | Details |
|---------|---------|---------|
| **BC** | Provincial Language Service (PLS) via PHSA | 24/7 OPI/VRI in 200+ languages; **free** to patients/families; used by all BC health authorities |
| **AB** | Alberta Health Services interpreter services | Available in major hospitals; not universal |
| **SK** | No central program | Hospital-by-hospital |
| **MB** | MIIC (Winnipeg) — free for refugees/newcomers | Limited to specific population |
| **ON** | **No provincial coverage** | Each hospital pays individually; some children's hospitals fund their own |
| **QC** | CIUSSS interpreter banks, SIO (Service d'interprétation d'urgence) | 24/7 service available; Bill 96 affects language requirements |
| **NS** | Telephone interpreting funded for physicians | Free to doctors seeing LEP patients |
| **PEI** | Telephone interpreting funded for physicians | Similar to NS |
| **NL / NB** | No central program | Hospital-by-hospital |
| **YT / NT / NU** | Indigenous language programs, territorial health services | Limited interpreter pools |

---

## 6. Gap Analysis — "911 for Translation" Positioning

### What exists today
| Capability | Covered? | Who |
|-----------|----------|-----|
| 24/7 on-demand phone interpretation | ✅ | LanguageLine, MCIS, CanTalk, Boostlingo |
| Free to end user | ✅ | BC PLS (BC only), some refugee programs |
| Available in any province | ❌ | No single service covers all Canada |
| Mobile app for community use | ❌ | All major services are enterprise/business-to-business |
| Consumer dial-in (no employer needed) | ❌ | Only LanguageLine pay-as-you-go ($3.95/min — expensive) |
| Dual healthcare + everyday context | ❌ | Healthcare services are siloed from consumer tools |
| AI + human hybrid (cost-efficient) | ⚠️ | Opalite (US-only), Boostlingo has AI pilot |
| Indigenous language coverage | ⚠️ | NWT/NU have programs but thin; MCIS has some |
| 911 dispatch integration | ⚠️ | Toronto uses LanguageLine; not universal |

### The "911 for Translation" vision — TranslateUs opportunity

**What users need in every setting:**
- **Dial-a-number or tap-an-app** → connected to an interpreter in seconds
- **Works everywhere:** hospital, clinic, pharmacy, 911, school, social services, community centre, home
- **Available to anyone** — no employer/enterprise contract required
- **PHIPA/PIPEDA compliant** with Canadian data residency
- **Free or low-cost to the user** (subsidized by institutions, government, or membership)
- **Bilingual with Indigenous language support**
- **AI-powered for cost efficiency** with human escalation for medical/legal

**The market gap is real:**
- 689,725 Canadians cannot converse in English or French (2021 Census)
- 8.5 million (23.2%) have a non-official mother tongue
- LEP patients experience hospital harm at a **30% higher rate** (CIHI)
- No existing service addresses both the **healthcare compliance** need and the **consumer accessibility** need in one product

---

## 7. Key Takeaways for TranslateUs

### What to build
A mobile-first, Canadian-hosted live interpretation platform with:
- **Instant connect** — <30 seconds to an interpreter (like 911)
- **AI tier** for routine/low-risk conversations ($0.30-0.90/min or flat fee)
- **Human tier** for medical/legal/high-stakes ($1-3/min)
- **PHIPA/PIPEDA compliant** with Canadian data residency
- **Works across settings** — healthcare, community, 911, everyday

### Pricing reference (target to beat)
| Competitor | Rate | TranslateUs Target |
|-----------|------|--------------------|
| LanguageLine pay-as-you-go | $3.95/min | **$1-2/min** (human); free/AI tier for basic |
| Opalite AI | $0.30-0.90/min | Match or undercut with Canadian hosting |
| Propio (group rate) | $0.49-0.85/min | Compete on availability + community access |
| Care to Translate | $21.99-$799/mo | **Free for individuals** (institution-paid) |

### Compliance checklist
- [ ] Register as a health information custodian (or partner with one)
- [ ] Canadian data residency (AWS Canada or similar)
- [ ] PHIPA compliance framework
- [ ] PIPEDA compliance
- [ ] SOC 2 Type II (industry expectation for scale)
- [ ] Interpreter screening + certification tracking
- [ ] NSGCIS or equivalent community interpreting standard

---

*End of market research — TranslateUs initial landscape scan.*