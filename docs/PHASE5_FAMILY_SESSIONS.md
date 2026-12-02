# Phase 5 — Family Session Persistence, Consent and API

**Implementation window:** Days 30–36, 1–7 December 2026  
**Day 31 status (2 December):** consent-gated persistence and the first role-scoped API are implemented. Streamlit integration and the callback request queue remain outstanding.

## Data boundary

The Phase 5 schema stores only:
- an opaque family session ID, lifecycle status and timestamps;
- one learner and one parent/guardian participant slot per session, each with its own locale;
- append-only, versioned consent decisions by participant and purpose;
- fixed-prompt option IDs, response status and revision count, attributed to the owning role;
- a SHA-256 hash of each role-scoped participant bearer token.

It does not accept names, phone numbers, email addresses, exact addresses, exact household income, free-text transcripts or identity documents. Raw bearer tokens are returned only by the session-creation response and are not stored in the database.

## Consent contract

- Session creation requires an explicit granted `session_persistence` decision from both participants under a non-empty policy version.
- Missing or declined persistence consent prevents session creation before any rows are staged.
- `counsellor_contact` and `optional_analytics` are separate purposes; neither implies the other or session persistence.
- Later decisions are appended, not overwritten. Withdrawing or declining persistence consent moves the session to `withdrawn`.
- A withdrawn session cannot accept response writes or be reactivated. A new session is required.
- Every response write re-checks that both participants' latest persistence decisions remain granted.

## API contract

All routes are under `/api/v1/family-sessions`.

| Method | Route | Behaviour |
|---|---|---|
| POST | `/` | Create a session after both persistence grants; return separate learner and parent bearer tokens once |
| GET | `/{session_id}` | Require the matching participant token; return participant locales, the caller's own consent history and the caller's own responses plus shared discussion responses |
| PUT | `/{session_id}/responses/{prompt_id}` | Require the matching participant token; save only the caller's role-owned prompt or a shared prompt |
| POST | `/{session_id}/consent` | Append a consent decision for the caller's own role; persistence withdrawal closes the session |

The API accepts only the six prompt IDs and option IDs already defined by the deterministic counselling flow. It derives prompt category and role from that allow-list; clients cannot claim another participant's role or submit arbitrary prompt categories/options. Revision counts are assigned by the server.

## Participant capability tokens

The creation endpoint generates independent high-entropy learner and parent bearer tokens. It stores only SHA-256 hashes and resolves the caller's role from the presented token. The session ID alone does not authorise reads or writes. A participant can read their own role-owned responses and shared responses, but not the other participant's private preference/concern answers or consent history.

**Prototype security limitation:** the bootstrap response returns both tokens to the creator so a local two-person demo can hand them to participants separately. This is not identity verification, secure participant enrolment or a production authentication system. The tokens currently have no expiry or individual rotation endpoint. Do not use real learner/family data or expose this API publicly. Production requires authenticated enrolment, secure per-participant token delivery, expiry/rotation/revocation, rate limiting, TLS, counsellor/admin access controls, retention/deletion policy and legal/privacy review for minors.

## Transaction and error behaviour

The API commits a create, response or consent change as one request transaction and rolls back on validation failure. Missing/invalid bearer credentials return 401; a role attempting another role's prompt returns 403; an unrelated session ID returns 404; invalid consent or response state returns 422. Session reads remain available after persistence withdrawal so participants can see the withdrawn state; all further writes are blocked.

## Remaining work

- Connect Streamlit to the API with explicit two-participant consent, separate token handoff, save/reload and withdrawal states.
- Add the truthful counsellor callback/follow-up request queue. Until a real partner/endpoint is approved and connected, the UI must say the request is recorded locally and has not been delivered to a counsellor.
- Add retention/deletion controls and a production authentication/authorisation design.
- Validate English/Marathi copy with a fluent reviewer and test keyboard, screen-reader, contrast and mobile behaviour with representative users/devices.

The repository leaves commit/rollback to the request service boundary. Tests use synthetic data and isolated SQLite. Production use with minors/family data requires appropriate consent, retention and legal/privacy review. Marathi copy remains draft pending human review.
