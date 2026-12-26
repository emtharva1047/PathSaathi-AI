# Counsellor follow-up request queue

The prototype records a participant's request for a human follow-up. It does **not** connect to a counsellor, send notifications, collect phone numbers or promise a response.

## API

- `POST /api/v1/family-sessions/{session_id}/follow-up-requests`: requires the participant bearer capability, an active session, and that participant's latest `session_persistence` and `counsellor_contact` decisions both be `granted`.
- `GET /api/v1/family-sessions/{session_id}/follow-up-requests`: returns only requests created by the authenticated participant.
- Allowed reason codes: `income`, `safety`, `job_security`, `progression`, `other`.
- New requests have status `requested`. The schema reserves `pending` and `closed` for a future authorised staff workflow; this increment does not expose an unauthenticated status mutation.
- A participant may have only one open (`requested` or `pending`) request at a time.

## Data minimisation and boundaries

The request stores only an opaque request/session/participant identifier, the participant role and locale, a fixed concern category, status and timestamps. It stores no name, phone, email, address, free-text transcript or other participant's answers. The participant's own consent is checked at request time; a later withdrawal prevents new requests. Existing requests are not proof of delivery or counsellor contact.

The current bootstrap token mechanism is a local synthetic prototype, not identity verification. Do not use real learner/family data. Production needs authenticated enrolment, secure contact capture and sharing consent, staff access control, status transition audit, retention/deletion procedures, notification delivery integration and legal/privacy review for minors. Until a real partner/endpoint exists, user-facing copy must say that the request is recorded locally and has not been delivered.
