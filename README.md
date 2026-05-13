# Nistula Technical Assessment

FastAPI webhook service that classifies inbound guest messages, drafts a response using Claude, computes a confidence score, and decides whether to auto-send, route for agent review, or escalate.

## Setup

1. Clone the repository and move into it.
2. Create and activate a virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy environment template and set your key/model:
   ```bash
   copy .env.example .env
   ```
   Ensure `.env` contains:
   ```env
   ANTHROPIC_API_KEY=your_key_here
   ANTHROPIC_MODEL=claude-sonnet-4-20250514
   ```
5. Start the API:
   ```bash
   uvicorn src.main:app --reload
   ```

## Endpoints

- `GET /health` → `{"status":"ok"}`
- `POST /webhook/message` → returns:
  - `message_id`
  - `query_type`
  - `drafted_reply`
  - `confidence_score`
  - `action`

## Manual testing with curl

### 1. Availability enquiry (`pre_sales_availability`)
```bash
curl -X POST "http://127.0.0.1:8000/webhook/message" ^
  -H "Content-Type: application/json" ^
  -d "{\"source\":\"whatsapp\",\"guest_name\":\"Rahul Sharma\",\"message\":\"Is the villa available from April 20 to 24?\",\"timestamp\":\"2026-05-05T10:30:00Z\",\"booking_ref\":\"NIS-2024-0891\",\"property_id\":\"villa-b1\"}"
```

### 2. Post check-in WiFi request (`post_sales_checkin`)
```bash
curl -X POST "http://127.0.0.1:8000/webhook/message" ^
  -H "Content-Type: application/json" ^
  -d "{\"source\":\"airbnb\",\"guest_name\":\"Maya Patel\",\"message\":\"Hi, we checked in and need the WiFi password.\",\"timestamp\":\"2026-05-06T13:00:00Z\",\"booking_ref\":\"NIS-2024-1020\",\"property_id\":\"villa-b1\"}"
```

### 3. AC complaint (`complaint` → `escalate`)
```bash
curl -X POST "http://127.0.0.1:8000/webhook/message" ^
  -H "Content-Type: application/json" ^
  -d "{\"source\":\"instagram\",\"guest_name\":\"Arjun Singh\",\"message\":\"The AC is not working and the room is very hot.\",\"timestamp\":\"2026-05-06T23:10:00Z\",\"booking_ref\":\"NIS-2024-1099\",\"property_id\":\"villa-b1\"}"
```

## Confidence scoring

Base score starts at `1.0` and deductions are applied:

- `complaint`: `-0.50`
- `special_request`: `-0.20`
- Drafted reply shorter than 50 chars: `-0.15`
- Vague user terms (`anything`, `something`, `etc.`): `-0.05`
- Missing `booking_ref`: `-0.05`
- Source is `instagram`: `-0.05`

Final score is clamped to `[0.0, 1.0]` and rounded to 2 decimals.

Action routing:

- `escalate` always for `complaint`
- `auto_send` when score `> 0.85`
- `agent_review` when score is `0.60` to `0.85` (inclusive)
- `escalate` when score `< 0.60`

## Design decisions

1. **Local classifier instead of Claude for query type**  
   Query-type routing is deterministic and latency-sensitive. Local regex/keyword classification is faster, cheaper, and easier to reason about than calling an LLM for a fixed taxonomy.

2. **`httpx` over Anthropic SDK**  
   The service calls Anthropic directly using async HTTP to keep dependencies minimal and make request/response behavior explicit (headers, payload shape, timeout handling, and upstream failure mapping).

## Database schema

See `schema.sql` for PostgreSQL DDL covering:
- canonical guest identity
- channel identity mapping
- reservations
- conversations
- message/event logging with AI confidence and routing outcome
