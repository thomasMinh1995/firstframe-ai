"""Run a QA worker once, independently of the SSH session that submits it."""
import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from uuid import UUID

_WORKER = """
import hashlib, os, pathlib, subprocess, sys
os.umask(0o077)
pack = pathlib.Path('output.pack')
with pack.open('xb') as stream:
    result = subprocess.run(sys.argv[1:], stdout=stream)
digest = hashlib.sha256(pack.read_bytes()).hexdigest()
pathlib.Path('pending').write_text(f'{result.returncode} {digest}')
os.replace('pending', 'receipt')
"""


def _folder(root: Path, run: str) -> Path:
    folder = root / run
    if str(UUID(run)) != run or folder.is_symlink():
        raise ValueError("Invalid QA run")
    return folder


def launch(root: Path, run: str, command: list[str], data: bytes) -> None:
    folder = _folder(root, run)
    folder.mkdir(mode=0o700, parents=True)
    child = subprocess.Popen(
        [sys.executable, "-B", "-c", _WORKER, *command], cwd=folder,
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    with child.stdin as pipe:
        pipe.write(data)


def recover(root: Path, run: str) -> bytes:
    folder = _folder(root, run)
    receipt, pack = folder / "receipt", folder / "output.pack"
    for path in (folder, receipt, pack):
        stat = path.lstat()
        if path.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
            raise ValueError("Unsafe QA path")
    data = pack.read_bytes()
    if receipt.read_text() != f"0 {sha256(data).hexdigest()}":
        raise ValueError("Failed or corrupt QA pack")
    return data
