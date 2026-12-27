"""Synthetic records only. The actual QA store is never mounted in CI."""
import hashlib
import json

import pytest
from cryptography.fernet import Fernet


def example(name):
    return {
        "brief": {"title": name, "response_language": "vi", "idea": f"Thử nghiệm {name}.",
                  "constraints": ["Đúng một cảnh.", "Lan gấp khăn rồi đặt xuống."]},
        "goal": "Mục tiêu riêng", "target_seconds": [120, 180],
        "scenes": [{"number": 1, "purpose": "Kiểm thử", "entry": "Lan cầm khăn.",
                    "ordered_actions": ["Lan gấp khăn."],
                    "stop": {"actor": "Lan", "kind": "action", "event": "Lan đặt xuống.", "state": "Khăn đã gấp."},
                    "variation": "Màu khăn", "exclusion": "Thêm người",
                    "sources": {"entry": "idea", "action-1": "R2", "stop": "R2",
                                "variation": "idea", "exclusion": "R1"}}],
    }


def pair():
    first, second = example("Nháp hư cấu một"), example("Nháp hư cấu hai")
    second["target_seconds"] = [300, 420]
    first["brief"]["idea"] += " 2–3 phút."
    second["brief"]["idea"] += " 5–7 phút."
    return [first, second]


def setup_pair(tmp_path):
    from scripts import family_holdouts as qa
    vault, keys = tmp_path / "store", tmp_path / "keys"
    manifest = qa.seal(pair(), vault, keys)
    return qa, vault / qa.VERSION, keys / qa.VERSION, manifest


def test_split_and_verify_without_key(tmp_path, monkeypatch, capsys):
    qa, vault, keys, manifest = setup_pair(tmp_path)
    public = json.loads(manifest)
    assert set(public) == {"version", "metric_version", "cases"}
    assert public["metric_version"] == "v1.1" and len(public["cases"]) == 2
    examples = {v["brief"]["title"]: v for v in pair()}
    for row in public["cases"]:
        assert set(row) == {"id", "brief_sha256", "answer_sha256"}
        for role in ("brief", "answer"):
            stem = row["id"] + "." + role
            encrypted = (vault / stem).read_bytes()
            assert hashlib.sha256(encrypted).hexdigest() == row[role + "_sha256"]
            plain = json.loads(Fernet((keys / stem).read_bytes()).decrypt(encrypted))
            if role == "brief":
                original = examples.pop(plain["title"])
                assert plain == original["brief"]
            else:
                assert plain["scenes"] == original["scenes"] and "brief" not in plain
                assert plain["id"] == row["id"] and plain["brief_sha256"] == row["brief_sha256"]
    assert not examples
    keys.rename(tmp_path / "unavailable")
    monkeypatch.setattr(Fernet, "decrypt", lambda *_: pytest.fail("Opened a case"))
    assert qa.verify(vault, manifest) == 2
    assert not any(capsys.readouterr())


@pytest.mark.parametrize("change", ["short", "duplicate", "missing", "leak", "order", "source", "target"])
def test_validate_before_writing(tmp_path, change):
    from scripts import family_holdouts as qa
    data = pair()
    a, b = data
    if change == "short":
        data.pop()
    elif change == "duplicate":
        b["brief"]["idea"] = a["brief"]["idea"]
    elif change == "missing":
        b["scenes"][0]["stop"]["state"] = ""
    elif change == "leak":
        a["brief"]["answer"] = "Private"
    elif change == "order":
        a["scenes"][0]["number"] = 2
    elif change == "source":
        a["scenes"][0]["sources"]["entry"] = "R9"
    else:
        a["target_seconds"] = [240, 90]
    with pytest.raises(ValueError):
        qa.seal(data, tmp_path / "store", tmp_path / "keys")
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("change", ["swap", "edit", "loss", "alias", "permission", "history", "opened",
                                    "version", "extra", "id", "hash", "repeat"])
def test_fail_closed(tmp_path, change):
    qa, vault, keys, manifest = setup_pair(tmp_path)
    public = json.loads(manifest)
    a, b = public["cases"]
    path = vault / (a["id"] + ".answer")
    other = vault / (b["id"] + ".answer")
    if change == "permission":
        path.chmod(0o644)
    elif change in ("swap", "edit", "loss", "alias"):
        path.unlink()
        if change == "alias":
            path.symlink_to(other)
        elif change != "loss":
            path.write_bytes(other.read_bytes() if change == "swap" else b"broken")
            path.chmod(0o400)
    elif change == "history":
        (vault / "sealed.json").unlink()
    elif change == "opened":
        (vault / "opened.json").touch()
    elif change == "repeat":
        with pytest.raises(FileExistsError):
            qa.seal(pair(), vault.parent, keys.parent)
        assert qa.verify(vault, manifest) == 2
        return
    else:
        if change == "version":
            public["version"] = "v0"
        elif change == "extra":
            a["title"] = "private"
        elif change == "id":
            a["id"] = b["id"]
        else:
            a["brief_sha256"] = "0" * 64
        manifest = qa.encode(public)
        if change != "hash":
            with pytest.raises(ValueError):
                qa.parse(manifest)
    with pytest.raises((OSError, ValueError)):
        qa.verify(vault, manifest)


def test_conflicting_target_and_incomplete_handoff(tmp_path):
    from scripts import family_holdouts as qa
    cases = pair()
    cases[1]["target_seconds"] = [120, 180]
    with pytest.raises(ValueError):
        qa.seal(cases, tmp_path / "data", tmp_path / "keys")
    cases = pair()
    scene = cases[0]["scenes"][0]
    cases[0]["scenes"].append(dict(scene, number=2, entry="Unrelated"))
    with pytest.raises(ValueError):
        qa.seal(cases, tmp_path / "data", tmp_path / "keys")


def test_require_the_original_seal_event(tmp_path):
    qa, vault, _, manifest = setup_pair(tmp_path)
    path = vault / "sealed.json"
    record = json.loads(path.read_bytes())
    del record["utc"]
    path.unlink()
    qa.write_private(path, qa.encode(record))
    with pytest.raises(ValueError):
        qa.verify(vault, manifest)


def test_no_git_or_shared_directory(tmp_path):
    from scripts import family_holdouts as qa
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(repo)
    for store, key in ((alias / "data", tmp_path / "keys"), (tmp_path / "data", repo / "keys"),
                       (repo.parent / "data", tmp_path / "data" / "keys")):
        with pytest.raises(ValueError):
            qa.seal(pair(), store, key)


def test_private_key_files_and_local_ledger(tmp_path):
    qa, vault, keys, manifest = setup_pair(tmp_path)
    assert len(list(keys.iterdir())) == 4
    assert all(p.stat().st_mode & 0o777 == 0o400 for p in keys.iterdir())
    assert set(json.loads((vault / "sealed.json").read_bytes())) == {"event", "utc", "manifest_sha256"}
    assert qa.verify(vault, manifest) == 2


def test_manifest_is_only_a_public_receipt():
    from scripts import family_holdouts as qa
    raw = qa.MANIFEST.read_bytes()
    assert len(qa.parse(raw)) == 2
    assert hashlib.sha256(raw).hexdigest() + "  manifest.json\n" == qa.MANIFEST.with_name("SHA256SUMS").read_text()
