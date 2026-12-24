"""Staging maintenance. A review entry never grants permission to delete."""
import argparse
import fcntl
import hashlib
import json
import os
import pwd
import re
import secrets
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

GIB = 1 << 30
SHA = re.compile("[0-9a-f]{40}")
IMAGE = re.compile("firstframe-staging-(frontend|backend):([0-9a-f]{40})")
IMAGE_ID = re.compile("sha256:[0-9a-f]{64}")
RELEASE = re.compile(r"release\.[a-zA-Z0-9]{6}")
PACKAGE = re.compile(r"\.firstframe-staging-[1-9][0-9]*-[1-9][0-9]*\.tar")


def docker(*args):
    return subprocess.check_output(
        ["docker", "--host=unix:///var/run/docker.sock", *args],
        env={"PATH": "/usr/bin:/bin:/usr/local/bin"}, text=True, stderr=subprocess.DEVNULL, timeout=15
    ).splitlines()


def disk(path):
    if not path.is_absolute() or path.resolve(strict=True) != path or not path.is_dir():
        raise ValueError
    fs = os.statvfs(path)
    used = fs.f_blocks - fs.f_bfree
    if not (0 <= fs.f_bavail <= fs.f_bfree <= fs.f_blocks and fs.f_frsize > 0
            and 0 <= fs.f_favail <= fs.f_files and fs.f_files > 0):
        raise ValueError
    percent = used * 100 // (used + fs.f_bavail)
    return path.stat().st_dev, percent, fs.f_bavail * fs.f_frsize, fs.f_files, fs.f_favail


def capacity(root, home, sizes, result):
    if sizes is not None and (len(sizes) != 3 or min(sizes) <= 0):
        raise ValueError
    required = max(4 * GIB, sum(sizes or ()) + GIB)
    result["required_bytes"] = required
    directory, = docker("info", "--format", "{{.DockerRootDir}}")
    system = disk(Path("/"))[0]
    if disk(root / "data")[0] == system:
        raise ValueError
    volumes = result["filesystems"] = {}
    for name, path in (("scp", home), ("releases", root / "releases"), ("docker", Path(directory))):
        dev, used, free, total, inodes = disk(path)
        if dev != system:
            raise ValueError
        volumes[name] = dict(used_percent=used, free_bytes=free, free_inodes=inodes, total_inodes=total)
        if used >= 90 or free < required or inodes * 100 < total * 5:
            result["blockers"].append(name + ": insufficient capacity")
    peak = max(info["used_percent"] for info in volumes.values())
    result["level"] = "critical" if peak >= 90 else "warning" if peak >= 80 else "normal"


def revision(folder, *, allow_empty=False):
    if not RELEASE.fullmatch(folder.name) or folder.is_symlink() or folder.is_mount():
        raise ValueError
    # Do not source the file: each release can contain credentials.
    fd = os.open(folder / "staging.env", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as config:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 65536:
            raise ValueError
        if allow_empty and info.st_size == 0:
            return None
        line, = [line for line in config if line.startswith(b"FIRSTFRAME_SHA=")]
        sha = line.rstrip(b"\r\n").split(b"=", 1)[1].decode("ascii")
        if not SHA.fullmatch(sha):
            raise ValueError
        return sha


def releases(root):
    pinned = {}
    for name in ("current", "previous"):
        folder = root / os.readlink(root / name)
        if folder.parent != root / "releases":
            raise ValueError
        pinned[name] = (folder, revision(folder))
    if pinned["current"][0] == pinned["previous"][0]:
        raise ValueError
    return pinned


def containers():
    ids, mounts, running = set(), set(), {}
    fmt = ('{{.Image}}|{{.State.Running}}|{{if .Config.Labels}}'
           '{{index .Config.Labels "com.docker.compose.project"}}|'
           '{{index .Config.Labels "com.docker.compose.service"}}{{else}}|{{end}}|{{json .Mounts}}')
    for cid in docker("container", "ls", "-aq", "--no-trunc"):
        line, = docker("container", "inspect", "--format", fmt, cid)
        image, active, project, service, raw = line.split("|", 4)
        if not IMAGE_ID.fullmatch(image) or active not in ("true", "false"):
            raise ValueError
        ids.add(image)
        bindings = json.loads(raw)
        if bindings is not None and not isinstance(bindings, list):
            raise ValueError
        for mount in bindings or []:
            if mount["Type"] == "bind":
                source = Path(mount["Source"])
                if not source.is_absolute():
                    raise ValueError
                mounts.add(source)
        if active == "true" and project == "firstframe-staging" and service in ("frontend", "backend"):
            if service in running:
                raise ValueError
            running[service] = image
    return ids, mounts, running


def entry(name, state, reason):
    return dict(name=name, state=state, reason=reason)


def images(pinned, incoming, ids, running, resources):
    current = pinned["current"][1]
    protected = {current, pinned["previous"][1]}
    verified = {}
    fmt = '{{.Id}} {{index .Config.Labels "org.opencontainers.image.revision"}}'
    for line in docker("image", "ls", "--no-trunc", "--format", "{{.Repository}}:{{.Tag}} {{.ID}}"):
        tag, image = line.split()
        match = IMAGE.fullmatch(tag)
        if not match:
            continue
        role, sha = match.groups()
        details, = docker("image", "inspect", "--format", fmt, tag)
        if not IMAGE_ID.fullmatch(image) or details != f"{image} {sha}":
            raise ValueError
        verified[role, sha] = image
        if sha in protected or sha == incoming:
            resources.append(entry(tag, "keep", "protected revision"))
        elif image in ids:
            resources.append(entry(tag, "keep", "container reference"))
        else:
            resources.append(entry(tag, "review", "unused tag; confirm release history"))
        resources[-1]["id"] = image
    for role in ("frontend", "backend"):
        if running[role] != verified[role, current] or any((role, sha) not in verified for sha in protected):
            raise ValueError


def known_layout(folder, prefix=""):
    allowed = {"staging.env", "compose.staging.yaml", "images.tar.gz", "deploy/staging/Caddyfile"}
    for path in folder.iterdir():
        if path.is_symlink() or path.is_mount():
            return False
        name = prefix + path.name
        if name in {"deploy", "deploy/staging"}:
            if not path.is_dir() or not known_layout(path, name + "/"):
                return False
        elif name not in allowed or not path.is_file() or path.stat().st_nlink != 1:
            return False
    return True


def files(root, home, pinned, incoming, mounts, resources):
    def mounted(path):
        return any(path == m or path in m.parents or m in path.parents for m in mounts)

    for path in sorted((root / "releases").iterdir()):
        if not RELEASE.fullmatch(path.name):
            continue
        if mounted(path):
            resources.append(entry(path.name, "keep", "bind mount"))
        elif any(path == target for target, _ in pinned.values()):
            resources.append(entry(path.name, "keep", "current or previous"))
        else:
            try:
                sha = revision(path)
                if not known_layout(path):
                    raise ValueError
            except (OSError, ValueError):
                resources.append(entry(path.name, "skip", "unverified release"))
                continue
            if sha == incoming or any(sha == rev for _, rev in pinned.values()):
                resources.append(entry(path.name, "keep", "protected revision"))
            else:
                resources.append(entry(path.name, "review", "confirm release history and contents"))
    for path in sorted(home.iterdir()):
        if not PACKAGE.fullmatch(path.name):
            continue
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != home.stat().st_uid:
            resources.append(entry(path.name, "skip", "unsafe file"))
        elif mounted(path):
            resources.append(entry(path.name, "keep", "bind mount"))
        elif time.time() - info.st_mtime < 86400:
            resources.append(entry(path.name, "keep", "recent"))
        else:
            resources.append(entry(path.name, "review", "older package; confirm inactive upload"))


def inventory(root, home, incoming, sizes):
    result = dict(mode="dry-run", upload="blocked", resources=[], blockers=[])
    phase = "filesystem layout or bundle sizes"
    try:
        capacity(root, home, sizes, result)
        phase = "release pointers or revision"
        if not SHA.fullmatch(incoming):
            raise ValueError
        pinned = releases(root)
        result["protected"] = {name: rev for name, (_, rev) in pinned.items()}
        result["protected"]["incoming"] = incoming
        phase = "container or image evidence"
        ids, mounts, running = containers()
        resources = []
        images(pinned, incoming, ids, running, resources)
        phase = "file inventory"
        files(root, home, pinned, incoming, mounts, resources)
        if pinned != releases(root):
            raise ValueError
        result["resources"] = resources
        if not result["blockers"]:
            result["upload"] = "ready"
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError, subprocess.SubprocessError):
        result["blockers"].append("unverified " + phase)
    return result


@contextmanager
def locked(control, wait=0):
    info = control.lstat()
    for folder in (control.parent, control.parent / "releases"):
        s = folder.lstat()
        if s.st_uid != os.geteuid() or not stat.S_ISDIR(s.st_mode) or s.st_mode & 0o022:
            raise ValueError
    if (control.resolve(strict=True) != control or info.st_uid != os.geteuid()
            or not stat.S_ISDIR(info.st_mode) or info.st_mode & 0o077):
        raise ValueError
    fd = os.open(control, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        for second in range(wait + 1):
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if second == wait:
                    raise
                time.sleep(1)
        yield fd
    finally:
        os.close(fd)


def read_private(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_nlink != 1 or info.st_mode & 0o022):
        raise ValueError
    return path.read_text().strip()


def save(control, ledger):
    with tempfile.NamedTemporaryFile(mode="w", dir=control, delete=False) as out:
        json.dump(ledger, out)
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, control / "ledger.json")


def fingerprint(path, uid):
    # The ledger writer records every inode at close, including the directory itself.
    package = PACKAGE.fullmatch(path.name)
    if not package and (not RELEASE.fullmatch(path.name) or not known_layout(path)):
        raise ValueError
    files = {}
    for p in [path] if package else [path, *path.rglob("*")]:
        s = p.lstat()
        if (s.st_uid != uid or not (stat.S_ISREG(s.st_mode) and s.st_nlink == 1
                                    or not package and stat.S_ISDIR(s.st_mode))):
            raise ValueError
        files[str(p.relative_to(path))] = [s.st_dev, s.st_ino, s.st_uid, s.st_size, s.st_mtime_ns]
    return files


def busy(path, files):
    # is_mount() alone misses same-device bind mounts.
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        mount = Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), line.split()[4]))
        if mount == path or path in mount.parents:
            return True
    ids = {(s[0], s[1]) for s in files.values()}
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            handles = [proc / "cwd", *(proc / "fd").iterdir()]
        except FileNotFoundError:
            continue
        for handle in handles:
            try:
                s = handle.stat()
            except FileNotFoundError:
                continue
            if (s.st_dev, s.st_ino) in ids:
                return True
    return False


def require_apply(control):
    if read_private(control / "mode") != "apply":
        raise ValueError


def retire(path, uid, record, control, ledger):
    files = record["files"]
    held = control / path.name
    if fingerprint(path, uid) != files or busy(path, files) or held.is_symlink() or held.exists():
        return False
    # Quarantine first so a replacement at the original name can never be unlinked.
    parent = os.open(path.parent, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        require_apply(control)
        os.rename(path.name, held, src_dir_fd=parent)
    finally:
        os.close(parent)
    if fingerprint(held, uid) != files or busy(held, files):
        raise ValueError
    record["status"] = "retired"
    save(control, ledger)
    require_apply(control)
    if held.is_dir():
        shutil.rmtree(held)
    else:
        held.unlink()
    return True


def matching_images(record, rows):
    for role in ("frontend", "backend"):
        tag = f"firstframe-staging-{role}:" + record["sha"]
        if tag not in record["images"] or rows.get(tag, {}).get("id") != record["images"][tag]:
            return False
    return True


def build_groups(items):
    groups = {}
    for name, item in items.items():
        if RELEASE.fullmatch(name) and SHA.fullmatch(item["sha"]):
            groups.setdefault(item["sha"], {})[name] = item
    return groups


def build_tags(sha):
    return [f"firstframe-staging-{role}:{sha}" for role in ("frontend", "backend")]


def image_evidence(image, sha, expected_tags):
    """Inspect only a recorded ID. A named image can have its own repository digest."""
    fmt = ('{{.Id}}|{{index .Config.Labels "org.opencontainers.image.revision"}}|'
           '{{json .RepoTags}}|{{json .RepoDigests}}|{{.Size}}')
    line, = docker("image", "inspect", "--format", fmt, image)
    actual, revision_label, tags, digests, size = line.split("|")
    if actual != image or revision_label != sha:
        return "wrong image or revision", 0
    tags, digests = json.loads(tags), json.loads(digests)
    if not isinstance(tags, list) or not isinstance(digests, list) or int(size) < 0:
        raise ValueError
    repos = {t.split(":")[0] for t in expected_tags}
    if (sorted(tags) != sorted(expected_tags) or len(digests) > len(repos)
            or any(d.partition("@")[0] not in repos or not IMAGE_ID.fullmatch(d.partition("@")[2])
                   for d in digests)):
        return "tag or digest alias", 0
    return None, int(size)


def build_evidence(root, sha, group, rows, sizes, done=(), gone=()):
    """Return a fixed, log-safe reason whenever the complete chain cannot be verified."""
    tags = build_tags(sha)
    try:
        stamps, hold = [], None
        ids, mounts, _ = containers()
        for name, item in group.items():
            order, end = item.get("order"), item["ended"]
            if (type(order) is not int or order < 1 or type(end) is not int or not 0 <= end <= time.time()
                    or item["status"] not in ("success", "retired") or item.get("incomplete")
                    or set(item["images"]) != set(tags) or not all(IMAGE_ID.fullmatch(i) for i in item["images"].values())
                    or not {".", "staging.env"} <= item["files"].keys()
                    or any(not isinstance(s, list) or len(s) != 5 or s[2] != os.geteuid()
                           or any(type(n) is not int or n < 0 for n in s) for s in item["files"].values())):
                return "unverified build history"
            stamps.append((order, end, name))
            path = root / "releases" / name
            if any(m == path or m in path.parents or path in m.parents for m in mounts):
                hold = "mount reference"
            if item["status"] == "retired":
                if path.exists() or path.is_symlink():
                    return "retired path present"
            elif (rows.get(name, {}).get("reason") == "bind mount" or revision(path) != sha
                  or fingerprint(path, os.geteuid()) != item["files"] or busy(path, item["files"])):
                hold = "mount, open or changed release"
        stamps.sort()
        if any(a[0] == b[0] or a[1] > b[1] for a, b in zip(stamps, stamps[1:])):
            return "ambiguous build history"
        owner = group[stamps[-1][2]]
        if any(t in rows if t in done else rows.get(t, {}).get("id") != owner["images"][t] for t in tags):
            return "unknown owner of current tag"
        for item in group.values():
            for image in item["images"].values():
                if image in ids:
                    hold = "container reference"
                if image in sizes or image in gone:
                    continue
                expected = [t for t in tags if t not in done and owner["images"][t] == image]
                if not expected and image in owner["images"].values():
                    continue  # Removed by a verified tag operation. Keep the original record.
                problem, sizes[image] = image_evidence(image, sha, expected)
                if problem:
                    return problem
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError, subprocess.SubprocessError):
        return "unverified release or Docker evidence"
    return hold


def describe_builds(root, items, report):
    # Only annotate a completed inventory. Never feed these rows to release/tag selection.
    rows = {r["name"]: r for r in report["resources"]}
    for sha, group in build_groups(items).items():
        if len(group) == 1:
            item, = group.values()
            if item["status"] != "success" or (isinstance(item.get("images"), dict) and matching_images(item, rows)):
                continue
        protected = sha in report["protected"].values() or any(
            rows.get(t, {}).get("reason") == "retained successful release" for t in build_tags(sha))
        sizes = {}
        problem = build_evidence(root, sha, group, rows, sizes)
        for name, item in group.items():
            for tag in build_tags(sha):
                recorded = [i["images"].get(tag) for i in group.values() if isinstance(i.get("images"), dict)]
                image = item["images"].get(tag) if isinstance(item.get("images"), dict) else None
                live = rows.get(tag, {}).get("id")
                if not isinstance(image, str) or not IMAGE_ID.fullmatch(image):
                    image = None
                kind = "shared ID" if recorded.count(image) > 1 else "owner" if image == live else "superseded ID"
                state = "keep" if protected else "skip" if problem else "review"
                reason = ("protected " if protected else "") + (problem or kind)
                role = IMAGE.fullmatch(tag)[1]
                row = entry(name + "/" + role, state, "same SHA " + reason)
                order, end = item.get("order"), item.get("ended")
                status = item.get("status")
                row.update(tag=tag, id=image, live_id=live, order=order if type(order) is int else None,
                           ended=end if type(end) is int else None, role=role,
                           status=status if status in ("success", "retired", "failed") else "unknown",
                           size_bytes=sizes.get(image))
                report["resources"].append(row)


def retention_rows(root, items, pins, report, retained=None):
    """Keep three distinct, recoverable revisions regardless of free space."""
    rows = {row["name"]: row for row in report["resources"]}
    pinned = {path.name: sha for path, sha in pins.values()}

    def verified(name, sha):
        path = root / "releases" / name
        item = items[name]
        try:
            return (item["status"] == "success" and not item.get("incomplete")
                    and type(item["ended"]) is int and 0 <= item["ended"] <= time.time()
                    and item["sha"] == sha and revision(path) == sha
                    and matching_images(item, rows)
                    and fingerprint(path, os.geteuid()) == item["files"])
        except (OSError, ValueError):
            return False

    # Inventory verifies both live pins even when bootstrapping an older ledger.
    kept = {sha for name, sha in pinned.items() if name not in items or verified(name, sha)}
    if retained is not None:
        retained.update({name: sha for name, sha in pinned.items() if name in items and verified(name, sha)})
    history = [((v.get("order", 0), v["ended"]), name) for name, v in items.items()
               if RELEASE.fullmatch(name) and name not in pinned and v["status"] == "success"]
    cutoff = None
    for stamp, name in sorted(history, reverse=True):
        if len(kept) >= 3 and stamp != cutoff:
            break
        sha = items[name]["sha"]
        if sha in kept and stamp != cutoff:
            continue
        if not verified(name, sha):
            if name in rows and rows[name]["state"] == "review":
                rows[name].update(state="skip", reason="unverified backup")
            continue
        kept.add(sha)
        if retained is not None:
            retained[name] = sha
        cutoff = stamp  # Keep all successes tied at the boundary in older ledgers.
        for key in (name, f"firstframe-staging-frontend:{sha}", f"firstframe-staging-backend:{sha}"):
            if rows[key]["state"] == "review":
                rows[key].update(state="keep", reason="retained successful release")
    return rows


def eligible(path, record, rows, *, tag_owner=None):
    row = rows[path.name]
    age = time.time() - record["ended"]
    if age < 0 or not isinstance(record["ended"], int):
        return False
    if PACKAGE.fullmatch(path.name):
        return ((record["status"] == "closed" and (row["state"] == "review" or row["reason"] == "recent"))
                or (record["status"] == "abandoned" and row["state"] == "review" and age >= 86400))
    if row["state"] != "review" or revision(path) != record["sha"]:
        return False
    if not matching_images(record if tag_owner is None else tag_owner, rows):
        return False
    return ((record["status"] == "success" or (record["status"] == "failed" and age >= 86400))
            and ("images.tar.gz" not in record["files"]
                 or time.time() - (path / "images.tar.gz").stat().st_mtime >= 86400))


class HoldRebuild(Exception):
    """Only fixed, non-sensitive reasons may appear in the inventory."""


def rebuild_groups(ledger):
    groups = build_groups(ledger["items"])
    # Identical pairs still follow the existing retention and tag path.
    repeated = {}
    for sha, group in groups.items():
        first = next(iter(group.values()))
        if any(r.get("images") != first.get("images") for r in group.values()):
            repeated[sha] = group
    for sha, debt in ledger.get("rebuilds", {}).items():
        if not SHA.fullmatch(sha):
            raise ValueError
        repeated[sha] = debt["records"]
    return repeated


def superseded(group):
    # Candidate IDs come exclusively from this chain, never from a dangling image scan.
    owner = max(group.values(), key=lambda r: r["order"])
    ids = {image for r in group.values() for image in r["images"].values()}
    return sorted(ids.difference(owner["images"].values()))


def verified_absences(group, rows, debt, tags, done):
    try:
        candidates = superseded(group)
        gone = debt.get("removed_ids", [])[:]
        intent = debt.get("id_intent")
        if (not all(IMAGE_ID.fullmatch(i) for i in candidates)
                or gone != candidates[:len(gone)]
                or (intent is not None and [intent] != candidates[len(gone):len(gone)+1])
                or ((gone or intent) and (debt.get("done") != tags or debt.get("intent")))):
            raise HoldRebuild("invalid ID progress")
        # Inspect failure alone cannot distinguish a missing image from engine failure.
        # Demand a successful full-ID listing including all live Staging tags.
        present = set(docker("image", "ls", "-a", "--no-trunc", "--quiet"))
        known = {r["id"] for name, r in rows.items() if IMAGE.fullmatch(name)}
        if (not known or not known <= present or not all(IMAGE_ID.fullmatch(i) for i in present)
                or present.intersection(gone)):
            raise HoldRebuild("inconsistent image listing")
        if intent and intent not in present:
            gone.append(intent)
        if not set(candidates[len(gone):]) <= present:
            raise HoldRebuild("ID missing without recorded intent")
        owner = max(group.values(), key=lambda r: r["order"])["images"]
        untagged = set(owner.values()).difference(owner[t] for t in tags if t not in done)
        if present.intersection(untagged):
            raise HoldRebuild("former tag owner still present")
        return gone
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError, subprocess.SubprocessError):
        raise HoldRebuild("unverified ID history or Docker listing") from None


def verify_rebuild(root, ledger, sha, group, pins, refresh):
    retained = {}
    report, rows = refresh(retained)
    tags = build_tags(sha)
    debt = ledger.get("rebuilds", {}).get(sha)
    done, intent = (debt["done"][:], debt.get("intent")) if debt is not None else ([], None)
    if (len(group) < 2 or any(not RELEASE.fullmatch(k) or r["sha"] != sha for k, r in group.items())
            or done != tags[:len(done)] or (intent is not None and [intent] != tags[len(done):len(done)+1])
            or (debt is not None and any(r["status"] != "retired" for r in group.values()))):
        raise HoldRebuild("unverified records")
    if intent and intent not in rows:
        done.append(intent)  # Resume only after a successful scan proves this name absent.
    if (sha in report["protected"].values() or sha in retained.values()
            or len(set(retained.values())) < 3 or any(p.name not in retained for p, _ in pins.values())):
        raise HoldRebuild("protected or insufficient backups")
    gone = verified_absences(group, rows, debt or {}, tags, done)
    reason = build_evidence(root, sha, group, rows, {}, done, gone)
    if reason:
        raise HoldRebuild(reason)
    last = max(group.values(), key=lambda r: r["order"])
    backups = (ledger["items"][k] for k in retained)
    if any(type(r.get("order")) is not int or r["order"] <= last["order"] or r["ended"] < last["ended"]
           for r in backups):
        raise HoldRebuild("backup order not proven")
    ids = {i for r in group.values() for i in r["images"].values()}
    others = [r for k, r in ledger["items"].items() if debt is not None or k not in group]
    for key, other in ledger.get("rebuilds", {}).items():
        if key != sha:
            others.extend(other["records"].values())
    if any(r.get("sha") == sha or ids.intersection(r.get("images", {}).values()) for r in others):
        raise HoldRebuild("another ledger owner")
    for path in (root / "releases").iterdir():
        if RELEASE.fullmatch(path.name) and path.name not in group and revision(path, allow_empty=True) == sha:
            raise HoldRebuild("other release reference")
    for name, item in group.items():
        if item["status"] != "retired" and (name not in rows or not eligible(
                root / "releases" / name, item, rows, tag_owner=last)):
            raise HoldRebuild("release not eligible")
    if any(rows[t]["state"] != "review" for t in tags if t not in done):
        raise HoldRebuild("referenced tag")
    return rows, done, gone


def remove_superseded(control, ledger, sha, group, check, armed, result):
    debt = ledger["rebuilds"][sha]
    candidates = superseded(group)
    for image in candidates[len(debt.get("removed_ids", [])):]:
        _, _, gone = check()
        if image not in gone:
            armed()
            debt["id_intent"] = image
            save(control, ledger)
            _, _, gone = check()
            if image in gone or image in containers()[0] or image_evidence(image, sha, [])[0]:
                raise HoldRebuild("image or reference changed")
            armed()
            docker("image", "rm", "--no-prune", image)
            _, _, gone = check()
            if image not in gone:
                raise HoldRebuild("ID removal unconfirmed")
            result["removed"].append(image)
        armed()
        debt["removed_ids"] = gone
        del debt["id_intent"]
        save(control, ledger)
    _, _, gone = check()
    if gone != candidates:
        raise HoldRebuild("ID verification pending")
    armed()
    del ledger["rebuilds"][sha]
    save(control, ledger)


def retire_rebuild(root, control, ledger, sha, group, pins, refresh, result, preview, fd):
    def check():
        return verify_rebuild(root, ledger, sha, group, pins, refresh)

    def armed():
        if not os.path.samestat(os.fstat(fd), control.lstat()) or releases(root) != pins:
            raise ValueError
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        saved = json.loads(read_private(control / "ledger.json"))
        if (ledger["active"] is not False or saved["active"] is not False
                or saved.get("rebuilds") != ledger.get("rebuilds")
                or any(saved["items"].get(name) != r for name, r in ledger["items"].items()
                       if RELEASE.fullmatch(name) and r["status"] == "success")):
            raise ValueError
        require_apply(control)

    rows, done, gone = check()
    folders = [name for name, r in group.items() if r["status"] != "retired"]
    tags = build_tags(sha)
    if preview is not None:
        for name in folders + tags[len(done):]:
            rows[name].update(state="candidate", reason="verified expired rebuild, releases before tags")
        for image in superseded(group)[len(gone):]:
            result.setdefault("notes", []).append(entry(image, "candidate", "verified obsolete ID after final tag"))
        return

    for name in folders:
        check()
        armed()
        if not retire(root / "releases" / name, os.geteuid(), group[name], control, ledger):
            raise HoldRebuild("release changed")
        result["removed"].append(name)

    # Move the whole chain out of legacy tag handling before the first untag.
    if sha not in ledger.get("rebuilds", {}):
        check()
        armed()
        ledger.setdefault("rebuilds", {})[sha] = dict(records=group, done=[])
        for name in group:
            del ledger["items"][name]
        save(control, ledger)
    debt = ledger["rebuilds"][sha]
    owner = max(group.values(), key=lambda r: r["order"])
    for tag in tags[len(debt["done"]):]:
        rows, done, _ = check()
        if tag not in done:
            armed()
            debt["intent"] = tag
            save(control, ledger)
            rows, _, _ = check()
            fmt = '{{.Id}} {{index .Config.Labels "org.opencontainers.image.revision"}}'
            image = owner["images"][tag]
            if (rows.get(tag, {}).get("id") != image or image in containers()[0]
                    or docker("image", "inspect", "--format", fmt, tag) != [image + " " + sha]):
                raise HoldRebuild("changed tag or container")
            armed()
            docker("image", "rm", "--no-prune", tag)
            result["removed"].append(tag)
            _, done, _ = check()
            if tag not in done:
                raise HoldRebuild("tag removal unconfirmed")
        armed()
        debt["done"] = done
        del debt["intent"]
        save(control, ledger)
    remove_superseded(control, ledger, sha, group, check, armed, result)


def sweep(root, home, control, ledger, scan, result, *, fd, preview=None):
    items = ledger["items"]
    if not isinstance(items, dict) or any(PACKAGE.fullmatch(p.name) or RELEASE.fullmatch(p.name)
                                          for p in control.iterdir()):
        raise ValueError  # A quarantined object needs inspection after an interrupted move.
    releases_dir = root / "releases"
    pins = releases(root)
    repeated = rebuild_groups(ledger)

    def refresh(retained=None):
        report = scan() if preview is None else preview
        if not report["resources"] or releases(root) != pins:
            raise ValueError
        return report, retention_rows(root, items, pins, report, retained)

    def drop_images():
        # A preview leaves folders in place. Simulate their retirement only for this report.
        planned = {r["name"] for r in (preview or {}).get("resources", ()) if r["state"] == "candidate"}
        for name, item in list(items.items()):
            if (not RELEASE.fullmatch(name) or (item["status"] != "retired" and name not in planned)
                    or (control / name).exists() or item["sha"] in repeated):
                continue
            sha = item["sha"]
            for role in ("frontend", "backend"):
                tag = f"firstframe-staging-{role}:{sha}"
                if not IMAGE.fullmatch(tag) or tag not in item["images"]:
                    continue
                if any(revision(p, allow_empty=True) == sha
                       for p in releases_dir.iterdir() if RELEASE.fullmatch(p.name) and p.name not in planned):
                    continue
                _, rows = refresh()
                row = rows.get(tag)
                if not row or row["id"] != item["images"][tag]:
                    if preview is None and not row and tag in result["removed"]:
                        del item["images"][tag]
                    else:
                        result.setdefault("notes", []).append(entry(tag, "skip", "unverified retired tag"))
                elif preview is not None:
                    if row["state"] == "review":
                        row.update(state="candidate", reason="only after last matching release and container are gone")
                elif row["state"] == "review":
                    fmt = '{{.Id}} {{index .Config.Labels "org.opencontainers.image.revision"}}'
                    expected = row["id"] + " " + sha
                    if (row["id"] in containers()[0]
                            or docker("image", "inspect", "--format", fmt, tag) != [expected]):
                        continue
                    require_apply(control)
                    docker("image", "rm", "--no-prune", tag)
                    result["removed"].append(tag)
                    del item["images"][tag]
            if preview is None and not item["images"]:
                del items[name]

    for group in ("uploads", "failed", "expired"):
        for name, item in list(items.items()):
            package = PACKAGE.fullmatch(name)
            if (not (package or RELEASE.fullmatch(name)) or item["status"] == "retired"
                    or (not package and item["sha"] in repeated)):
                continue
            tier = "uploads" if package else "failed" if item["status"] == "failed" else "expired"
            if group != tier:
                continue
            report, rows = refresh()
            path = (home if package else releases_dir) / name
            uid = home.stat().st_uid if package else os.geteuid()
            if item.get("incomplete"):
                if (item["status"] != "failed" or item["sha"] in report["protected"].values()
                        or time.time() - item["ended"] < 86400 or rows.get(name, {}).get("state") not in ("review", "skip")):
                    continue
            elif name not in rows or not eligible(path, item, rows):
                continue
            if preview is not None:
                if fingerprint(path, uid) == item["files"] and not busy(path, item["files"]):
                    rows[name].update(state="candidate", reason="verified " + group)
                else:
                    rows[name].update(state="skip", reason="busy or changed")
            elif retire(path, uid, item, control, ledger):
                result["removed"].append(name)
                if package:
                    del items[name]
        if group == "failed" and preview is None:
            drop_images()
        report, _ = refresh()
        result["samples"][group] = report["filesystems"]
    # Measure the final reserve after dropping expired tags. Backups are never a deletion tier.
    drop_images()
    for sha, records in repeated.items():
        try:
            retire_rebuild(root, control, ledger, sha, records, pins, refresh, result, preview, fd)
        except HoldRebuild as hold:
            result.setdefault("notes", []).append(entry("rebuild/" + sha, "skip", "same SHA " + str(hold)))
    report, _ = refresh()
    result["samples"]["reserve"] = report["filesystems"]
    result.update(upload=report["upload"], blockers=report["blockers"], cleanup="success")


def maintain(root, home, incoming, sizes, apply=False):
    def scan():
        return inventory(root, home, incoming, sizes)

    if not apply:
        return scan()
    result = dict(mode="apply", cleanup="failed", upload="blocked", removed=[], samples={})
    control = root / "maintenance"
    try:
        with locked(control) as fd:
            require_apply(control)
            ledger = json.loads(read_private(control / "ledger.json"))
            if ledger["active"] is not False:
                result["cleanup"] = "deferred"
                return result
            result["before"] = scan()["filesystems"]
            sweep(root, home, control, ledger, scan, result, fd=fd)
            ledger["last"] = dict(at=int(time.time()), removed=result["removed"])
            save(control, ledger)
    except BlockingIOError:
        result["cleanup"] = "deferred"
    except (OSError, ValueError, ArithmeticError, TypeError, KeyError, IndexError, AttributeError,
            RuntimeError, subprocess.SubprocessError):
        result.update(cleanup="failed", upload="blocked")
    return result


def deployment_check(scan, phase):
    report = scan()
    if not report["resources"]:
        raise ValueError
    print(phase, json.dumps({k: report[k] for k in ("filesystems", "protected", "required_bytes", "blockers")}))
    if report["level"] != "normal":
        print("::warning::Staging disk usage at least 80%")
    return report


def record_release(items, folder, sha, report, status):
    order = 1 + max((v.get("order", 0) for v in items.values()), default=0)
    items[folder.name] = dict(status=status, sha=sha, ended=int(time.time()), order=order,
                              files=fingerprint(folder, os.geteuid()),
                              images={r["name"]: r["id"] for r in report["resources"]
                                      if r["name"].endswith(":" + sha)})


def close_upload(control, home, ledger, abandoned):
    active = ledger["active"]
    run, attempt, _ = active["token"].split(".")
    package = home / f".firstframe-staging-{run}-{attempt}.tar"
    if (not PACKAGE.fullmatch(package.name) or active["uid"] != home.stat().st_uid
            or active["phase"] not in ("upload", "served", "restored")):
        raise ValueError
    held = control / package.name
    if held.exists():
        abandoned = abandoned or active["phase"] == "upload"
        if fingerprint(held, active["uid"]) != active["files"] or busy(held, active["files"]):
            raise ValueError
        if active["phase"] != "served" or abandoned:
            os.link(held, package)
        held.unlink()
    if (active["phase"] != "served" or abandoned) and (package.exists() or package.is_symlink()):
        files = fingerprint(package, active["uid"])
        if busy(package, files):
            raise ValueError
        ledger["items"][package.name] = dict(files=files, ended=int(time.time()),
                                             status="abandoned" if abandoned else "closed")
    ledger["active"] = False
    save(control, ledger)


def install_bundle(root, package, control, ledger, sha, scan, fd):
    active = ledger["active"]
    held = control / package.name
    source = sys.stdin.read()
    if not source.endswith("\n# End of complete installer\n") or held.exists() or held.is_symlink():
        raise ValueError
    files = active["files"] = fingerprint(package, active["uid"])
    if busy(package, files):
        raise ValueError
    save(control, ledger)
    package.rename(held)
    if fingerprint(held, active["uid"]) != files or busy(held, files):
        raise ValueError
    with held.open("rb") as bundle:
        digest = hashlib.file_digest(bundle, "sha256")
    if digest.hexdigest() != active["digest"] or releases(root)["current"][1] != active["before"]:
        raise ValueError
    release = root / "releases" / ("release." + secrets.token_hex(3))
    release.mkdir(mode=0o700)
    (release / "staging.env").touch(mode=0o600)  # Recognizable even if extraction stops before metadata.
    active.update(phase="install", release=release.name)
    save(control, ledger)
    child = subprocess.run(["bash", "-s", "--", str(held), str(release), sha], input=source,
                           text=True, capture_output=True, pass_fds=(fd,))
    rc = child.returncode
    output = child.stdout.splitlines()
    rollback = "none"
    if rc and "switching" in output:
        rollback = "success" if output[-1] == "rollback=success" else "failed"
    try:
        report = deployment_check(scan, "probe")
        if rollback == "failed" or report["protected"]["current"] != (active["before"] if rc else sha):
            raise ValueError
        if rc:
            rows = {r["name"]: r for r in report["resources"]}
            for path, rev in releases(root).values():
                if rev in (sha, active["before"]):
                    record = ledger["items"][path.name]
                    if (record["status"] != "success" or record["sha"] != rev or not matching_images(record, rows)
                            or fingerprint(path, os.geteuid()) != record["files"]):
                        raise ValueError
        if not rc and (output[-1:] != ["probe=200/200/401"] or releases(root)["current"][0] != release):
            raise ValueError
        record_release(ledger["items"], release, sha, report, "failed" if rc else "success")
        if rc and "switching" not in output:
            ledger["items"][release.name].update(incomplete=True, images={})
        active["phase"] = "restored" if rc else "served"
        save(control, ledger)
    except (ValueError, OSError, KeyError):
        print("rollback=" + ("failed" if rollback == "failed" else "unverified"), "install_rc=" + str(rc))
        print("::warning::Release or rollback image pair unverified. Preserve the reservation.")
        return rc or 1
    print("rollback=" + rollback, "install_rc=" + str(rc))
    if not rc:
        print("probe=200/200/401")
        print("Deployed", sha)
    return rc


def deploy(root, home, sha, sizes, args):
    control = root / "maintenance"
    try:
        action, run, attempt, digest, *completed = args
        package = home / f".firstframe-staging-{run}-{attempt}.tar"
        if not PACKAGE.fullmatch(package.name) or not SHA.fullmatch(sha) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError
        token = f"{run}.{attempt}.{sha}"
        uid = home.stat().st_uid
        def scan():
            return inventory(root, home, sha, sizes)
        with locked(control, wait=20) as fd:
            ledger_path = control / "ledger.json"
            ledger = json.loads(read_private(ledger_path)) if ledger_path.exists() else dict(active=False, items={})
            active = ledger["active"]
            if action == "prepare":
                if active is not False:
                    if active["token"] not in completed or active["token"] == token:
                        raise ValueError
                    close_upload(control, home, ledger, True)
                if package.exists() or package.is_symlink():
                    raise ValueError
            elif active["token"] != token or active["digest"] != digest or active["uid"] != uid:
                raise ValueError
            elif action == "install" and active["phase"] == "upload":
                return install_bundle(root, package, control, ledger, sha, scan, fd)
            elif action == "finish":
                if active["phase"] == "served":
                    # systemd has no SSH session. Bind its SCP inventory to this deployment.
                    ledger["timer"] = dict(sha=sha, uid=uid, home=str(home),
                                           tool=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
                close_upload(control, home, ledger, False)
            else:
                raise ValueError
            report = deployment_check(scan, "before")
            if not ledger_path.exists():
                for folder, rev in reversed(releases(root).values()):  # previous, then current
                    record_release(ledger["items"], folder, rev, report, "success")
            mode = read_private(control / "mode") if (control / "mode").exists() else "dry-run"
            if mode not in ("apply", "dry-run", "off"):
                raise ValueError
            result = dict(removed=[], samples={})
            if mode == "apply":
                sweep(root, home, control, ledger, scan, result, fd=fd)
                save(control, ledger)
                report = deployment_check(scan, "after")
            retention_rows(root, ledger["items"], releases(root), report)
            describe_builds(root, ledger["items"], report)
            report["resources"].extend(result.get("notes", []))
            if any(r["reason"].startswith("same SHA protected") for r in report["resources"]):
                print("::warning::Repeated or unresolved build of a protected revision. Check image IDs.")
            print("cleanup=" + result.get("cleanup", mode), "mode=" + mode, "removed=", result["removed"])
            if action == "finish" and report["level"] == "critical":
                print("::error::Staging disk still at or above 90%. Review retained resources.")
            for row in report["resources"]:
                print(row["state"], row["name"], row["reason"])
            if action == "prepare":
                if report["upload"] != "ready":
                    print("::error::deploy=blocked insufficient capacity")
                    return 1
                ledger["active"] = dict(token=token, digest=digest, uid=uid, phase="upload",
                                        before=report["protected"]["current"])
                save(control, ledger)
            return 0
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError, subprocess.SubprocessError):
        print("::warning::Staging state unverified. Inspect maintenance ledger and live releases.")
        return 1


def schedule_window(now):
    local = datetime.fromtimestamp(now, ZoneInfo("Asia/Ho_Chi_Minh"))
    daily = local.replace(hour=3, minute=0, second=0, microsecond=0)
    if daily > local:
        daily -= timedelta(days=1)
    start = int(daily.timestamp())
    return start, start + (now - start) // 21600 * 21600


def pending(control, ledger, now, pins=None):
    if ledger.get("rebuilds"):
        return True
    if any(PACKAGE.fullmatch(p.name) or RELEASE.fullmatch(p.name) for p in control.iterdir()):
        return True
    if pins:
        # A deploy may have served a fourth release but failed its final sweep.
        retained = {path.name for path, _ in pins.values()}
        retained.update(name for name, item in ledger["items"].items()
                        if RELEASE.fullmatch(name) and item["status"] == "success")
        if len(retained) > 3:
            return True
    return any(item["status"] in ("retired", "closed")
               or (item["status"] in ("abandoned", "failed") and now - item["ended"] >= 86400)
               for item in ledger["items"].values())


def timer_home(binding, current):
    uid = binding["uid"]
    if (type(uid) is not int or uid <= 0 or binding["sha"] != current
            or binding["tool"] != hashlib.sha256(Path(__file__).read_bytes()).hexdigest()):
        raise ValueError
    home = Path(pwd.getpwuid(uid).pw_dir)
    if (str(home) != binding["home"] or home.resolve(strict=True) != home
            or not home.is_dir() or home.stat().st_uid != uid):
        raise ValueError
    return home


def cycle(root, home, sha, request, *, timer=False):
    """Check the serving VM independently of an incoming deployment."""
    control = root / "maintenance"
    now = int(time.time())
    result = dict(status="failed", depth="none", workflow=sha, request=request, at=now, removed=[])
    try:
        if timer:
            if request not in ("scheduled", "dry-run"):
                raise ValueError
        elif not SHA.fullmatch(sha) or request not in ("scheduled", "dry-run", "apply"):
            raise ValueError
        scheduled = request == "scheduled"
        with locked(control) as fd:
            ledger = json.loads(read_private(control / "ledger.json"))
            if ledger["active"] is not False:
                result.update(status="deferred")
                return result
            mode = read_private(control / "mode") if (control / "mode").exists() else "dry-run"
            if mode not in ("dry-run", "off", "apply"):
                raise ValueError
            result["mode"] = mode
            if timer and mode == "off":
                result.update(status="off")
                return result
            if request == "apply" and mode != "apply":
                result.update(status="denied")
                return result
            pins = releases(root)
            current = result["current"] = pins["current"][1]
            result["previous"] = pins["previous"][1]
            if timer:
                home = timer_home(ledger["timer"], current)
            daily, slot = schedule_window(now)
            last = ledger.get("schedule", {})
            full, tick = last.get("full", 0), last.get("slot", 0)
            if not (0 <= full <= now and 0 <= tick <= slot):
                raise ValueError
            if timer and scheduled and tick == slot:
                result.update(status="duplicate")
                return result
            result.update(last_full=full, depth="quick", blockers=[])
            capacity(root, home, None, result)
            result["before"] = result.pop("filesystems")
            # A missing slot includes busy deploys and failures before IAP connected.
            deep = (not scheduled or full < daily or tick < slot - 21600 or result["blockers"]
                    or result["level"] != "normal" or pending(control, ledger, now, pins if timer else None))

            def scan():
                report = inventory(root, home, current, None)
                if not report["resources"] or releases(root) != pins:
                    raise ValueError
                return report

            if deep:
                result["depth"] = "full"
                report = scan()
                work = dict(removed=result["removed"], samples={})
                if request != "dry-run" and mode == "apply":
                    sweep(root, home, control, ledger, scan, work, fd=fd)
                    ledger["last"] = dict(at=now, removed=work["removed"])
                    save(control, ledger)
                    report = scan()
                    retention_rows(root, ledger["items"], pins, report)
                else:
                    sweep(root, home, control, ledger, scan, work, fd=fd, preview=report)
                describe_builds(root, ledger["items"], report)
                report["resources"].extend(work.get("notes", []))
                for key in ("resources", "level", "blockers"):
                    result[key] = report[key]
                result["after"] = report["filesystems"]
            else:
                result["after"] = result["before"]
            if result["blockers"]:
                result.update(status="blocked")
                return result
            if scheduled and mode != "off":
                result["last_full"] = now if deep else full
                ledger["schedule"] = dict(slot=slot, full=result["last_full"])
                save(control, ledger)
            result.update(status="ok")
    except BlockingIOError:
        result.update(status="deferred")
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, RuntimeError, AttributeError,
            IndexError, subprocess.SubprocessError):
        result.update(status="failed")
    return result


def timer_cycle(root, request):
    report = cycle(root, None, None, request, timer=True)
    # Keep inventory and owner details out of the system journal.
    rows = report.pop("resources", [])
    report.pop("workflow")
    names = [row["name"] for row in rows if row["state"] == "candidate"]
    report["candidates"] = len(names)
    if request == "dry-run":
        report["candidate_names"] = names
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--timer", choices=("scheduled", "dry-run"))
    cli.add_argument("--deploy", nargs="+", metavar="ACTION")
    cli.add_argument("--cycle", choices=("scheduled", "dry-run", "apply"))
    cli.add_argument("--tool", help="Expected SHA256 of the installed tool")
    cli.add_argument("--apply", action="store_true", help="Require local authorization and a verified ledger")
    cli.add_argument("--sha")
    cli.add_argument("--bytes", type=int, nargs=3, metavar=("BUNDLE", "ARCHIVE", "STREAM"))
    args = cli.parse_args()
    if args.timer:
        if (args.deploy or args.cycle or args.apply or args.bytes or args.sha is not None or args.tool is not None
                or socket.gethostname() != "firstframe-staging" or os.geteuid() != 0):
            cli.error("Use --timer alone as root on firstframe-staging")
        result = timer_cycle(Path("/srv/firstframe-staging"), args.timer)
        print(json.dumps(result))
        return 0 if result["status"] in ("ok", "deferred", "off", "duplicate") else 1
    if not args.sha:
        cli.error("--sha is required outside systemd")
    try:
        uid = int(os.environ["SUDO_UID"])
        home = Path(pwd.getpwuid(uid).pw_dir)
        if socket.gethostname() != "firstframe-staging" or uid <= 0 or home.stat().st_uid != uid or os.geteuid():
            raise ValueError
    except (KeyError, ValueError, OSError, OverflowError):
        cli.error("Run on firstframe-staging via sudo as the deployment account")
    if args.cycle:
        if (args.deploy or args.apply or args.bytes or
                args.tool != hashlib.sha256(Path(__file__).read_bytes()).hexdigest()):
            cli.error("Verify installed tool version and cycle arguments")
        result = cycle(Path("/srv/firstframe-staging"), home, args.sha, args.cycle)
        print(json.dumps(result))
        return 0 if result["status"] in ("ok", "deferred") else 1
    if not args.bytes or args.tool:
        cli.error("Deployment and standalone inventory require --bytes")
    if args.deploy:
        return deploy(Path("/srv/firstframe-staging"), home, args.sha, args.bytes, args.deploy)
    result = maintain(Path("/srv/firstframe-staging"), home, args.sha, args.bytes, args.apply)
    print(json.dumps(result, indent=2))
    return 0 if result["upload"] == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())
