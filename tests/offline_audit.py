"""Check an offline target, run the prepared suite or summarize an existing audit stream."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_sandbox as sandbox


def fixture_pins(target):
    """Use the same reviewed Ubuntu package pins on both Noble interpreters."""
    pins = json.loads((sandbox.ROOT / "tests/sandbox/fixtures.json").read_text())
    return {**pins["common"], **pins["host" if target == "host" else "noble"]}


def inventory(target, archive, includes):
    """Validate bytes and modes in the actual archive, including explicitly supplied new sources."""
    pins = fixture_pins(target)
    extras = set(includes) | {Path(name) for name in pins if (sandbox.ROOT / name).is_file()}
    sandbox.snapshot(archive, extras)
    delta = sandbox.snapshot_delta(archive, "HEAD", extras, fixture_paths=pins)
    found = delta["fixtures"]
    problems = []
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
    result = subprocess.run([*command, "bash", "-c", checks], stdin=archive, text=True,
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
    for key in ("target", "snapshot", "fixtures", "environment", "image"):
        if result["plan"].get(key) != plan.get(key):
            problems.append("changed " + key)
    return problems


def audit(target, includes, run, selected, compare=None):
    """Use a single checked snapshot for preflight and optional execution. Preserve child failures."""
    start = time.monotonic()
    with tempfile.TemporaryFile() as archive:
        plan = inventory(target, archive, includes)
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
            command.extend(["bash", "tests/sandbox/fixtures.bash", target])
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--run", action="store_true", help="execute after a clean preflight")
    mode.add_argument("--compare", type=Path, metavar="EVENTS", help="compare preflight to a prior full audit")
    parser.add_argument("--selected", nargs="+", help="focused unittest modules or IDs for --run")
    mode.add_argument("--summary", type=Path, metavar="EVENTS", help="inspect a completed or interrupted audit")
    args = parser.parse_args()
    if args.summary:
        if args.target or args.include or args.run or args.selected:
            parser.error("--summary takes only the audit events file")
        result = summarize(args.summary)
        print(json.dumps(result, indent=2))
        return int(not result["passed"])
    if not args.target or (args.selected and not args.run) or os.getuid() == 0:
        parser.error("Use an ordinary user and --target. Focused selections also require --run.")
    return audit(args.target, args.include, args.run, args.selected, args.compare)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error)) from error
