# PathSaathi AI — 60-Calendar-Day Delivery Roadmap

**Owner-approved window:** 2 November–31 December 2026 (exactly 60 calendar days)  
**Mode:** Solo developer; resume-first engineering portfolio  
**Cadence:** One scheduled development run per day  
**Work allocation:** Up to four focused hours per day; this is a planning target, not a claim of elapsed runtime  
**Hard deadline:** 31 December 2026. Do not extend the plan without explicit owner approval.  
**Stack:** Python 3.12+, Streamlit, FastAPI, SQLAlchemy 2.x, SQLite locally, PostgreSQL-ready URL configuration, Pandas where justified, Pytest, Ruff, GitHub Actions, retrieval-grounded LLM API and PDF reporting.

## Calendar and phase plan

Day 1 is 2 November 2026. Day 60 is 31 December 2026.

| Phase | Project days | Calendar dates | Scope | Exit evidence | Status |
|---|---:|---|---|---|---|
| 1. Research and requirements | 1–5 | 2–6 Nov | Official SIH26241 review, personas/use cases, SRS, architecture, risks, outcome contract, traceability and acceptance | Requirements mapped, source policy and acceptance baseline | Complete |
| 2. Foundation | 6–12 | 7–13 Nov | Streamlit/FastAPI skeleton, config/logging, SQLAlchemy models, local SQLite, PostgreSQL-ready URL, API health, locale scaffold, read-only catalogue/evidence API, validation and CI | App/API start, explicit schema creation, request-scoped SQLite repositories, safe evidence responses and CI green | Complete (13 Nov) |
| 3. Counselling/profile/pathway | 13–22 | 14–23 Nov | Learner and parent context, guided bilingual prompts, advisory shortlisting, eligibility and source-backed explainers | Deterministic recommendations, eligible/ineligible/unknown outcomes, explainable tests | Complete (23 Nov) |
| 4. Course/outcome explorer | 23–29 | 24–30 Nov | Canonical CSV validation/preview, source-linked qualifications/outcomes, filters and comparisons; organiser mapping only after authorised SIH files arrive | Provenance-aware preview, accurate comparison semantics and explicit external-data boundary | Complete — software gate (30 Nov); SIH mapping blocked by #5 |
| 5. Family counselling/escalation | 30–36 | 1–7 Dec | Shared sessions, distinct learner/parent roles and preferences, consent and callback request workflow | Role separation, consent tests, honest escalation queue | Incomplete carryover — Streamlit consent workflow, callback queue and retention controls remain open in #56 |
| 6. AI and reporting | 37–41 | 8–12 Dec | Retrieval-grounded bilingual Q&A, safe prompts, source display and PDF report | Evidence-backed responses with source/caveat display; report export | In progress — Day 37 design contract recorded; implementation not yet claimed |
| 7. Admin analytics, quality and privacy | 42–47 | 13–18 Dec | Aggregate dashboard, optional self-reported concern shifts, small-cohort suppression, security, data-quality and usability review | Privacy-safe analytics, QA and usability evidence | Not started |
| 8. Portfolio release | 48–60 | 19–31 Dec | Production database configuration, deployment, CI, docs, screenshots, diagrams, demo script, resume summary, limitations and end-to-end validation | Deployed API/UI, verified persistence, E2E smoke tests and portfolio evidence | Not started |

## Database and deployment sequence

**Phase 2 (local development):**
- SQLAlchemy 2.x models and repository adapters are part of the foundation.
- SQLite is the default local database (sqlite:///./data/pathsaathi.db).
- Schema creation is explicit; importing modules must not create files or open database connections.
- PATHSAATHI_DATABASE_URL accepts a PostgreSQL-compatible SQLAlchemy URL. The optional postgres dependency extra installs Psycopg 3.
- Unit and integration tests use isolated in-memory SQLite databases.
- Do not provision a managed production database or deploy the application during this phase.

**Phase 8 (production release):**
- Select and provision managed PostgreSQL only when release prerequisites are ready.
- Add/verify migrations, indexes, pooling, secret management, backup/restore notes and production integration tests.
- Deploy FastAPI and Streamlit separately to compatible hosts; do not assume Streamlit is a native Vercel app.
- Configure HTTPS, CORS, health checks, environment variables, logs and smoke tests.
- Verify the full UI → API → PostgreSQL journey.
- Never commit production credentials or real learner/family records.

## Product flow

Learner/parent onboarding and consent → joint bilingual counselling → contextual profile → verified outcome evidence → trade/job-role/NSQF explainer → human callback/escalation request → optional self-reported pre/post concern check-in → privacy-safe admin dashboard → shareable report.

## Responsible data and AI rules

- The SIH dummy dataset has not yet been received. Track it in [issue #5](https://github.com/emtharva1047/PathSaathi-AI/issues/5). Use synthetic fixtures only for tests and clearly labelled demonstrations.
- Use NCVET/NQR qualification records and exact qualification files for entry criteria/progression. Any DGT tracer study must retain exact state/cohort/sample/period caveats.
- Do not conflate placement, employment, trade-related employment, apprenticeship or self-employment.
- Never derive provider-level outcomes from state/trade aggregates.
- Earnings must retain currency, time basis, statistic type, follow-up period and observation count where available.
- Missing values remain unknown; LLM output cannot fill data gaps.
- AI answers retrieve approved evidence and disclose source date, cohort and geography. Deterministic evidence display must work without the LLM provider.
- Keep Maharashtra/Marathi as configurable pilot assumptions pending mentor confirmation ([issue #6](https://github.com/emtharva1047/PathSaathi-AI)).
- Keep learner and parent preferences distinct; preserve learner agency.
- Human escalation is a callback/request queue until a real partner/endpoint exists.
- Admin analytics are aggregate only, suppress small cohorts and never expose identities or raw transcripts.
- Sentiment/concern shifts are optional self-report, never covert emotion inference.
- Collect only broad optional income/location bands. Production use with minors requires appropriate consent, retention and legal/privacy review.
- Never guarantee admission, salary, placement or job security; do not claim validated psychometrics.

## Phase 1 completion evidence

- [x] Official SIH26241 requirements recorded.
- [x] Joint learner-parent, bilingual, outcome-data, progression, escalation, admin analytics and low-literacy requirements mapped.
- [x] SRS, architecture, data contract, provenance policy and risks documented.
- [x] External dependencies #5 and #6 tracked.

## Phase 2 progress

- [x] Python project metadata, Streamlit shell, FastAPI health route, shared logging and CI scaffold.
- [x] English/Marathi navigation and resilient API-status indicator.
- [x] Typed course/outcome domain records, repository protocols and in-memory adapters.
- [x] Local SQLAlchemy 2.x models for courses and outcome evidence.
- [x] SQLite engine/session helpers with explicit schema creation and isolated in-memory test support.
- [x] SQLAlchemy repositories implement exact-match course/outcome queries without broadening provider scope.
- [x] PostgreSQL-ready URL configuration and optional Psycopg 3 dependency.
- [x] Local database tests cover round trips, unknown values, exact filters, duplicate IDs and database constraints.
- [x] FastAPI lazily creates a reusable SQLAlchemy session factory on first database-backed request and disposes its engine at shutdown; schema creation remains explicit.
- [x] Read-only course and outcome list/detail endpoints expose provenance and exact filters; unverified outcome values and numeric numerator/denominator/sample-size metadata are withheld, while unknowns remain null.
- [x] Provider-specific API filters return only provider-geography evidence; the health route remains database-independent.
- [x] Fresh GitHub Actions validation for the repository/domain/database increment (run #99: compileall, Ruff and 42 tests passed).
- [x] Fresh GitHub Actions validation for the read-only API increment (run #103: compileall, Ruff and 50 tests passed; one Starlette/httpx deprecation warning).
- [x] Reopened and completed Phase 2 local SQLite issue #9; production PostgreSQL/deployment remain in Phase 8 issue #11.
- [x] Add locale-managed step progress, explicit Back/Continue controls and contextual Help to the Streamlit shell; rendering-contract tests cover English and Marathi states.
- [x] GitHub Actions validation for accessibility shell and rendering-contract tests (runs #112 and #113: compileall passed, Ruff passed, Pytest 52 passed each; one Starlette/httpx deprecation warning per run).
- [x] Add bounded `limit`/`offset` pagination to course and outcome list APIs (default 50, maximum 100), applying bounds in SQL and matching stable identifier ordering in in-memory adapters.
- [x] GitHub Actions validation for catalogue pagination (run #117: compileall passed, Ruff passed, Pytest 61 passed; one existing Starlette/httpx deprecation warning).
- [x] Add an end-to-end FastAPI/SQLite lifecycle smoke test using the real lazy database dependency; verify database-independent health, lazy engine/session-factory creation, engine reuse across requests and shutdown cleanup.
- [x] GitHub Actions validation for the lifecycle smoke test (run #120: compileall passed, Ruff passed, Pytest 62 passed; one existing Starlette/httpx deprecation warning).
- [x] Add a network-level local-stack smoke check that starts real Uvicorn and verifies the Streamlit health client through offline → online → offline states; GitHub Actions run #123 passed compileall, Ruff, 62 tests and the live-process smoke check (one existing Starlette/httpx deprecation warning).
- [x] Add offline-state Streamlit render-contract coverage for Home, Learner profile and Explore pathways in English and Marathi; assert the localised warning/fallback copy, page content, progress, Help and available navigation controls remain rendered when the API is unavailable.
- [x] GitHub Actions validation for offline-state UI coverage (PR #24 run #127: compileall passed, Ruff passed, 68 tests passed and the live FastAPI/Streamlit health-client smoke check passed; one existing Starlette/httpx deprecation warning).
- [x] Read `PATHSAATHI_API_URL` as the Streamlit health-client default, preserve explicit-argument precedence, validate absolute HTTP(S) URLs and fail closed without a request for blank/malformed, credential-bearing, query-bearing or fragment-bearing values.
- [x] Document the API URL override and add regression tests for environment override, explicit override and seven invalid URL configurations.
- [x] Extend the network smoke check to start the real Streamlit process, verify its health and HTML endpoints while FastAPI is offline, and confirm Streamlit remains healthy through the API offline → online → offline lifecycle.
- [x] Validate runtime configuration at startup: required text settings, API port range, explicit boolean tokens and supported SQLite/PostgreSQL SQLAlchemy URLs; reject invalid values before serving requests without opening a database connection.
- [x] GitHub Actions validation for runtime settings (PR #27 run #136: compileall passed, Ruff passed, Pytest 113 passed and the real Streamlit/FastAPI process smoke check passed; one existing Starlette/httpx deprecation warning).
- [x] GitHub Actions validation for API URL configuration (PR #25 run #130: compileall passed, Ruff passed, 77 tests passed and the live FastAPI/Streamlit health-client smoke check passed; one existing Starlette/httpx deprecation warning).
- [ ] Cross-phase usability/accessibility follow-up: validate understandability, contrast, focus order, screen-reader output, mobile behaviour, read-aloud need and translations with target users/human Marathi reviewer ([issue #14](https://github.com/emtharva1047/PathSaathi-AI)); this remains required before public accessibility/usability claims but does not block the Phase 2 foundation exit gate.

- [x] Add a direct regression test proving each database dependency invocation receives a distinct SQLAlchemy session and closes it at request completion (PR #28, Actions run #139).
- [x] Complete the Phase 2 foundation acceptance review; see [PHASE2_ACCEPTANCE.md](docs/PHASE2_ACCEPTANCE.md). Human/device accessibility validation remains an explicit cross-phase follow-up in issue #14.

## Phase 3 progress

- [x] Add immutable learner and parent context records with distinct preferences, participant references and preferred languages.
- [x] Restrict location to normalized broad-region codes and household income to a configured band identifier; no exact address or amount fields are present.
- [x] Add deterministic `eligible` / `ineligible` / `unknown` education-criterion evaluation. Missing, unverified or stale qualification criteria and unknown learner education remain unknown.
- [x] Require qualification code, accepted education levels, publisher, HTTP(S) source URL and verification date before criteria can produce an eligible/ineligible result.
- [x] Add 16 focused local tests for profile separation, data minimization, source provenance and all eligibility states. GitHub Actions PR run #142 and merged-main run #144 both passed compileall, Ruff, 130 Pytest tests and the live Streamlit/FastAPI process smoke check (one existing Starlette/httpx deprecation warning).
- [x] Add seven-step, one-question-at-a-time profile capture in English and Marathi for learner education, broad optional region, learner interests/work preferences, parent-reported concerns and parent priorities.
- [x] Keep the draft in Streamlit session state only; do not write profiles to the API/database before consent and retention design. Leave household-income bands uncollected until a pilot taxonomy is approved.
- [x] Add bilingual UI/domain integration tests for one-question rendering, back/continue navigation, role separation, optional unknowns, Marathi language and session-only save. PR #32 merged as `b2c9ee6`; GitHub Actions run #148 passed compileall, Ruff, 138 Pytest tests and the live Streamlit/FastAPI process smoke check (one existing Starlette/httpx deprecation warning).
- [x] Build deterministic advisory shortlisting from learner-stated interests and work preferences only; return exact reason codes and English/Marathi explanations without aptitude or ability scores.
- [x] Keep every catalogue option explorable when preferences are empty or unmatched; use stable identifier tie-breaking and no learner ranking.
- [x] Apply eligibility as a hard gate: only verified-eligible preference matches enter the eligible shortlist; unknown matches are separated for verification and ineligible matches remain explore-only.
- [x] Add a bilingual Streamlit explorer with four clearly labelled synthetic themes and no fabricated course, NSQF, fee or outcome claims.
- [x] GitHub Actions PR run #154 and merged-main run #155 passed compilation, Ruff, 159 Pytest tests and the live Streamlit/FastAPI smoke check; eligibility-gate follow-up PR #35 run #157 also passed the same checks (one existing Starlette/httpx deprecation warning per run).

- [x] Add a curated, source-backed NQR qualification explainer with job description, alternative entry routes, minimum age, learning modules, total duration, NSQF level, progression and NQR validity.
- [x] Withhold claims when the qualification is expired, archived, unknown or lacks complete claim-level provenance; mark Marathi translation as draft until human review.
- [x] Support whole and half-step NSQF levels with Decimal domain values, SQL NUMERIC(3,1), query validation and API numeric serialization.
- [x] Model alternative qualification entry routes as OR branches with AND conditions, using exact qualification code/version and source provenance per condition.
- [x] Add education, verified prior NSQF, verified relevant experience and minimum-age conditions with conservative eligible/ineligible/unknown evaluation.
- [x] Curate all four Assistant Baking Technician routes from NQR 12209 / the FICSI qualification file; the result stays unknown until required learner facts are supplied and verified.
- [x] Add English/Marathi condition and route explanations without collecting date of birth or employer names; keep the education-only evaluator unchanged.
- [x] Add focused tests for alternative routes, half-step NSQF levels, AND requirements, age boundaries, incomplete/unverified evidence, stale sources and privacy boundaries.
- [x] Integrate the multi-route evaluator into the Streamlit qualification explorer. Reuse only the saved session-only education level; display all four routes, every condition's bilingual status/explanation, exact source references and the reason the overall result remains unknown. Do not collect age, date of birth, prior-qualification documents or work history in this UI.
- [x] Add six deterministic joint counselling prompts in English and Marathi: learner evidence questions, parent self-reported concerns, learner priorities, parent information needs, learner next step and a shared family discussion topic.
- [x] Keep every answer under a fixed prompt ID and role; distinguish unanswered, empty, skipped and answered states, and record revision counts when a participant changes a response.
- [x] Add one-question-at-a-time controls, optional Skip, Back/Continue, a role-separated review and per-answer revision. The learner's own next-step choice remains visible and parent concerns are explicitly self-reported.
- [x] Keep the draft in Streamlit session state only; no API, database, counsellor, analytics or LLM call. Use fixed option IDs rather than free text; Marathi is marked draft pending human review.
- [x] Display saved learner education, broad region, interests and work preferences beside the family conversation review, separately from parent self-reported concerns/priorities; missing profile fields remain not provided and never prefill prompt answers.
- [x] Validate profile-context rendering and answer separation in English/Marathi, including populated, empty and absent profiles. PR #43 merged as `e8b7f4f`; PR run #187 and merged-main run #188 passed compileall, Ruff, 214 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning per run); issue #42 closed.
- [x] Add opt-in browser-native read-aloud for each page introduction in English and Marathi, with explicit Read/Stop controls, installed locale-matching voices, visible-text fallback and no audio recording/upload.
- [x] Test HTML escaping, locale labels, explicit activation, Stop behaviour and Streamlit integration.
- [x] Add a cross-flow Phase 3 regression for saved learner/parent context → learner-only advisory shortlist → source-backed multi-route eligibility → role-separated family review; verify missing evidence remains unknown and answers remain unchanged. PR #45 merged as `2e4e2d8`; PR run #193 and merged-main run #194 passed compileall, Ruff, 222 Pytest tests and live Streamlit/FastAPI smoke checks (one existing Starlette/httpx deprecation warning per run). PR #44 merged as `96f914c`; PR run #190 and merged-main run #191 passed compileall, Ruff, 220 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning per run). Browser/device voice availability, Marathi pronunciation and screen-reader behaviour remain open in issue #14.

## Phase 3 exit review — 23 November 2026

The implementation review is recorded in [PHASE3_ACCEPTANCE.md](docs/PHASE3_ACCEPTANCE.md). The Day 22 cross-flow regression merged as PR #45 (`2e4e2d8`); PR run #193 and merged-main run #194 passed Python compilation, Ruff, 222 Pytest tests and the live Streamlit/FastAPI smoke test. Phase 3's deterministic implementation scope is complete. Human Marathi, target-user, screen-reader, keyboard, contrast, mobile and device voice validation remain open in issue #14 and are not inferred from automated tests.

## Phase 4 progress — 28 November 2026

- [x] Create issue [#46](https://github.com/emtharva1047/PathSaathi-AI/issues/46) for the canonical provenance-aware CSV import boundary.
- [x] Add a strict UTF-8 CSV preview parser with exact header mapping, file/row limits, dataset identity, source filename, SHA-256 and UTC import timestamp.
- [x] Validate metric/geography/status semantics, source references, provider granularity, count bounds, rate reconciliation, earnings units/statistics and ISO dates.
- [x] Preserve blank values as unknown; derive a rate only from an explicit valid numerator/denominator pair and emit a warning.
- [x] Prevent uploaded files from asserting verified status; require all-or-nothing readiness before records can be staged.
- [x] Add synthetic-only row/header/provenance/numeric/error-path tests. The importer is preview-only and makes no database writes.
- [x] GitHub Actions run #199 passed compileall, Ruff, 249 Pytest tests and the live Streamlit/FastAPI smoke check; one existing Starlette/httpx deprecation warning.
- [x] Add the bilingual Streamlit CSV review preview: reject unsupported filenames/MIME types and oversized payloads before parsing, require dataset identity, show SHA-256/UTC metadata and every finding, and render a row table only when every row passes. `synthetic_demo`, `needs_review` and `stale` remain explicit; no authentication, persistence, approval or verified-status promotion is added. Marathi copy still needs fluent human review (PR [#49](https://github.com/emtharva1047/PathSaathi-AI/pull/49), Actions run [#204](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/45542099992)).
- [x] Add a bilingual read-only outcome explorer over the FastAPI evidence API with exact metric/geography/trade/provider/cohort/observation filters, provider-level scope enforcement and bounded stable pagination.
- [x] Repeat the verified numeric-value gate in the UI; display metric definition, cohort/observation/follow-up periods, counts/sample size only when API provenance permits, source links, publication/verification dates and methodology.
- [x] Add side-by-side comparison compatibility checks for metric code/definition, metric kind, currency/unit/statistic semantics, geography granularity and trade/job role; disclose geography/provider/cohort/observation/follow-up differences without pooling or deriving aggregate outcomes.
- [x] Validate the Day 25 increment in GitHub Actions run [#208](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/45752147679): Python compilation, Ruff, 280 Pytest tests and live Streamlit/FastAPI smoke check passed (one existing Starlette/httpx deprecation warning).
- [ ] Map the official SIH file only after its authorised data dictionary and licence are received (issue [#5](https://github.com/emtharva1047/PathSaathi-AI/issues/5)).
- [x] Add bilingual course catalogue search over the existing read-only API with exact state/district/trade/provider/NSQF filters, provenance display and bounded pagination. Preserve exact half-step NSQF validation, safe HTTP(S)-only source links, unknown fields, API-only results and bounded stable pagination; do not infer local availability, seats, fees, admissions or outcomes. PR [#53](https://github.com/emtharva1047/PathSaathi-AI/pull/53) merged as `c451f66`; PR run [#214](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/45936879448) and merged-main run [#215](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/45936965342) passed compileall, Ruff, 310 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning); issue #52 closed.
- [x] Add a cross-layer Phase 4 regression that drives the Streamlit course catalogue, CSV preview and outcome explorer through the real FastAPI routes and request-scoped SQLAlchemy sessions on isolated SQLite in English and Marathi. Synthetic records remain labelled and API-withheld outcome values/counts must remain absent from the UI (tests/test_phase4_journey.py). PR [#54](https://github.com/emtharva1047/PathSaathi-AI/pull/54), Actions run [#217](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/46104298781): compileall, Ruff, 312 Pytest tests and live Streamlit/FastAPI smoke check passed (one existing Starlette/httpx deprecation warning). See [Phase 4 acceptance review](docs/PHASE4_ACCEPTANCE.md).
- [ ] Map the authorised SIH dataset only after its data dictionary and licence are received; issue [#5](https://github.com/emtharva1047/PathSaathi-AI/issues/5) remains an external blocker.

## Phase 4 acceptance review — 28 November 2026

See [PHASE4_ACCEPTANCE.md](docs/PHASE4_ACCEPTANCE.md). The Day 27 cross-layer regression passed GitHub Actions run [#217](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/46104298781): compileall, Ruff, 312 Pytest tests and the live Streamlit/FastAPI smoke check. The implementation is ready for a final Day 29 review. The official SIH dataset mapping remains blocked by issue #5; the review does not claim real-data ingestion. Human Marathi/accessibility validation remains open in issue #14.

## Phase 5 progress — 1 December 2026

- [x] Add SQLAlchemy tables for opaque family sessions, one learner and one parent/guardian participant slot, append-only purpose-specific consent records and fixed-prompt responses.
- [x] Require both participants to grant versioned session-persistence consent before a session can be created; missing or declined consent stages no rows.
- [x] Keep counsellor-contact and optional-analytics consent separate; append later decisions and close the session on persistence withdrawal.
- [x] Enforce role ownership, same-session participant foreign keys, answered/empty/skipped distinctions and revision metadata; enable SQLite foreign-key checks.
- [x] Add isolated SQLite tests for consent gating, role-separated round trips, revision, withdrawal, optional-consent separation and cross-session foreign-key rejection.
- [ ] Add consent-aware family-session API endpoints and request validation.
- [ ] Connect the Streamlit family conversation to explicit consent, save/reload and withdrawal states.
- [ ] Add a truthful counsellor callback request queue; no live partner integration is available.

See [Phase 5 design](docs/PHASE5_FAMILY_SESSIONS.md). PR #57 validation run [#223](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/46571934199) passed compileall, Ruff, 320 Pytest tests and the live FastAPI/Streamlit smoke check (one existing Starlette/httpx deprecation warning). Initial run #222 exposed a consent/participant insert-order defect; the repository now flushes the session and participant rows before the append-only consent ledger, and the corrected run passed.

## Progress log

| Date | Increment | Evidence |
|---|---|---|
| 2026-12-01 | Started Phase 5 with consent-gated SQLAlchemy family-session, role-separated participant, append-only consent and fixed-prompt response persistence; added isolated SQLite integrity tests and documented remaining API/UI/callback work | PR #57 run #223: compileall, Ruff, 320 Pytest tests and live FastAPI/Streamlit smoke check passed (one existing Starlette/httpx deprecation warning); no real learner/family data or identity/contact fields are stored. |
| 2026-11-02 | Project window began; Phase 1 documentation baseline carried forward and verified | Existing SRS, architecture, mapping, data contract and risk documents |
| 2026-11-02 | Bilingual Streamlit shell and API health fallback | GitHub Actions run 41380633847: compileall, Ruff and 13 tests passed |
| 2026-11-02 | Typed domain records and in-memory repository contracts | 19 focused repository tests reported passing locally; CI for this increment pending |
| 2026-11-03 | Added SQLAlchemy course/outcome models, SQLite session helpers, PostgreSQL-ready URL configuration and SQLAlchemy repositories; provider queries now require provider-level geography | GitHub Actions run #99: compileall passed, Ruff passed, Pytest 42 passed; PR #15 merged as 3efda43 |
| 2026-11-03 | Reconciled project documentation and issue plan to the owner's exact 60-day window | README/ROADMAP/architecture updated; issue #9 reopened then completed; issue #11 moved to Phase 8; issue #13 completed |
| 2026-11-04 | Added lazy request-scoped FastAPI database sessions and read-only course/outcome list/detail endpoints with provenance-aware value withholding and provider-scope filtering | PR #17 merged as e900263; GitHub Actions run #103: compileall passed, Ruff passed, 50 tests passed (one Starlette/httpx deprecation warning); issue #16 completed |
| 2026-11-04 | Tightened the API response contract so unverified numerator, denominator and sample-size metadata are withheld alongside unverified values | PR #19 merged as e31ff27; GitHub Actions run #108: compileall passed, Ruff passed, 50 tests passed (one Starlette/httpx deprecation warning); issue #18 completed |
| 2026-11-05 | Added three-step progress, explicit Back/Continue controls and contextual Help in English/Marathi; added rendering-contract tests and documented what static review cannot validate | PR #20 merged as aab687e; GitHub Actions runs #112 and #113 passed compileall, Ruff and 52 tests each (one Starlette/httpx deprecation warning per run); target-user and assistive-technology validation remain open in issue #14 |
| 2026-11-06 | Added bounded, stable offset pagination to course/outcome APIs and both repository adapters, with API-bound validation and integration tests | PR #21; GitHub Actions run #117 passed compileall, Ruff and 61 tests (one Starlette/httpx deprecation warning) |
| 2026-11-07 | Added a FastAPI/SQLite lifecycle smoke test against the real lazy database dependency, including database-independent health, engine reuse and shutdown cleanup | PR #22; GitHub Actions run #120 passed compileall, Ruff and 62 tests (one Starlette/httpx deprecation warning) |
| 2026-11-08 | Added a network-level smoke script that launches Uvicorn on an ephemeral loopback port and exercises the same health client used by Streamlit; added the smoke check to CI and documented manual startup/offline-fallback verification | GitHub Actions run #123 passed compileall, Ruff, 62 tests and the live-process smoke check (one existing Starlette/httpx deprecation warning) |
| 2026-11-09 | Added six offline UI render-contract cases covering all three informational pages in English and Marathi; the tests assert translated offline status/fallback copy and preserve page content, progress, Help and navigation controls | GitHub Actions run #127 on PR #24: compileall passed, Ruff passed, Pytest 68 passed and live-process smoke check passed (one existing Starlette/httpx deprecation warning) |
| 2026-11-10 | Hardened the Streamlit API health client to honour PATHSAATHI_API_URL, validate HTTP(S) base URLs and fail closed on unsafe/malformed configuration; added environment/explicit override and invalid-URL regression cases | PR #25 run #130: compileall passed, Ruff passed, Pytest 77 passed and live-process smoke check passed (one existing Starlette/httpx deprecation warning) |
| 2026-11-11 | Extended the live-process smoke check to start the actual Streamlit server, verify its health and HTML endpoints while the API is offline, and keep it healthy after FastAPI shutdown | PR #26 run #133: compileall passed, Ruff passed, Pytest 77 passed and real Streamlit/FastAPI process lifecycle smoke check passed (one existing Starlette/httpx deprecation warning) |
| 2026-11-12 | Added fail-fast runtime settings validation for required text values, API_PORT range, DATABASE_ECHO boolean tokens and SQLite/PostgreSQL SQLAlchemy URL syntax; added isolated regression coverage | PR #27 GitHub Actions run #136: compileall passed, Ruff passed, Pytest 113 passed and real Streamlit/FastAPI process smoke check passed (one existing Starlette/httpx deprecation warning) |
| 2026-11-13 | Added a direct request-scope session lifecycle regression test and completed the Phase 2 foundation acceptance review | PR #28 GitHub Actions run #139: compileall passed, Ruff passed, Pytest 114 passed and the real Streamlit/FastAPI process smoke check passed (one existing Starlette/httpx deprecation warning); human/device validation remains open in issue #14 |

| 2026-11-14 | Started Phase 3 with separate immutable learner/parent context records and a source-backed three-state education eligibility evaluator | PR #30 / Actions run #142 and merged-main run #144: compileall and Ruff passed, 130 Pytest tests passed and live Streamlit/FastAPI smoke check passed (one existing Starlette/httpx deprecation warning); no official qualification criteria or real learner data added |
| 2026-11-15 | Added a seven-step bilingual learner/parent profile wizard with separate role-owned fields, optional broad region, unknown-preserving defaults, full-width controls and a session-only review/save; income-band capture remains disabled pending an approved taxonomy | PR #32 merged as `b2c9ee6`; Actions run #148 passed compileall, Ruff, 138 Pytest tests and the live Streamlit/FastAPI process smoke check (one existing Starlette/httpx deprecation warning); issue #31 closed |
| 2026-11-16 | Added deterministic learner-preference pathway matching, exact reason codes, bilingual explanations, separate source-backed education eligibility and an unrestricted synthetic-demo exploration screen | PR #34 merged as `ea0a145`; PR run #154 and merged-main run #155 passed compileall, Ruff, 159 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning per run); issue #33 closed; eligibility-gate follow-up PR #35 run #157 passed compileall, Ruff, 159 tests and live smoke check |
| 2026-11-17 | Added a provenance-gated bilingual NQR qualification explainer using Assistant Baking Technician (NQR 12209; code/version QG-03-FI-02932-2024-V2-FICSI, V4.0), including alternative entry routes, learning modules, NSQF progression and validity; expanded NSQF domain, persistence and API filters to support exact half-levels | PR #36 merged as 8f681248; PR run #165 and merged-main run #166 passed compileall, Ruff, 176 Pytest tests and live Streamlit/FastAPI smoke checks (one existing Starlette/httpx deprecation warning per run); issue #37 opened for multi-route eligibility; no provider availability or outcome figures inferred; Marathi translation remains unreviewed |
| 2026-11-18 | Added source-backed OR/AND eligibility routes for Assistant Baking Technician: Grade 10; Grade 8 + 36 months; NSQF 2.5 + 18 months; NSQF 2 + 36 months; minimum age 16 on every route. Missing or unverified learner evidence remains unknown; age is completed years only and experience uses opaque evidence references. | PR #38 merged as c1e659a; PR run #168 and merged-main run #169 both passed compileall, Ruff, 192 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning per run); issue #37 closed. The education-only evaluator remains unchanged; no admission decision is made. |
| 2026-11-19 | Integrated the source-backed multi-route eligibility evaluator into the Streamlit qualification explorer, using only saved session-only education; rendered all four routes, every condition, bilingual explanations and exact source links; expired criteria now hide route thresholds and exact criterion references. | PR #39 merged as `493024c`; PR run #176 and merged-main run #177 passed Python compilation, Ruff, 197 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning); issue #40 opened for the guided joint counselling prompt flow. |
| 2026-11-20 | Added a six-prompt deterministic joint learner-parent conversation with role-owned answers, explicit question/preference/discussion categories, optional skip, Back/Continue, revision tracking and a final family review; integrated it as a fourth bilingual Streamlit page. All responses remain session-only with no external writes. | PR #41 merged as `0f03eb3`; PR validation runs #181, #182 and #183 passed Python compilation, Ruff, 211 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning); issue #40 closed. Role ownership is prompt-defined rather than identity-authenticated; consent and persistent shared sessions remain Phase 5 work. Issue #14 remains open for human Marathi, target-user, assistive-technology and device checks. |
| 2026-11-21 | Connected saved profile context to the joint conversation review: learner education/region/interests/work preferences and parent self-reported concerns/priorities appear in separate sections; missing context remains not provided and profile values never prefill prompt answers. | PR #43 merged as `e8b7f4f`; PR run #187 and merged-main run #188 passed compileall, Ruff, 214 Pytest tests and live Streamlit/FastAPI smoke checks (one existing Starlette/httpx deprecation warning per run); issue #42 closed. Marathi remains draft; issue #14 remains open for human/device validation. |
| 2026-11-22 | Added opt-in browser-native read-aloud for the page introduction on all four pages in English/Marathi, using an installed matching device voice only after explicit Read activation; added Stop, localised status/fallback, escaped text and no audio recording/upload. | PR #44 merged as `96f914c`; PR run #190 and merged-main run #191 passed compileall, Ruff, 220 Pytest tests and live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning per run). Dynamic prompts are not read aloud; real-device voice availability, Marathi pronunciation and screen-reader behaviour remain open in issue #14. |
| 2026-11-23 | Completed the Phase 3 exit review with a cross-flow regression for saved learner/parent context → learner-only advisory shortlist → source-backed NQR multi-route eligibility → role-separated family review in English/Marathi. | PR #45 merged as `2e4e2d8`; PR run #193 and merged-main run #194 passed compileall, Ruff, 222 Pytest tests and live Streamlit/FastAPI smoke checks (one existing Starlette/httpx deprecation warning per run). |
| 2026-11-24 | Started Phase 4 with a canonical, provenance-aware CSV preview importer: strict headers/row widths, file hash and dataset metadata, metric/geography/status validation, provider-scope safeguards, rate/count reconciliation, earnings semantics and all-or-nothing readiness. | PR #47; GitHub Actions run #199 passed compileall, Ruff, 249 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning). Runs #196–198 exposed two test-fixture defects; both were corrected before the successful run. Official SIH dataset remains unavailable in issue #5; no data is persisted and no real outcomes are claimed. |

| 2026-11-25 | Added the bilingual, preview-only Streamlit outcome CSV review with pre-parse file checks, dataset audit metadata, complete row diagnostics and an all-rows-valid table gate | PR #49; Actions run #204 passed compileall, Ruff, 260 Pytest tests and live Streamlit/FastAPI smoke check. Run #203 exposed a missing SHA-256 display label; corrected before #204. Issue #5 remains open for official SIH data. |

## Release acceptance checklist

- [x] Deterministic joint learner-parent prompt/review flow with distinct role-owned answers and learner-agency guardrails (session-only prototype).
- [x] Saved learner/parent profile context is displayed separately from conversation answers; missing values remain not provided and profile data never auto-fills prompt responses.
- [ ] Phase 5 consent, persistent shared-session workflow and counsellor callback request queue.
- [ ] Reviewed English/Marathi key flows with accessible guided steps and optional read-aloud.
- [x] Eligibility states distinguish eligible, ineligible and unknown.
- [x] Advisory recommendations explain why options are shortlisted and are not psychometric claims.
- [x] Canonical outcome CSV preview validates source, denominator, cohort, geography, period and units; it remains preview-only, and SIH-specific mapping/persistence are not claimed.
- [x] Add a source-backed NQR qualification explainer with exact record validity, entry routes, job-role summary and NSQF progression; the read-only API course catalogue explorer is also implemented. Bulk catalogue ingestion still requires an authorised source.
- [ ] Callback request queue is honest about partner availability.
- [ ] Admin dashboard is aggregate-only with small-cohort suppression.
- [ ] Optional concern changes are self-reported.
- [ ] Retrieval-grounded AI discloses evidence and unknowns; deterministic mode works offline.
- [ ] PDF report includes evidence references and caveats.
- [ ] Local SQLite and production PostgreSQL workflows are tested.
- [ ] FastAPI and Streamlit are deployed separately and E2E verified.
- [ ] CI, setup docs, screenshots, demo script, known limitations and resume summary are complete.



| 2026-11-26 | Added a bilingual read-only outcome evidence explorer, exact API filters for geography/cohort/observation scope, stable bounded pagination and conservative side-by-side comparisons; provider IDs remain provider-geography-only and numeric values require the full verified API contract | PR [#51](https://github.com/emtharva1047/PathSaathi-AI/pull/51); Actions run [#208](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/45752147679) passed compileall, Ruff, 280 Pytest tests and the live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning). Official SIH dummy data remains unavailable in issue #5; no local/synthetic outcomes are substituted. Next Phase 4 task: course catalogue search, issue [#52](https://github.com/emtharva1047/PathSaathi-AI/issues/52). |
| 2026-11-27 | Added a bilingual read-only course catalogue explorer over `GET /api/v1/courses` with exact state/district/trade/provider filters, Decimal-validated whole/half-step NSQF bounds, bounded stable pagination, explicit offline/empty/invalid states, source-backed qualification/job-role/entry-requirement display, unknown-preserving fields and credential-free HTTP(S)-only source links. The curated NQR example remains separate; no synthetic fallback or admission/provider/fee/placement claims are introduced. | PR [#53](https://github.com/emtharva1047/PathSaathi-AI/pull/53) merged as `c451f66`; PR run [#214](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/45936879448) and merged-main run [#215](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/45936965342) passed compileall, Ruff, 310 Pytest tests and live Streamlit/FastAPI smoke check (one existing Starlette/httpx deprecation warning). Issue #52 closed; official SIH dummy data remains unavailable in issue #5. |
| 2026-11-28 | Added a cross-layer Phase 4 regression using isolated SQLite, the real FastAPI catalogue/evidence routes and Streamlit course, CSV-preview and outcome renderers in English/Marathi; synthetic outcome values/counts are asserted to remain withheld at the UI boundary | PR [#54](https://github.com/emtharva1047/PathSaathi-AI/pull/54), Actions run [#217](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/46104298781): compileall, Ruff, 312 Pytest tests and live Streamlit/FastAPI smoke check passed (one existing Starlette/httpx deprecation warning). Official SIH mapping remains blocked by issue #5. |
| 2026-11-30 | Closed the Phase 4 software implementation gate after reviewing the canonical CSV preview, bilingual outcome/course explorers, provenance boundaries and English/Marathi cross-layer regression; documented the unavailable organiser dataset as an external blocker. | Main-head Actions run [#219](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/46104592438) on `02829757f089a98b03b1a64d57f838c9e357eae3` passed compileall, Ruff, Pytest and the live Streamlit/FastAPI smoke-check steps; PR validation run #217 recorded 312 passing tests. Issue #5 remains open for the authorised SIH files, data dictionary and licence; no SIH-specific mapping or real-data import is claimed. Issue #14 remains open for human Marathi/device/usability checks. Phase 5 starts 1 Dec. |


## Phase 5 progress — 2 December 2026 (Day 31/60)

- [x] Add consent-aware FastAPI session creation, authenticated session reads, role-owned response writes and participant-specific consent updates.
- [x] Issue separate high-entropy learner/parent bearer capabilities; persist only SHA-256 hashes and require the matching token for each role.
- [x] Restrict writes to the six deterministic counselling prompt IDs and their approved option IDs; derive role/category server-side and assign revision counts server-side.
- [x] Limit session reads to the caller's own consent history and own role-owned responses plus shared discussion responses; do not expose the other participant's private concern/preference answers.
- [x] Add API tests for both-role consent gating, token hashing, missing/invalid/cross-session credentials, role separation, prompt allow-listing, revisions and withdrawal.
- [ ] Connect Streamlit to explicit consent, private token handoff, save/reload and withdrawal states.
- [ ] Add the truthful counsellor callback/follow-up request queue.
- [ ] Add retention/deletion controls and complete production identity/authorisation design.

The API is a local prototype capability boundary, not real-world identity verification. The bootstrap endpoint returns both role tokens to the creator for a local demo; do not use real learner/family data or expose it publicly. Production requires secure participant enrolment/token delivery, expiry/rotation/revocation, TLS, rate limiting, retention/deletion controls and legal/privacy review.

The official SIH outcome dataset remains an independent external dependency in issue #5. Human Marathi and target-user/device accessibility validation remains open in issue #14. The fixed 31 December 2026 deadline is unchanged.

## Phase 5 progress — 5 December 2026 (Day 34/60)

- [x] Add a dependency-free client for the consent-aware family-session API with strict HTTP(S) base-URL validation, positive timeout validation, explicit participant capability arguments, and bounded locale/policy/consent/response-state validation.
- [x] Keep bearer capabilities out of persistent client configuration and request logs; callers must supply the owning participant token for each protected operation.
- [x] Fail closed on transport/HTTP/invalid-JSON errors with safe user-facing messages that do not expose response bodies or network diagnostics.
- [x] Add contract tests for dual-participant consent creation, role-token headers, skipped response preservation, consent withdrawal, malformed URLs/tokens, API outages and safe HTTP errors.
- [ ] Validate this increment through PR #59 GitHub Actions before merge. No local test execution is claimed.
- [ ] Streamlit consent, private token handoff, save/reload and withdrawal UI remains outstanding; this PR provides only the transport client.
- [ ] Callback queue, retention/deletion controls, production identity/access controls and human Marathi/device validation remain outstanding.

PR [#59](https://github.com/emtharva1047/PathSaathi-AI/pull/59) contains the client and tests. The owner-approved 60-day window and 31 December 2026 deadline are unchanged.


| 2026-12-07 | Verified the consent-aware family-session API client from PR #59 after merge. Main-head Actions run [#231](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/47604441363) completed successfully for commit [919faf5](https://github.com/emtharva1047/PathSaathi-AI/commit/919faf5662a4f0bfb6e91147c299ad6ec35fd2e9): compileall, Ruff, 340 Pytest tests and the live Streamlit/FastAPI smoke check passed. The PR validation run [#230](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/47471944641) also passed; two dependency deprecation warnings were reported. Phase 5 remains in progress: Streamlit consent/token handoff/save/reload/withdrawal UI and the truthful callback queue are not implemented yet. Issue #56 remains open. |


## Phase 6 progress — 8 December 2026 (Day 37/60)

- [x] Define the retrieval, provenance, typed answer-envelope, deterministic fallback, prompt-safety, privacy and PDF-report contracts in [PHASE6_AI_REPORTING.md](docs/PHASE6_AI_REPORTING.md).
- [x] Explicitly preserve exact provider/geography/cohort scope, unknowns, metric definitions and source caveats; synthetic, stale and unverified evidence cannot support factual outcome claims.
- [x] Record test expectations for provider failure, prompt injection, English/Marathi handling, secret minimisation and PDF validity; no paid-provider test calls are permitted.
- [ ] Implement repository-backed retrieval and deterministic answer service.
- [ ] Add optional LLM provider adapter with no-tool policy and safe fallback.
- [ ] Generate a privacy-minimised PDF report with citations and caveats.

**Carryover:** Phase 5 exit criteria were not fully met by Day 36. Issue #56 remains open for Streamlit consent/token handoff/save/reload/withdrawal, the truthful counsellor callback queue and retention/deletion controls. This carryover does not change the fixed 60-day deadline; Phase 6 work proceeds without marking Phase 5 complete.

| 2026-12-08 | Started Phase 6 with a technical safety/acceptance contract for retrieval-grounded bilingual answers and PDF reporting. No LLM provider, PDF generator or end-user feature is claimed as implemented in this documentation increment. Phase 5 carryover remains tracked in issue #56. |


## Phase 7 progress — 13 December 2026 (Day 42/60)

- [x] Add a pure, consent-aware admin aggregation service for engagement, joint participation, concern categories and paired before/after self-reports.
- [x] Suppress every dimension/category/paired-shift group below the configurable minimum size; return aggregate records only, never session keys or participant rows.
- [x] Reject duplicate session events, duplicate same-stage self-reports and invalid rating ranges; include no text analysis or covert emotion inference.
- [x] Validate compileall, Ruff, Pytest and the live-stack smoke check through GitHub Actions before merge (PR #66 run #245 and merged-main run #246 passed).
- [ ] Integrate the service with an authorised admin view and verify access control; this increment does not expose a dashboard or claim production authorisation.

The implementation uses synthetic test fixtures only. Small-cohort suppression is a minimum-cell safeguard, not a complete formal disclosure-control guarantee; production analytics still require complementary suppression, role-based access review and privacy/legal review. The exact 60-day deadline remains 31 December 2026.


## Phase 6 implementation — 15 December 2026 (Day 44/60)

- [x] Add a provider-independent deterministic retrieval service over the existing outcome repository contract.
- [x] Apply exact metric, geography, trade/job-role, provider, state/district, cohort and observation-period filters; independently re-check returned records so a permissive adapter cannot broaden scope.
- [x] Exclude synthetic, stale, unverified, provenance-incomplete and unknown-valued records from numeric factual evidence.
- [x] Bound retrieval to 1–20 records and a configured freshness window; return an explicit insufficient-evidence state rather than widening geography or inventing a fallback.
- [x] Validate the increment through GitHub Actions (compileall, Ruff, Pytest and live-stack smoke check) before merge (PR #67 run #247 passed).
- [ ] Add deterministic bilingual answer envelopes, then a no-tool optional LLM adapter and safe provider-failure fallback.
- [ ] Add privacy-minimised PDF byte generation and validity tests.

The retrieval service returns each source record independently; it does not pool unlike cohorts, denominators, periods, metric types or earnings units. Tests use synthetic fixtures only. The authorised SIH dataset remains unavailable (#5), and Phase 5 UI/escalation carryover remains open (#56). The fixed 31 December 2026 deadline is unchanged.


| 2026-12-16 | Merged PR [#67](https://github.com/emtharva1047/PathSaathi-AI/pull/67) as [6e5ecde](https://github.com/emtharva1047/PathSaathi-AI/commit/6e5ecdebd7dd0ec8037cf159fbc78731dfa1f84e). Its GitHub Actions run [#247](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/49451862356) passed compilation, Ruff, Pytest and the live FastAPI/Streamlit smoke check. The merged-main push run [#248](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/49709325865) was still in progress when this note was prepared; do not treat the new main head as green until that run completes. The PR adds exact-scope, freshness- and provenance-gated deterministic retrieval with explicit insufficient-evidence behaviour. No real SIH outcome dataset or LLM integration is claimed. |



## Day 46/60 — 17 December 2026: deterministic bilingual answer envelope

- [x] Add a typed English/Marathi answer envelope over the existing exact-scope retrieval result.
- [x] Preserve source IDs, publisher/URL, metric definition/value semantics, geography, trade, cohort, observation period, denominator, sample size, follow-up period and verification date per citation.
- [x] Keep observations independent; do not pool metrics or infer missing values. Missing/incomplete evidence returns an explicit insufficient-evidence response.
- [x] Mark Marathi copy as draft requiring fluent human review; deterministic answers do not require an LLM provider.
- [x] Add focused tests for English, Marathi, denominator/provenance preservation, unknown/insufficient evidence and invalid locale.
- [ ] Run compileall, Ruff, Pytest and the live-stack smoke check in GitHub Actions before merge.
- [ ] Continue with the no-tool optional LLM adapter and safe provider-failure fallback; PDF reporting remains outstanding.

This increment formats only evidence already approved by `services.evidence_retrieval`. It does not claim the SIH dummy dataset is available, does not create labour-market facts, and does not send family data to an LLM. Phase 5 UI/callback and Phase 7 admin-view carryover remain open. The fixed 31 December 2026 deadline is unchanged.

## Day 49/60 — 20 December 2026: Phase 8 release-readiness gate

- [x] Record a release/deployment gate covering API + Streamlit hosting topology, environment configuration, PostgreSQL operations, CI, privacy, product acceptance and deployed end-to-end evidence in [PHASE8_RELEASE_READINESS.md](docs/PHASE8_RELEASE_READINESS.md).
- [x] Verify main head `60a62f499811ac668186a550a3640e6bdc947528` through GitHub Actions push run [#252](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/50437128263): dependency installation, compileall, Ruff, Pytest and the live FastAPI/Streamlit health-client smoke check all completed successfully.
- [ ] Verify PR [#69](https://github.com/emtharva1047/PathSaathi-AI/pull/69) checks before merge; its path-identifier hardening is not yet part of main.
- [ ] Complete Streamlit consent/token handoff/save/reload/withdrawal, truthful callback queue and retention/deletion controls in issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56).
- [ ] Complete Phase 8 production PostgreSQL, migrations and deployment in issue [#11](https://github.com/emtharva1047/PathSaathi-AI/issues/11), using synthetic data only until privacy/authentication gates pass.

The release-readiness document is a gate, not evidence of deployment. Main CI is green at the recorded head, but public deployment and production family-data readiness are not claimed. SIH dataset issue #5 and human/device accessibility validation issue #14 remain external blockers. The 31 December 2026 deadline remains fixed.


## Day 50/60 — 21 December 2026: family-session API client hardening

- [x] Validate session and prompt identifiers against a strict 1–128 character allow-list before constructing family-session API paths.
- [x] Reject traversal strings, path separators, query delimiters and percent-encoded separator attempts before any network request.
- [x] Add regression tests proving unsafe read, response-write and consent-update identifiers fail before `urlopen`.
- [x] Merge [PR #69](https://github.com/emtharva1047/PathSaathi-AI/pull/69) as [4d4f82a](https://github.com/emtharva1047/PathSaathi-AI/commit/4d4f82a5125d220d409e83c288481412d1f4d58f).
- [x] Verify PR Actions run [#253](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/50511620163): compileall, Ruff, Pytest and the live FastAPI/Streamlit smoke check all passed.
- [ ] Verify merged-main push run [#256](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/50720878380), which was queued at the time of this update.
- [ ] Continue issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56): Streamlit consent/token handoff/save/reload/withdrawal and truthful callback request queue.

This increment hardens the existing API client only. It does not complete Streamlit persistence integration, secure participant enrolment, callback delivery, retention/deletion, production authentication or real-family-data readiness. The 31 December 2026 deadline remains fixed.


## Day 51/60 — 22 December 2026: Streamlit persistent family-session workflow

- [x] Add a bilingual persistent-session panel to the existing family conversation page.
- [x] Require separate learner and parent persistence-consent declarations before session creation; the UI does not treat a skipped counselling answer as consent.
- [x] Add role-specific participant token entry, server-authorised session reload, role-visible response save/skip actions and persistence-consent withdrawal.
- [x] Keep the existing session-only counselling path available when the API is offline.
- [x] Add unit tests for the strict dual-consent gate.
- [x] Merge PR [#70](https://github.com/emtharva1047/PathSaathi-AI/pull/70) as [a9ce8ef](https://github.com/emtharva1047/PathSaathi-AI/commit/a9ce8ef8f74a27fb5f7e588d332a766e5c4791b5) after Actions run [#269](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/51262435093) passed compileall, Ruff, **377 Pytest tests** and the live FastAPI/Streamlit process smoke check (one Starlette/httpx deprecation warning).
- [ ] Add an honest callback/follow-up request queue and retention/deletion controls; keep issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56) open.
- [ ] Complete the remaining Phase 6 LLM/PDF and Phase 7 admin/privacy work, then Phase 8 deployment and end-to-end release gates.

The current panel is a synthetic local prototype. Its two checkboxes are consent declarations, not independently authenticated consent; the bootstrap API returns both role tokens to the creator, and entered tokens are held in Streamlit server-side session state for the active browser session. This is not production identity/authentication and must not be used with real learner/family data. No callback is delivered to a counsellor. PR checks have not yet been observed for the latest head, and no test pass or merge is claimed. The fixed 31 December 2026 deadline remains unchanged.


## Day 53/60 — 24 December 2026: persistent family-session UI validated and merged

- [x] Integrate the existing consent-aware family-session API client into the bilingual Streamlit family conversation page.
- [x] Require both learner and parent persistence-consent declarations before session bootstrap; clearly disclose that these are prototype declarations, not independent identity or consent verification.
- [x] Support role-specific token entry, server-authorised reload, role-scoped response save/skip and persistence withdrawal.
- [x] Preserve the original session-only counselling path when the API is unavailable.
- [x] Merge PR [#70](https://github.com/emtharva1047/PathSaathi-AI/pull/70) as [a9ce8ef](https://github.com/emtharva1047/PathSaathi-AI/commit/a9ce8ef8f74a27fb5f7e588d332a766e5c4791b5).
- [x] Verify PR Actions run [#269](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/51262435093): Python 3.12 dependency installation, compileall, Ruff, **377 Pytest tests** and the live FastAPI/Streamlit process smoke check all passed. One Starlette/httpx deprecation warning remains.
- [ ] Add the truthful counsellor callback/follow-up request queue and retention/deletion controls; keep issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56) open until its acceptance criteria are met.

The PR validation run tested GitHub's merge ref. A separate post-merge `push` run for the squash commit was not returned by the Actions lookup, so do not claim a merged-main push run is green. The bootstrap endpoint returns both role tokens to the creator and the checkboxes are declarations only; this remains a synthetic local prototype, not secure participant enrolment or production identity verification. No counsellor delivery is connected, and real learner/family data must not be used. Phase 6 LLM/PDF, Phase 7 dashboard/access control and Phase 8 deployment/release checks remain incomplete. The 31 December 2026 deadline is unchanged.


## Day 55/60 — 26 December 2026: consent-gated counsellor follow-up queue

- [x] Merge [PR #71](https://github.com/emtharva1047/PathSaathi-AI/pull/71) as [bc94b12](https://github.com/emtharva1047/PathSaathi-AI/commit/bc94b125dea22921816248617e89da2bf5f8aa4b).
- [x] Add a participant-scoped FastAPI follow-up request queue. Creation requires that participant's latest persistence and counsellor-contact consent; reads are private to the requesting participant; allowed reasons are fixed categories and duplicate open requests are rejected.
- [x] Store no phone, email, address or free-text conversation in the queue. Requests remain in the truthful `requested` state; no notification or counsellor delivery is claimed.
- [x] Verify PR-head GitHub Actions run [#277](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/51716005016): dependency installation, compileall, Ruff, Pytest and the live FastAPI/Streamlit health-client smoke check passed.
- [ ] Verify the post-merge `push` workflow for the new main commit; it had not appeared in the Actions lookup at the time of this update.
- [ ] Complete the Streamlit follow-up request journey, retention/deletion controls and production identity/access safeguards in issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56).

This is a local follow-up request queue only. Prototype bearer tokens are not identity verification; do not use real learner/family data. The fixed 31 December 2026 deadline remains unchanged.

 
## Day 56/60 — 27 December 2026: bilingual Streamlit follow-up request journey

- [x] Add client methods for creating and listing participant-scoped follow-up requests; support the API's JSON-list response with strict method-level shape checks.
- [x] Integrate the queue into the persistent family-session panel in English and Marathi.
- [x] Require an explicit participant action to grant counsellor-contact consent before submitting a fixed-category request; the API independently enforces persistence and contact consent.
- [x] Display the participant's own request status and repeat that requests are stored locally and have not been delivered to a counsellor.
- [x] Verify PR-head GitHub Actions run [#280](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/52048941799): dependency installation, compileall, Ruff, Pytest and the live Streamlit/FastAPI smoke check all passed.
- [ ] Complete retention/deletion controls, production authentication and independent participant consent safeguards in issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56).

This UI is a synthetic local prototype. It does not contact a counsellor, send notifications or verify participant identity. The bearer capability remains a prototype access mechanism; do not use real learner/family data. The 31 December 2026 deadline remains fixed.


## Day 57/60 — 28 December 2026: merge bilingual counsellor follow-up journey

- [x] Verify PR [#72](https://github.com/emtharva1047/PathSaathi-AI/pull/72) head checks in Actions run [#280](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/52048941799): dependency installation, compileall, Ruff, Pytest and the live Streamlit/FastAPI smoke check passed.
- [x] Merge PR #72 as [ade0eef](https://github.com/emtharva1047/PathSaathi-AI/commit/ade0eeffc4b85a6681431e922f4eb40b99e250d5).
- [x] Complete the English/Marathi Streamlit follow-up journey with fixed concern categories, explicit participant contact-consent action, participant-scoped request status and clear local-only/not-delivered messaging.
- [ ] Verify the merged-main push workflow [#281](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/52215889542); it was queued when this entry was written.
- [ ] Continue issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56): retention/deletion controls, production identity/access safeguards and independent participant consent validation.

The follow-up queue remains local only. No counsellor endpoint, notification or delivery is connected; bearer tokens are prototype capabilities, not identity verification. Use synthetic data only. The 31 December 2026 deadline remains fixed.


## Day 60/60 — 31 December 2026: final deadline and verified repository status

- [x] Verify the latest main commit: `87cf6e94861935c2085396f37ea8513644caf5a1` (Day 57 bilingual counsellor follow-up journey documentation).
- [x] Verify merged-main GitHub Actions push run [#283](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/52215952111) for that commit. The `checks` job completed successfully: dependency installation, Python compilation, Ruff, Pytest and live FastAPI/Streamlit health-client smoke check.
- [x] Reconcile the README with the actual final-day CI evidence and outstanding release gates.
- [ ] Do not mark Phase 8 or the full SIH product complete: issue [#11](https://github.com/emtharva1047/PathSaathi-AI/issues/11) still tracks PostgreSQL migrations/operations and hosted deployment; issue [#56](https://github.com/emtharva1047/PathSaathi-AI/issues/56) still tracks retention/deletion and production identity/consent safeguards.
- [ ] Remaining scope also includes retrieval-grounded optional LLM integration and PDF reporting, aggregate admin analytics/access control, authorised SIH outcome data ([#5](https://github.com/emtharva1047/PathSaathi-AI/issues/5)), and human Marathi/target-user/device accessibility validation ([#14](https://github.com/emtharva1047/PathSaathi-AI/issues/14)).

**Final assessment:** the 60-calendar-day window ends today, 31 December 2026. CI is green for the inspected main commit, and the repository contains substantial tested Python, Streamlit and FastAPI implementation. However, green CI is not a deployed end-to-end release. No production PostgreSQL, hosted application, real counsellor delivery, real SIH outcomes, validated Marathi UX or production readiness for family/minor data is claimed. Keep synthetic data only and retain the open issues as explicit limitations; do not extend the owner's deadline or relabel unfinished work as complete.
