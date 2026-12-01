# Database Configuration and Local Development

## Local default

PathSaathi AI uses SQLAlchemy 2.x with SQLite for local development:

~~~text
sqlite:///./data/pathsaathi.db
~~~

The URL is read from PATHSAATHI_DATABASE_URL. If it is not set, the local SQLite URL
is used. The engine helper creates the parent directory for a file-backed SQLite URL,
but it does not connect to the database until a session/query is used.

## Explicit schema setup

Schema creation is intentionally explicit:

~~~python
from database.session import create_database_engine, create_schema

engine = create_database_engine()
create_schema(engine)
~~~

Importing backend.main, database.models or database.session does not create tables.
The helper is intended for local development and tests, not as a production migration
strategy.

## Sessions and transactions

create_session_factory(engine) creates SQLAlchemy sessions. Repository add methods
stage records and flush them, but do not commit. The service or unit-of-work boundary
owns commit/rollback. Use get_session(factory) as a FastAPI dependency generator when
wiring database-backed routes.

## PostgreSQL compatibility

Set PATHSAATHI_DATABASE_URL to a PostgreSQL SQLAlchemy URL and install the optional
driver:

~~~bash
pip install -e ".[postgres]"
export PATHSAATHI_DATABASE_URL="postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME"
~~~

Never commit a connection string containing credentials. PostgreSQL URL support is
configuration readiness only; managed production database provisioning, migrations
and deployment are reserved for Phase 8.

## Test isolation

Automated database tests use sqlite+pysqlite:///:memory: with an isolated SQLAlchemy
engine and session factory. They do not read or write a developer's local database file.

## Phase 5 family-session persistence

The Phase 5 foundation adds SQLAlchemy tables for family sessions, role-separated learner/parent
participants, append-only purpose-specific consent decisions and fixed-prompt responses. Session
creation requires explicit versioned session-persistence consent from both participants; optional
counsellor-contact and analytics consent remain separate. Withdrawing persistence consent closes
the session and blocks further answer writes. Composite foreign keys enforce that responses and
consent records refer to a participant in the same session. SQLite connections enable foreign-key
enforcement for local tests. See [Phase 5 family-session design](PHASE5_FAMILY_SESSIONS.md).

This is a persistence/domain foundation only: the API/UI save flow, counsellor queue, identity
authorisation, deletion tooling and production retention controls remain incomplete.

## Runtime settings validation

The core settings object validates environment-backed values before the application serves
requests. Invalid configuration raises a concise `ValueError`; URL parsing does not open a
database connection.

- `APP_NAME`, `APP_ENV` and `API_HOST` must be non-blank; the host cannot contain whitespace.
- `API_PORT` must be an integer in the TCP port range 1–65535.
- `DATABASE_ECHO` accepts explicit true/false tokens: `true/false`, `1/0`, `yes/no`
  or `on/off`. Unknown tokens are rejected rather than silently interpreted as false.
- `PATHSAATHI_DATABASE_URL` must parse as a SQLite or PostgreSQL SQLAlchemy URL.
  PostgreSQL URLs must include a host. This is syntax/configuration validation only;
  it does not test credentials, open a connection or provision a database.


## NSQF level precision

NSQF levels are stored as exact Decimal values and persisted with SQLAlchemy
NUMERIC(3,1), supporting whole and half-step levels from 1.0 through 10.0 (for
example, 2.5). Domain and repository validation reject arbitrary decimal values;
the catalogue API accepts half-step filter bounds and serializes the value as a
JSON number. Unknown levels remain null. No hosted PostgreSQL database or
production migration was introduced; production migration planning remains in
Phase 8.
