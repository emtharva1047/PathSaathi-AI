"""Small, dependency-free client for the consent-aware family-session API.

Bearer capabilities are accepted only as call arguments. Callers should keep them
in the owning participant's private Streamlit session state and never log them.
"""
from __future__ import annotations

import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from typing import Any


_SAFE_IDENTIFIER = re.compile(r"^[A-Za-z0-9_-]{1,128}$")


def _validate_identifier(value: str, label: str) -> None:
    """Reject path separators and URL metacharacters in API path identifiers."""
    if not isinstance(value, str) or _SAFE_IDENTIFIER.fullmatch(value) is None:
        raise ValueError(f"Invalid {label}.")


class FamilySessionApiError(RuntimeError):
    """An API failure with a safe status code and non-sensitive message."""

    def __init__(self, status_code: int | None, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code


def _base_url(value: str) -> str:
    base = value.strip().rstrip("/")
    try:
        parsed = urlsplit(base)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("API base URL must be an absolute HTTP(S) URL without credentials or query.") from exc
    return base


class FamilySessionApiClient:
    """Synchronous JSON client matching the current FastAPI family-session contract."""

    def __init__(self, base_url: str, *, timeout: float = 3.0) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        self.base_url = _base_url(base_url)
        self.timeout = timeout

    def _request(
        self,
        method: str,
        path: str,
        *,
        payload: dict[str, Any] | None = None,
        token: str | None = None,
    ) -> dict[str, Any]:
        if not path.startswith("/api/v1/family-sessions"):
            raise ValueError("Unsupported family-session API path.")
        headers = {"Accept": "application/json"}
        body = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        if token is not None:
            if not 32 <= len(token) <= 128 or any(char.isspace() for char in token):
                raise ValueError("Invalid participant capability format.")
            headers["Authorization"] = f"Bearer {token}"
        request = Request(self.base_url + path, data=body, headers=headers, method=method)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
                status = response.status
        except HTTPError as exc:
            # Do not surface server response bodies: they may contain implementation details.
            raise FamilySessionApiError(exc.code, "Family-session service rejected the request.") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise FamilySessionApiError(None, "Family-session service is unavailable. Your local draft is unchanged.") from exc
        if not 200 <= status < 300:
            raise FamilySessionApiError(status, "Family-session service returned an unexpected response.")
        try:
            result = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise FamilySessionApiError(status, "Family-session service returned an invalid response.") from exc
        if not isinstance(result, (dict, list)):
            raise FamilySessionApiError(status, "Family-session service returned an invalid response.")
        return result

    def create(
        self,
        *,
        learner_locale: str,
        parent_locale: str,
        policy_version: str,
    ) -> dict[str, Any]:
        if learner_locale not in {"en", "mr"} or parent_locale not in {"en", "mr"}:
            raise ValueError("Unsupported participant locale.")
        if not policy_version.strip() or len(policy_version) > 40:
            raise ValueError("A valid consent policy version is required.")
        return self._request(
            "POST",
            "/api/v1/family-sessions",
            payload={
                "participants": [
                    {"role": "learner", "locale": learner_locale},
                    {"role": "parent", "locale": parent_locale},
                ],
                "consents": [
                    {"role": role, "purpose": "session_persistence", "decision": "granted",
                     "policy_version": policy_version}
                    for role in ("learner", "parent")
                ],
            },
        )

    def read(self, session_id: str, *, token: str) -> dict[str, Any]:
        _validate_identifier(session_id, "session identifier")
        return self._request("GET", f"/api/v1/family-sessions/{session_id}", token=token)

    def save_response(
        self, session_id: str, prompt_id: str, *, token: str,
        status: str, selected_values: list[str],
    ) -> dict[str, Any]:
        _validate_identifier(session_id, "session identifier")
        _validate_identifier(prompt_id, "prompt identifier")
        if status not in {"answered", "empty", "skipped"}:
            raise ValueError("Unsupported response status.")
        return self._request(
            "PUT", f"/api/v1/family-sessions/{session_id}/responses/{prompt_id}",
            token=token, payload={"status": status, "selected_values": selected_values},
        )

    def update_consent(
        self, session_id: str, *, token: str, purpose: str,
        decision: str, policy_version: str,
    ) -> dict[str, Any]:
        _validate_identifier(session_id, "session identifier")
        if purpose not in {"session_persistence", "counsellor_contact", "optional_analytics"}:
            raise ValueError("Unsupported consent purpose.")
        if decision not in {"granted", "declined", "withdrawn"}:
            raise ValueError("Unsupported consent decision.")
        if not policy_version.strip() or len(policy_version) > 40:
            raise ValueError("A valid consent policy version is required.")
        return self._request(
            "POST", f"/api/v1/family-sessions/{session_id}/consent",
            token=token,
            payload={"purpose": purpose, "decision": decision, "policy_version": policy_version},
        )

    def create_follow_up(
        self, session_id: str, *, token: str, reason: str
    ) -> dict[str, Any]:
        """Create a participant-owned follow-up request after server-side consent checks."""
        _validate_identifier(session_id, "session identifier")
        if reason not in {"income", "safety", "job_security", "progression", "other"}:
            raise ValueError("Unsupported follow-up reason.")
        result = self._request(
            "POST",
            f"/api/v1/family-sessions/{session_id}/follow-up-requests",
            token=token,
            payload={"reason": reason},
        )
        if not isinstance(result, dict):
            raise FamilySessionApiError(200, "Follow-up service returned an invalid response.")
        return result

    def list_follow_ups(self, session_id: str, *, token: str) -> list[dict[str, Any]]:
        """List only the authenticated participant's follow-up requests."""
        _validate_identifier(session_id, "session identifier")
        result = self._request(
            "GET",
            f"/api/v1/family-sessions/{session_id}/follow-up-requests",
            token=token,
        )
        if not isinstance(result, list) or not all(isinstance(item, dict) for item in result):
            raise FamilySessionApiError(200, "Follow-up service returned an invalid response.")
        return result
