from uuid import uuid4

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from src.models.message import (
    ActionType,
    InboundMessage,
    NormalisedMessage,
    QueryType,
    WebhookResponse,
)
from src.services.classifier import classify_query
from src.services.claude_service import ClaudeServiceError, generate_reply
from src.services.confidence import calculate_confidence


UPSTREAM_FAILURE_ERROR = "upstream_failure"
AUTO_SEND_THRESHOLD = 0.85
AGENT_REVIEW_THRESHOLD = 0.60

router = APIRouter(prefix="/webhook", tags=["webhook"])


def derive_action(query_type: QueryType, confidence_score: float) -> ActionType:
    if query_type == "complaint":
        return "escalate"
    if confidence_score > AUTO_SEND_THRESHOLD:
        return "auto_send"
    if confidence_score >= AGENT_REVIEW_THRESHOLD:
        return "agent_review"
    return "escalate"


@router.post("/message", response_model=WebhookResponse)
async def receive_message(payload: InboundMessage) -> WebhookResponse | JSONResponse:
    query_type = classify_query(payload.message)
    normalised_message = NormalisedMessage(
        message_id=uuid4(),
        source=payload.source,
        guest_name=payload.guest_name,
        message=payload.message,
        timestamp=payload.timestamp,
        booking_ref=payload.booking_ref,
        property_id=payload.property_id,
        query_type=query_type,
    )

    try:
        drafted_reply = await generate_reply(normalised_message)
    except ClaudeServiceError as exc:
        return JSONResponse(
            status_code=502,
            content={"error": UPSTREAM_FAILURE_ERROR, "detail": str(exc)},
        )

    confidence_score = calculate_confidence(normalised_message, drafted_reply)
    action = derive_action(query_type, confidence_score)

    return WebhookResponse(
        message_id=normalised_message.message_id,
        query_type=query_type,
        drafted_reply=drafted_reply,
        confidence_score=confidence_score,
        action=action,
    )
