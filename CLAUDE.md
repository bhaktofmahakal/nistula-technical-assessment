# Nistula Technical Assessment — Claude Code Prompt

Build the complete Nistula Summer 2026 Technical Assessment. Staff-level production code. No unnecessary comments. No boilerplate fluff. No over-engineering. Ship exactly what is asked.

---

## Repository Structure to Create

```
nistula-technical-assessment/
├── .env.example
├── .gitignore
├── README.md
├── thinking.md
├── schema.sql
├── requirements.txt          # if Python
├── src/
│   ├── main.py               # FastAPI entry point
│   ├── config.py             # env/settings
│   ├── models/
│   │   └── message.py        # Pydantic models
│   ├── services/
│   │   ├── classifier.py     # query type classifier
│   │   ├── claude_service.py # Claude API integration
│   │   └── confidence.py     # confidence scoring logic
│   └── routers/
│       └── webhook.py        # POST /webhook/message
```

Use **Python + FastAPI**. Use `httpx` for async HTTP. Use `python-dotenv` for env. Use `uuid` stdlib for IDs.

---

## Part 1 — Webhook Endpoint

### `src/config.py`
Load and validate env vars on startup. Fail fast if `ANTHROPIC_API_KEY` is missing. Export a single `settings` object.

### `src/models/message.py`
Two Pydantic v2 models:

**InboundMessage** — matches the exact webhook payload:
```json
{
  "source": "whatsapp",
  "guest_name": "Rahul Sharma",
  "message": "Is the villa available from April 20 to 24? What is the rate for 2 adults?",
  "timestamp": "2026-05-05T10:30:00Z",
  "booking_ref": "NIS-2024-0891",
  "property_id": "villa-b1"
}
```
`source` must be a `Literal["whatsapp", "booking_com", "airbnb", "instagram", "direct"]`.

**WebhookResponse** — the output:
```json
{
  "message_id": "uuid",
  "query_type": "pre_sales_availability",
  "drafted_reply": "Hi Rahul! Great news...",
  "confidence_score": 0.91,
  "action": "auto_send"
}
```
`action` is derived: `auto_send` if score > 0.85, `agent_review` if 0.60–0.85, `escalate` if below 0.60 or query_type is `complaint`.

**NormalisedMessage** — internal unified schema with `message_id` (UUID4), all inbound fields, plus `query_type`.

### `src/services/classifier.py`

Classify `message_text` into exactly one of:
- `pre_sales_availability`
- `pre_sales_pricing`
- `post_sales_checkin`
- `special_request`
- `complaint`
- `general_enquiry`

Use keyword/pattern matching first (fast, deterministic). Do NOT call Claude for classification — keep it local. Write clear regex/keyword rules. Return `general_enquiry` as fallback.

### `src/services/claude_service.py`

Call `https://api.anthropic.com/v1/messages` directly via `httpx.AsyncClient`. Model: `claude-sonnet-4-20250514`. Max tokens: 400.

System prompt must include the full property context:
```
Property: Villa B1, Assagao, North Goa
Bedrooms: 3 | Max guests: 6 | Private pool: Yes
Check-in: 2pm | Check-out: 11am
Base rate: INR 18,000 per night (up to 4 guests)
Extra guest: INR 2,000 per night per person
WiFi password: Nistula@2024
Caretaker: Available 8am to 10pm
Chef on call: Yes, pre-booking required
Availability April 20-24: Available
Cancellation: Free up to 7 days before check-in

You are Nistula's guest communication assistant. Reply as a warm, professional hospitality brand. Be concise and specific. Never hallucinate information not in context. If uncertain, say so and offer to follow up.
```

User message to Claude must include: guest name, source channel, query type, and the actual message text.

### `src/services/confidence.py`

Implement confidence scoring with documented logic. Base score starts at 1.0. Deductions:
- `complaint` query type: −0.50 (always escalate)
- `special_request`: −0.20 (needs human judgment)
- Claude reply is short (< 50 chars): −0.15 (likely failed to answer)
- Message contains vague terms ("anything", "something", "etc."): −0.05
- No booking_ref provided: −0.05
- Source is `instagram`: −0.05 (informal channel, tone risk)

Clamp final score to [0.0, 1.0]. Return float rounded to 2 decimal places.

### `src/routers/webhook.py`

Single route: `POST /webhook/message`

Pipeline:
1. Validate inbound payload
2. Generate `message_id` (UUID4)
3. Classify → `query_type`
4. Build `NormalisedMessage`
5. Call Claude
6. Score confidence
7. Derive `action`
8. Return `WebhookResponse`

Handle errors: if Claude call fails, return HTTP 502 with `{"error": "upstream_failure", "detail": "..."}`. If payload invalid, FastAPI handles 422 automatically.

### `src/main.py`

Mount router. Add startup log. No middleware bloat. CORS only if needed. Health check at `GET /health` returning `{"status": "ok"}`.

### `.env.example`
```
ANTHROPIC_API_KEY=sk-ant-...
```

### `requirements.txt`
```
fastapi
uvicorn[standard]
httpx
pydantic
pydantic-settings
python-dotenv
```

---

## Part 2 — schema.sql

Write PostgreSQL DDL. Use `UUID` primary keys throughout. Use `TIMESTAMPTZ` for all timestamps. Add indexes where reads will be frequent. No ORM, raw SQL only.

Tables required:

**guests**
- `id UUID PK`
- `name TEXT NOT NULL`
- `email TEXT`
- `phone TEXT`
- Unique index on phone. One guest record regardless of how many channels they contact from.
- `created_at TIMESTAMPTZ DEFAULT now()`

**channel_identities**
- `id UUID PK`
- `guest_id UUID FK → guests`
- `channel TEXT NOT NULL` (whatsapp, booking_com, airbnb, instagram, direct)
- `channel_guest_id TEXT NOT NULL` (their ID on that platform)
- UNIQUE(`channel`, `channel_guest_id`)
- This is how you link one guest across multiple channels.

**reservations**
- `id UUID PK`
- `booking_ref TEXT UNIQUE NOT NULL`
- `guest_id UUID FK → guests`
- `property_id TEXT NOT NULL`
- `check_in DATE`, `check_out DATE`
- `status TEXT` (confirmed, cancelled, completed)
- `created_at TIMESTAMPTZ DEFAULT now()`

**conversations**
- `id UUID PK`
- `guest_id UUID FK → guests`
- `reservation_id UUID FK → reservations NULLABLE`
- `channel TEXT NOT NULL`
- `status TEXT NOT NULL DEFAULT 'open'` (open, resolved, escalated)
- `created_at TIMESTAMPTZ DEFAULT now()`
- `updated_at TIMESTAMPTZ DEFAULT now()`

**messages**
- `id UUID PK` (this is the `message_id` from webhook)
- `conversation_id UUID FK → conversations`
- `direction TEXT NOT NULL` (inbound, outbound)
- `source_channel TEXT NOT NULL`
- `raw_text TEXT NOT NULL`
- `query_type TEXT`
- `ai_confidence_score NUMERIC(4,2)`
- `drafted_reply TEXT`
- `action TEXT` (auto_send, agent_review, escalate)
- `delivery_status TEXT` (pending, sent, failed)
- `sent_by TEXT` (ai, agent) — NULL if inbound
- `agent_edited BOOLEAN DEFAULT false`
- `timestamp TIMESTAMPTZ NOT NULL`
- `created_at TIMESTAMPTZ DEFAULT now()`

Add SQL comments on every table explaining the design decision. At the end, add a `-- DESIGN NOTE:` block (3–4 sentences) on the hardest decision made: separating `guests` from `channel_identities` for cross-channel identity resolution, and why `conversations` sits between guests and messages rather than linking messages directly to reservations.

---

## Part 3 — thinking.md

Write in clean Markdown. Exactly 400 words or under across all three answers. Direct, professional tone. No filler.

### Question A — Immediate Response (write the actual message)

The AI message should:
- Acknowledge the problem immediately and with genuine empathy
- Confirm a human (caretaker) is being contacted right now
- Give a real ETA or honest uncertainty
- Not make refund promises the AI cannot honour
- Be warm but action-oriented — not corporate

Then explain in 2–3 lines: why this wording (urgency acknowledgment + concrete action + no false promises).

### Question B — System Response

Walk through the full automated pipeline triggered on complaint detection at 3am:
1. Query type → `complaint`, score < 0.60 → action = `escalate`
2. Webhook to on-call caretaker (WhatsApp / SMS)
3. Notification to property manager (push + SMS)
4. Conversation flagged `escalated` in DB, `urgent` tag added
5. 30-minute timer starts — if no human marks it `acknowledged`, escalation moves up: owner is notified, guest gets a second message confirming we are still on it
6. All events timestamped and logged against the reservation

### Question C — Pattern Detection & Prevention

Third hot water complaint at Villa B1 in two months:
- System should tag complaints by category (hot water, AC, WiFi, etc.) using keyword extraction
- After 2 complaints of same type at same property → alert property manager with pattern summary
- After 3 → automated maintenance ticket created and owner notified
- Pre-arrival checklist feature: system sends caretaker a checklist 24h before each check-in including items previously flagged — hot water verified, AC tested, etc.
- Dashboard metric: complaint recurrence rate per property per category, visible to ops team

---

## README.md

Include:
1. Setup instructions (clone → pip install → copy .env → uvicorn)
2. How to test with curl (3 example payloads covering different query types)
3. Confidence scoring logic explained clearly (what deducts, why)
4. Design decisions: why local classifier instead of Claude, why httpx over anthropic SDK

Keep it clear and honest. Write it like you're onboarding a fellow engineer, not submitting a school project.

---

## Code Quality Rules (non-negotiable)

- No `# This function does X` comments — code must be self-documenting through naming
- No dead code, no TODO stubs unless genuinely noting a known gap
- Every function has a single responsibility
- No hardcoded strings except the property context block (which must be a constant)
- Error messages must be actionable, not generic ("upstream_failure" not "something went wrong")
- Python type hints on every function signature
- No `print()` in production paths — use `logging` or FastAPI's logger
- Test locally with at least these 3 payloads before considering done:
  - Availability enquiry (pre_sales_availability)
  - Post check-in WiFi request (post_sales_checkin)  
  - Complaint about AC (complaint → escalate)

---

## What NOT to Do

- Do not use the `anthropic` Python SDK — call the API directly with `httpx` (shows you understand the underlying HTTP)
- Do not add Docker, Makefile, CI config, or any infra not asked for
- Do not add pytest files — testing was done manually per instructions
- Do not add type stubs or mypy config
- Do not return extra fields in the webhook response beyond what is specified
- Do not commit `.env` or any real API key
