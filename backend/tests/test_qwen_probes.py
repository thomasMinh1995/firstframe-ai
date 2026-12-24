import copy

import pytest
from scripts import qwen_probes as probes


def test_frozen_public_cells():
    rows = list(probes.matrix())
    assert len(rows) == len(set(rows)) == 512
    assert {r[0] for r in rows} == {"plan", "review", "clarify", "scene", "line"}
    assert {r[-2] for r in rows} == {1219, 1220}
    assert all(r[1].startswith("L") for r in rows)
    for left, right in zip(rows[::2], rows[1::2]):
        assert left[:-1] == right[:-1] and left[-1] != right[-1]


@pytest.mark.parametrize("key", ["messages", "format", "options", "model"])
def test_reject_drift_before_sending(key):
    a, b = probes.pair({"messages": [], "format": {}, "options": {}}, 1219)
    old = copy.deepcopy(b)
    probes.check(a, b)
    assert b == old
    b[key] = "changed"
    with pytest.raises(ValueError):
        probes.check(a, b)


def test_budget_holdout_and_composition(tmp_path):
    rows = list(probes.matrix())
    for i, value in [(0, "compose"), (1, "K1-vi-en")]:
        bad = list(rows[0])
        bad[i] = value
        with pytest.raises(ValueError):
            probes.validate([tuple(bad), *rows[1:]])
    with pytest.raises(ValueError):
        probes.validate(rows + [rows[0]])


def test_offline_validators_distinguish_changed_contracts():
    from scripts.qwen_probe_replay import replay

    a = ("line", "L1-vi-en", "B", 1219, probes.SMALL)
    r = {"done": True, "message": {"content": '{"text":"I cannot decide."}'}}
    assert replay(a, r, False) == "different_contract"
    assert replay(a, r, True) == "accepted"
    assert replay(a, {**r, "done_reason": "length"}, True) == "incomplete"
    assert replay(a, {**r, "message": {"content": "{}"}}, True) == "invalid_schema"


def test_dry_manifest_and_exact_dispatch(monkeypatch, tmp_path):
    import json

    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setattr(probes, "reference", lambda *args: probes.StructuredRequest(
        "hello", args[2], probes.workflow._ReasoningOutput, stage="reasoning"))
    sent = []
    monkeypatch.setattr(probes, "preflight", lambda r: r.update(provider_version="0.40.19"))

    def send(url, *, json, trust_env, timeout):
        assert url == probes.LOCAL + "/api/chat" and not trust_env and timeout == 180
        sent.append(probes.fingerprint(json))
        return probes.httpx.Response(200, request=probes.httpx.Request("POST", url),
                                     json={"model": json["model"], "done": True})

    monkeypatch.setattr(probes.httpx, "post", send)
    probes.run(tmp_path, tmp_path / "dry")
    assert not sent
    probes.run(tmp_path, tmp_path / "live", live=True)
    manifest = json.loads((tmp_path / "live/manifest.json").read_text())
    assert len(sent) == 512 and sent == manifest["hashes"]
    assert sent == json.loads((tmp_path / "dry/manifest.json").read_text())["hashes"]
    with pytest.raises(FileExistsError):
        probes.run(tmp_path, tmp_path / "live", live=True)
    assert len(sent) == 512

    live = tmp_path / "live"
    probes.run(tmp_path, live, live=True, resume=True)
    assert len(sent) == 512
    (live / "510.json").unlink()
    with pytest.raises(FileNotFoundError):
        probes.run(tmp_path, live, live=True, resume=True)
    assert len(sent) == 512
    manifest["hashes"][0] = "changed"
    (live / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        probes.run(tmp_path, live, live=True, resume=True)
    assert len(sent) == 512
