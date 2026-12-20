"""Check an offline target, run the prepared suite or summarize an existing audit stream."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_sandbox as sandbox


# Skipping an installed editor or the upgrade cannot qualify a requested build.
PACKAGE_CASES = {
    "test_release_snapshot.CandidatePackageTests.test_archives_manifest_modes_and_current_source_agree",
    "test_release_snapshot.CandidatePackageTests.test_historical_install_upgrade_and_source_only_lifecycle",
    "test_release_snapshot.CandidatePackageTests.test_built_archive_github_update_uses_fixtures_and_rejects_tampering",
    "test_release_terminal.PackagedScreenTests.test_installed_parent_route_unicode_midline_resize_and_selection",
    "test_zsh.ShellFavouritesTests.test_installed_zsh_favourites_and_lifecycle",
    "test_zsh.ShellFavouritesTests.test_installed_vi_replies_preserve_pending_edit",
}


def package_inputs(release, historical):
    """Select exactly eleven candidate files and the preserved installer pair inside the checkout."""
    root = sandbox.ROOT
    directories = {}
    for role, folder in (("release", release), ("historical", historical)):
        path = root / folder
        if not path.is_dir() or path.resolve() != path or path == root:
            raise ValueError(f"Expected a real {role} directory in the checkout")
        directories[role] = path.relative_to(root).as_posix()
    version = (root / "VERSION").read_text().strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-z0-9.]+)?", version):
        raise ValueError("Invalid checkout version")
    base = "cli-interactive-help-v" + version
    artifacts = {"BUILD-INFO.json", f"cli-help-v{version}-linux-x86_64", base + "-source.tar.gz",
                 base + "-linux-x86_64.run", base + "-linux-x86_64.tar.gz"}
    names = artifacts | {name + ".checksum" for name in artifacts} | {"SHA256SUMS.checksum"}
    if {item.name for item in (root / release).iterdir()} != names:
        raise ValueError("Expected the complete first build for the checkout version")
    old = "cli-interactive-help-v0.1.1-alpha-linux-x86_64.run"
    files = {Path(directories["release"]) / name for name in names}
    files.update(Path(directories["historical"]) / name for name in (old, old + ".checksum"))
    return directories, files


def package_environment(plan):
    """Expose only sandbox paths to both the passive verifier and the actual test process."""
    if "packages" not in plan:
        return []
    return ["env", "CLI_HELP_TEST_RELEASE_DIR=/tmp/src/" + plan["packages"]["release"],
            "CLI_HELP_TEST_HISTORICAL_DIR=/tmp/src/" + plan["packages"]["historical"]]


def fixture_pins(target):
    """Use the same reviewed Ubuntu package pins on both Noble interpreters."""
    pins = json.loads((sandbox.ROOT / "tests/sandbox/fixtures.json").read_text())
    return {**pins["common"], **pins["host" if target == "host" else "noble"]}


def inventory(target, archive, includes, packages=None):
    """Validate bytes and modes in the actual archive, including explicitly supplied new sources."""
    pins = fixture_pins(target)
    extras = set(includes) | {Path(name) for name in pins if (sandbox.ROOT / name).is_file()}
    directories, files = package_inputs(*packages) if packages else (None, set())
    extras.update(files)
    sandbox.snapshot(archive, extras)
    delta = sandbox.snapshot_delta(archive, "HEAD", extras, fixture_paths=set(pins) | set(map(str, files)))
    found = delta["fixtures"]
    problems = []
    if directories:
        delta["packages"] = directories
        for path in sorted(files):
            executable = path.name.endswith((".run", "-linux-x86_64"))
            if str(path) not in found or bool(int(found[str(path)]["mode"], 8) & 0o100) != executable:
                problems.append("missing package file or incorrect executable mode: " + str(path))
    for name, expected in pins.items():
        if name not in found:
            problems.append("missing fixture: " + name)
        elif found[name] != expected:
            problems.append("fixture digest or mode mismatch: " + name)
    for name in delta["unresolved"]:
        problems.append("unresolved input: " + name)
    for name, change in delta["changes"].items():
        if change == "deleted" and name in ("tests/run.sh", "tests/sandbox/fixtures.bash", "tests/timed_unittest.py"):
            problems.append("missing runner: " + name)
    return dict(target=target, **delta, problems=problems)


def probe(plan, archive):
    """Inspect the actual interpreter and shell in isolation. Never build images or run package loaders."""
    target = plan["target"]
    if target != "host":
        plan["image"] = subprocess.check_output(
            [*sandbox.PODMAN, "image", "inspect", "--format", "{{.Id}}", sandbox.image_name(target)],
            text=True).strip()
    # The bootstrap identifies the OS, Bash and Python. Pin the same container
    # by ID for execution even if another process later reassigns the local tag.
    command = sandbox.sandbox_command(target, image=plan.get("image"))
    checks = """
        set -eu
        for tool in tmux git gcc dpkg-deb tar; do command -v "$tool" >/dev/null || exit 1; done
        uname -smr
        git --version
        tmux -V
        tests/reports/zsh-revisit/zsh-static --version
    """
    if "packages" in plan:
        # Read the extracted snapshot, never another copy of the checkout.
        checks += """
        python3 -IB - <<'PY'
import os, sys
from pathlib import Path
sys.path.insert(0, "tests")
from test_release_snapshot import verify_candidate, verify_historical
verify_candidate(Path(os.environ["CLI_HELP_TEST_RELEASE_DIR"]))
verify_historical(Path(os.environ["CLI_HELP_TEST_HISTORICAL_DIR"]))
PY
"""
    result = subprocess.run([*command, *package_environment(plan), "bash", "-c", checks], stdin=archive, text=True,
                            stdout=subprocess.PIPE, timeout=90, check=True)
    plan["environment"] = result.stdout.splitlines()
    archive.seek(0)


def summarize(path):
    """Account for ordered outcomes, skips and incomplete runs without inferring success from a prefix."""
    cases, fixtures, problems = [], [], []
    started = []
    checkpoints = {}
    active = None
    with path.open() as stream:
        for line in stream:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                problems.append("invalid or truncated event")
                break
            event = row["event"]
            if "sandbox-end" in checkpoints:
                problems.append("events after sandbox exit")
                break
            if event == "test-start":
                if active is not None:
                    problems.append("overlapping test starts")
                active = row["test"]
                started.append(active)
            elif event == "test-end":
                if row["test"] != active or not row["outcomes"]:
                    problems.append("unmatched or empty result: " + row["test"])
                cases.append(row)
                active = None
            elif event == "fixture-outcome":
                fixtures.append(row)
            elif event in ("snapshot-start", "launch", "suite-start", "discovery-end",
                           "unittest-start", "unittest-end", "suite-end", "sandbox-end"):
                if event in checkpoints:
                    problems.append("duplicate checkpoint: " + event)
                checkpoints[event] = row

    origin = checkpoints.get("snapshot-start", {})
    plan = checkpoints.get("launch", {}).get("plan", {})
    end = checkpoints.get("sandbox-end", {})
    totals = checkpoints.get("unittest-end", {})
    required = ["snapshot-start", "launch", "suite-start", "unittest-start", "unittest-end",
                "suite-end", "sandbox-end"]
    if not origin.get("selected"):
        required.insert(3, "discovery-end")
        if started != checkpoints.get("discovery-end", {}).get("tests"):
            problems.append("started IDs differ from full discovery")
    if list(checkpoints) != required or not plan.get("snapshot") or not plan.get("environment"):
        problems.append("missing or unordered audit checkpoints")
    if plan.get("target") != origin.get("target") or plan.get("unresolved") or plan.get("problems"):
        problems.append("inconsistent or incomplete target evidence")
    if active is not None or not started or len(started) != len(set(started)) or (
            [case["test"] for case in cases] != started or totals.get("tests_run") != len(cases)):
        problems.append("incomplete or duplicate test results")
    if fixtures:
        problems.append("fixture outcomes require review")
    if plan.get("packages"):
        required_cases = PACKAGE_CASES.intersection(started) if origin.get("selected") else PACKAGE_CASES
        verified = {case["test"] for case in cases if case["outcomes"] and
                    all(outcome["status"] == "pass" for outcome in case["outcomes"])}
        for name in sorted(required_cases - verified):
            problems.append("unverified package check: " + name)
    outcomes = [item for case in cases for item in case["outcomes"]] + fixtures
    skipped = sum(item["status"] == "skip" for item in outcomes)
    if skipped != totals.get("skipped") or any(
            item["status"] == "skip" and not item.get("reason") for item in outcomes):
        problems.append("missing skip evidence")
    failed = (any(item["status"] not in ("pass", "skip", "expected-failure") for item in outcomes)
              or any(totals.get(field) for field in ("failures", "errors", "unexpected_successes")))
    code = end.get("exit_code")
    suite_code = checkpoints.get("suite-end", {}).get("exit_code")
    seconds = end["monotonic"] - origin["monotonic"] if end and origin else None
    passed = not problems and not failed and code == suite_code == 0 and seconds is not None and seconds >= 0
    return dict(plan=plan, selected=origin.get("selected"), seconds=seconds, exit_code=code,
                suite_exit=suite_code, passed=passed, problems=problems, unfinished=active,
                totals=totals, skipped=skipped, fixtures=fixtures, cases=cases)


def compare_run(plan, result):
    """Explain why an earlier full target cannot count toward this snapshot. Never skip tests."""
    problems = []
    if not result["passed"] or result["selected"]:
        problems.append("prior evidence is not a successful full run")
    for key in ("target", "snapshot", "fixtures", "environment", "image", "packages"):
        if result["plan"].get(key) != plan.get(key):
            problems.append("changed " + key)
    return problems


def audit(target, includes, run, selected, compare=None, packages=None):
    """Use a single checked snapshot for preflight and optional execution. Preserve child failures."""
    start = time.monotonic()
    with tempfile.TemporaryFile() as archive:
        plan = inventory(target, archive, includes, packages)
        if not plan["problems"]:
            try:
                probe(plan, archive)
            except (OSError, subprocess.SubprocessError) as error:
                plan["problems"].append(f"target probe failed: {error}")
        if compare and not plan["problems"]:
            plan["problems"].extend(compare_run(plan, summarize(compare)))
        print(json.dumps(plan, indent=2), flush=True)
        if plan["problems"] or not run:
            return int(bool(plan["problems"]))

        timing = sandbox.SandboxTiming(target)
        if timing.report is None:
            return 1
        path = Path(timing.report.name)
        try:
            timing.event("snapshot-start", monotonic=start, target=target, selected=selected)
            command = sandbox.sandbox_command(target, timing.stream, image=plan.get("image"))
            command.extend([*package_environment(plan), "bash", "tests/sandbox/fixtures.bash", target])
            if selected:
                command.extend(["--selected", *selected])
            timing.event("launch", plan=plan)
            code = timing.run(command, archive)
            timing.event("sandbox-end", exit_code=code)
        finally:
            timing.close()
    summary = summarize(path)
    output = path.with_name("summary.json")
    output.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Audit summary: {output}", file=sys.stderr)
    return code or int(not summary["passed"])


def main():
    """Preflight by default. Summary mode reads an existing stream without launching a sandbox."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["host", *sandbox.TARGETS])
    parser.add_argument("--include", action="append", default=[], type=Path, metavar="FILE")
    parser.add_argument("--release-dir", type=Path, help="First build inside the checkout, paired with --historical-dir")
    parser.add_argument("--historical-dir", type=Path, help="Preserved v0.1.1-alpha upgrade fixture directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--run", action="store_true", help="execute after a clean preflight")
    mode.add_argument("--compare", type=Path, metavar="EVENTS", help="compare preflight to a prior full audit")
    parser.add_argument("--selected", nargs="+", help="focused unittest modules or IDs for --run")
    mode.add_argument("--summary", type=Path, metavar="EVENTS", help="inspect a completed or interrupted audit")
    args = parser.parse_args()
    if bool(args.release_dir) != bool(args.historical_dir):
        parser.error("Supply --release-dir and --historical-dir together")
    packages = (args.release_dir, args.historical_dir) if args.release_dir else None
    if args.summary:
        if args.target or args.include or args.run or args.selected or packages:
            parser.error("--summary takes only the audit events file")
        result = summarize(args.summary)
        print(json.dumps(result, indent=2))
        return int(not result["passed"])
    if not args.target or (args.selected and not args.run) or os.getuid() == 0:
        parser.error("Use an ordinary user and --target. Focused selections also require --run.")
    return audit(args.target, args.include, args.run, args.selected, args.compare, packages)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error)) from error
