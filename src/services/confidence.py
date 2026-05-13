import re

from src.models.message import NormalisedMessage

COMPLAINT_QUERY = "complaint"
SPECIAL_REQUEST_QUERY = "special_request"
INSTAGRAM_SOURCE = "instagram"
VAGUE_TERM_PATTERN = re.compile(r"\b(anything|something|etc\.?)\b")


def calculate_confidence(message: NormalisedMessage, drafted_reply: str) -> float:
    score = 1.0

    if message.query_type == COMPLAINT_QUERY:
        score -= 0.50
    if message.query_type == SPECIAL_REQUEST_QUERY:
        score -= 0.20
    if len(drafted_reply.strip()) < 50:
        score -= 0.15
    if VAGUE_TERM_PATTERN.search(message.message.lower()):
        score -= 0.05
    if not message.booking_ref:
        score -= 0.05
    if message.source == INSTAGRAM_SOURCE:
        score -= 0.05

    return round(min(max(score, 0.0), 1.0), 2)
