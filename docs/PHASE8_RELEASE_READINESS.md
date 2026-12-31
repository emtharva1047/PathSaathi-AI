# Phase 8 — Release Readiness and Deployment Gate

**Owner-approved release window:** 19–31 December 2026 (Days 48–60).  
**Status checked:** 21 December 2026 (Day 50/60).  
**Deadline:** 31 December 2026. This checklist does not extend the 60-day plan.

This document is the release gate for the portfolio deployment. A green CI run is necessary but is not evidence that the application is safe for real family data or that a hosted deployment works.

## Verified repository baseline

- Main head at this review: `60a62f499811ac668186a550a3640e6bdc947528`.
- GitHub Actions push run [#252](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/50437128263) completed successfully for that commit. The `checks` job reports successful completion for dependency installation, Python compilation, Ruff, Pytest and the live FastAPI/Streamlit health-client smoke check.
- Open [PR #69](https://github.com/emtharva1047/PathSaathi-AI/pull/69) hardens family-session API path identifiers. It is not merged; do not treat its changes as part of main until its own checks are verified and it is merged.
- [Issue #56](https://github.com/emtharva1047/PathSaathi-AI/issues/56) remains open: the Streamlit family-session consent/token handoff/save/reload/withdrawal journey, callback request queue and retention/deletion controls are not complete.
- [Issue #11](https://github.com/emtharva1047/PathSaathi-AI/issues/11) tracks production PostgreSQL, migrations and deployment.
- The authorised SIH dummy outcome dataset remains unavailable ([issue #5](https://github.com/emtharva1047/PathSaathi-AI/issues/5)); all demo fixtures must remain clearly synthetic.
- Human Marathi review and target-user/device accessibility validation remain open ([issue #14](https://github.com/emtharva1047/PathSaathi-AI/issues/14)).

## Deployment topology

Deploy the Python API and Streamlit UI as separate services. Streamlit is not a native Vercel application; select a host that supports a persistent Python Streamlit process. The API host must support Python 3.12, ASGI/ Uvicorn and outbound database connectivity. Use a managed PostgreSQL service only after credentials, network policy, migrations and backup ownership are confirmed.

The browser-facing Streamlit service should call the API through HTTPS using `PATHSAATHI_API_URL`. The API must bind to `0.0.0.0` and the platform-provided port. Do not hardcode hostnames, ports, database credentials or API secrets into source files.

## Environment configuration

| Variable | Service | Release requirement |
|---|---|---|
| `APP_ENV` | API | Set to the host's production environment label; never rely on development defaults. |
| `APP_NAME` | API | Non-empty display/service name. |
| `API_HOST` | API | `0.0.0.0` inside the service container/host. |
| `API_PORT` | API | Platform-provided port, validated in the range 1–65535. |
| `PATHSAATHI_DATABASE_URL` | API | Secret-managed PostgreSQL SQLAlchemy URL with the compatible Psycopg 3 driver installed. Never commit this value. |
| `DATABASE_ECHO` | API | Explicitly `false` in production; SQL parameter logging may disclose sensitive data. |
| `PATHSAATHI_API_URL` | Streamlit | Public HTTPS base URL of the deployed API, without embedded credentials, query or fragment. |

The default SQLite URL is for local development only. Do not use a local SQLite file as the production database for independently scaled services.

## Release gates

### Gate A — code and CI

- [x] Confirm main head and latest push workflow.
- [x] Confirm compileall, Ruff, Pytest and live-process smoke-check steps succeeded in run #252.
- [x] Review and merge PR [#69](https://github.com/emtharva1047/PathSaathi-AI/pull/69) as [4d4f82a](https://github.com/emtharva1047/PathSaathi-AI/commit/4d4f82a5125d220d409e83c288481412d1f4d58f) after PR Actions run [#253](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/50511620163) passed compilation, Ruff, Pytest and the live-stack smoke check.
- [ ] Verify merged-main push run [#256](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/50720878380); it was queued at the Day 50 review.
- [ ] Ensure no committed secrets, local database files, real learner records or unlabelled synthetic outcomes.

### Gate B — database and operations

- [ ] Add/verify Alembic migrations from an empty PostgreSQL database; do not rely on import-time or startup schema creation.
- [ ] Verify indexes, transaction boundaries, connection pooling and bounded connection lifetime.
- [ ] Configure credentials through host secret management and rotate any credential exposed during setup.
- [ ] Document backup frequency, restore owner, restore procedure and a tested recovery point.
- [ ] Confirm logs exclude bearer tokens, personal responses, database URLs and request bodies containing family data.
- [ ] Configure HTTPS, CORS allow-list, health checks, rate limits and environment separation.
- [ ] Verify the deployed API's health and read-only catalogue endpoints against PostgreSQL.

### Gate C — product and privacy

- [ ] Complete the Streamlit family-session journey only after explicit learner and parent persistence consent is captured separately.
- [ ] Hand each participant only their own capability through a private channel; never display both tokens together in a public screen or logs.
- [ ] Verify save, reload, role isolation, consent withdrawal and write blocking after withdrawal.
- [ ] Implement truthful callback request capture. Until an approved counsellor endpoint is connected, clearly state that a request is recorded but not delivered.
- [ ] Define and implement retention/deletion handling and production authentication/authorisation before any real family data is accepted.
- [ ] Keep admin views aggregate-only, enforce small-cohort suppression and restrict access to authorised administrators.
- [ ] Keep outcome numbers hidden unless the exact metric, cohort, geography, period, denominator and provenance are verified.
- [ ] Obtain fluent Marathi review and real-device accessibility/usability evidence before claiming language or accessibility validation.

### Gate D — deployed end-to-end evidence

- [ ] Deploy API and Streamlit independently with separate environment variables.
- [ ] Verify API health from the Streamlit host, not only from a developer machine.
- [ ] Verify UI → API → PostgreSQL reads/writes using synthetic test accounts and records only.
- [ ] Verify API outage behaviour, invalid configuration, database outage and recovery.
- [ ] Run the full automated suite against the release commit and retain the Actions URL.
- [ ] Capture dated screenshots and a short demo recording with synthetic data only.
- [ ] Publish architecture/deployment diagram, setup instructions, demo script, limitations and resume-ready project summary.

## Explicit non-goals for this release

- No claim of live counsellor delivery without a real connected partner.
- No claim of production identity verification from prototype bearer tokens.
- No real learner/parent/minor data in the public demo.
- No invented placement, earnings, fees, safety or job-security facts while the SIH dataset is unavailable.
- No claim of WCAG conformance or validated Marathi UX without the required human/device review.
- No claim that a successful CI run proves hosted PostgreSQL or public deployment works.

## Day 49 decision

The repository's main-branch CI is green at the recorded head, but the application is **not release-ready for real family data**. The highest-risk remaining product work is the family-session Streamlit integration and privacy/identity controls in issue #56. Deployment work in issue #11 must be limited to synthetic-data portfolio validation until those controls are implemented and reviewed. Keep the deadline fixed at 31 December 2026.


## Day 50 update — 21 December 2026

The family-session API client now rejects unsafe session and prompt path identifiers before network access. PR #69 was merged after its dedicated CI run #253 passed. This is a client-side hardening change only: the Streamlit save/reload/withdrawal journey, callback queue, retention/deletion and production participant authentication remain open. Merged-main run #256 was queued when this document was updated, so the new main head is not yet declared green. The release remains unsuitable for real family data, and the 31 December 2026 deadline is unchanged.


## Final-day review — 31 December 2026

The latest main commit reviewed for the fixed deadline was `87cf6e94861935c2085396f37ea8513644caf5a1`. Its merged-main push workflow [#283](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/52215952111) completed successfully, including dependency installation, compileall, Ruff, Pytest and the live FastAPI/Streamlit health-client smoke check.

This does not satisfy the production release gates above. The deployed API/Streamlit topology, PostgreSQL migration/backup/restore operations and end-to-end hosted flow have not been verified. The latest family-session UI records local follow-up requests but does not deliver them; prototype bearer capabilities are not identity verification. Retention/deletion, independent consent safeguards and production authentication remain open in issue #56. Retrieval-grounded LLM/PDF and aggregate admin analytics/access control remain outstanding in the roadmap. The authorised SIH dataset (#5) and human Marathi/device validation (#14) are still external dependencies.

**Decision at the 31 December 2026 deadline:** report a tested portfolio prototype with a green CI run, not a production deployment or fully completed SIH solution. Keep synthetic data only. Do not accept real learner/family/minor data. No deadline extension is made by this record.
