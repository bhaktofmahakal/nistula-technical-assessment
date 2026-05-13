import re

from src.models.message import QueryType


COMPLAINT: QueryType = "complaint"
GENERAL_ENQUIRY: QueryType = "general_enquiry"
POST_SALES_CHECKIN: QueryType = "post_sales_checkin"
PRE_SALES_AVAILABILITY: QueryType = "pre_sales_availability"
PRE_SALES_PRICING: QueryType = "pre_sales_pricing"
SPECIAL_REQUEST: QueryType = "special_request"

CLASSIFICATION_RULES: tuple[tuple[QueryType, tuple[re.Pattern[str], ...]], ...] = (
    (
        COMPLAINT,
        (
            re.compile(r"\b(complaint|angry|unacceptable|refund|dirty|smell|leak|broken)\b"),
            re.compile(r"\b(no|not|isn't|isnt|doesn't|doesnt)\s+.*\b(hot water|water|ac|a/c|air conditioning|wifi|wi-fi|power)\b"),
            re.compile(r"\b(hot water|ac|a/c|air conditioning|wifi|wi-fi|power)\s+.*\b(not working|down|broken|failed|issue|problem)\b"),
        ),
    ),
    (
        POST_SALES_CHECKIN,
        (
            re.compile(r"\b(check[\s-]?in|checked in|check[\s-]?out|arrival|arrive|key|keys|directions?|address)\b"),
            re.compile(r"\b(wifi|wi-fi|password|caretaker|housekeeping)\b"),
        ),
    ),
    (
        SPECIAL_REQUEST,
        (
            re.compile(r"\b(chef|cook|decor|decoration|birthday|anniversary|late check[\s-]?out|early check[\s-]?in)\b"),
            re.compile(r"\b(extra bed|baby cot|crib|dietary|vegan|parking|airport pickup|cab|taxi)\b"),
        ),
    ),
    (
        PRE_SALES_AVAILABILITY,
        (
            re.compile(r"\b(available|availability|vacant|vacancy|dates?|nights?|book|booking)\b"),
            re.compile(r"\b(from|between)\s+\w+\s+\d{1,2}\b"),
        ),
    ),
    (
        PRE_SALES_PRICING,
        (
            re.compile(r"\b(price|pricing|rate|rates|tariff|cost|charge|charges|discount|offer)\b"),
            re.compile(r"\b(inr|rs\.?|rupees?)\b"),
        ),
    ),
)


def classify_message(message_text: str) -> QueryType:
    normalised_text = message_text.lower().strip()
    for query_type, patterns in CLASSIFICATION_RULES:
        if any(pattern.search(normalised_text) for pattern in patterns):
            return query_type
    return GENERAL_ENQUIRY


def classify_query(message_text: str) -> QueryType:
    return classify_message(message_text)
