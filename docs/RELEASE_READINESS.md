# Day 59 — Release Readiness and Deployment Gate

**Review date:** 30 December 2026  
**Project deadline:** 31 December 2026 (Day 60/60)  
**Status:** Release preparation only; production deployment is not yet verified.

## Current verified baseline

- The default branch is `main`, at commit `87cf6e94861935c2085396f37ea8513644caf5a1` when this review began.
- The merged-main GitHub Actions push workflow for that commit completed successfully as run [#283](https://github.com/emtharva1047/PathSaathi-AI/actions/runs/52215952111).
- CI runs Python 3.12 dependency installation, `compileall`, Ruff, Pytest and the live FastAPI/Streamlit process smoke check.
- The existing stack supports local SQLite and a PostgreSQL-compatible SQLAlchemy URL. The database documentation explicitly says this configuration does not provision a managed database or apply production migrations.
- The family follow-up queue is a local prototype. It does not deliver requests to a counsellor; prototype bearer capabilities are not production identity verification.

## Production deployment gate

Do not mark deployment complete until every applicable item below is evidenced in the target hosting account.

### Infrastructure and secrets

- [ ] Owner-approved hosting accounts and project ownership are confirmed.
- [ ] A managed PostgreSQL instance is provisioned in the intended region and its backup/restore policy is recorded.
- [ ] `PATHSAATHI_DATABASE_URL` is configured only in the host's secret manager; no credentials are committed to Git.
- [ ] Alembic migrations exist, are reviewed, and apply from an empty database and from the supported previous schema.
- [ ] Separate development/staging/production settings are used; debug mode and SQL echo are disabled in production.
- [ ] CORS allows only the deployed Streamlit origin; HTTPS and host health checks are enabled.
- [ ] Deployment logs and error reporting avoid tokens, contact details, family answers and other personal data.

### Application and security

- [ ] FastAPI and Streamlit are deployed independently and their public health endpoints are verified.
- [ ] A deployed end-to-end smoke test confirms Streamlit → FastAPI → PostgreSQL read/write behaviour using synthetic data only.
- [ ] Authentication and participant authorisation are independently reviewed. The current prototype bearer tokens and UI consent declarations are not production identity verification.
- [ ] Retention, deletion, backup expiry, consent withdrawal and incident-response procedures are implemented and tested.
- [ ] Production use with minors/family data is blocked until consent, retention and applicable legal/privacy reviews are approved.
- [ ] Counsellor escalation is not described as live unless an approved partner, secure delivery integration and operational ownership are confirmed. Until then, show the local request queue as not delivered.

### Evidence and user experience

- [ ] Qualification records are revalidated against the active NCVET KaushalVerse repository, with exact code/version/status, awarding body, qualification-file URL and verification date.
- [ ] SIH outcome data is obtained through the authorised channel, licence and data dictionary are checked, and metric definitions/denominators/provenance pass the import contract. Synthetic examples remain labelled and are never presented as real outcomes.
- [ ] Human Marathi language review and target-user/device accessibility checks are recorded. Automated tests do not establish WCAG conformance or user comprehension.
- [ ] AI responses remain retrieval-grounded and disclose source date, cohort and geography; deterministic evidence display works when the LLM provider is unavailable.
- [ ] PDF reports expose source references, unknowns and limitations and do not leak other participants' private responses.

## Current external blockers

The repository evidence available for this review does not establish access to a hosting account, production database credentials, approved production secrets, a deployment URL, or a production migration. These are required to complete issue [#11](https://github.com/emtharva1047/PathSaathi-AI/issues/11). No deployment is claimed in this review.

The SIH dummy outcome dataset (#5), pilot/counsellor partner confirmation (#6), human/device accessibility validation (#14), and remaining family-session retention/identity safeguards (#56) also remain open. They must not be silently waived by a portfolio release.

## Day 60 acceptance

On 31 December 2026, publish a final release note that distinguishes:
1. features implemented and merged;
2. checks actually passed on the final main commit;
3. deployments actually reachable and end-to-end verified;
4. external dependencies and production safeguards still outstanding.

If infrastructure credentials or approvals remain unavailable, release the tested source and honest deployment instructions as a **portfolio prototype**, not as a production-deployed counselling service. The fixed 60-day schedule ends on 31 December 2026; do not extend it.
