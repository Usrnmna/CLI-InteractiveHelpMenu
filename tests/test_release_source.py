"""Compare committed release inputs to disposable archives, independent of checkout edits."""

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_release_snapshot import build_release
import verify_release_source


class ReleaseSourceTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root).decode().strip()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-q")
        self.data = {name: b"source" for name in build_release.SOURCE_FILES}
        self.data.update({"VERSION": b"1.2.3-alpha\n", "docs/plan.md": b"plan", "cli_help/main.py": b"code"})
        executable_helpers = {"tools/menu_benchmark/instrument.py", "tools/menu_benchmark/phase1/helper.py"}
        self.data.update({name: b"benchmark" for name in executable_helpers})
        self.data["tools/other/helper.py"] = b"ordinary"
        for name, data in self.data.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(0o755 if name.endswith(".sh") or name in executable_helpers else 0o644)
        self.git("add", ".")
        self.tree = self.git("write-tree")
        self.base = "cli-interactive-help-v1.2.3-alpha"
        self.manifest = self.root / "BUILD-INFO.json"
        self.manifest.write_text(json.dumps(dict(version="1.2.3-alpha", source_files={
            name: hashlib.sha256(data).hexdigest() for name, data in self.data.items()})))
        self.source = self.root / (self.base + "-source.tar.gz")
        self.source.write_bytes(build_release.archive(self.data, self.base))
        (self.root / (self.base + "-linux-x86_64.tar.gz")).write_bytes(
            build_release.archive({**self.data, "cli-help": b"launcher"}, self.base))

    def check(self, ref):
        return verify_release_source.compare(self.root, ref, self.root)

    def test_dirty_worktree_does_not_change_the_intended_tree(self):
        (self.root / "docs/plan.md").write_text("changed")
        (self.root / "ROADMAP.md").write_text("later proposal")
        (self.root / "cli_help/settings.py").touch()
        self.git("add", "docs", "cli_help", "ROADMAP.md")
        self.assertTrue(self.check(self.tree)["match"])
        result = self.check(self.git("write-tree"))
        self.assertFalse(result["match"])
        for delta in result["differences"].values():
            self.assertEqual(delta["content"], ["ROADMAP.md", "docs/plan.md"])
            self.assertEqual(delta["missing"], ["cli_help/settings.py"])

    def test_mode_only_difference_and_extra_path(self):
        self.git("update-index", "--chmod=+x", "cli_help/main.py")
        result = self.check(self.git("write-tree"))
        self.assertFalse(result["match"])
        for label in ("source", "runtime"):
            self.assertEqual(list(result["differences"][label]["mode"]), ["cli_help/main.py"])
        self.git("rm", "--cached", "docs/plan.md")
        self.assertEqual(self.check(self.git("write-tree"))["differences"]["manifest"]["extra"], ["docs/plan.md"])

    def test_manifest_and_archives_are_checked_independently(self):
        self.source.write_bytes(build_release.archive({**self.data, "README.md": b"other"}, self.base))
        result = self.check(self.tree)
        self.assertFalse(result["match"])
        self.assertEqual(result["differences"]["source"]["content"], ["README.md"])
        self.assertFalse(result["differences"]["manifest"]["content"])
        self.manifest.write_text('{"version":"1","version":"2"}')
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.check(self.tree)

    def test_invalid_ref_and_unsafe_archive_fail_closed(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.check("missing-revision")
        self.source.write_bytes(build_release.archive({"../escape": b"invalid"}, self.base))
        with self.assertRaisesRegex(ValueError, "Invalid"):
            self.check(self.tree)
