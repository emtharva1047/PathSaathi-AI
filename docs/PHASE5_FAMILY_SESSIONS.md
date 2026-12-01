# Phase 5 — Family Session Persistence and Consent

**Implementation window:** Days 30–36, 1–7 December 2026  
**Day 30 status:** persistence/domain foundation implemented; API/UI integration and callback queue remain in progress.

## Data boundary

The first Phase 5 increment adds SQLAlchemy persistence without adding identity or contact data:

- family_sessions: opaque session ID, lifecycle status and timestamps.
- family_participants: one learner and one parent/guardian slot per session, each with its own English/Marathi locale.
- family_consent_records: append-only, versioned decisions by participant and purpose.
- family_responses: fixed-prompt option IDs, response status and revision count, attributed to the owning role. Shared discussion prompts have no single participant owner.

The schema intentionally does not accept names, phone numbers, email addresses, exact addresses, exact household income, free-text transcripts or identity documents.

## Consent contract

- Session creation requires an explicit granted session_persistence decision from both participants under a non-empty policy version.
- Missing or declined persistence consent prevents session creation before any rows are staged.
- counsellor_contact and optional_analytics are separate purposes; neither implies the other or session persistence.
- Later decisions are appended, not overwritten. Withdrawing or declining persistence consent moves the session to withdrawn.
- A withdrawn session cannot accept response writes or be reactivated. A new session is required.
- Every response write re-checks that both participants' latest persistence decisions remain granted.
- The repository leaves commit/rollback to the caller; session, participants and initial consent must be committed together.

## Role and answer integrity

- Database uniqueness permits one learner and one parent slot per session.
- Composite foreign keys prevent consent or response records from referring to a participant in another session.
- A fixed prompt ID cannot be reassigned from learner to parent or vice versa.
- answered, empty and skipped remain distinct. Answered requires option IDs; empty/skipped contain none.
- Revisions update the existing prompt row and retain an explicit revision counter.

## Limitations and next work

This is the persistence/domain layer only. It does not yet expose session-write endpoints or connect the Streamlit family page to persistence. It does not authenticate participant identity. It does not implement callback delivery, counsellor access controls, analytics events, deletion tooling or a production retention schedule.

Next: consent-aware API schemas/endpoints, Streamlit consent and save/reload states, and the truthful callback request queue. Production use with minors/family data requires legal/privacy review, participant verification, retention/deletion policy and access controls. Marathi copy remains draft until fluent human review.
