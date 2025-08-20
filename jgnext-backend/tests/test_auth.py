import pytest
from src.core.auth import create_access_token, create_refresh_token, verify_token, refresh_token


def test_create_and_verify_tokens():
    access = create_access_token(42, {"username": "tester"}, expires_minutes=1)
    payload = verify_token(access, expected_type="access")
    assert payload.get("sub") == "42"
    assert payload.get("username") == "tester"

    refresh = create_refresh_token(42, {"username": "tester"}, expires_days=1)
    refreshed = refresh_token(refresh)
    assert refreshed.access_token
    assert refreshed.refresh_token


def test_invalid_token_type():
    access = create_access_token(1, {}, expires_minutes=1)
    with pytest.raises(Exception):
        # expecting refresh type but given access
        verify_token(access, expected_type="refresh")
