"""Contract tests for the dependency-free family-session API client."""
from __future__ import annotations

import json
from urllib.error import URLError
from unittest.mock import patch

import pytest

from app.family_session_client import FamilySessionApiClient, FamilySessionApiError


class StubResponse:
    status = 200

    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


TOKEN = "t" * 48


def test_create_sends_both_explicit_persistence_grants() -> None:
    client = FamilySessionApiClient("http://localhost:8000/")
    with patch(
        "app.family_session_client.urlopen",
        return_value=StubResponse({"session_id": "opaque", "status": "active"}),
    ) as mocked:
        result = client.create(
            learner_locale="en", parent_locale="mr", policy_version="family-v1"
        )

    request = mocked.call_args.args[0]
    payload = json.loads(request.data)
    assert result["session_id"] == "opaque"
    assert request.full_url == "http://localhost:8000/api/v1/family-sessions"
    assert request.method == "POST"
    assert [(item["role"], item["decision"]) for item in payload["consents"]] == [
        ("learner", "granted"), ("parent", "granted")
    ]
    assert all(item["purpose"] == "session_persistence" for item in payload["consents"])
    assert [item["locale"] for item in payload["participants"]] == ["en", "mr"]


def test_read_uses_only_the_supplied_participant_capability() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch(
        "app.family_session_client.urlopen",
        return_value=StubResponse({"status": "active"}),
    ) as mocked:
        client.read("session-1", token=TOKEN)

    request = mocked.call_args.args[0]
    assert request.method == "GET"
    assert request.get_header("Authorization") == f"Bearer {TOKEN}"
    assert request.data is None


def test_save_response_preserves_empty_and_skipped_states() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch(
        "app.family_session_client.urlopen",
        return_value=StubResponse({"status": "skipped"}),
    ) as mocked:
        client.save_response(
            "session-1", "learner_priorities", token=TOKEN,
            status="skipped", selected_values=[],
        )

    request = mocked.call_args.args[0]
    assert request.method == "PUT"
    assert json.loads(request.data) == {"status": "skipped", "selected_values": []}


def test_consent_withdrawal_uses_participant_token_and_explicit_purpose() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch(
        "app.family_session_client.urlopen",
        return_value=StubResponse({"decision": "withdrawn"}),
    ) as mocked:
        client.update_consent(
            "session-1", token=TOKEN, purpose="session_persistence",
            decision="withdrawn", policy_version="family-v2",
        )

    request = mocked.call_args.args[0]
    assert request.method == "POST"
    assert request.get_header("Authorization") == f"Bearer {TOKEN}"
    assert json.loads(request.data) == {
        "purpose": "session_persistence",
        "decision": "withdrawn",
        "policy_version": "family-v2",
    }


@pytest.mark.parametrize("url", [
    "", "not-a-url", "ftp://localhost", "http://user:secret@localhost",
    "http://localhost?debug=1", "http://localhost#fragment",
])
def test_invalid_base_urls_fail_closed(url: str) -> None:
    with pytest.raises(ValueError):
        FamilySessionApiClient(url)


def test_invalid_capability_is_rejected_before_network_call() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch("app.family_session_client.urlopen") as mocked:
        with pytest.raises(ValueError):
            client.read("session-1", token="short")
    mocked.assert_not_called()


def test_api_outage_returns_safe_error_without_exposing_exception_details() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch(
        "app.family_session_client.urlopen",
        side_effect=URLError("private network diagnostic"),
    ):
        with pytest.raises(FamilySessionApiError) as error:
            client.read("session-1", token=TOKEN)

    assert error.value.status_code is None
    assert "private network diagnostic" not in str(error.value)
    assert "local draft is unchanged" in str(error.value)


def test_http_error_body_is_not_exposed_to_ui() -> None:
    from urllib.error import HTTPError
    client = FamilySessionApiClient("http://localhost:8000")
    error_response = HTTPError(
        "http://localhost:8000", 401, "unauthorized",
        hdrs=None, fp=None,
    )
    with patch("app.family_session_client.urlopen", side_effect=error_response):
        with pytest.raises(FamilySessionApiError) as error:
            client.read("session-1", token=TOKEN)
    assert error.value.status_code == 401
    assert "unauthorized" not in str(error.value)


def test_create_rejects_unknown_locale_and_policy_version() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch("app.family_session_client.urlopen") as mocked:
        with pytest.raises(ValueError):
            client.create(learner_locale="hi", parent_locale="mr", policy_version="v1")
        with pytest.raises(ValueError):
            client.create(learner_locale="en", parent_locale="mr", policy_version=" ")
    mocked.assert_not_called()


@pytest.mark.parametrize("session_id", ["", "../other", "session/child", "session?x=1", "session%2Fchild"])
def test_read_rejects_unsafe_session_path_before_network_call(session_id: str) -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch("app.family_session_client.urlopen") as mocked:
        with pytest.raises(ValueError):
            client.read(session_id, token=TOKEN)
    mocked.assert_not_called()


@pytest.mark.parametrize("prompt_id", ["", "../consent", "prompt/other", "prompt?x=1"])
def test_save_rejects_unsafe_prompt_path_before_network_call(prompt_id: str) -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch("app.family_session_client.urlopen") as mocked:
        with pytest.raises(ValueError):
            client.save_response(
                "session-1", prompt_id, token=TOKEN,
                status="answered", selected_values=[],
            )
    mocked.assert_not_called()


def test_consent_update_rejects_unsafe_session_path_before_network_call() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch("app.family_session_client.urlopen") as mocked:
        with pytest.raises(ValueError):
            client.update_consent(
                "../other", token=TOKEN, purpose="session_persistence",
                decision="withdrawn", policy_version="family-v2",
            )
    mocked.assert_not_called()

 
def test_create_follow_up_sends_fixed_reason_with_participant_token() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch(
        "app.family_session_client.urlopen",
        return_value=StubResponse({"request_id": "req-1", "status": "requested"}),
    ) as mocked:
        result = client.create_follow_up("session-1", token=TOKEN, reason="safety")

    request = mocked.call_args.args[0]
    assert result["request_id"] == "req-1"
    assert request.full_url.endswith(
        "/api/v1/family-sessions/session-1/follow-up-requests"
    )
    assert request.method == "POST"
    assert request.get_header("Authorization") == f"Bearer {TOKEN}"
    assert json.loads(request.data) == {"reason": "safety"}


def test_list_follow_ups_accepts_participant_scoped_list_response() -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    payload = [{"request_id": "req-1", "status": "requested"}]
    with patch(
        "app.family_session_client.urlopen",
        return_value=StubResponse(payload),
    ) as mocked:
        result = client.list_follow_ups("session-1", token=TOKEN)

    request = mocked.call_args.args[0]
    assert result == payload
    assert request.method == "GET"
    assert request.get_header("Authorization") == f"Bearer {TOKEN}"


@pytest.mark.parametrize("reason", ["", "unrestricted", "../other"])
def test_create_follow_up_rejects_unapproved_reason_before_network_call(reason: str) -> None:
    client = FamilySessionApiClient("http://localhost:8000")
    with patch("app.family_session_client.urlopen") as mocked:
        with pytest.raises(ValueError):
            client.create_follow_up("session-1", token=TOKEN, reason=reason)
    mocked.assert_not_called()
