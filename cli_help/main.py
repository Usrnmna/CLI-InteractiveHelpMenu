#!/usr/bin/env python3
"""Entry point and NUL-delimited Bash and Zsh buffer-edit protocol."""

import sys

# Passive modes must not create bytecode files while importing project modules.
sys.dont_write_bytecode = True

import argparse
import json
import locale
import os
from pathlib import Path

from bash_builtins import BUILTINS
from core import HelpError, find_context, insert_option, load_profiles
from discovery_settings import Settings
from git_choices import GitEdit
from command_paths import load_driver_registry


ROOT = Path(__file__).resolve().parent.parent
MAX_LINE_BYTES = 65536
REQUEST_TIMEOUT = 2.0


class SafeArgumentParser(argparse.ArgumentParser):
    """Report usage errors without echoing unrecognized arguments or their values."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "interactive-help: invalid_arguments: Invalid command-line arguments; use --help for supported forms.\n")


def read_request(fd):
    """Consume one bounded cursor-NUL-line-NUL pipe and close it before resolution.

    Require EOF even after the second field. A stalled or malformed producer
    cannot hold the editor indefinitely or supply a second request.
    """
    import select
    import stat
    import time

    try:
        with os.fdopen(fd, "rb", buffering=0) as pipe:
            if ("CLI_HELP_LINE" in os.environ or "CLI_HELP_POINT" in os.environ
                    or not stat.S_ISFIFO(os.fstat(fd).st_mode)):
                raise ValueError
            limit = MAX_LINE_BYTES + 12 + 2
            deadline = time.monotonic() + REQUEST_TIMEOUT
            data = bytearray()
            while len(data) <= limit:
                left = deadline - time.monotonic()
                if left <= 0 or not select.select([pipe], [], [], left)[0]:
                    raise ValueError
                block = pipe.read(min(8192, limit + 1 - len(data)))
                if not block:
                    break
                data.extend(block)
            if len(data) > limit or data.count(0) != 2 or not data.endswith(b"\0"):
                raise ValueError
            point, line, _ = data.split(b"\0")
            if len(line) > MAX_LINE_BYTES or b"\n" in line or b"\r" in line:
                raise ValueError
            return point.decode("ascii"), line.decode("utf-8")
    except (OSError, ValueError) as error:
        raise HelpError("Invalid or incomplete shell request.", "invalid_request") from error


def buffer_input(request_fd=None):
    """Keep legacy direct callers separate from widgets. Never retry a failed pipe."""
    if request_fd is not None:
        raw_point, line = read_request(request_fd)
    else:
        line = os.environ.get("CLI_HELP_LINE", "")
        raw_point = os.environ.get("CLI_HELP_POINT", "0")
    if not raw_point.isascii() or not raw_point.isdecimal() or len(raw_point) > 12:
        raise HelpError("Expected a character offset within the pending line.", "invalid_cursor")
    point = int(raw_point)
    if not 0 <= point <= len(line):
        raise HelpError("Expected a character offset within the pending line.", "invalid_cursor")
    return line, point


def choose_option(context, keys):
    """Attach curses to /dev/tty while reserving stdout for the edit response."""
    import curses
    from ui import run_browser

    saved_input = os.dup(0)
    saved_output = os.dup(1)
    try:
        with open("/dev/tty", "r+b", buffering=0) as terminal:
            os.dup2(terminal.fileno(), 0)
            os.dup2(terminal.fileno(), 1)
            try:
                return curses.wrapper(run_browser, context.profile, context.query, keys, choices=context.choices,
                                      recent="show_recent" in keys)
            except curses.error as error:
                raise HelpError(f"The terminal cannot display the browser: {error}") from error
    finally:
        os.dup2(saved_input, 0)
        os.dup2(saved_output, 1)
        os.close(saved_input)
        os.close(saved_output)


def print_report(report, output_format):
    """Keep the original JSON serialization unless readable output was requested."""
    if output_format == "text":
        from diagnostics import format_text
        text = format_text(report)
        # Redirected output can use a narrower encoding than a local path.
        encoding = sys.stdout.encoding or "utf-8"
        print(text.encode(encoding, "backslashreplace").decode(encoding))
    else:
        print(json.dumps(report, ensure_ascii=True, indent=2))


def private_options(parser, args):
    """Run passive policy reporting or one explicit, exact store operation.

    Return False for unrelated modes. Refuse duplicate selectors and ambiguous
    deletions before importing the store or touching a private directory.
    """
    if args.privacy_status:
        if args.flag:
            parser.error("A flag requires a command.")
        from favourites import LIMIT, PER_COMMAND, TOTAL
        print_report({
            "schema_version": 1, "mode": "privacy_status",
            "availability": "unchecked", "storage": "private local plaintext",
            "max_bytes_per_file": LIMIT, "identity": "command path and option spelling",
            "favourites": {"recording": "manual", "retention": "until removed"},
            "recent_options": {"recording": os.environ.get("CLI_HELP_RECENT_OPTIONS") == "1",
                               "scope": "bundled single-option replies",
                               "per_command": PER_COMMAND, "total": TOTAL, "retained_when_disabled": True},
            "learning": False, "shell_history": False,
        }, "json")
        return True
    for store in ("favourites", "recent_options"):
        for operation in ("list", "clear", "clear_all"):
            action = operation + "_" + store
            selection = getattr(args, action)
            if selection is None or selection is False:
                continue
            command = None if operation == "clear_all" else selection or None
            selector = "--" + action.replace("_", "-")
            if sum(word.partition("=")[0] == selector for word in sys.argv[1:]) != 1:
                parser.error("Spell out the store operation exactly once.")
            if args.flag and (not command or len(args.flag) != 1):
                parser.error("Specify one flag with an exact command.")
            for word in (command or []) + (args.flag or []):
                if not word or not word.isascii() or not word.isprintable() or " " in word:
                    parser.error("Invalid identity.")
            from favourites import clear, identities
            flag = args.flag[0] if args.flag else None
            try:
                if operation == "list":
                    print_report(identities(command, flag, recent=store == "recent_options"), "json")
                else:
                    clear(command, flag, recent=store == "recent_options")
            except (OSError, ValueError, RuntimeError) as error:
                raise HelpError("Cannot access private options. Check private storage and retry.") from error
            return True
    if args.flag:
        parser.error("A flag requires a store operation.")
    return False


def main():
    """Validate inputs, run the selector, and emit edits only after acceptance."""
    parser = SafeArgumentParser(description="Browse command help without executing the pending command.",
                                allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bash", action="store_true", help="Edit a pending Readline buffer")
    mode.add_argument("--zsh", action="store_true", help="Edit a pending ZLE buffer")
    parser.add_argument("--request-fd", choices=(3,), type=int, action="append",
                        help="Receive the cursor and line on pipe fd 3 instead of the legacy environment")
    parser.add_argument("--shell", choices=("bash", "zsh"), help="Shell for --doctor or --explain (default: bash)")
    mode.add_argument("--privacy-status", action="store_true", help="Report policy without reading private lists")
    for store in ("favourites", "recent-options"):
        mode.add_argument("--list-" + store, nargs="*", metavar="COMMAND",
                          help="Show saved identities, optionally for an exact command path")
        mode.add_argument("--clear-" + store, nargs="+", metavar="COMMAND",
                          help="Forget entries for an exact command path")
        mode.add_argument("--clear-all-" + store, action="store_true",
                          help="Forget entries for every command in this list")
    parser.add_argument("--flag", action="append", help="Select one exact spelling with --flag=--option")
    mode.add_argument("--list-commands", action="store_true", help="List available command profiles")
    mode.add_argument("--check", action="store_true", help="Validate profiles and key configuration")
    mode.add_argument("--doctor", action="store_true", help="Passively report runtime requirements and configuration")
    mode.add_argument("--explain", action="store_true", help="Explain the pending buffer without disclosing operands")
    mode.add_argument("--list-drivers", action="store_true", help="List built-in and configured driver paths")
    mode.add_argument("--import-man", metavar="COMMAND", nargs="+", help="Import manual documentation as a profile and manual-only driver")
    mode.add_argument("--scan-installed", action="store_true", help="Bulk import installed commands' manuals without executing the commands")
    mode.add_argument("--review-report", type=Path, metavar="REPORT", help="Interactively correct and preview a scan collection")
    mode.add_argument("--check-collection", type=Path, metavar="DIRECTORY", help="Passively inspect collection consistency")
    parser.add_argument("--format", choices=("json", "text"),
                        help="Output for --doctor, --explain or --check-collection (default: json)")
    parser.add_argument("--preview-backup", metavar="ID", help="Check a restoration without writes using --check-collection and --expect-snapshot")
    mode.add_argument("--recover-collection", type=Path, metavar="DIRECTORY", help="Restore a selected existing review backup after snapshot confirmation")
    parser.add_argument("--restore-backup", help="Review-backup identifier for --recover-collection")
    parser.add_argument("--expect-snapshot", help="Exact snapshot identifier from --check-collection")
    mode.add_argument("--discover", metavar="COMMAND", nargs="+", help="Print discovered help for a command and optional subcommand path as JSON")
    parser.add_argument("--refresh", action="store_true", help="Bypass the cache with --discover")
    parser.add_argument("--man-page", help="Manual page name for --import-man; defaults to the hyphenated command path")
    manual_input = parser.add_mutually_exclusive_group()
    manual_input.add_argument("--man-text", type=Path, help="Rendered UTF-8 manual text to import")
    manual_input.add_argument("--man-file", type=Path, help="Local roff or compressed manual file to render and import")
    parser.add_argument("--output-dir", type=Path, help="Destination containing profiles/ and drivers/ for import or scan")
    parser.add_argument("--replace", action="store_true", help="Allow import or scan to replace existing matching profiles/routes")
    parser.add_argument("--scan-path", action="append", type=Path, help="Inventory this directory instead of PATH; repeat for multiple directories")
    parser.add_argument("--include", action="append", help="Include executable basenames matching this glob; repeat to add patterns")
    parser.add_argument("--exclude", action="append", help="Exclude executable basenames matching this glob")
    parser.add_argument("--limit", type=int, help="Maximum manual scan jobs; zero means unlimited")
    parser.add_argument("--scan-subcommands", action="store_true", help="Also scan manual paths declared by loaded drivers")
    parser.add_argument("--strict-scan", action="store_true", help="Return failure if the scan reports entries needing adjustment")
    args = parser.parse_args()
    if args.request_fd and (len(args.request_fd) != 1 or not (args.bash or args.zsh or args.explain)):
        parser.error("Use one request pipe with --bash, --zsh or --explain")
    request_fd = 3 if args.request_fd else None
    if args.shell and not (args.doctor or args.explain):
        parser.error("--shell requires --doctor or --explain")
    if args.format and not (args.doctor or args.explain or args.check_collection):
        parser.error("--format requires passive inspection")
    if args.preview_backup is not None and not (args.check_collection and args.preview_backup and args.expect_snapshot):
        parser.error("Preview requires collection inspection, a backup and a snapshot")
    if args.recover_collection:
        if not (args.restore_backup and args.expect_snapshot):
            parser.error("Recovery requires a selected backup and inspection snapshot")
    elif args.restore_backup is not None or (args.expect_snapshot is not None and not args.preview_backup):
        parser.error("Recovery choices require --recover-collection")
    if args.refresh and not args.discover:
        parser.error("--refresh requires --discover COMMAND")
    if args.import_man and not args.output_dir:
        parser.error("--import-man requires --output-dir")
    if args.scan_installed and not args.output_dir:
        parser.error("--scan-installed requires --output-dir")
    if not args.import_man and any((args.man_page, args.man_text, args.man_file)):
        parser.error("Manual input options require --import-man")
    if not (args.import_man or args.scan_installed) and (args.output_dir or args.replace):
        parser.error("Output and replacement options require --import-man or --scan-installed")
    if not args.scan_installed and (any((args.scan_path, args.include, args.exclude, args.scan_subcommands, args.strict_scan)) or args.limit is not None):
        parser.error("Scan options require --scan-installed")
    try:
        if private_options(parser, args):
            return 0
        if args.check_collection or args.recover_collection:
            from collection import inspect_collection, preview_review_backup, restore_review_backup
            mode_name = ("preview_backup" if args.preview_backup else
                         "check_collection" if args.check_collection else "recover_collection")
            try:
                if args.preview_backup:
                    report = preview_review_backup(args.check_collection, args.preview_backup, args.expect_snapshot)
                elif args.check_collection:
                    report = inspect_collection(args.check_collection, include_sources=args.format == "text")
                else:
                    report = restore_review_backup(args.recover_collection, args.restore_backup, args.expect_snapshot)
            except (OSError, ValueError, RuntimeError, RecursionError) as error:
                report = {"schema_version": 1, "mode": mode_name,
                          "status": "rejected", "code": getattr(error, "code", "collection_unreadable"),
                          "detail": "Collection inspection or recovery was rejected; inspect paths, locks, schema validity, and snapshot freshness."}
                if getattr(error, "backup", None) is not None:
                    report["backup"] = str(error.backup)
            except KeyboardInterrupt:
                report = {"schema_version": 1, "mode": mode_name, "status": "rejected",
                          "code": "inspection_cancelled" if args.check_collection else "recovery_cancelled",
                          "detail": "Inspection was cancelled." if args.check_collection else "Recovery was cancelled; inspect the collection and retained backups before retrying."}
            print_report(report, args.format)
            return int(report["status"] in {"invalid", "rejected"})
        if args.doctor or args.explain:
            from diagnostics import doctor, explain
            if args.doctor:
                report = doctor(ROOT, shell=args.shell or "bash", include_section=args.format == "text")
            else:
                try:
                    line, point = buffer_input(request_fd)
                    report = explain(ROOT, line, point, shell=args.shell or "bash", include_section=args.format == "text")
                except HelpError as error:
                    report = {"schema_version": 1, "mode": "explain", "status": "rejected",
                              "code": error.code, "detail": str(error)}
            print_report(report, args.format)
            return int(report["status"] in {"rejected", "attention_required"})
        if args.review_report:
            from review import run_review
            return run_review(args.review_report)
        if args.scan_installed:
            from bulk_scan import scan_installed
            driver_directory = os.environ.get("CLI_HELP_DRIVERS")
            registry = load_driver_registry(Path(driver_directory).expanduser() if driver_directory else None)
            report = scan_installed(args.output_dir, args.scan_path, args.include or (), args.exclude or (),
                                    args.limit or 0, args.scan_subcommands, Settings.from_environment().timeout,
                                    args.replace, registry,
                                    progress=lambda record: print(f"{' '.join(record['command'])}: {record['status']} ({record['reason']})", file=sys.stderr))
            print(json.dumps({key: report[key] for key in ("report", "summary", "inventory_count", "inventory_warnings", "errors", "interrupted")}, indent=2))
            if report["interrupted"]:
                return 130
            return int(bool(report["errors"] or report["inventory_warnings"] or report["summary"]["failed"] or
                            args.strict_scan and report["summary"]["needs_adjustment"]))
        if args.import_man:
            from manual_import import import_manual
            result = import_manual(args.import_man, args.output_dir, args.man_page, args.man_text,
                                   args.man_file, Settings.from_environment().timeout, args.replace)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.bash or args.zsh:
            line, point = buffer_input(request_fd)
        custom = os.environ.get("CLI_HELP_PROFILES")
        bundled_commands = set()
        profiles = load_profiles(ROOT / "profiles", Path(custom).expanduser() if custom else None,
                                 bundled_commands=bundled_commands)
        driver_directory = os.environ.get("CLI_HELP_DRIVERS")
        drivers = load_driver_registry(Path(driver_directory).expanduser() if driver_directory else None)
        if args.list_drivers:
            for name, driver in sorted(drivers.items()):
                for path in sorted(driver.paths):
                    print(" ".join((name, *path)))
            return 0
        if args.list_commands:
            for profile in profiles:
                print(" ".join(profile["command"]))
            return 0
        settings = Settings.from_environment()
        if args.discover:
            from discovery import discover
            command, *path = args.discover
            if not path and command in BUILTINS:
                command, path = "builtin", [command]
            print(json.dumps(discover(command, settings, args.refresh, tuple(path), drivers), ensure_ascii=False, indent=2))
            return 0
        from ui import load_keys, escape_delay
        config = os.environ.get("CLI_HELP_CONFIG")
        keys = load_keys(Path(config).expanduser() if config else None)
        escape_delay()
        if args.check:
            print(f"Validated {len(profiles)} command profiles, {len(drivers)} drivers, browser keybindings, and discovery settings.")
            return 0
        locale.setlocale(locale.LC_ALL, "")
        if locale.getpreferredencoding(False).lower().replace("-", "") != "utf8":
            raise HelpError("A UTF-8 shell locale is required.")

        def lookup(command, subcommands=(), **invocation):
            """Load discovery only when resolution needs a probe or cache identity check."""
            from discovery import discover
            return discover(command, settings, subcommands=subcommands, driver_registry=drivers, **invocation)

        context = find_context(line, point, profiles, shell="zsh" if args.zsh else "bash",
                               discover=lookup, driver_registry=drivers, bundled_commands=bundled_commands)
        # A custom replacement loses its bundled identity at load time. A
        # discovery result must never qualify, even with the same command name.
        command = context.profile["command"]
        recent = (os.environ.get("CLI_HELP_RECENT_OPTIONS") == "1"
                  and tuple(command) in bundled_commands and "discovery" not in context.profile
                  and any(context.profile is profile for profile in profiles))
        if not recent:
            keys.pop("show_recent", None)
        selected = choose_option(context, keys)
        if selected is None:
            return 0
        line, point = insert_option(context, selected)
        response = f"{point}\0{line}\0".encode("utf-8", "surrogateescape")
        sys.stdout.buffer.write(response)
        sys.stdout.buffer.flush()
        # Emission is observable here. Shell application and execution are not.
        # Exclude marked batches, even when only one mark remains.
        if recent and (not isinstance(selected, GitEdit) or selected.value is not None):
            from favourites import record_recent
            flag = selected.flags[0] if isinstance(selected, GitEdit) else selected["flag"]
            try:
                record_recent(command, flag)
            except (OSError, ValueError, RuntimeError):
                # Bash and Zsh both discard the edit on nonzero helper exit.
                pass
        return 0
    except HelpError as error:
        message = "".join(character if character.isprintable() else " " for character in str(error))
        print(f"\ninteractive-help: {error.code}: {message}", file=sys.stderr)
        return 1
    except (OSError, ValueError, ImportError, RuntimeError, RecursionError, locale.Error):
        # Unexpected system/configuration errors can embed paths, input values,
        # or third-party output. Keep normal terminal diagnostics deterministic.
        print("\ninteractive-help: runtime_error: Check runtime availability, permissions, and configuration; use --doctor for passive inspection.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
