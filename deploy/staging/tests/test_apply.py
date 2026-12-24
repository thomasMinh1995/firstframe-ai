import json
import os
import subprocess
import time
import unittest
from unittest.mock import patch

import test_inventory as fixture
from deploy.staging import cleanup as bot

NOW = 2_000_000_000
OLD = fixture.OLD
TAGS = [role + ":" + OLD for role in fixture.IMAGES]


class ApplyTest(unittest.TestCase):
    def setUp(self):
        self.vm = fixture.InventoryTest()
        self.vm.setUp()
        self.addCleanup(self.vm.doCleanups)
        self.root, self.home = self.vm.root, self.vm.home
        self.control = self.root / "maintenance"
        self.control.mkdir(mode=0o700)
        self.mode = self.control / "mode"
        self.mode.write_text("apply")
        self.package = self.home / ".firstframe-staging-888-1.tar"
        self.package.write_bytes(b"package")
        self.release = self.vm.releases / "release.abcdef"
        self.release.mkdir()
        (self.release / "staging.env").write_text(f"FIRSTFRAME_SHA={OLD}\nSECRET=private\n")
        self.removed = []
        self.vm.protected = fixture.image_id(fixture.IMAGES[0], fixture.CURRENT)
        self.items = {}
        self.record(self.package, "abandoned")
        self.record(self.release, "failed")
        self.partial = self.vm.releases / "release.X8Y9Z0"
        self.partial.mkdir()
        (self.partial / "staging.env").touch()
        (self.partial / "images.tar.gz").write_bytes(b"incomplete")

    def record(self, path, status, age=86400):
        os.utime(path, (NOW - age, NOW - age))
        files = {}
        for p in [path, *path.rglob("*")]:
            s = p.lstat()
            files[str(p.relative_to(path))] = [s.st_dev, s.st_ino, s.st_uid, s.st_size, s.st_mtime_ns]
        images = {tag: fixture.image_id(tag.split(":")[0], OLD) for tag in TAGS}
        self.items[path.name] = dict(status=status, ended=NOW-age, files=files, sha=OLD, images=images)
        self.write()

    def add_success(self, sha):
        path = self.vm.releases / "release.111111"
        path.mkdir()
        (path / "staging.env").write_text(f"FIRSTFRAME_SHA={sha}\n")
        with patch.object(time, "time", return_value=NOW):
            bot.record_release(self.items, path, sha, self.vm.report(), "success")
        self.write()
        return path

    def write(self, active=False):
        (self.control / "ledger.json").write_text(json.dumps(dict(active=active, items=self.items)))

    def docker(self, kind, *args):
        if kind == "image" and args[0] == "rm":
            self.assertEqual(args[:2], ("rm", "--no-prune"))
            self.assertIn(args[-1], TAGS)
            self.removed.append(args[-1])
            return []
        return [line for line in self.vm.docker(kind, *args) if line.split(" ")[0] not in self.removed]

    def invoke(self, apply=True, busy=False, incoming=fixture.NEXT):
        with patch.object(bot, "disk", self.vm.disk), patch.object(bot, "docker", self.docker), \
                patch.object(time, "time", return_value=NOW), patch.object(bot, "busy", return_value=busy):
            args = self.root, self.home, incoming, (1, 1, 1)
            return bot.maintain(*args, apply)

    def test_auto_cleanup_then_repeat(self):
        self.invoke(False)
        self.assertTrue(self.package.exists())
        report = self.invoke()
        self.assertFalse(self.package.exists(), "Closed, expired upload was only inventoried")
        self.assertFalse(self.release.exists())
        self.assertCountEqual(self.removed, TAGS)
        self.assertNotIn("private", json.dumps(report))
        self.assertEqual(list(report["samples"]), ["uploads", "failed", "expired", "reserve"])
        self.assertEqual((report["cleanup"], self.invoke()["removed"]), ("success", []))
        self.assertEqual((self.partial / "images.tar.gz").read_bytes(), b"incomplete")

    def test_age_and_closed_upload(self):
        self.record(self.package, "abandoned", 86399)
        self.record(self.release, "failed", 86399)
        self.invoke()
        self.assertTrue(self.package.exists() and self.release.exists())
        self.record(self.package, "closed", 1)
        self.invoke()
        self.assertFalse(self.package.exists(), "Completed upload remains")

    def test_keep_third_until_a_newer_success(self):
        self.record(self.release, "success")
        self.invoke()
        self.assertTrue(self.release.is_dir())
        self.vm.free = 3 * fixture.GIB
        self.invoke()
        self.assertTrue(self.release.is_dir())
        self.assertFalse(self.removed)
        self.add_success(fixture.NEXT)
        self.invoke()
        self.assertFalse(self.release.exists())
        self.assertCountEqual(self.removed, TAGS)

    def test_switch_and_lock(self):
        for mode in ("off", "dry-run"):
            self.mode.write_text(mode)
            self.assertEqual(self.invoke()["cleanup"], "failed")
        self.mode.write_text("apply")
        with bot.locked(self.control):
            self.assertEqual(self.invoke()["cleanup"], "deferred")
        self.write(active=True)
        self.assertEqual(self.invoke()["cleanup"], "deferred")
        self.assertTrue(self.package.exists() and self.release.exists())

    def test_missing_metadata_and_replaced_inode(self):
        self.package.rename(self.home / "other")
        self.package.write_bytes(b"package")
        os.utime(self.package, (NOW-86400, NOW-86400))
        self.items.pop(self.release.name)
        self.write()
        self.invoke()
        self.assertTrue(self.package.exists() and self.release.exists())
        self.assertFalse(self.removed)

    def test_mount_and_link(self):
        self.vm.mounts = [{"Type": "bind", "Source": str(self.release / "staging.env")}]
        self.package.unlink()
        self.package.symlink_to(self.release / "staging.env")
        self.invoke()
        self.assertTrue(self.package.is_symlink() and self.release.exists())
        self.assertFalse(self.removed)

    def test_changed_tag_or_unproven_images(self):
        images = self.items[self.release.name]["images"]
        for ids in ({}, dict(images, **{TAGS[0]: "sha256:" + "f"*64})):
            self.items[self.release.name]["images"] = ids
            self.write()
            self.invoke()
            self.assertTrue(self.release.exists())
            self.assertFalse(self.removed)

    def test_retired_unknown_owner_cannot_discard_mismatched_id(self):
        self.release.rename(self.root / "gone")
        record = self.items[self.release.name]
        record.update(status="retired", images={TAGS[0]: "sha256:" + "f"*64})
        self.write()
        self.invoke()
        items = json.loads((self.control / "ledger.json").read_text())["items"]
        self.assertEqual(items.get(self.release.name), record)
        self.assertFalse(self.removed)

    def test_stopped_container_and_shared_revision(self):
        self.vm.protected = fixture.image_id(fixture.IMAGES[0], OLD)
        other = self.vm.releases / "release.zzzzzz"
        other.mkdir()
        (other / "staging.env").write_text(f"FIRSTFRAME_SHA={OLD}\n")
        self.record(other, "success")
        self.invoke()
        self.assertFalse(self.release.exists() or self.removed)
        self.vm.free = fixture.GIB
        self.invoke()
        self.assertTrue(other.exists())
        self.add_success(fixture.NEXT)
        self.invoke()
        self.assertFalse(other.exists())
        self.assertNotIn(TAGS[0], self.removed)
        self.assertIn(TAGS[1], self.removed)

    def test_docker_failure_then_retry(self):
        original = self.docker

        def unstable(*args):
            if args[1] == "rm" and self.removed:
                raise subprocess.TimeoutExpired("docker", 15)
            return original(*args)

        with patch.object(self, "docker", unstable):
            self.assertEqual(self.invoke()["cleanup"], "failed")
        self.assertEqual(len(self.removed), 1)
        self.assertEqual(self.invoke()["cleanup"], "success")
        self.assertCountEqual(self.removed, TAGS)

    def test_busy_or_wrong_owner(self):
        self.invoke(busy=True)
        self.assertTrue(self.package.exists() and self.release.exists())
        self.items[self.package.name]["files"]["."][2] += 1
        self.write()
        self.invoke()
        self.assertTrue(self.package.exists())

    def test_emergency_stop_after_first_tag(self):
        original = self.docker

        def stop(*args):
            if args[1] == "rm":
                self.mode.write_text("off")
            return original(*args)

        with patch.object(self, "docker", stop):
            self.assertEqual(self.invoke()["cleanup"], "failed")
        self.assertEqual(len(self.removed), 1)

    def test_quarantine_and_rollback(self):
        original = os.rename

        def interrupt(*args, **kwargs):
            original(*args, **kwargs)
            raise OSError

        with patch.object(os, "rename", interrupt):
            self.assertEqual(self.invoke()["cleanup"], "failed")
        self.assertEqual(self.invoke()["cleanup"], "failed")
        self.assertEqual((self.control / self.package.name).read_bytes(), b"package")
        self.assertTrue(self.release.exists())

    def test_ambiguous_rollback(self):
        (self.root / "previous").unlink()
        (self.root / "previous").symlink_to((self.root / "current").resolve())
        self.assertEqual(self.invoke()["cleanup"], "failed")
        self.assertTrue(self.package.exists() and self.release.exists())

    @unittest.skipUnless(os.getenv("FF_TRIAL") == "github-hosted" and os.getenv("GITHUB_ACTIONS") == "true",
                         "Reserved for a disposable hosted Docker daemon")
    def test_hosted_automatic_cleanup(self):
        import tarfile
        docker = bot.docker
        self.assertFalse(docker("image", "ls", "-aq", "--filter", "reference=firstframe-staging-*"))
        archive = self.root / "empty.tar"
        with tarfile.open(archive, "w"):
            pass
        ids = {}
        for sha in (fixture.CURRENT, fixture.PREVIOUS, fixture.NEXT, OLD):
            tags = [role + ":" + sha for role in fixture.IMAGES]
            docker("image", "import", "--change", "LABEL org.opencontainers.image.revision=" + sha,
                   str(archive), tags[0])
            docker("image", "tag", *tags)
            ids[sha], = docker("image", "inspect", "--format", "{{.Id}}", tags[0])
        docker("image", "tag", TAGS[0], "ff-trial-witness:keep")
        backup = self.add_success(fixture.NEXT)
        retained = [role + ":" + fixture.NEXT for role in fixture.IMAGES]
        self.items[backup.name]["images"] = dict.fromkeys(retained, ids[fixture.NEXT])
        self.items[self.release.name]["images"] = dict.fromkeys(TAGS, ids[OLD])
        self.write()
        running = dict.fromkeys(("frontend", "backend"), ids[fixture.CURRENT])
        with patch.object(self, "docker", docker), patch.object(bot, "containers", return_value=(set(), set(), running)):
            self.vm.free = 3 * fixture.GIB
            self.mode.write_text("dry-run")
            self.assertEqual(self.invoke()["removed"], [])
            self.mode.write_text("apply")
            applied = self.invoke(incoming=fixture.CURRENT)
            self.assertEqual(applied["upload"], "blocked")
            self.assertCountEqual(applied["removed"], [self.package.name, self.release.name, *TAGS])
            self.assertEqual(self.invoke(incoming=fixture.CURRENT)["removed"], [])
            self.assertEqual(bot.revision(backup), fixture.NEXT)
            for tag in retained:
                self.assertEqual(docker("image", "inspect", "--format", "{{.Id}}", tag), [ids[fixture.NEXT]])
            self.mode.write_text("off")
            self.assertEqual(self.invoke()["cleanup"], "failed")
        self.assertEqual(docker("image", "inspect", "--format", "{{.Id}}", "ff-trial-witness:keep"), [ids[OLD]])
        print("Hosted cleanup: dry-run 0, apply 1 archive + 1 release + 2 tags, retry 0, off refused")

        # Exercise actual retagging and untagged removal on this disposable daemon.
        layer = self.root / "shared"
        layer.write_bytes(b"shared layer fixture")
        with tarfile.open(archive, "w") as tar:
            tar.add(layer, arcname="shared")
        records, builds = {}, []
        self.vm.free = 8 * fixture.GIB
        self.mode.write_text("apply")
        for order in (1, 2):
            pair = {}
            for tag in TAGS:
                docker("image", "import", "--change", "LABEL org.opencontainers.image.revision=" + OLD,
                       "--change", f"LABEL build={order}-{tag.split(':')[0]}", str(archive), tag)
                pair[tag], = docker("image", "inspect", "--format", "{{.Id}}", tag)
            builds.append(pair)
            folder = self.vm.releases / f"release.bbb00{order}"
            folder.mkdir()
            (folder / "staging.env").write_text(f"FIRSTFRAME_SHA={OLD}\n")
            records[folder.name] = dict(sha=OLD, status="success" if order == 1 else "retired", order=order,
                                        ended=NOW-86400, images=pair, files=bot.fingerprint(folder, os.geteuid()))
        folder.rename(self.root / "retired")
        all_ids = {image for pair in builds for image in pair.values()}
        self.assertEqual(len(all_ids), 4)
        layers = {docker("image", "inspect", "--format", "{{json .RootFS.Layers}}", i)[0] for i in all_ids}
        self.assertEqual(len(layers), 1)
        self.assertTrue(json.loads(layers.pop()))
        protected = [(backup, fixture.NEXT), *reversed(bot.releases(self.root).values())]
        for order, (path, sha) in enumerate(protected, 3):
            records[path.name] = dict(sha=sha, status="success", order=order, ended=NOW-1,
                                      images=dict.fromkeys(bot.build_tags(sha), ids[sha]),
                                      files=bot.fingerprint(path, os.geteuid()))
        self.items = records
        self.write()
        real_containers = bot.containers

        def scan():
            return bot.cycle(self.root, self.home, fixture.CURRENT, "dry-run")

        def preview():
            return {r["name"] for r in scan()["resources"] if r["state"] == "candidate"}

        with patch.object(self, "docker", docker), patch.object(bot, "disk", self.vm.disk), \
                patch.object(bot, "busy", return_value=False), patch.object(time, "time", return_value=NOW), \
                patch.object(bot, "containers", lambda: (*real_containers()[:2], running)):
            expected = {"release.bbb001", *TAGS, *builds[0].values()}
            stopped, = docker("container", "create", builds[0][TAGS[0]], "/unused")
            self.assertEqual(preview(), set())
            docker("container", "rm", stopped)
            self.assertEqual(preview(), expected)
            self.assertCountEqual(self.invoke(incoming=fixture.CURRENT)["removed"], expected)
            self.assertFalse(all_ids.intersection(docker("image", "ls", "-a", "--no-trunc", "--quiet")))
            self.assertFalse(preview())
            self.assertEqual(self.invoke(incoming=fixture.CURRENT)["removed"], [])
            for path, sha in protected:
                self.assertEqual(bot.revision(path), sha)
                for tag in bot.build_tags(sha):
                    self.assertEqual(docker("image", "inspect", "--format", "{{.Id}}", tag), [ids[sha]])
            self.assertEqual(docker("image", "inspect", "--format", "{{.Id}}", "ff-trial-witness:keep"), [ids[OLD]])
        print("Hosted rebuild: shared layer, stopped held, release + 2 tags + 2 IDs, retry 0, 3 backups and witness intact")
