CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE guests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX guests_phone_unique_idx
    ON guests (phone)
    WHERE phone IS NOT NULL;

CREATE TABLE channel_identities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    guest_id UUID NOT NULL REFERENCES guests(id) ON DELETE CASCADE,
    channel TEXT NOT NULL CHECK (channel IN ('whatsapp', 'booking_com', 'airbnb', 'instagram', 'direct')),
    channel_guest_id TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (channel, channel_guest_id)
);

CREATE INDEX channel_identities_guest_id_idx ON channel_identities (guest_id);

CREATE TABLE reservations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_ref TEXT NOT NULL UNIQUE,
    guest_id UUID NOT NULL REFERENCES guests(id) ON DELETE RESTRICT,
    property_id TEXT NOT NULL,
    check_in DATE,
    check_out DATE,
    status TEXT CHECK (status IN ('confirmed', 'cancelled', 'completed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX reservations_guest_id_idx ON reservations (guest_id);
CREATE INDEX reservations_property_id_idx ON reservations (property_id);

CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    guest_id UUID NOT NULL REFERENCES guests(id) ON DELETE RESTRICT,
    reservation_id UUID REFERENCES reservations(id) ON DELETE SET NULL,
    channel TEXT NOT NULL CHECK (channel IN ('whatsapp', 'booking_com', 'airbnb', 'instagram', 'direct')),
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved', 'escalated')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX conversations_guest_id_idx ON conversations (guest_id);
CREATE INDEX conversations_reservation_id_idx ON conversations (reservation_id);
CREATE INDEX conversations_status_updated_at_idx ON conversations (status, updated_at DESC);

CREATE TABLE messages (
    id UUID PRIMARY KEY,
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    direction TEXT NOT NULL CHECK (direction IN ('inbound', 'outbound')),
    source_channel TEXT NOT NULL CHECK (source_channel IN ('whatsapp', 'booking_com', 'airbnb', 'instagram', 'direct')),
    raw_text TEXT NOT NULL,
    query_type TEXT,
    ai_confidence_score NUMERIC(4,2),
    drafted_reply TEXT,
    action TEXT CHECK (action IN ('auto_send', 'agent_review', 'escalate')),
    delivery_status TEXT CHECK (delivery_status IN ('pending', 'sent', 'failed')),
    sent_by TEXT CHECK (sent_by IN ('ai', 'agent')),
    agent_edited BOOLEAN NOT NULL DEFAULT false,
    timestamp TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX messages_conversation_id_timestamp_idx ON messages (conversation_id, timestamp DESC);
CREATE INDEX messages_query_type_idx ON messages (query_type);
CREATE INDEX messages_action_idx ON messages (action);
CREATE INDEX messages_delivery_status_idx ON messages (delivery_status);

COMMENT ON TABLE guests IS 'Canonical guest profile table; one row per real guest to avoid duplicate guest entities across channels.';
COMMENT ON TABLE channel_identities IS 'Maps each external channel identity to a single guest so cross-channel message history resolves to one person.';
COMMENT ON TABLE reservations IS 'Reservation facts keyed by booking_ref, tied to the canonical guest and property for operational context.';
COMMENT ON TABLE conversations IS 'Session-level container for a guest interaction stream, optionally linked to a reservation, with lifecycle status for triage.';
COMMENT ON TABLE messages IS 'Immutable message/event log for inbound and outbound communication, including AI classification, confidence, draft, and routing outcome.';

-- DESIGN NOTE:
-- The hardest design choice is decoupling identity from communication channel. A guest may contact us on WhatsApp today and Instagram tomorrow,
-- so guests must stay canonical while channel_identities tracks platform-specific identifiers and preserves a single source of truth.
-- Conversations sit between guests and messages because issue handling is session-oriented, not message-oriented, and often starts before a reservation is confirmed.
-- This avoids over coupling messages to reservations while still allowing reservation linkage when a booking_ref is known.
