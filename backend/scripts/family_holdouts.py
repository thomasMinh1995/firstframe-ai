"""Offline QA only. Verify the two sealed envelopes without a key or a model."""
import argparse
import hashlib
import json
import os
import re
import secrets
import stat
from datetime import UTC, datetime
from pathlib import Path

VERSION = "independent-v1"
METRIC = "v1.1"
MANIFEST = Path(__file__).resolve().parents[2] / "demo/evaluations/independent-family-films-v1/manifest.json"
ROLES = ("brief", "answer")


def require(condition):
    if not condition:
        raise ValueError("Invalid or unavailable QA seal")


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(case):
    brief = case["brief"]
    require(set(brief) == {"title", "idea", "constraints", "response_language"})
    require(brief["response_language"] == "vi" and text(brief["title"]) and text(brief["idea"]))
    rules = brief["constraints"]
    require(isinstance(rules, list) and rules and all(map(text, rules)))
    require(text(case["goal"]) and case["target_seconds"] in ([120, 180], [300, 420]))
    minutes = "–".join(str(t // 60) for t in case["target_seconds"]) + " phút"
    require(minutes in brief["idea"])
    require(isinstance(case["scenes"], list) and case["scenes"])
    refs = {"idea"} | {f"R{i + 1}" for i in range(len(rules))}
    for n, scene in enumerate(case["scenes"], 1):
        require(scene["number"] == n and all(text(scene[k]) for k in ("purpose", "entry", "variation", "exclusion")))
        if n > 1:
            require(scene["entry"] == case["scenes"][n - 2]["stop"]["state"])
        actions, stop = scene["ordered_actions"], scene["stop"]
        require(isinstance(actions, list) and actions and all(map(text, actions)))
        require(stop["kind"] in ("action", "dialogue") and all(text(stop[k]) for k in ("actor", "event", "state")))
        marks = {"entry", "stop", "variation", "exclusion"} | {f"action-{i+1}" for i in range(len(actions))}
        require(set(scene["sources"]) == marks)
        require(all(text(v) and set(v.split()) <= refs for v in scene["sources"].values()))


def outside_git(path):
    folder = path.resolve()
    require(not any(os.path.lexists(parent / ".git") for parent in (folder, *folder.parents)))
    return folder


def write_private(path, data):
    with path.open("xb") as f:
        os.fchmod(f.fileno(), 0o400)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def seal(cases, store, keys):
    """Called once by the QA author. Neither private input nor keys go into the checkout."""
    from cryptography.fernet import Fernet

    require(len(cases) == 2)
    for case in cases:
        validate(case)
    require(len({c["brief"]["idea"].strip().casefold() for c in cases}) == 2)
    require(cases[0]["target_seconds"] != cases[1]["target_seconds"])
    store, keys = outside_git(store), outside_git(keys)
    require(not store.is_relative_to(keys) and not keys.is_relative_to(store))
    vault, ring = store / VERSION, keys / VERSION
    for folder in (vault, ring):
        if os.path.lexists(folder):
            raise FileExistsError("Version already reserved")
    for folder in (vault, ring):
        folder.mkdir(mode=0o700, parents=True)
    cases = list(cases)
    secrets.SystemRandom().shuffle(cases)
    rows = []
    for case in cases:
        row = {"id": secrets.token_hex(16)}
        for role in ROLES:
            filename = row["id"] + "." + role
            payload = case["brief"] if role == "brief" else {
                "id": row["id"], "brief_sha256": row["brief_sha256"], "brief_version": VERSION,
                "metric_version": METRIC, "goal": case["goal"], "target_seconds": case["target_seconds"],
                "scenes": case["scenes"],
            }
            key = Fernet.generate_key()
            blob = Fernet(key).encrypt(encode(payload))
            write_private(ring / filename, key)
            write_private(vault / filename, blob)
            row[role + "_sha256"] = digest(blob)
        rows.append(row)
    manifest = encode({"version": VERSION, "metric_version": METRIC, "cases": rows})
    write_private(vault / "sealed.json", encode({
        "event": "sealed", "utc": datetime.now(UTC).isoformat(), "manifest_sha256": digest(manifest),
    }))
    verify(vault, manifest)
    return manifest


def parse(manifest):
    data = json.loads(manifest)
    require(encode(data) == manifest and set(data) == {"version", "metric_version", "cases"})
    require(data["version"] == VERSION and data["metric_version"] == METRIC)
    rows = data["cases"]
    require(isinstance(rows, list) and len(rows) == 2)
    for row in rows:
        require(set(row) == {"id", "brief_sha256", "answer_sha256"})
        require(re.fullmatch("[0-9a-f]{32}", row["id"]))
        for role in ROLES:
            require(re.fullmatch("[0-9a-f]{64}", row[role + "_sha256"]))
    require(len({r["id"] for r in rows}) == 2)
    require(len({r[k + "_sha256"] for r in rows for k in ROLES}) == 4)
    return rows


def read_private(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid())
    require(stat.S_IMODE(info.st_mode) == 0o400)
    return path.read_bytes()


def verify(vault, manifest):
    """Only accept the original sealed state. An opening event ends this check."""
    rows = parse(manifest)
    outside_git(vault)
    info = vault.lstat()
    require(vault.name == VERSION and stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid())
    require(stat.S_IMODE(info.st_mode) == 0o700)
    hashes = {r["id"] + "." + role: r[role + "_sha256"] for r in rows for role in ROLES}
    require({p.name for p in vault.iterdir()} == {"sealed.json", *hashes})
    event = json.loads(read_private(vault / "sealed.json"))
    require(set(event) == {"event", "utc", "manifest_sha256"})
    require(datetime.fromisoformat(event["utc"]).tzinfo == UTC)
    require(event["event"] == "sealed" and event["manifest_sha256"] == digest(manifest))
    for name, expected in hashes.items():
        require(digest(read_private(vault / name)) == expected)
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vault", type=Path)
    args = parser.parse_args()
    try:
        raw = MANIFEST.read_bytes()
        require(MANIFEST.with_name("SHA256SUMS").read_text() == digest(raw) + "  manifest.json\n")
        count = verify(args.vault, raw)
    except (ValueError, KeyError, TypeError, OSError):
        parser.exit(1, "QA seal unverified\n")
    print(f"{VERSION} · {count}/2 verified")
