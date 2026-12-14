import json
import os
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

GIB = 1 << 30
CURRENT, PREVIOUS, NEXT, OLD = (c * 40 for c in "abcd")
IMAGES = ("firstframe-staging-frontend", "firstframe-staging-backend")


def image_id(role, sha):
    return "sha256:" + str(IMAGES.index(role)) * 24 + sha


class InventoryTest(unittest.TestCase):
    def test_compose_checks_read_only_inventory(self):
        workflow = Path(".github/workflows/staging.yml").read_text()
        self.assertIn("python3 -m unittest discover -s deploy/staging/tests",
                      workflow.split("  deploy:")[0],
                      "Compose must run the inventory regression suite without deploy permissions")

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.releases = self.root / "releases"
        self.releases.mkdir()
        for name, sha in (("current", CURRENT), ("previous", PREVIOUS)):
            path = self.releases / ("release." + sha[:6])
            path.mkdir()
            (path / "staging.env").write_text(f"FIRSTFRAME_SHA={sha}\nAPI_KEY=secret42\n")
            (self.root / name).symlink_to(path)
        self.used, self.free, self.inodes = 79, 21 * GIB, 5
        self.running = CURRENT
        self.protected = image_id(IMAGES[0], OLD)
        self.mounts = []

    def disk(self, path):
        if path == self.root / "data":
            return 2, 6, 94 * GIB, 100, 90
        return 1, self.used, self.free, 100, self.inodes

    def docker(self, kind, *args):
        if kind == "info":
            return ["/var/lib/docker"]
        if kind == "image" and args[0] == "ls":
            return [f"{role}:{sha} {image_id(role, sha)}"
                    for role in IMAGES for sha in (CURRENT, PREVIOUS, NEXT, OLD)]
        if kind == "image" and args[0] == "inspect":
            role, sha = args[-1].split(":")
            return [image_id(role, sha) + " " + sha]
        if kind == "container" and args[0] == "ls":
            return [*IMAGES, "stopped"]
        if kind == "container" and args[0] == "inspect":
            if args[-1] == "stopped":
                return [self.protected + "|false|||" + json.dumps(self.mounts)]
            role = args[-1]
            service = role.split("-")[-1]
            return [f"{image_id(role, self.running)}|true|firstframe-staging|{service}|[]"]
        raise AssertionError("Unexpected Docker operation")

    def report(self, sizes=(1, 1, 1)):
        self.assertTrue(Path("deploy/staging/cleanup.py").is_file(),
                        "No read-only capacity and retention report on dev")
        from deploy.staging import cleanup
        with patch.object(cleanup, "disk", self.disk), patch.object(cleanup, "docker", self.docker):
            return cleanup.inventory(self.root, self.home, NEXT, sizes)

    def test_boundaries_and_large_bundle(self):
        for self.used, level in ((79, "normal"), (80, "warning"), (89, "warning"), (90, "critical")):
            result = self.report()
            self.assertEqual(result["level"], level)
            self.assertEqual(result["upload"], "blocked" if self.used >= 90 else "ready")
        self.used, self.free = 79, 4 * GIB
        self.assertEqual(self.report()["upload"], "ready")
        large = self.report((GIB, GIB, 3 * GIB))
        self.assertEqual((large["required_bytes"], large["upload"]), (6 * GIB, "blocked"))
        self.free -= 1
        self.assertEqual(self.report()["upload"], "blocked")
        self.free, self.inodes = 5 * GIB, 4
        self.assertEqual(self.report()["upload"], "blocked")
        self.used, self.free, self.inodes = 100, 0, 84
        self.assertEqual(self.report()["upload"], "blocked")

    def test_read_only_candidates_and_protected_images(self):
        package = self.home / ".firstframe-staging-123-1.tar"
        package.write_bytes(b"fake")
        os.utime(package, (1, 1))
        (self.home / ".firstframe-staging-123-2.tar").symlink_to(package)
        result = self.report()
        self.assertEqual(result["mode"], "dry-run")
        self.assertNotIn("secret42", json.dumps(result))
        states = {r["name"]: r["state"] for r in result["resources"] if r["reason"]}
        for role in IMAGES:
            for sha in (CURRENT, PREVIOUS, NEXT):
                self.assertEqual(states[f"{role}:{sha}"], "keep")
        self.assertEqual(states[IMAGES[0] + ":" + OLD], "keep")
        self.assertEqual(states[IMAGES[1] + ":" + OLD], "review")
        self.assertEqual(states[package.name], "review")
        self.assertEqual(states[".firstframe-staging-123-2.tar"], "skip")
        self.assertEqual(package.read_bytes(), b"fake")

    def test_uncertain_inventory_fails_closed(self):
        self.running = OLD
        self.assertEqual(self.report()["upload"], "blocked")
        self.running = CURRENT
        (self.root / "previous").unlink()
        blocked = self.report()
        self.assertEqual(blocked["upload"], "blocked")
        self.assertFalse(any(item["state"] == "review" for item in blocked["resources"]))

    def test_parent_bind_and_unknown_release_are_not_candidates(self):
        package = self.home / ".firstframe-staging-123-1.tar"
        package.touch()
        os.utime(package, (1, 1))
        self.mounts = [{"Type": "bind", "Source": str(self.home)}]
        release = self.releases / "release.abcdef"
        release.mkdir()
        (release / "staging.env").write_text(f"FIRSTFRAME_SHA={OLD}\n")
        (release / "extra").symlink_to(self.home)
        states = {r["name"]: r["state"] for r in self.report()["resources"]}
        self.assertEqual(states[package.name], "keep")
        self.assertEqual(states[release.name], "skip")

    def test_untrusted_evidence(self):
        original = self.docker

        def bad_label(kind, *args):
            if kind == "image" and args[0] == "inspect":
                return ["secret42"]
            return original(kind, *args)

        with patch.object(self, "docker", bad_label):
            result = self.report()
            self.assertEqual(result["upload"], "blocked")
            self.assertNotIn("secret42", json.dumps(result))
        with patch.object(self, "docker", side_effect=subprocess.TimeoutExpired("docker", 15)):
            self.assertEqual(self.report()["upload"], "blocked")
        with patch.object(self, "disk", return_value=(1, 25, 8 * GIB, 100, 80)):
            self.assertEqual(self.report()["upload"], "blocked")
        for sizes in ((1, 1, 0), (1, 1)):
            self.assertEqual(self.report(sizes)["upload"], "blocked")
        (self.root / "current/staging.env").write_text(f"FIRSTFRAME_SHA={CURRENT}\nFIRSTFRAME_SHA={OLD}\n")
        self.assertEqual(self.report()["upload"], "blocked")

    def test_incomplete_mount_list_and_shared_release(self):
        self.mounts = {}
        self.assertEqual(self.report()["upload"], "blocked")
        self.mounts = []
        link = self.root / "previous"
        link.unlink()
        link.symlink_to((self.root / "current").resolve())
        self.assertEqual(self.report()["upload"], "blocked")

    def test_release_with_linked_archive_is_skipped(self):
        release = self.releases / "release.abcdef"
        release.mkdir()
        (release / "staging.env").write_text(f"FIRSTFRAME_SHA={OLD}\n")
        target = self.home / "other"
        target.touch()
        os.link(target, release / "images.tar.gz")
        states = {r["name"]: r["state"] for r in self.report()["resources"]}
        self.assertEqual(states[release.name], "skip")

    def test_disk_measures_available_blocks_and_inodes(self):
        from deploy.staging import cleanup
        fs = SimpleNamespace(f_blocks=110, f_bfree=30, f_bavail=20,
                             f_frsize=4096, f_files=200, f_favail=12)
        with patch.object(os, "statvfs", return_value=fs):
            self.assertEqual(cleanup.disk(self.home)[1:], (80, 20 * 4096, 200, 12))
            fs.f_files = 0
            with self.assertRaises(ValueError):
                cleanup.disk(self.home)
