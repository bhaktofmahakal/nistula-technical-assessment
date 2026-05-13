## Question A — Immediate Response

Hi, I’m really sorry you’re dealing with this right now, especially this late. I’m contacting our on-duty caretaker immediately and marking this as urgent. They should reach you in about 15–20 minutes; if there is any delay, I’ll keep you updated here every few minutes until it’s resolved.

This wording leads with empathy and acknowledges the guest’s immediate stress.  
It gives a concrete action and ETA instead of a vague “we’ll check.”  
It avoids refund or compensation promises that only a human manager can authorize.

## Question B — System Response

At 3am, the inbound message is classified as `complaint`. Confidence scoring then applies the complaint penalty, drops below `0.60`, and forces `action = escalate`.  

The escalation workflow runs immediately:
1. An incident webhook is sent to the on-call caretaker through WhatsApp/SMS with guest name, property, booking reference, and raw complaint text.
2. The property manager receives a parallel push notification and SMS with severity `urgent`.
3. The conversation record is updated to `status = escalated`, and an `urgent` tag is attached for queue prioritization.
4. A 30-minute acknowledgement timer starts.
5. If no human marks the escalation as `acknowledged` before timeout, escalation level increases: owner is notified, and the guest receives a second proactive update confirming active follow-up.
6. Every state transition and outbound notification is timestamped and logged against the linked reservation/conversation trail for auditability.

## Question C — Pattern Detection & Prevention

The third hot water complaint in two months should trigger prevention logic, not only reactive handling.

Each complaint is categorized using keyword extraction into a normalized issue taxonomy (`hot_water`, `ac`, `wifi`, etc.) and stored with property ID and timestamp. A rules engine evaluates recurrence by property + category over rolling windows:
- At 2 complaints: auto-alert property manager with a compact pattern summary (count, dates, affected reservations, recent notes).
- At 3 complaints: open a maintenance ticket automatically and notify owner with priority escalation context.

Before every check-in, the system sends a 24-hour pre-arrival checklist to the caretaker that includes historically recurrent issues for that property (for Villa B1: hot water verification required).  

Ops dashboard surfaces complaint recurrence rate by property and category, so teams can prioritize systemic fixes and measure whether interventions reduce repeat incidents.
