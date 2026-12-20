"""Validate offline evidence using private fixture files and synthetic event streams."""

import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import offline_audit as audit


class AuditInputsTests(unittest.TestCase):
    def test_exact_packages_use_only_the_reviewed_files_and_sandbox_paths(self):
        """Record the captured bytes, modes and roles before allowing a package run."""
        with tempfile.TemporaryDirectory() as folder, patch.object(audit.sandbox, "ROOT", Path(folder)):
            root = Path(folder)
            (root / "VERSION").write_text("1.2.3-alpha\n")
            release, history = Path("dist/build one"), Path("releases/old")
            (root / release).mkdir(parents=True)
            (root / history).mkdir(parents=True)
            old = root / history / "cli-interactive-help-v0.1.1-alpha-linux-x86_64.run"
            old.write_bytes(b"old")
            old.chmod(0o755)
            (root / history / (old.name + ".checksum")).write_bytes(b"old checksum")
            (root / history / "unrelated").touch()
            for name in ("BUILD-INFO.json", "cli-help-v1.2.3-alpha-linux-x86_64",
                         "cli-interactive-help-v1.2.3-alpha-source.tar.gz",
                         "cli-interactive-help-v1.2.3-alpha-linux-x86_64.tar.gz",
                         "cli-interactive-help-v1.2.3-alpha-linux-x86_64.run"):
                artifact = root / release / name
                artifact.write_bytes(b"new")
                if name.endswith((".run", "-linux-x86_64")):
                    artifact.chmod(0o755)
                (root / release / (name + ".checksum")).write_bytes(b"sidecar")
            with self.assertRaises(ValueError):
                audit.package_inputs(release, history)
            (root / release / "SHA256SUMS.checksum").touch()

            def capture():
                with patch.object(audit, "fixture_pins", return_value={}), patch.object(
                        audit.sandbox.subprocess, "check_output", side_effect=[b"VERSION\0", b"tree", b"", b"sha1", b""]):
                    return audit.inventory("host", io.BytesIO(), [], (root / release, history))

            plan = capture()
            self.assertFalse(plan["problems"])
            self.assertEqual(len(plan["fixtures"]), 13)
            self.assertNotIn("releases/old/unrelated", plan["fixtures"])
            self.assertEqual(audit.package_environment(plan), ["env", "CLI_HELP_TEST_RELEASE_DIR=/tmp/src/dist/build one",
                                                              "CLI_HELP_TEST_HISTORICAL_DIR=/tmp/src/releases/old"])
            self.assertEqual(audit.package_environment({}), [])
            artifact.chmod(0o644)
            self.assertTrue(capture()["problems"])
            artifact.chmod(0o755)
            artifact.write_bytes(b"changed")
            self.assertNotEqual(plan["fixtures"], capture()["fixtures"])
            old.unlink()
            with self.assertRaises(FileNotFoundError):
                capture()
            old.symlink_to(artifact)
            with self.assertRaises(ValueError):
                capture()
            (root / release / "another-build").touch()
            with self.assertRaises(ValueError):
                audit.package_inputs(release, history)

    def test_package_arguments_must_be_paired_and_explicit(self):
        for args in (["--target", "host", "--release-dir", "dist/a"],
                     ["--target", "host", "--historical-dir", "releases/b"],
                     ["--summary", "events", "--release-dir", "a", "--historical-dir", "b"]):
            with self.subTest(args=args), patch.object(audit.sys, "argv", ["audit", *args]), \
                    patch.object(audit.sys, "stderr", io.StringIO()), self.assertRaises(SystemExit) as error:
                audit.main()
            self.assertEqual(error.exception.code, 2)

    def test_fixture_identity_unresolved_inputs_and_shared_changes(self):
        """Compare pinned bytes and permissions in the archive, independently of the checkout."""
        with tempfile.TemporaryDirectory() as folder, patch.object(audit.sandbox, "ROOT", Path(folder)):
            root = Path(folder)
            client = root / "tool"
            source = root / "ui.py"
            source.write_text("old")
            pins = {"tool": dict(mode="755", sha256=hashlib.sha256(b"correct").hexdigest())}

            def plan():
                stream = io.BytesIO()
                listing = [b"ui.py\0", b"tree\n", b"", b"sha1\n", b"tool\0"]
                with patch.object(audit, "fixture_pins", return_value=pins), patch.object(
                        audit.sandbox.subprocess, "check_output", side_effect=listing):
                    return audit.inventory("host", stream, [])

            self.assertIn("missing fixture: tool", plan()["problems"])
            client.write_bytes(b"wrong release")
            client.chmod(0o755)
            self.assertTrue(plan()["problems"])
            client.write_bytes(b"correct")
            client.chmod(0o644)
            self.assertTrue(plan()["problems"])
            client.chmod(0o755)
            good = plan()
            self.assertEqual(good["fixtures"], pins)
            self.assertFalse(good["problems"])
            source.write_text("new")
            self.assertNotEqual(good["snapshot"], plan()["snapshot"])

    def test_unresolved_path_or_missing_fixture_stops_before_probe(self):
        failed = dict(problems=["unresolved input: new.py"])
        with patch.object(audit, "inventory", return_value=failed), patch.object(audit, "probe") as probe, \
                patch.object(audit.sandbox, "SandboxTiming") as timing, patch("builtins.print"):
            self.assertEqual(audit.audit("host", [], True, None), 1)
            probe.assert_not_called()
            timing.assert_not_called()

    def test_pins_use_distinct_clients_and_common_shell(self):
        host = audit.fixture_pins("host")
        noble = audit.fixture_pins("noble310")
        self.assertEqual(noble, audit.fixture_pins("noble312"))
        self.assertIn("tests/reports/fzf-revisit/0.67.0-1.deb", host.keys() - noble.keys())
        self.assertIn("tests/reports/fzf-revisit/0.44.1-1ubuntu0.3.deb", noble.keys() - host.keys())
        self.assertEqual(host["tests/reports/zsh-revisit/zsh-static"], noble["tests/reports/zsh-revisit/zsh-static"])


class AuditSummaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name, "events.jsonl")
        self.events = [
            dict(event="snapshot-start", target="host", monotonic=2, selected=None),
            dict(event="launch", plan=dict(target="host", snapshot="digest", environment=["Bash"])),
            dict(event="suite-start"),
            dict(event="discovery-end", tests=["one", "two"]),
            dict(event="unittest-start"),
            dict(event="test-start", test="one"),
            dict(event="test-end", test="one", outcomes=[dict(status="pass")]),
            dict(event="test-start", test="two"),
            dict(event="test-end", test="two", outcomes=[dict(status="skip", reason="platform")]),
            dict(event="unittest-end", tests_run=2, skipped=1),
            dict(event="suite-end", exit_code=0),
            dict(event="sandbox-end", exit_code=0, monotonic=17),
        ]

    def report(self, events, trailing=""):
        self.path.write_text("".join(json.dumps(row) + "\n" for row in events) + trailing)
        return audit.summarize(self.path)

    def test_ordered_ids_duration_skips_and_focused_execution(self):
        result = self.report(self.events)
        self.assertTrue(result["passed"])
        self.assertEqual(result["seconds"], 15)
        self.assertEqual([row["test"] for row in result["cases"]], ["one", "two"])
        self.assertEqual(result["cases"][1]["outcomes"][0]["reason"], "platform")
        self.events.pop(3)
        self.assertFalse(self.report(self.events)["passed"])
        self.events[0]["selected"] = ["module"]
        self.assertTrue(self.report(self.events)["passed"])

    def test_interrupted_or_truncated_runs_never_pass(self):
        for count in range(len(self.events)):
            self.assertFalse(self.report(self.events[:count])["passed"])
        stopped = self.report(self.events[:8], '{"event":')
        self.assertEqual(stopped["unfinished"], "two")
        self.assertIsNone(stopped["exit_code"])
        self.assertFalse(stopped["passed"])
        self.assertFalse(self.report(self.events + self.events)["passed"])

    def test_retention_requires_matching_complete_full_evidence(self):
        result = self.report(self.events)
        plan = result["plan"]
        self.assertEqual(audit.compare_run(plan, result), [])
        for key in ("target", "snapshot", "fixtures", "environment", "image", "packages"):
            self.assertEqual(audit.compare_run({**plan, key: "changed"}, result), ["changed " + key])
        self.assertTrue(audit.compare_run(plan, self.report(self.events[:-1])))
        self.assertTrue(audit.compare_run(plan, dict(result, selected=["module"])))

    def test_package_skips_and_incomplete_full_runs_are_unverified(self):
        """Allow unrelated focused checks, but never count partial package evidence as a full run."""
        self.events[1]["plan"]["packages"] = {"release": "dist/a", "historical": "releases/b"}
        with patch.object(audit, "PACKAGE_CASES", {"one"}):
            self.assertTrue(self.report(self.events)["passed"])
        with patch.object(audit, "PACKAGE_CASES", {"one", "missing"}):
            self.assertFalse(self.report(self.events)["passed"])
            self.events.pop(3)
            self.events[0]["selected"] = ["some.module"]
            self.assertTrue(self.report(self.events)["passed"])
        with patch.object(audit, "PACKAGE_CASES", {"two"}):
            self.assertIn("unverified package check: two", self.report(self.events)["problems"])

    def test_fixture_failure_subtest_and_bad_accounting(self):
        fixture = dict(event="fixture-outcome", status="error", test="setUpClass")
        result = self.report(self.events[:5] + [fixture] + self.events[5:])
        self.assertFalse(result["passed"])
        self.assertEqual(result["fixtures"], [fixture])
        fixture.update(status="skip", reason="missing tool")
        with patch.dict(self.events[9], skipped=2):
            result = self.report(self.events[:5] + [fixture] + self.events[5:])
            self.assertFalse(result["passed"])
            self.assertEqual(result["skipped"], 2)
            self.assertNotIn("missing skip evidence", result["problems"])
        for index, changes in ((3, dict(tests=["two", "one"])), (6, dict(test="two")),
                               (6, dict(outcomes=[dict(status="fail", subtest="one (i=1)")])),
                               (8, dict(outcomes=[dict(status="skip")])), (9, dict(tests_run=4)),
                               (10, dict(exit_code=1)), (11, dict(exit_code=143))):
            with self.subTest(index=index, changes=changes), patch.dict(self.events[index], changes):
                self.assertFalse(self.report(self.events)["passed"])
