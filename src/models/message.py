from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

SourceChannel = Literal["whatsapp", "booking_com", "airbnb", "instagram", "direct"]
QueryType = Literal[
    "pre_sales_availability",
    "pre_sales_pricing",
    "post_sales_checkin",
    "special_request",
    "complaint",
    "general_enquiry",
]
ActionType = Literal["auto_send", "agent_review", "escalate"]


class InboundMessage(BaseModel):
    source: SourceChannel
    guest_name: str = Field(min_length=1)
    message: str = Field(min_length=1)
    timestamp: datetime
    booking_ref: str | None = None
    property_id: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class NormalisedMessage(BaseModel):
    message_id: UUID
    source: SourceChannel
    guest_name: str
    message: str
    timestamp: datetime
    booking_ref: str | None = None
    property_id: str
    query_type: QueryType


class WebhookResponse(BaseModel):
    message_id: UUID
    query_type: QueryType
    drafted_reply: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    action: ActionType

    model_config = ConfigDict(extra="forbid")
