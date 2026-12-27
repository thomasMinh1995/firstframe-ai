import sys
import time
from uuid import uuid4

import pytest


def test_detached_receipt_can_be_read_twice_without_repeating_job(tmp_path):
    from scripts.staging_qa_pack import launch, recover
    run = str(uuid4())
    worker = [sys.executable, "-c", "import sys; print(sys.stdin.read().upper())"]
    launch(tmp_path, run, worker, b"record")
    with pytest.raises(FileExistsError):
        launch(tmp_path, run, worker, b"duplicate")
    for _ in range(100):
        if (tmp_path / run / "receipt").exists():
            break
        time.sleep(.05)
    assert recover(tmp_path, run) == recover(tmp_path, run) == b"RECORD\n"
    assert not (tmp_path / run).stat().st_mode & 0o077
    (tmp_path / run / "output.pack").write_bytes(b"wrong")
    with pytest.raises(ValueError):
        recover(tmp_path, run)


def test_never_accept_unfinished_or_unrelated_pack(tmp_path):
    from scripts.staging_qa_pack import recover
    run = str(uuid4())
    (tmp_path / run).mkdir(mode=0o700)
    with pytest.raises(FileNotFoundError):
        recover(tmp_path, run)
    with pytest.raises(ValueError):
        recover(tmp_path, "../" + run)
    linked = str(uuid4())
    (tmp_path / linked).symlink_to(tmp_path / run)
    with pytest.raises(ValueError):
        recover(tmp_path, linked)
