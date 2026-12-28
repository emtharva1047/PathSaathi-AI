"""Streamlit bridge for consent-aware persistent family counselling sessions.

The prototype keeps bearer capabilities in Streamlit's server-side session
state while the active browser session is open; it does not write them to the
project database. The bootstrap screen displays both capabilities to the
creator. This is for synthetic local demonstrations only, not production
identity verification or independent consent authentication.
"""
from __future__ import annotations

import os
from typing import Any

from app.counselling_flow import COUNSELLING_COPY, PROMPTS
from app.family_session_client import FamilySessionApiClient, FamilySessionApiError


POLICY_VERSION = "family-v1"


def can_create_persistent_session(learner_consented: bool, parent_consented: bool) -> bool:
    """Require independent explicit persistence consent from both participants."""
    return learner_consented is True and parent_consented is True


def _client() -> FamilySessionApiClient:
    return FamilySessionApiClient(
        os.getenv("PATHSAATHI_API_URL", "http://127.0.0.1:8000")
    )


def _copy(locale: str) -> dict[str, str]:
    if locale == "मराठी":
        return {
            "title": "जतन केलेली कौटुंबिक चर्चा (प्रोटोटाइप)",
            "learner_consent": "विद्यार्थी: ही चर्चा जतन करण्यास माझी स्पष्ट संमती आहे.",
            "parent_consent": "पालक: ही चर्चा जतन करण्यास माझी स्पष्ट संमती आहे.",
            "create": "संमतीनंतर सत्र तयार करा",
            "session": "सत्र क्रमांक",
            "role": "तुमची भूमिका",
            "learner": "विद्यार्थी",
            "parent": "पालक",
            "token": "तुमचा वैयक्तिक प्रवेश कोड",
            "open": "माझे सत्र उघडा",
            "save": "उत्तर जतन करा",
            "skip": "हा प्रश्न वगळा",
            "withdraw": "जतन करण्याची संमती मागे घ्या",
            "prototype": "फक्त कृत्रिम डेमोसाठी. दोन चेकबॉक्स स्वतंत्र ओळख किंवा संमती पडताळत नाहीत. प्रवेश कोड ओळख सिद्ध करत नाहीत; ते शेअर करू नका.",
            "created": "सत्र तयार झाले. प्रत्येक कोड संबंधित व्यक्तीलाच स्वतंत्रपणे द्या.",
            "loaded": "तुमच्या भूमिकेसाठी उपलब्ध उत्तरे लोड झाली.",
            "withdrawn": "जतन करण्याची संमती मागे घेतली. सत्र बंद झाले.",
            "consent_required": "दोन्ही व्यक्तींची स्वतंत्र संमती आवश्यक आहे.",
            "not_connected": "सेवा उपलब्ध नाही. तुमचा सध्याचा स्थानिक मसुदा बदललेला नाही.",
            "invalid": "सत्र किंवा प्रवेश कोड तपासा.",
            "no_prompts": "या भूमिकेसाठी प्रश्न उपलब्ध नाहीत.",
            "follow_up_title": "समुपदेशकाकडून संपर्काची विनंती",
            "follow_up_reason": "कशाबद्दल मदत हवी आहे?",
            "follow_up_reasons": {"income": "उत्पन्न", "safety": "सुरक्षितता", "job_security": "नोकरीची सुरक्षितता", "progression": "पुढील शिक्षण / प्रगती", "other": "इतर"},
            "follow_up_consent": "माझ्या समुपदेशक संपर्क संमतीची नोंद करा आणि संपर्कासाठी विनंती जतन करा.",
            "follow_up_submit": "संपर्क विनंती नोंदवा",
            "follow_up_refresh": "विनंतीची स्थिती तपासा",
            "follow_up_created": "तुमची विनंती स्थानिक रांगेत नोंदवली आहे.",
            "follow_up_not_delivered": "ही विनंती समुपदेशकाला पाठवलेली नाही. सध्या कोणतीही समुपदेशन सेवा जोडलेली नाही.",
            "follow_up_status": "स्थिती",
            "follow_up_requested": "नोंदवली",
            "follow_up_pending": "प्रलंबित",
            "follow_up_closed": "बंद",
            "follow_up_error": "विनंती नोंदवता आली नाही. संमती आणि सत्राची स्थिती तपासा.",
        }
    return {
        "title": "Persistent family session (prototype)",
        "learner_consent": "Learner: I explicitly agree to save this family conversation.",
        "parent_consent": "Parent/guardian: I explicitly agree to save this family conversation.",
        "create": "Create session after both consents",
        "session": "Session ID",
        "role": "Your role",
        "learner": "Learner",
        "parent": "Parent/guardian",
        "token": "Your private participant access token",
        "open": "Open my session",
        "save": "Save response",
        "skip": "Skip this question",
        "withdraw": "Withdraw persistence consent",
        "prototype": "Synthetic demo only. The two checkboxes do not verify identity or independent consent. Tokens do not verify identity; never share a participant token.",
        "created": "Session created. Hand each token privately to its matching participant.",
        "loaded": "Responses visible to your role have been loaded.",
        "withdrawn": "Persistence consent withdrawn. The session is now closed.",
        "consent_required": "Separate consent from both participants is required.",
        "not_connected": "The service is unavailable. Your current local draft is unchanged.",
        "invalid": "Check the session ID or participant token.",
        "no_prompts": "No prompts are available for this role.",
        "follow_up_title": "Request a counsellor follow-up",
        "follow_up_reason": "What would you like help with?",
        "follow_up_reasons": {"income": "Income", "safety": "Safety", "job_security": "Job security", "progression": "Further learning / progression", "other": "Other"},
        "follow_up_consent": "I consent to recording my counsellor-contact permission and saving this follow-up request.",
        "follow_up_submit": "Record follow-up request",
        "follow_up_refresh": "Refresh request status",
        "follow_up_created": "Your request has been recorded in the local queue.",
        "follow_up_not_delivered": "This request has not been sent to a counsellor. No counselling service is currently connected.",
        "follow_up_status": "Status",
        "follow_up_requested": "Recorded",
        "follow_up_pending": "Pending",
        "follow_up_closed": "Closed",
        "follow_up_error": "The request could not be recorded. Check consent and session status.",
    }


def _render_role_responses(st: Any, locale: str, client: FamilySessionApiClient,
                           session_id: str, token: str, role: str,
                           session_view: dict[str, Any], copy: dict[str, str]) -> None:
    """Render only prompt IDs owned by this participant or shared by the family."""
    prompt_copy = COUNSELLING_COPY.get(locale, COUNSELLING_COPY["English"])
    visible = {
        item.get("prompt_id"): item
        for item in session_view.get("visible_responses", [])
        if isinstance(item, dict)
    }
    prompts = [prompt for prompt in PROMPTS if prompt.role in {role, "shared"}]
    if not prompts:
        st.info(copy["no_prompts"])
        return

    for prompt in prompts:
        labels = prompt_copy["option_labels"][prompt.prompt_id]
        st.markdown(f"**{prompt_copy['prompt_titles'][prompt.prompt_id]}**")
        st.write(prompt_copy["prompt_questions"][prompt.prompt_id])
        existing = visible.get(prompt.prompt_id, {})
        current = existing.get("selected_values", [])
        selected = st.multiselect(
            prompt_copy["select_label"],
            options=list(prompt.options),
            default=[value for value in current if value in prompt.options],
            format_func=labels.get,
            key=f"persistent_{session_id}_{role}_{prompt.prompt_id}",
        )
        left, right = st.columns(2)
        if left.button(copy["save"], key=f"persistent_save_{session_id}_{role}_{prompt.prompt_id}"):
            try:
                client.save_response(
                    session_id, prompt.prompt_id, token=token,
                    status="answered" if selected else "empty",
                    selected_values=list(selected),
                )
                st.session_state["persistent_family_view"] = client.read(
                    session_id, token=token
                )
                st.success(copy["loaded"])
            except (FamilySessionApiError, ValueError):
                st.error(copy["not_connected"])
        if right.button(copy["skip"], key=f"persistent_skip_{session_id}_{role}_{prompt.prompt_id}"):
            try:
                client.save_response(
                    session_id, prompt.prompt_id, token=token,
                    status="skipped", selected_values=[],
                )
                st.session_state["persistent_family_view"] = client.read(
                    session_id, token=token
                )
                st.success(copy["loaded"])
            except (FamilySessionApiError, ValueError):
                st.error(copy["not_connected"])


def _render_follow_up(
    st: Any,
    locale: str,
    client: FamilySessionApiClient,
    session_id: str,
    token: str,
    role: str,
    copy: dict[str, Any],
) -> None:
    """Offer a consent-gated request and display only this participant's queue."""
    st.markdown(f"**{copy['follow_up_title']}**")
    st.caption(copy["follow_up_not_delivered"])
    reason = st.selectbox(
        copy["follow_up_reason"],
        options=["income", "safety", "job_security", "progression", "other"],
        format_func=copy["follow_up_reasons"].get,
        key=f"follow_up_reason_{session_id}_{role}",
    )
    consent = st.checkbox(
        copy["follow_up_consent"],
        key=f"follow_up_contact_consent_{session_id}_{role}",
    )
    if st.button(
        copy["follow_up_submit"],
        key=f"follow_up_submit_{session_id}_{role}",
    ):
        if not consent:
            st.error(copy["follow_up_error"])
        else:
            try:
                client.update_consent(
                    session_id,
                    token=token,
                    purpose="counsellor_contact",
                    decision="granted",
                    policy_version="follow-up-v1",
                )
                created = client.create_follow_up(
                    session_id, token=token, reason=reason
                )
                st.session_state[f"follow_up_requests_{session_id}_{role}"] = [created]
                st.success(copy["follow_up_created"])
                st.info(copy["follow_up_not_delivered"])
            except (FamilySessionApiError, ValueError):
                st.error(copy["follow_up_error"])

    if st.button(
        copy["follow_up_refresh"],
        key=f"follow_up_refresh_{session_id}_{role}",
    ):
        try:
            st.session_state[f"follow_up_requests_{session_id}_{role}"] = (
                client.list_follow_ups(session_id, token=token)
            )
        except (FamilySessionApiError, ValueError):
            st.error(copy["follow_up_error"])

    requests = st.session_state.get(
        f"follow_up_requests_{session_id}_{role}", []
    )
    for item in requests:
        status_key = f"follow_up_{item.get('status', 'unknown')}"
        status_label = copy.get(status_key, item.get("status", "unknown"))
        st.write(
            f"{copy['follow_up_status']}: {status_label} · "
            f"{copy['follow_up_reasons'].get(item.get('reason'), item.get('reason', ''))}"
        )
        st.caption(copy["follow_up_not_delivered"])


def render_persistent_family_session(st: Any, locale: str) -> None:
    """Render dual-consent bootstrap, role-scoped reload/save and withdrawal."""
    copy = _copy(locale)
    with st.expander(copy["title"], expanded=False):
        st.warning(copy["prototype"])
        learner_consent = st.checkbox(copy["learner_consent"], key="persistent_learner_consent")
        parent_consent = st.checkbox(copy["parent_consent"], key="persistent_parent_consent")
        if st.button(copy["create"], key="persistent_create_session"):
            if not can_create_persistent_session(learner_consent, parent_consent):
                st.error(copy["consent_required"])
            else:
                try:
                    created = _client().create(
                        learner_locale="mr" if locale == "मराठी" else "en",
                        parent_locale="mr" if locale == "मराठी" else "en",
                        policy_version=POLICY_VERSION,
                    )
                    st.session_state["persistent_family_session_id"] = created["session_id"]
                    st.success(copy["created"])
                    st.code(f"Learner token: {created['participant_tokens']['learner']}")
                    st.code(f"Parent token: {created['participant_tokens']['parent']}")
                    st.caption(created.get("token_warning", copy["prototype"]))
                except (FamilySessionApiError, ValueError, KeyError):
                    st.error(copy["not_connected"])

        session_id = (
            st.text_input(
                copy["session"],
                value=st.session_state.get("persistent_family_session_id", ""),
                key="persistent_family_session_id_input",
            )
            or ""
        ).strip()
        role = st.selectbox(copy["role"], ["learner", "parent"],
                            format_func=lambda value: copy[value],
                            key="persistent_family_role")
        token = (
            st.text_input(
                copy["token"],
                type="password",
                key=f"persistent_token_{role}",
            )
            or ""
        ).strip()
        if st.button(copy["open"], key="persistent_open_session"):
            if not session_id or not token:
                st.error(copy["invalid"])
            else:
                try:
                    view = _client().read(session_id, token=token)
                    st.session_state["persistent_family_view"] = view
                    st.session_state["persistent_family_active_role"] = role
                    st.success(copy["loaded"])
                except (FamilySessionApiError, ValueError):
                    st.error(copy["invalid"])

        view = st.session_state.get("persistent_family_view")
        if (isinstance(view, dict)
                and st.session_state.get("persistent_family_active_role") == role
                and session_id == view.get("session_id")
                and token):
            st.caption(f"Session status: {view.get('status', 'unknown')}")
            active_client = _client()
            _render_role_responses(st, locale, active_client, session_id, token, role, view, copy)
            st.divider()
            _render_follow_up(st, locale, active_client, session_id, token, role, copy)
            if st.button(copy["withdraw"], key=f"persistent_withdraw_{role}"):
                try:
                    result = _client().update_consent(
                        session_id, token=token, purpose="session_persistence",
                        decision="withdrawn", policy_version=POLICY_VERSION,
                    )
                    st.session_state.pop("persistent_family_view", None)
                    st.success(copy["withdrawn"])
                    st.caption(f"Session status: {result.get('session_status', 'unknown')}")
                except (FamilySessionApiError, ValueError):
                    st.error(copy["not_connected"])
