import pytest

from gdai_auth import (
    ASSISTANT_CLIENT_ID,
    NOT_THROUGH_THE_ASSISTANT_CODE,
    KeycloakUser,
    NotThroughTheAssistant,
    ensure_not_via_assistant,
    service_company_principal,
)


def _user(raw) -> KeycloakUser:
    return KeycloakUser(
        sub="kc-1",
        roles=(),
        groups=("/company-acme", "/company-acme/owners"),
        email=None,
        name=None,
        preferred_username=None,
        raw=raw,
    )


def test_assistant_client_id():
    assert ASSISTANT_CLIENT_ID == "gdai-assistant"


def test_token_issued_to_the_assistant_is_via_assistant():
    assert _user({"azp": "gdai-assistant"}).via_assistant is True


def test_screen_token_is_not_via_assistant():
    assert _user({"azp": "lq-front"}).via_assistant is False


def test_token_without_azp_is_not_via_assistant():
    assert _user({}).via_assistant is False


def test_service_principal_is_not_via_assistant():
    assert service_company_principal("billing-api", "acme").via_assistant is False


def test_ensure_not_via_assistant_lets_the_person_through():
    ensure_not_via_assistant(_user({"azp": "lq-front"}))


def test_ensure_not_via_assistant_refuses_the_assistant():
    with pytest.raises(NotThroughTheAssistant) as exc:
        ensure_not_via_assistant(_user({"azp": "gdai-assistant"}))
    assert exc.value.code == NOT_THROUGH_THE_ASSISTANT_CODE
    assert NOT_THROUGH_THE_ASSISTANT_CODE == "not_through_the_assistant"
    assert exc.value.sub == "kc-1"
