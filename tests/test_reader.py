from flowjudge.capture.reader import load_jsonl, load_har


def test_load_jsonl_one():
    rows = load_jsonl("fixtures/one_ok.jsonl")
    assert rows[0]["method"] == "GET"
    assert rows[0]["response_json"]["id"] == 1


def test_load_har_keeps_raw_secret():
    rows = load_har("fixtures/s5_secret.har")
    assert "secret-token-xyz" in str(rows[0]["request_headers"])
