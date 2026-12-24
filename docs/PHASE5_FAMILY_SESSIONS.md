# Phase 5 — Family Session Persistence, Consent and API

**Implementation window:** Days 30–36, 1–7 December 2026  
**Day 36 status (7 December):** consent-gated persistence, role-scoped API endpoints and a dependency-free API client are merged and validated. Streamlit integration and the callback request queue remain outstanding.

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


## Validation update — 7 December 2026 (Day 36/60)

- [x] Merge the dependency-free family-session API client in [PR #59](https://github.com/emtharva1047/PathSaathi-AI/pull/59), commit [919faf5](https://github.com/emtharva1047/PathSaathi-AI/commit/919faf5662a4f0bfb6e91147c299ad6ec35fd2e9).
- [x] Verify PR Actions run [#230](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/47471944641): compileall, Ruff, 340 Pytest tests and live Streamlit/FastAPI smoke check passed; two dependency deprecation warnings were reported.
- [x] Verify merged-main Actions run [#231](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/47604441363): compileall, Ruff, 340 Pytest tests and live Streamlit/FastAPI smoke check passed.
- [ ] Streamlit consent, separate private token handoff, save/reload and withdrawal workflow.
- [ ] Truthful counsellor callback/follow-up queue; no partner delivery is connected.
- [ ] Retention/deletion controls and production authentication/access safeguards.

The API client is transport infrastructure only. It does not constitute a completed Streamlit integration or a live counsellor connection. Keep synthetic data only; the prototype tokens are not identity verification. The 31 December 2026 deadline remains fixed.


## API client hardening — 21 December 2026 (Day 50/60)

- [x] Reject unsafe session identifiers in participant reads and consent updates before making a request.
- [x] Reject unsafe session and prompt identifiers in response writes before making a request.
- [x] Restrict path identifiers to ASCII letters, digits, underscore and hyphen, with a 128-character maximum. This prevents slash, dot-segment, query, fragment and percent-encoding path manipulation at the client boundary.
- [x] Merge [PR #69](https://github.com/emtharva1047/PathSaathi-AI/pull/69) as [4d4f82a](https://github.com/emtharva1047/PathSaathi-AI/commit/4d4f82a5125d220d409e83c288481412d1f4d58f); PR Actions run [#253](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/50511620163) passed compileall, Ruff, Pytest and the live-stack smoke check.

This validation closes a client-side path-construction gap; it does not replace server-side authorisation. The Streamlit workflow still does not persist answers through this client. Both bearer capabilities are still returned by the prototype bootstrap endpoint to its creator, so this is not secure participant enrolment or identity verification. Do not use real family data.


## Streamlit integration increment — 22 December 2026 (Day 51/60)

PR [#70](https://github.com/emtharva1047/PathSaathi-AI/pull/70) adds a bilingual persistent-session panel below the existing session-only family conversation. The panel:

- requires separate learner and parent persistence-consent declarations before calling session creation;
- displays the two role-scoped bootstrap capabilities for this synthetic prototype and allows each role to enter its own token;
- reads the server-filtered response view and only renders prompts owned by the selected role plus shared prompts;
- supports saving answered/empty states, recording skipped states and withdrawing persistence consent;
- retains the existing session-only conversation when the API is unavailable.

**Security boundary:** the two checkboxes are declarations, not independently authenticated consent. The current API returns both participant tokens to the creator; the UI therefore remains a local synthetic demonstration, not real-world identity verification. Tokens are held in Streamlit server-side session state during the active browser session and are not written to the project database by this UI. Production requires secure separate participant enrolment/handoff, token lifecycle controls, TLS, access logging review, consent evidence appropriate to minors, retention/deletion procedures and legal/privacy review.

The PR is open and its latest GitHub Actions checks have not yet been observed. No merge or passing test result is claimed. Callback queue, deletion/retention controls and production authentication remain outstanding. Do not use real family data.


## Streamlit persistent-session integration — 24 December 2026 (Day 53/60)

- [x] Merge [PR #70](https://github.com/emtharva1047/PathSaathi-AI/pull/70) as [a9ce8ef](https://github.com/emtharva1047/PathSaathi-AI/commit/a9ce8ef8f74a27fb5f7e588d332a766e5c4791b5).
- [x] Verify PR Actions run [#269](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/51262435093): compileall, Ruff, **377 Pytest tests** and live FastAPI/Streamlit process smoke check passed; one Starlette/httpx deprecation warning was emitted.
- [x] Add bilingual dual-consent declarations, participant role/token entry, authorised reload, role-visible response save/skip and persistence withdrawal in Streamlit.
- [x] Keep the session-only conversation usable when the persistent API is offline.

The GitHub Actions run validated the PR merge ref; no separate post-merge `push` run for the squash commit was returned by the Actions lookup. The UI remains a local synthetic demonstration: the bootstrap API returns both tokens to its creator, checkboxes do not authenticate independent consent, and the prototype must not be used with real learner/family data.

**Still outstanding:** truthful counsellor callback/follow-up queue; retention/deletion controls; secure participant enrolment, token expiry/rotation/revocation and production authentication; human Marathi/device/accessibility validation. No live counsellor delivery is connected. Issue #56 remains open. The 31 December 2026 deadline is unchanged.
