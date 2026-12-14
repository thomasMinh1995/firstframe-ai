"""Read-only staging preflight. A review entry never grants permission to delete."""
import argparse
import json
import os
import pwd
import re
import socket
import stat
import subprocess
import time
from pathlib import Path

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
    if len(sizes) != 3 or min(sizes) <= 0:
        raise ValueError
    required = max(4 * GIB, sum(sizes) + GIB)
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


def revision(folder):
    if not RELEASE.fullmatch(folder.name) or folder.is_symlink() or folder.is_mount():
        raise ValueError
    # Do not source the file: each release can contain credentials.
    fd = os.open(folder / "staging.env", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as config:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 65536:
            raise ValueError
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
        elif mounted(path) or time.time() - info.st_mtime < 86400:
            resources.append(entry(path.name, "keep", "mounted or recent"))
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


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sha", required=True)
    cli.add_argument("--bytes", type=int, nargs=3, metavar=("BUNDLE", "ARCHIVE", "STREAM"), required=True)
    args = cli.parse_args()
    try:
        uid = int(os.environ["SUDO_UID"])
        home = Path(pwd.getpwuid(uid).pw_dir)
        if socket.gethostname() != "firstframe-staging" or uid <= 0 or home.stat().st_uid != uid:
            raise ValueError
    except (KeyError, ValueError, OSError, OverflowError):
        cli.error("Run on firstframe-staging via sudo as the deployment account")
    result = inventory(Path("/srv/firstframe-staging"), home, args.sha, args.bytes)
    print(json.dumps(result, indent=2))
    return 0 if result["upload"] == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())
