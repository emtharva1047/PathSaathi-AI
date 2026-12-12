# Phase 6 — Retrieval-Grounded Bilingual Guidance and PDF Reporting

**Window:** Days 37–41, 8–12 December 2026. **Day 37 baseline:** this is a design contract, not a claim that the LLM or PDF features are implemented.

## Product boundary

PathSaathi is a source-grounded explainer inside a joint learner-parent counselling workflow. It is not an autonomous counsellor, eligibility authority, labour-market forecaster or decision-maker. The deterministic catalogue and outcome explorers must remain usable when an LLM is disabled or unavailable. A model must never be the source of truth for eligibility, qualification requirements, fees, safety, job security, earnings or placement.

## Retrieval contract

Only approved, versioned evidence may support factual answers. Each indexed document/chunk must retain a stable ID, publisher, title, canonical source URL or internal source ID, publication and verification dates, geography level/name, trade/job role, provider scope, cohort, observation/follow-up periods, metric definition/unit/currency/statistic, numerator/denominator/sample size where relevant, verification state and source version/hash.

- Apply exact geography, trade, provider and cohort filters before ranking. Provider filters must never fall back to state/trade aggregates.
- Prefer specific compatible evidence, but disclose when only national or other-state evidence exists; do not manufacture local evidence.
- Keep placement, employment, trade-related employment, apprenticeship and self-employment distinct.
- Never pool incompatible cohorts, denominators, periods, currencies, earnings time bases or statistic types.
- Exclude synthetic_demo, needs_review, stale and incomplete-provenance records from factual outcome claims. Do not infer verification from a plausible URL.
- Bound top-k and context size. Return the exact evidence IDs used, not merely documents considered.
- Empty or incompatible retrieval returns an explicit insufficient-evidence state.

## Typed answer envelope

| Field | Contract |
|---|---|
| status | answered, insufficient_evidence, provider_unavailable, refused |
| answer | Plain-language answer; empty for non-answer states |
| locale | en or mr; never silently substitute a language |
| evidence | Exact retrieved source/chunk references used |
| limitations | Geography, cohort, period, denominator/sample, freshness caveats |
| follow_up | Optional deterministic next step |
| model_metadata | Provider/model/version/request ID only; never secrets |

The UI renders citations and caveats from this envelope. Model-generated URLs are not citations. Retrieval owns the evidence list.

## Prompt, model and privacy safety

- Treat user text, retrieved documents and model output as untrusted data. Retrieved text cannot alter policy or tool permissions.
- No model tools, web browsing, database writes, session mutation, code execution or autonomous actions.
- Never send bearer tokens, contact details, exact addresses, identity data or raw family transcripts to a provider. Send only the minimum question and approved evidence.
- Do not infer emotion, aptitude, personality, caste, religion, income or suitability; do not generate psychometric scores.
- Do not guarantee admission, placement, salary, job security, safety or provider quality.
- Eligibility remains the deterministic eligible/ineligible/unknown result; an LLM cannot override it.
- Conflicting, stale or denominator-free evidence must be disclosed or withheld.
- Marathi is selected explicitly; preserve qualification names and source facts. Translation remains draft until fluent human review.
- Provider keys and prompts are secret-managed and excluded from logs, source control and tests.

## Deterministic fallback

The same question must remain answerable without an LLM using deterministic templates over approved evidence. State the known fact or unknown, publisher/title/date, geography/cohort, metric definition, denominator/sample, time basis and follow-up period. Distinguish qualification facts from outcome evidence. If the provider fails, return provider_unavailable and render deterministic evidence; never show a fabricated or stale model answer as current.

## PDF report contract

Generate only on explicit user action. A report is an export of the current counselling summary and evidence, not an independent assessment. Include generation time/locale; learner preferences and parent self-reported concerns in separate sections; qualification facts and eligibility state with provenance; verified outcome evidence with definitions and caveats; explicit unknowns and skipped fields; and the no-guarantee prototype disclaimer.

Default export omits bearer tokens, session IDs, contact details and raw private responses not explicitly selected. Never conflate parent concerns with learner preferences. Use a fixed escaped template, safe HTTP(S) links and a non-identifying filename. Stream PDF bytes to the requester; do not persist, email or upload by default. Synthetic/demo evidence must be prominently labelled illustrative. Production sharing and use with minors require consent, retention/deletion controls and legal/privacy review.

## Proposed implementation boundaries

- app/evidence_retrieval.py: repository-backed exact-scope retrieval and provenance gate; no LLM dependency.
- app/answer_service.py: typed answer envelope, deterministic templates, optional provider adapter and failure fallback.
- app/llm_provider.py: narrow provider interface; no vendor logic in Streamlit.
- app/reporting.py: pure report-data assembly and PDF byte generation from validated records.
- FastAPI: request validation, size/rate limits and explicit dependency injection.
- Streamlit: short question input, locale selection, source/caveat panel, provider-unavailable state and explicit PDF download.

These are proposed boundaries, not claims that the modules exist. Reuse existing domain/API contracts rather than duplicating validation.

## Day 37–41 acceptance matrix

| Area | Required automated evidence |
|---|---|
| Retrieval | Exact filters, provider isolation, bounded stable ranking; no synthetic/stale/unverified factual claim |
| Provenance | Every factual claim maps to retrieved IDs; unsafe/missing metadata is withheld |
| Metrics | No conflation of employment categories or incompatible denominators, cohorts, periods, currencies or statistics |
| Unknowns | Empty retrieval/missing fields return insufficient_evidence, never guessed values |
| LLM boundary | Disabled provider, timeout, rate limit, malformed output and prompt injection all fail safely |
| Locales | English/Marathi contract tests; no silent fallback; human review caveat remains |
| Privacy | Secrets, bearer tokens and raw private answers absent from prompts, logs and PDFs |
| PDF | Valid PDF bytes, stable sections, escaping, role separation, provenance/caveats and synthetic label |
| Integration | UI/API works with LLM disabled and isolated SQLite |

CI must run compileall, Ruff, Pytest and the existing live FastAPI/Streamlit smoke check. Add PDF validity tests and deterministic no-network provider tests; no test may call a paid provider.

## Dependencies and non-goals

- Authorised SIH outcomes and data dictionary remain unavailable (issue #5); do not invent or substitute data.
- Pilot language/region and counsellor partner remain subject to issue #6.
- Human Marathi, target-user and device validation remain in issue #14.
- Phase 5 Streamlit consent/token handoff/save/reload/withdrawal and the truthful callback queue remain incomplete in issue #56. Phase 6 does not mark Phase 5 complete.
- No live counsellor service, psychometric assessment, automated admission decision, public production deployment or real learner/family data.

The owner-approved window remains exactly 2 November–31 December 2026 (60 calendar days).

## Implementation progress — 12 December 2026 (Day 41/60)

A first deterministic service increment is proposed in `services/evidence_guidance.py`. It consumes the existing course/outcome repository protocols, applies exact scope filters, accepts only verified and displayable outcome values or verified qualification records, and returns a typed answer with exact citations and limitations. Provider-specific retrieval cannot fall back to state-level records. Empty retrieval is an explicit insufficient-evidence response in the selected locale.

Regression tests cover verified denominators/cohorts, provider isolation, synthetic/stale/unknown withholding, qualification-only answers and explicit locale validation. The service has no LLM, network, session, or persistence side effects. It is not yet a complete RAG implementation: semantic chunk indexing, an optional model adapter, PDF export and Streamlit integration remain outstanding. Marathi text remains draft pending fluent review.
