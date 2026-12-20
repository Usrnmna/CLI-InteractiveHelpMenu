"""Parent-option resolution and passive, operand-free diagnostic contracts."""

import copy
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cli_help"))

from command_paths import help_route, load_driver_registry, resolve_path
from core import HelpError, find_context, insert_option, load_profiles
from diagnostics import doctor, explain, format_text
from discovery import ProbeExitError, Settings, discover
from drivers import parse_driver


SECRET = "PRIVATE_DIAGNOSTIC_SENTINEL"
LEAF = {"command": ["docker", "compose", "up"], "description": "Leaf contract",
        "categories": [{"name": "Options", "options": [
            {"flag": "--detach", "summary": "Detach"},
            {"flag": "--timeout", "summary": "Wait", "argument": "SECONDS"}]}]}


class ParentOptionTests(unittest.TestCase):
    def setUp(self):
        self.registry = load_driver_registry(ROOT / "config/drivers.example")

    def test_inherited_arity_protects_values_without_forwarding_them(self):
        for command in (["kubectl"], ["kubectl", "apply"]):
            profile = dict(LEAF, command=command)
            lookup = Mock(return_value=profile)
            prefix = " ".join(command) + " -n"
            context = find_context(prefix + " " + SECRET, len(prefix), [], lookup, self.registry)
            self.assertEqual(lookup.call_count, 1)
            self.assertNotIn(SECRET, str(lookup.call_args))
            with self.assertRaises(HelpError) as caught:
                insert_option(context, profile["categories"][0]["options"][0])
            self.assertEqual(caught.exception.code, "option_value_protected")
            self.assertNotIn(SECRET, str(caught.exception))

    def test_parent_options_resolve_exact_leaf_and_argument_offset(self):
        cases = [
            ["-f", "private.yml", "-f", "second.yml", "--profile", "debug"],
            ["--file=private.yml", "--profile=debug", "--project-name=private"],
            ["-fprivate.yml", "-pprivate", "--dry-run"],
            ["--parallel", "-1", "--compatibility=true"],
        ]
        for options in cases:
            words = ["docker", "--context", "private", "compose", *options, "up", "--detach"]
            with self.subTest(options=options):
                path = resolve_path(words, [], self.registry)
                self.assertEqual(path.words, ("docker", "compose", "up"))
                self.assertEqual(path.argument_start, len(words) - 1)
                self.assertEqual(help_route("docker", path.words[1:], self.registry).arguments,
                                 ("compose", "up", "--help"))

    def test_missing_values_unknown_flags_and_bundles_are_rejected_without_echo(self):
        for options in (["-f"], ["--file="], ["-f", "--profile"], ["--unknown=" + SECRET],
                        ["-Z" + SECRET], ["--profile", "debug", "--"], ["--dry-run=maybe"]):
            words = ["docker", "compose", *options]
            if options not in (["-f"], ["--file="], ["-f", "--profile"]):
                words.append("up")
            with self.subTest(options=options), self.assertRaises(HelpError) as raised:
                resolve_path(words, [], self.registry)
            self.assertNotIn(SECRET, str(raised.exception))
            self.assertIn(raised.exception.code, {"option_value_required", "unsupported_option"})

    def test_literal_midline_edit_keeps_prefix_quotes_suffix_and_cursor(self):
        prefix = "command sudo -n env LABEL='café' docker --context private compose -f '日本 file.yml' --profile=debug up\t "
        line = prefix + "--det\t  'tail 日本'"
        context = find_context(line, len(prefix + "--de"), [LEAF], driver_registry=self.registry)
        self.assertEqual(insert_option(context, LEAF["categories"][0]["options"][0]),
                         (prefix + "--detach\t  'tail 日本'", len(prefix + "--detach\t")))
        for value in ("", "-1", "'quoted value'"):
            line = prefix + "--timeout " + value + " --det"
            if value:
                self.assertEqual(find_context(line, len(line), [LEAF], driver_registry=self.registry).profile, LEAF)
            else:
                with self.assertRaises(HelpError):
                    find_context(line, len(line), [LEAF], driver_registry=self.registry)

    def test_cursor_before_within_and_after_leaf_uses_completed_words_only(self):
        parent = copy.deepcopy(LEAF)
        parent["command"] = ["docker", "compose"]
        parent["categories"][0]["options"] = [{"flag": "--profile", "argument": "NAME", "summary": "Profile"}]
        line = "docker compose -f private.yml  up --det"
        before = line.index("  up") + 1
        context = find_context(line, before, [parent, LEAF], driver_registry=self.registry)
        self.assertEqual(context.profile["command"], ["docker", "compose"])
        probe = Mock()
        with self.assertRaises(HelpError):
            find_context(line, line.index("up") + 1, [], discover=probe, driver_registry=self.registry)
        probe.assert_not_called()
        self.assertEqual(find_context(line, len(line), [LEAF], driver_registry=self.registry).profile, LEAF)

    def test_nested_parent_metadata_and_legacy_routes_remain_compatible(self):
        document = {"command": "tool", "paths": [
            {"command": ["group"], "help": ["help", "group"], "option_values": ["--config"]},
            {"command": ["group", "child"], "help": ["help", "group", "child"], "option_flags": ["--quiet"]},
            {"command": ["group", "child", "leaf"], "help": ["help", "group", "child", "leaf"]}]}
        name, driver = parse_driver(document)
        words = "tool group --config private child --quiet leaf".split()
        self.assertEqual(resolve_path(words, [], {name: driver}).words, ("tool", "group", "child", "leaf"))
        for field in ("option_values", "option_flags"):
            for bad in (None, "--x", ["--x", "--x"], ["--x=private"], [None]):
                changed = copy.deepcopy(document)
                changed["paths"][0][field] = bad
                with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                    parse_driver(changed)
        document["paths"][0]["option_flags"] = ["--config"]
        with self.assertRaisesRegex(ValueError, "arity"):
            parse_driver(document)
        with self.assertRaisesRegex(ValueError, "root"):
            parse_driver({"command": "tool", "paths": [{"command": [], "help": ["--help"], "option_flags": ["--quiet"]}]})

    def test_fixed_probe_never_receives_parent_values_or_pending_operands(self):
        line = "docker compose -f '" + SECRET + ".yml' --profile debug up --det"
        with patch("discovery.shutil.which", side_effect=lambda name: sys.executable if name == "docker" else None), \
                patch("discovery.run_probe", return_value="  --detach  Detach\n") as probe:
            resolver = lambda command, **kwargs: discover(command, Settings(cache_ttl=0),
                                                           driver_registry=self.registry, **kwargs)
            find_context(line, len(line), [], discover=resolver, driver_registry=self.registry)
        probe.assert_called_once_with([os.path.abspath(sys.executable), "compose", "up", "--help"], 2.0)

    def test_manual_import_retains_parent_option_metadata(self):
        from manual_import import ManualCollection

        parent = copy.deepcopy(LEAF)
        parent["command"] = ["docker", "compose"]
        with tempfile.TemporaryDirectory() as directory:
            with ManualCollection(Path(directory)) as collection:
                result = collection.save(parent, "docker-compose", driver_defaults=self.registry["docker"])
            route = json.loads(Path(result["driver"]).read_text())["paths"][0]
        self.assertIn("--file", route["option_values"])
        self.assertIn("--dry-run", route["option_flags"])

    def test_existing_child_and_end_of_options_boundaries_remain_closed(self):
        leaf = copy.deepcopy(LEAF)
        leaf["command"] = ["docker", "compose", "exec"]
        for suffix in (" service echo --det", " -- service --det"):
            line = "docker compose -f private.yml exec" + suffix
            with self.subTest(suffix=suffix), self.assertRaises(HelpError):
                find_context(line, len(line), [leaf], driver_registry=self.registry)


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux request pipes required")
class RequestPipeTests(unittest.TestCase):
    def request(self, data, expected, *args, **environment):
        """Use a real producer, including payloads larger than a kernel pipe."""
        result = subprocess.run(
            ["bash", "-c", 'exec "$@" 3<&0 </dev/null', "test", sys.executable, "-B",
             str(ROOT / "cli_help/main.py"), "--explain", "--request-fd", "3", *args],
            env=dict(PATH="/usr/bin:/bin", LC_ALL="C.UTF-8", CLI_HELP_DISCOVERY="off", **environment),
            input=data, capture_output=True, timeout=6)
        self.assertNotIn(SECRET.encode(), result.stdout + result.stderr)
        self.assertEqual(result.returncode, expected, (result.stdout, result.stderr))
        return json.loads(result.stdout) if result.stdout else None

    def test_request_boundaries_and_mixed_inputs(self):
        prefix = "rsync 'é' --ar"
        line = (prefix + " " + SECRET).encode()
        header = f"{len(prefix)}\0".encode()
        payload = header + line + b"\0"
        self.request(payload, 0)
        self.request(header + line.ljust(65536) + b"\0", 0, "--shell", "zsh")
        for invalid in (b"", header, payload[:-1], payload + b"x", payload + b"\0",
                        header + line.ljust(65537) + b"\0", header + b"\xff\0",
                        header + line + b"\r\0", header + line + b"\n\0",
                        b"-1\0abc\0", b"0000000000001\0abc\0", b"4\0abc\0",
                        b"2\0\xc3\xa9\0", b"1\0a\0b\0"):
            with self.subTest(size=len(invalid)):
                self.assertEqual(self.request(invalid, 1)["status"], "rejected")
        for key in ("CLI_HELP_LINE", "CLI_HELP_POINT"):
            self.assertEqual(self.request(payload, 1, **{key: ""})["code"], "invalid_request")
        self.request(payload, 2, "--request-fd", "3")
        self.request(payload, 2, "--request-fd", "4")

    def test_timeout_wrong_type_and_close_before_resolution(self):
        import main
        with patch.dict(os.environ, {}, clear=True):
            reader, writer = os.pipe()
            try:
                os.write(writer, b"0\0\0")
                with patch.object(main, "REQUEST_TIMEOUT", 0.02), self.assertRaises(HelpError):
                    main.buffer_input(reader)
                with self.assertRaises(OSError):
                    os.fstat(reader)
            finally:
                os.close(writer)
            with tempfile.TemporaryFile() as regular, self.assertRaises(HelpError):
                main.buffer_input(os.dup(regular.fileno()))
            reader, writer = os.pipe()
            os.write(writer, b"2\0\xc3\xa9a\0")
            os.close(writer)
            self.assertEqual(main.buffer_input(reader), ("éa", 2))
            with self.assertRaises(OSError):
                os.fstat(reader)
            with self.assertRaises(HelpError):
                main.buffer_input(reader)


class PassiveDiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.environment = patch.dict(os.environ, {"CLI_HELP_DRIVERS": str(ROOT / "config/drivers.example"),
            "CLI_HELP_DISCOVERY": "auto", "CLI_HELP_CACHE_DIR": str(self.folder / "absent-cache"),
            "CLI_HELP_PROFILES": "", "CLI_HELP_CONFIG": ""})
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_passive_modes_never_launch_probes_or_write_files(self):
        original_open = io.open

        def read_only(file, mode="r", *args, **kwargs):
            self.assertFalse(any(character in mode for character in "wax+"), mode)
            return original_open(file, mode, *args, **kwargs)

        with patch("subprocess.Popen", side_effect=AssertionError("Process started")), \
                patch("discovery.run_probe", side_effect=AssertionError("Probe started")), \
                patch("discovery.write_cache", side_effect=AssertionError("Cache written")), \
                patch("os.mkdir", side_effect=AssertionError("Directory created")), \
                patch("os.replace", side_effect=AssertionError("File replaced")), patch("io.open", side_effect=read_only):
            health = doctor(ROOT)
            ready = explain(ROOT, "rsync --ar", len("rsync --ar"))
            pending = explain(ROOT, "docker compose -f private.yml up --det", len("docker compose -f private.yml up --det"))
            for report in (health, ready, pending):
                original = copy.deepcopy(report)
                self.assertNotIn("private.yml", format_text(report))
                self.assertEqual(report, original)
        self.assertEqual(health["mode"], "doctor")
        self.assertEqual(ready["status"], "ready")
        self.assertEqual(ready["profile"]["kind"], "bundled")
        self.assertEqual(pending["resolved_command"], ["docker", "compose", "up"])
        self.assertEqual(pending["code"], "discovery_required")
        self.assertFalse((self.folder / "absent-cache").exists())

    def diagnostic_cli(self, *args, line="", **variables):
        """Run the public passive interface with captured streams and a controlled cursor."""
        env = dict(os.environ, CLI_HELP_LINE=line, CLI_HELP_POINT=str(len(line)), LC_ALL="C.UTF-8")
        env.update(variables)
        return subprocess.run([sys.executable, str(ROOT / "cli_help/main.py"), *args], env=env,
                              capture_output=True, text=True, timeout=15)

    def test_edit_boundaries_in_both_passive_formats(self):
        for shell in ("bash", "zsh"):
            for prefix, status, code, advice in (
                    ("rsync --", "rejected", "active_delimiter", "before the --"),
                    ("git log -n", "ready", "option_value_protected", "manually")):
                for fmt in ("text", "json"):
                    result = self.diagnostic_cli("--explain", "--shell", shell, "--format", fmt,
                                                 line=prefix + " " + SECRET, CLI_HELP_POINT=str(len(prefix)))
                    self.assertEqual(result.returncode, int(status == "rejected"), result)
                    for phrase in (status, code, advice):
                        self.assertIn(phrase, result.stdout)
                    self.assertNotIn(SECRET, result.stdout + result.stderr)

    def test_text_and_json_status_parity_and_private_inputs(self):
        for mode, line, env, status, fragments in (
            ("--doctor", "", {"PATH": str(self.folder)}, 1,
             ("attention_required", "Required  bash unavailable", "Optional  man unavailable", "PATH")),
            ("--doctor", "", {"CLI_HELP_ESCAPE_DELAY": SECRET}, 1,
             ("invalid_escape_delay", "CLI_HELP_ESCAPE_DELAY", "20-1000")),
            ("--explain", "git log --pretty", {}, 0,
             ("ready", "context_valid", "Command  git log", "Profile  bundled", "git-log.json", "Route  built in")),
            ("--explain", "docker compose -f " + SECRET + " up --det", {"CLI_HELP_DISCOVERY": "off"}, 0,
             ("needs_discovery", "discovery_disabled", "docker compose up", "Route  configured", "CLI_HELP_DISCOVERY")),
            ("--explain", "missing-fixture-command --", {"PATH": str(self.folder)}, 0,
             ("discovery_required", "executable missing", "PATH")),
            ("--explain", "git " + SECRET + " --", {}, 1,
             ("rejected", "unsupported_subcommand", "driver route")),
            ("--explain", "rsync -- " + SECRET + " --ar", {}, 1,
             ("end_of_options", "before the -- delimiter")),
            ("--explain", "rsync --ar", {"CLI_HELP_POINT": SECRET}, 1,
             ("invalid_cursor", "character offset")),
        ):
            with self.subTest(mode=mode, fragments=fragments):
                default = self.diagnostic_cli(mode, line=line, **env)
                explicit = self.diagnostic_cli("--format", "json", mode, line=line, **env)
                text = self.diagnostic_cli(mode, "--format", "text", line=line, **env)
                for result in (default, explicit, text):
                    self.assertEqual(result.returncode, status, result)
                    self.assertEqual(result.stderr, "")
                    self.assertNotIn(SECRET, result.stdout)
                self.assertEqual(default.stdout, explicit.stdout)
                self.assertEqual(json.loads(default.stdout)["schema_version"], 1)
                for fragment in fragments:
                    self.assertIn(fragment, text.stdout)
        self.assertFalse((self.folder / "absent-cache").exists())

    def test_invalid_format_or_nonpassive_mode_rejected_before_dispatch(self):
        for args in (("--doctor", "--format", SECRET), ("--explain", "--format"),
                     ("--bash", "--format", "text"), ("--check", "--format", "json"),
                     ("--discover", SECRET, "--format", "text")):
            result = self.diagnostic_cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertNotIn(SECRET, result.stderr)

    def test_text_escapes_configuration_paths_and_omits_contents(self):
        config = self.folder / "broken\n\x1b[31m.json"
        config.write_text(json.dumps({"keys": {SECRET: ["z"]}}))
        result = self.diagnostic_cli("--doctor", "--format=text", CLI_HELP_CONFIG=str(config))
        self.assertEqual(result.returncode, 1)
        self.assertIn("configuration_invalid", result.stdout)
        self.assertIn("CLI_HELP_CONFIG", result.stdout)
        self.assertIn("keybindings", result.stdout)
        self.assertIn(r"broken\n\x1b[31m", result.stdout)
        self.assertNotIn(SECRET, result.stdout + result.stderr)
        self.assertNotIn("\x1b", result.stdout)

    def test_failure_section_does_not_change_json_or_expose_rejected_values(self):
        invalid = self.folder / "café"
        invalid.mkdir()
        (invalid / "bad.json").write_text(json.dumps({"command": SECRET}))
        for name, value in (("CLI_HELP_DRIVERS", str(invalid)), ("CLI_HELP_PROFILES", str(invalid)),
                            ("CLI_HELP_DISCOVERY", SECRET), ("CLI_HELP_CACHE_TTL", SECRET)):
            with self.subTest(variable=name), patch.dict(os.environ, {name: value}):
                for mode in ("--doctor", "--explain"):
                    text = self.diagnostic_cli(mode, "--format=text", line="git log --", PYTHONIOENCODING="ascii")
                    self.assertEqual(text.returncode, 1)
                    self.assertIn(name, text.stdout)
                    self.assertNotIn(SECRET, text.stdout + text.stderr)
                    self.assertEqual(text.stderr, "")
                self.assertNotIn("section", doctor(ROOT)["configuration"])
                self.assertNotIn("section", explain(ROOT, "git log --", 10))

    def test_pending_values_unknown_prefixes_and_operands_are_not_reported(self):
        lines = ["kubectl --token=" + SECRET + " get --", "sudo --bad=" + SECRET + " rsync --",
                 "env --bad=" + SECRET + " rsync --", "git " + SECRET + " --",
                 "env PYTHON" + SECRET + "=private rsync --", "rsync --exclude='" + SECRET + "' --ar",
                 "docker compose -f " + SECRET + ".yml --profile debug up --det"]
        for line in lines:
            with self.subTest(line=line):
                report = explain(ROOT, line, len(line))
                self.assertNotIn(SECRET, json.dumps(report))
                self.assertNotIn(line, json.dumps(report))
                self.assertNotIn(SECRET, format_text(report))
        registry = load_driver_registry(ROOT / "config/drivers.example")
        with self.assertRaises(HelpError) as raised:
            find_context(lines[0], len(lines[0]), [], driver_registry=registry)
        self.assertEqual(raised.exception.code, "unsupported_option")
        self.assertNotIn(SECRET, str(raised.exception))
        self.assertNotIn(SECRET, str(ProbeExitError(9, SECRET)))

    def test_custom_profile_provenance_and_configuration_failures_are_safe(self):
        profiles = self.folder / "profiles"
        profiles.mkdir()
        profile = copy.deepcopy(LEAF)
        (profiles / "custom.json").write_text(json.dumps(profile))
        with patch.dict(os.environ, {"CLI_HELP_PROFILES": str(profiles)}):
            line = "docker compose -f private.yml up --det"
            report = explain(ROOT, line, len(line))
            self.assertEqual(report["profile"], {"kind": "custom", "file": str(profiles / "custom.json")})
            (profiles / "custom.json").write_text('{"command":"' + SECRET + '"}')
            self.assertNotIn(SECRET, json.dumps(doctor(ROOT)))
            self.assertNotIn(SECRET, json.dumps(explain(ROOT, line, len(line))))

    def test_cli_diagnostics_do_not_create_bytecode_or_echo_rejected_cursor(self):
        runtime = self.folder / "runtime"
        import shutil
        shutil.copytree(ROOT / "cli_help", runtime / "cli_help", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / "profiles", runtime / "profiles")
        environment = dict(os.environ)
        environment.pop("PYTHONDONTWRITEBYTECODE", None)
        for mode in ("--doctor", "--explain"):
            environment.update(CLI_HELP_LINE="rsync --ar", CLI_HELP_POINT=SECRET if mode == "--explain" else "10")
            result = subprocess.run([sys.executable, str(runtime / "cli_help/main.py"), mode],
                                    env=environment, capture_output=True, text=True, timeout=15)
            self.assertNotIn(SECRET, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)["mode"], mode[2:])
            result = subprocess.run([sys.executable, str(runtime / "cli_help/main.py"), mode, "--format", "text"],
                                    env=environment, capture_output=True, text=True, timeout=15)
            self.assertNotIn(SECRET, result.stdout + result.stderr)
            self.assertIn(mode[2:].capitalize(), result.stdout)
        self.assertFalse(list(runtime.rglob("*.pyc")))
        result = subprocess.run([sys.executable, str(ROOT / "cli_help/main.py"), "--doctor", "--bad=" + SECRET],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(SECRET, result.stdout + result.stderr)

    def test_normal_cli_errors_omit_pending_values_and_invalid_cursor(self):
        for line, point in [("kubectl --token=" + SECRET + " get --", None),
                            ("sudo --bad=" + SECRET + " rsync --", None),
                            ("git " + SECRET + " --", None), ("rsync --ar", SECRET)]:
            environment = dict(os.environ, CLI_HELP_LINE=line, CLI_HELP_POINT=point or str(len(line)))
            result = subprocess.run([sys.executable, "-B", str(ROOT / "cli_help/main.py"), "--bash"],
                                    env=environment, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertNotIn(SECRET, result.stderr)


if __name__ == "__main__":
    unittest.main()
