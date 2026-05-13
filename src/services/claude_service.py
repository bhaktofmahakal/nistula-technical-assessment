from typing import Any

import httpx

from src.config import settings
from src.models.message import NormalisedMessage

PROPERTY_CONTEXT = """Property: Villa B1, Assagao, North Goa
Bedrooms: 3 | Max guests: 6 | Private pool: Yes
Check-in: 2pm | Check-out: 11am
Base rate: INR 18,000 per night (up to 4 guests)
Extra guest: INR 2,000 per night per person
WiFi password: Nistula@2024
Caretaker: Available 8am to 10pm
Chef on call: Yes, pre-booking required
Availability April 20-24: Available
Cancellation: Free up to 7 days before check-in

You are Nistula's guest communication assistant. Reply as a warm, professional hospitality brand. Be concise and specific. Never hallucinate information not in context. If uncertain, say so and offer to follow up."""

MAX_TOKENS = 400
CONTENT_TYPE_HEADER = "application/json"


class ClaudeServiceError(RuntimeError):
    pass


def build_user_prompt(message: NormalisedMessage) -> str:
    return "\n".join(
        (
            f"Guest name: {message.guest_name}",
            f"Source channel: {message.source}",
            f"Query type: {message.query_type}",
            f"Message text: {message.message}",
        )
    )


async def generate_reply(message: NormalisedMessage) -> str:
    payload = {
        "model": settings.anthropic_model,
        "max_tokens": MAX_TOKENS,
        "system": PROPERTY_CONTEXT,
        "messages": [{"role": "user", "content": build_user_prompt(message)}],
    }
    headers = {
        "x-api-key": settings.anthropic_api_key,
        "anthropic-version": settings.anthropic_version,
        "content-type": CONTENT_TYPE_HEADER,
    }

    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.post(
                settings.anthropic_api_url,
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise ClaudeServiceError(_extract_error_detail(exc.response)) from exc
    except httpx.HTTPError as exc:
        raise ClaudeServiceError(f"Anthropic request failed: {exc}") from exc

    return _extract_reply_text(response.json())


def _extract_error_detail(response: httpx.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        return f"Anthropic API returned HTTP {response.status_code}"

    error = body.get("error")
    if isinstance(error, dict):
        message = error.get("message")
        if isinstance(message, str) and message:
            return f"Anthropic API returned HTTP {response.status_code}: {message}"
    return f"Anthropic API returned HTTP {response.status_code}"


def _extract_reply_text(response_json: dict[str, Any]) -> str:
    content = response_json.get("content")
    if not isinstance(content, list):
        raise ClaudeServiceError("Anthropic response did not include message content")

    text_parts = [
        block.get("text", "").strip()
        for block in content
        if isinstance(block, dict) and block.get("type") == "text"
    ]
    reply = "\n".join(part for part in text_parts if part)
    if not reply:
        raise ClaudeServiceError("Anthropic response did not include text content")
    return reply
