import pytest
from unittest.mock import Mock, patch
from app.modules.api_tester import validate_url, parse_json_object, execute_request

def test_validate_url_accepts_https():
    assert validate_url(" https://example.com ") == "https://example.com"

def test_validate_url_rejects_missing_scheme():
    with pytest.raises(ValueError):
        validate_url("example.com")

def test_parse_json_object():
    assert parse_json_object('{"name":"Leonardo"}') == {"name":"Leonardo"}

def test_parse_json_rejects_array():
    with pytest.raises(ValueError):
        parse_json_object("[1,2]")

def test_execute_request_returns_normalized_result():
    fake = Mock(status_code=200, ok=True, url="https://example.com",
                headers={"Content-Type":"application/json"}, content=b'{"ok":true}')
    fake.json.return_value = {"ok": True}
    with patch("app.modules.api_tester.requests.request", return_value=fake):
        result = execute_request("https://example.com")
    assert result["status_code"] == 200
    assert result["success"] is True
    assert result["body"] == {"ok": True}

def test_execute_request_rejects_invalid_method():
    with pytest.raises(ValueError):
        execute_request("https://example.com", "TRACE")
