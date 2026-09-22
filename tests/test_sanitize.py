from flowjudge.sanitize import mask_headers, mask_json, sanitize_record


def test_masks_authorization_header():
    out = mask_headers({"Authorization": "Bearer secret-token-xyz"})
    assert "secret-token-xyz" not in str(out)
    assert out["Authorization"] == "***"


def test_masks_nested_password():
    out = mask_json({"user": {"password": "hunter2", "name": "a"}})
    assert out["user"]["password"] == "***"
    assert out["user"]["name"] == "a"


def test_sanitize_record_strips_token_everywhere():
    rec = {
        "method": "GET",
        "url": "http://localhost/x",
        "status": 200,
        "request_headers": {"authorization": "Bearer secret-token-xyz"},
        "response_headers": {},
        "request_json": None,
        "response_json": {"token": "secret-token-xyz"},
    }
    out = sanitize_record(rec)
    assert "secret-token-xyz" not in str(out)
