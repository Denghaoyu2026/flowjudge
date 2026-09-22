from types import SimpleNamespace

from flowjudge.capture.addon import FlowDumpAddon


def test_addon_appends_jsonl(tmp_path):
    p = tmp_path / "f.jsonl"
    addon = FlowDumpAddon(str(p))
    req = SimpleNamespace(method="GET", pretty_url="http://localhost/users/1", url="http://localhost/users/1", headers={"h": "1"}, text="")
    resp = SimpleNamespace(status_code=200, headers={"Content-Type": "application/json"}, text='{"id":1}')
    addon.response(SimpleNamespace(request=req, response=resp))
    text = p.read_text(encoding="utf-8")
    assert "/users/1" in text
    assert "flowjudge.infer" not in open("src/flowjudge/capture/addon.py", encoding="utf-8").read()
