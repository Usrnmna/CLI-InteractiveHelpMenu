"""Passive configuration and context reports without discovery or persistence."""

import hashlib
import importlib.util
import json
import locale
import math
import os
from pathlib import Path
import shutil
import sys
import time

from command_paths import help_route, load_driver_registry
from core import VALUE_ADVICE, find_context, load_profiles, read_json, tokenize, validate_profile
from discovery import (CACHE_VERSION, Settings, cache_identity,
                       module_help_route, read_cache_document)
from errors import HelpError


MAX_CACHE_INSPECTION = 128
REFRESH_GUIDANCE = "Use --discover with the documented command path and --refresh for an explicit active lookup."


def configured_paths(root, expand=True):
    """Report only explicitly selected configuration locations, never other environment values."""
    paths = {"bundled_profiles": str(root / "profiles")}
    for field, variable in (("custom_profiles", "CLI_HELP_PROFILES"), ("drivers", "CLI_HELP_DRIVERS"), ("keys", "CLI_HELP_CONFIG")):
        value = os.environ.get(variable)
        try:
            paths[field] = str(Path(value).expanduser()) if value and expand else value or None
        except RuntimeError as error:
            raise HelpError("A selected configuration location cannot be expanded; inspect the profile, driver, and key paths.",
                            "configuration_invalid") from error
    return paths


def load_configuration(root, *, failure=None):
    """Load runtime data once. Optionally identify a failing section without exposing its values."""
    section = "paths"
    try:
        paths = configured_paths(root)
        section = "profiles"
        profiles = load_profiles(root / "profiles", Path(paths["custom_profiles"]) if paths["custom_profiles"] else None)
        section = "drivers"
        drivers = load_driver_registry(Path(paths["drivers"]) if paths["drivers"] else None)
        section = "discovery"
        return profiles, drivers, Settings.from_environment(), paths
    except (OSError, ValueError, ImportError, RuntimeError):
        if failure is not None:
            failure["section"] = section
        raise


def driver_selection(root, paths):
    """Describe explicit activation without inferring provenance from copied content."""
    selected = paths["drivers"]
    supplied = root / "config/drivers.example"
    return {"source": "CLI_HELP_DRIVERS" if selected else "built_in",
            "directory": selected, "composition": "built_in_then_one_directory",
            "supplied_directory": str(supplied), "supplied_available": supplied.is_dir(),
            "supplied_selected": bool(selected and Path(selected).resolve() == supplied.resolve()),
            "detail": "One explicit directory overlays built-in routes. Copied collections are custom selections; no automatic layering occurs."}


def route_provenance(command, invocation, registry, static_profile=False):
    """Report route ownership without disclosing arbitrary configured operands.

    Drivers may contain private constant arguments or custom manual aliases.
    Only known documentation selectors and resolved command words are displayed;
    the original route remains unchanged for explicitly configured discovery.
    static_profile indicates an exact profile match for the selected path.
    """
    if invocation.builtin and not static_profile:
        return {"kind": "bash_builtin", "help_topic": invocation.builtin, "manual": "bash-builtins"}
    if invocation.module:
        arguments, manual = module_help_route(invocation.module, tuple(command[1:]), invocation.interpreter_options)
        return {"kind": "module_adapter", "help_arguments": list(arguments), "manual": manual}
    name, *words = command
    driver = registry.get(name)
    try:
        route = help_route(name, tuple(words), registry)
    except ValueError:
        return {"kind": "profile_only" if static_profile else "unconfigured", "help_arguments": [], "manual": None,
                "detail": ("An explicit static profile supplies this path; automatic discovery is unconfigured."
                           if static_profile else "An explicit static profile or driver route is required for this path.")}
    arguments = list(route.arguments)
    if name == "pytest" and not words:
        # Match discovery's mandatory project/plugin isolation override.
        arguments = ["--help", "--noconftest"]
    public_words = {"help", "--help", "-h", "-help", "all", "flags", "--noconftest", *words}
    displayed_arguments = [word if word in public_words else "<redacted>" for word in arguments]
    public_manual = route.manual is None or route.manual in {name, "-".join(command)}
    built_in = name in load_driver_registry()
    result = {"kind": "configured" if route.source else "built_in" if built_in else "generic",
              "help_arguments": displayed_arguments, "help_arguments_redacted": displayed_arguments != arguments,
              "manual": route.manual if public_manual else "<redacted>", "manual_redacted": not public_manual,
              "stop_at_positional": route.stop_at_positional,
              "stop_at_options": list(route.stop_at_options)}
    if name == "pytest" and not words:
        result["help_override"] = "pytest_no_conftest"
    if name == "yarn" and words == ["run"]:
        result["help_arguments_pending_identity"] = True
    if route.source:
        result["file"] = route.source
    if driver:
        result["global_options"] = {"composition": "built_in_union_overlay" if built_in else "configured",
                                    "overlay_file": driver.source}
    return result


def source_warning_codes(warnings):
    """Classify stored warnings into fixed labels without returning cached prose."""
    rules = (("timed out", "source_timeout"), ("exceeded", "source_output_limit"),
             ("Cannot start", "source_start_failed"), ("No option declarations", "source_unparsed"),
             ("man executable is unavailable", "manual_unavailable"),
             ("Module identity", "module_identity_unverified"),
             ("System module manuals", "system_manual_version_unverified"))
    result = set()
    for warning in warnings if isinstance(warnings, list) else []:
        matched = {code for fragment, code in rules if isinstance(warning, str) and fragment in warning}
        result.update(matched or {"source_warning"})
    return sorted(result)


def shell_locale_is_utf8():
    """Inspect the environment's CTYPE encoding independently of Python UTF-8 mode.

    Locale changes are process-local and restored before returning. Python's
    preferred encoding can be UTF-8 while Bash still uses the ASCII C locale.
    """
    previous = locale.setlocale(locale.LC_CTYPE)
    try:
        locale.setlocale(locale.LC_CTYPE, "")
        encoding = (locale.nl_langinfo(locale.CODESET) if hasattr(locale, "nl_langinfo")
                    else locale.getpreferredencoding(False))
        return encoding.lower().replace("-", "") == "utf8"
    except (locale.Error, ValueError):
        return False
    finally:
        locale.setlocale(locale.LC_CTYPE, previous)


def doctor(root, *, shell="bash", include_section=False):
    """Inspect requirements and data; availability does not establish executable versions."""
    paths = configured_paths(root, expand=False)
    checks = []

    def check(name, success, detail, required=True):
        checks.append({"name": name, "status": "ok" if success else "unavailable",
                       "detail": detail, "required": required})

    check("linux", sys.platform.startswith("linux"), "The interactive runtime requires Linux.")
    check("python", sys.version_info >= (3, 10), "Python 3.10 or newer is required.")
    check("utf8", shell_locale_is_utf8(), "A UTF-8 shell locale is required; Python UTF-8 mode alone is insufficient.")
    check("curses", importlib.util.find_spec("_curses") is not None,
          "Curses availability is inspected without attaching a terminal.")
    for name in (("zsh", "man") if shell == "zsh" else ("bash", "stty", "man")):
        checks.append({"name": name, "status": "available" if shutil.which(name) else "unavailable",
                       "executable": shutil.which(name), "required": name != "man",
                       "detail": "Availability only; no program was started. Bash 4.4+ is required." if name == "bash" else "Availability only; no program was started."})
    check("terminal", os.isatty(0) and os.isatty(1), "No terminal was opened; redirected diagnostic output is supported.", False)
    failure = {}
    try:
        profiles, drivers, settings, paths = load_configuration(root, failure=failure)
        failure["section"] = "keys"
        from ui import load_keys, escape_delay
        load_keys(Path(paths["keys"]) if paths["keys"] else None)
        failure.clear()
        configuration = {"status": "valid", "profiles": len(profiles), "drivers": len(drivers),
                         "escape_delay_ms": escape_delay(),
                         "driver_selection": driver_selection(root, paths),
                         "discovery_mode": settings.mode, "source_timeout_seconds": settings.timeout,
                         "cache_ttl_seconds": settings.cache_ttl,
                         "cache_directory": str(settings.cache_dir) if settings.cache_dir else None}
    except (HelpError, OSError, ValueError, ImportError, RuntimeError, RecursionError) as error:
        code = "invalid_escape_delay" if getattr(error, "code", None) == "invalid_escape_delay" else "configuration_invalid"
        configuration = {"status": "invalid", "code": code,
                         "detail": "Inspect the selected profile, driver, key, and discovery settings; no configuration content is included."}
        if include_section:
            configuration.update(failure)
    failed = configuration["status"] != "valid" or any(item["required"] and item["status"] == "unavailable" for item in checks)
    return {"schema_version": 1, "mode": "doctor", "status": "attention_required" if failed else "ok",
            "paths": paths, "checks": checks, "configuration": configuration,
            "execution": "passive; executable versions and interactive rendering are unverified"}


def inspect_cache(command, executable_word, invocation, settings, registry):
    """Read bounded candidate envelopes; unperformed identity probes remain explicit.

    Module and guarded-tool cache keys depend on active version evidence. Passive
    inspection may locate a candidate but never declares that evidence current.
    No cached prose, arbitrary warnings, or subprocess output enters the report.
    """
    summary = {"status": "disabled", "ttl_seconds": settings.cache_ttl,
               "freshness": "ttl_and_executable_identity", "refresh_guidance": REFRESH_GUIDANCE}
    if invocation.module and settings.mode == "auto":
        summary["freshness"] = "fixed_module_version_before_each_cache_read; unchanged-version edits require TTL or refresh"
    if settings.mode == "off" or not settings.cache_ttl or settings.cache_dir is None:
        return summary, None
    name = Path(executable_word).name
    guarded = name in {"yq", "yarn", "esptool", "esptool.py"}
    needs_identity = guarded or bool(invocation.module and settings.mode == "auto")
    manual_scope = None
    if invocation.module:
        arguments, manual_name = module_help_route(invocation.module, tuple(command[1:]), invocation.interpreter_options)
    else:
        try:
            route = help_route(name, tuple(command[1:]), registry)
        except ValueError:
            summary["status"] = "not_applicable"
            summary["detail"] = "No automatic discovery route is configured for this command path."
            summary["refresh_guidance"] = "Supply or edit an explicit static profile, or configure a reviewed driver route."
            return summary, None
        arguments, manual_name = list(route.arguments), route.manual
        manual_scope = route.manual_scope
        if name == "pytest" and len(command) == 1:
            arguments = ["--help", "--noconftest"]
    executable = shutil.which(executable_word)
    if not executable:
        summary["status"] = "executable_missing"
        return summary, None
    manual = shutil.which("man")
    expected = cache_identity(command, os.path.abspath(executable), arguments, manual_name,
                              os.path.abspath(manual) if manual else None, settings,
                              invocation.module, invocation.interpreter_options, manual_scope)
    summary["status"] = "miss"
    candidates = []
    try:
        if needs_identity:
            # Iteration is bounded even when a cache directory contains many entries.
            from itertools import islice
            candidates = list(islice(settings.cache_dir.glob("*.json"), MAX_CACHE_INSPECTION + 1))
            summary["inspection_limited"] = len(candidates) > MAX_CACHE_INSPECTION
            candidates = candidates[:MAX_CACHE_INSPECTION]
        else:
            digest = hashlib.sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest()
            candidates = [settings.cache_dir / (digest + ".json")]
        matches = []
        for path in candidates:
            try:
                document = read_cache_document(path)
                identity = document["identity"]
                compared = {key: value for key, value in expected.items() if not (guarded and key == "help_arguments")}
                if not isinstance(identity, dict) or any(identity.get(key) != value for key, value in compared.items()):
                    continue
                if identity.get("version") != CACHE_VERSION:
                    continue
                profile = document["profile"]
                validate_profile(profile, path)
                if profile["command"] != list(command):
                    continue
                age = time.time() - document["created"]
                if not math.isfinite(age) or age < 0:
                    continue
                matches.append((age, profile))
            except (OSError, ValueError, KeyError, TypeError, RecursionError):
                continue
        if not matches:
            return summary, None
        age, profile = min(matches, key=lambda entry: entry[0])
        fresh = age < settings.cache_ttl
        discovery = profile.get("discovery", {})
        warnings = discovery.get("warnings", []) if isinstance(discovery, dict) else []
        summary.update({"status": ("candidate_requires_verification" if needs_identity else "available") if fresh else "expired",
                        "age_seconds": round(age, 3), "source_warning_count": len(warnings) if isinstance(warnings, list) else 0,
                        "source_warnings": source_warning_codes(warnings)})
        return summary, profile if fresh else None
    except OSError:
        summary["status"] = "unavailable"
        return summary, None


def profile_origin(profile_path, paths):
    """Locate exact static-profile provenance without exposing profile contents."""
    for kind, directory in (("custom", paths["custom_profiles"]), ("bundled", paths["bundled_profiles"])):
        if directory:
            for path in sorted(Path(directory).glob("*.json")):
                document = read_json(path)
                if isinstance(document, dict) and document.get("command") == list(profile_path):
                    return {"kind": kind, "file": str(path)}
    return {"kind": "discovery_required"}


def explain(root, line, point, *, shell="bash", include_section=False):
    """Explain the buffer/cursor using the real context validator and no target probes."""
    report = {"schema_version": 1, "mode": "explain", "status": "rejected",
              "code": "configuration_invalid", "execution": "passive; pending input omitted"}
    try:
        profiles, registry, settings, paths = load_configuration(root, failure=report if include_section else None)
        report["driver_selection"] = driver_selection(root, paths)
        tokens = tokenize(line)
        observed = {}

        def observe(command, profile_path, invocation):
            origin = profile_origin(profile_path, paths)
            static_profile = origin["kind"] in {"bundled", "custom"}
            cache, cached_profile = (({"status": "not_applicable"}, None) if invocation.builtin and not static_profile else
                                     inspect_cache(command, tokens[invocation.executable_index].value,
                                                   invocation, settings, registry))
            observed.update({"cache_profile": cached_profile, "invocation": invocation})
            report.update({"resolved_command": list(command), "profile": origin,
                           "route": route_provenance(command, invocation, registry, static_profile),
                           "cache": cache, "discovery_mode": settings.mode})

        def passive_lookup(executable, subcommands=(), **module):
            if settings.mode == "off":
                raise HelpError("Discovery is disabled; an ordinary static profile is required.", "discovery_disabled")
            if report["profile"]["kind"] in {"bundled", "custom"}:
                raise HelpError("The guarded profile requires active executable verification.", "identity_verification_required")
            if observed.get("cache_profile") is not None:
                report["profile"] = {"kind": "cached"}
                return observed["cache_profile"]
            raise HelpError("Documentation requires an explicit help/manual lookup; passive inspection performs none.", "discovery_required")

        context = find_context(line, point, profiles, discover=passive_lookup, driver_registry=registry,
                               observe=observe, shell=shell)
        unverified = report.get("profile", {}).get("kind") == "cached" and report["cache"]["status"] == "candidate_requires_verification"
        report.update({"status": "metadata_unverified" if unverified else "ready",
                       "code": "identity_verification_required" if unverified else "context_valid",
                       "detail": "Cached metadata was used only for passive argument checks; active identity remains unverified." if unverified else "The editable position is valid for the available metadata; no insertion or execution occurred."})
        if context.protected_arity:
            if unverified:
                report["detail"] += " " + VALUE_ADVICE
            else:
                report.update(code="option_value_protected", detail=VALUE_ADVICE)
    except HelpError as error:
        report.update({"code": error.code, "detail": str(error) if error.code != "invalid_configuration" else "The configuration or command context is unsupported; inspect the documented constraints."})
        if error.code in {"discovery_required", "identity_verification_required", "discovery_disabled"}:
            report["status"] = "needs_discovery"
    except (OSError, ValueError, ImportError, RuntimeError, RecursionError):
        report.update({"code": "inspection_failed", "detail": "Passive inspection could not read or validate the selected configuration and cache."})
    return report


# Use fixed corrections, never raw exceptions, configured help arguments,
# cached prose or input tokens. Leave the versioned JSON reports unchanged.
RUNTIME_FIXES = {
    "linux": "Run the interactive helper on Linux.",
    "python": "Select Python 3.10 or newer with CLI_HELP_PYTHON.",
    "utf8": "Select an installed UTF-8 shell locale, then restart the shell.",
    "curses": "Use a Python build with curses support.",
    "zsh": "Make Zsh 5.9 or newer available on PATH.",
    "bash": "Make Bash 4.4 or newer available on PATH.",
    "stty": "Make stty available on PATH.",
    "man": "Install man-db if you need manual lookup.",
    "terminal": "Use an interactive terminal for Alt-H. Redirected reports are supported.",
}

SECTION_FIXES = {
    "paths": "Check home expansion in CLI_HELP_PROFILES, CLI_HELP_DRIVERS and CLI_HELP_CONFIG.",
    "profiles": "Check bundled profiles and CLI_HELP_PROFILES for unreadable files, invalid JSON or duplicate commands.",
    "drivers": "Check CLI_HELP_DRIVERS for invalid routes, duplicate drivers or conflicting argument forms.",
    "keys": "Check curses support and CLI_HELP_CONFIG for an unreadable file or conflicting keybindings.",
    "discovery": "Check CLI_HELP_DISCOVERY (auto, man or off), CLI_HELP_DISCOVERY_TIMEOUT, CLI_HELP_CACHE_DIR and CLI_HELP_CACHE_TTL.",
}

CORRECTIONS = {
    "invalid_escape_delay": "Set CLI_HELP_ESCAPE_DELAY to 20-1000 milliseconds or unset it.",
    "configuration_invalid": "Check selected paths, JSON and discovery settings, then run --check.",
    "invalid_configuration": "Check the supported command form and run --doctor to inspect configuration.",
    "invalid_driver": "Check the selected CLI_HELP_DRIVERS directory and route declarations.",
    "inspection_failed": "Check read permissions and configuration with --doctor.",
    "invalid_cursor": "Set CLI_HELP_POINT to a character offset within CLI_HELP_LINE.",
    "unsupported_shell_syntax": "Use a single simple command without expansions, pipes or redirections.",
    "unsupported_subcommand": "Check the subcommand or add a reviewed profile or driver route.",
    "unsupported_option": "Check the option spelling and its declared argument form.",
    "end_of_options": "Move the cursor before the -- delimiter.",
    "child_argument_boundary": "Move the cursor before the child command or positional boundary.",
    "discovery_disabled": "Supply a static profile or review CLI_HELP_DISCOVERY.",
    "identity_verification_required": "Verify the executable identity through normal auto discovery before relying on this metadata.",
    "collection_changed": "Repeat --check-collection and choose a backup against the new complete snapshot.",
    "collection_locked": "Check for active writers and repeat inspection after they finish. Leave locks intact.",
    "invalid_backup": "Inspect the manifest, paired declarations and target directories. Choose a valid backup.",
    "restore_requires_removal": "Review manually. This backup would require deleting a file.",
    "inspection_cancelled": "Repeat inspection when ready.",
}


def _doctor_lines(report):
    """Summarize availability, optional omissions and effective settings without rechecking the system."""
    lines = ["Doctor  " + report["status"], "Passive check. Versions and interactive rendering are unverified."]
    available = [item["name"] for item in report["checks"] if item["status"] != "unavailable"]
    if available:
        lines.append("Available  " + ", ".join(available))
    for item in report["checks"]:
        if item["status"] == "unavailable":
            label = "Required" if item["required"] else "Optional"
            lines.append(f"{label}  {item['name']} unavailable. {RUNTIME_FIXES[item['name']]}")
    config = report["configuration"]
    lines.extend(["", "Configuration  " + config["status"]])
    if config["status"] == "valid":
        selected = config["driver_selection"]
        source = "supplied examples" if selected["supplied_selected"] else selected["source"]
        if source == "built_in":
            source = "built in"
        lines.extend([f"Loaded  {config['profiles']} profiles, {config['drivers']} drivers ({source})",
                      f"Discovery  {config['discovery_mode']}   Timeout  {config['source_timeout_seconds']:g}s"
                      f"   Escape delay  {config['escape_delay_ms']}ms",
                      f"Cache  {config['cache_directory']}   TTL  {config['cache_ttl_seconds']}s"])
    else:
        code = config["code"]
        advice = SECTION_FIXES.get(config.get("section"), CORRECTIONS[code])
        lines.append(f"{code}  {advice}")
    for field, label in (("bundled_profiles", "Bundled profiles"), ("custom_profiles", "CLI_HELP_PROFILES"),
                         ("drivers", "CLI_HELP_DRIVERS"), ("keys", "CLI_HELP_CONFIG")):
        if report["paths"][field]:
            lines.append(f"{label}  {report['paths'][field]}")
    return lines


def _explain_lines(report):
    """Separate effective documentation, routing and cache evidence, even for a partial rejection."""
    code = report["code"]
    lines = [f"Explain  {report['status']}  ({code})", "Passive check. No command was run or edited."]
    cache = report.get("cache", {})
    if "resolved_command" in report:
        lines.append("Command  " + " ".join(report["resolved_command"]))
        for label, source in (("Profile", report["profile"]), ("Route", report["route"])):
            origin = source["kind"].replace("_", " ")
            if source.get("file"):
                origin += "  " + source["file"]
            lines.append(f"{label}  {origin}")
        overlay = report["route"].get("global_options", {}).get("overlay_file")
        if overlay and overlay != report["route"].get("file"):
            lines.append("Global option overlay  " + overlay)
        lines.append("Discovery  " + report["discovery_mode"])
        state = "Cache  " + cache["status"].replace("_", " ")
        if "age_seconds" in cache:
            state += f"   Age  {cache['age_seconds']}s   TTL  {cache['ttl_seconds']}s"
        lines.append(state)
        if cache.get("inspection_limited"):
            lines.append("Cache inspection was limited. Additional entries may exist.")
        if cache.get("source_warnings"):
            lines.append("Source warnings  " + ", ".join(cache["source_warnings"]))
    if report.get("section") in SECTION_FIXES:
        lines.append("Next  " + SECTION_FIXES[report["section"]])
    elif code == "context_valid":
        lines.append("The cursor position is valid for the available documentation.")
    elif code == "discovery_required":
        if report.get("route", {}).get("kind") == "unconfigured":
            lines.append("Next  Add an explicit profile or a reviewed driver route for this path.")
        elif cache.get("status") == "executable_missing":
            lines.append("Next  Check the executable on PATH or supply a static profile.")
        else:
            lines.append("Next  Supply a static profile or run an explicit active lookup with --discover and --refresh.")
    else:
        # The resolver's other reason-coded messages already give a concrete correction.
        lines.append("Next  " + (CORRECTIONS.get(code) or report["detail"]))
    return lines


def _collection_lines(report):
    """List inspection evidence or validated preview actions, omitting document and backup contents."""
    preview = report["mode"] == "preview_backup"
    title = "Backup preview" if preview else "Collection"
    status = report["status"]
    if preview and status == "preview":
        count = len(report["changes"])
        status = "1 file would change" if count == 1 else f"{count} files would change"
    lines = [f"{title}  {status}", "Read-only. No files, locks or settings changed."]
    if report["status"] == "rejected":
        code = report["code"]
        lines.append(f"{code}  " + CORRECTIONS.get(code, "Check the directory, permissions and inspection limits."))
        return lines
    lines.extend(["Directory  " + report["directory"], "Snapshot  " + report["snapshot"]])
    if preview:
        lines.append("Backup  " + report["backup"])
        for item in report["changes"]:
            lines.append(f"  {item['action']}  {item['path']}")
        if report["changes"]:
            lines.append("Stop here to decline. Applying requires a separate --recover-collection with the same ID and snapshot.")
        return lines
    if not report["inspection_complete"]:
        lines.append("Inspection incomplete. Resolve the findings and inspect again before recovery.")
    if report.get("sources"):
        lines.extend(["", "If selected over shipped defaults", "Matching routes replace built-ins. Other routes remain.",
                      "Global options merge with built-ins. Static profiles supply menu rows before discovery."])
        for item in report["sources"]:
            flag = "  [stale review]" if item["stale"] else ""
            lines.append(f"  {' '.join(item['command'])}  {item['effect']}  {item['file']}{flag}")
    if report["findings"]:
        lines.extend(["", "Findings"])
        for item in report["findings"]:
            lines.append(f"  {item['severity']}  {item['code']}  " + ", ".join(item["locations"]))
            lines.append("    " + item["detail"])
    if report["review_backups"]:
        lines.extend(["", "Backup IDs", *("  " + name for name in report["review_backups"])])
        if report["inspection_complete"] and not any(item["code"] == "lock_ownership_uncertain" for item in report["findings"]):
            lines.append("Check a choice with --preview-backup ID --expect-snapshot SNAPSHOT before recovery.")
    return lines


def format_text(report):
    """Format one passive report without I/O. Escape controls and surrogate bytes in each output line."""
    render = {"doctor": _doctor_lines, "explain": _explain_lines,
              "check_collection": _collection_lines, "preview_backup": _collection_lines}
    return "\n".join(line if line.isprintable() else ascii(line)[1:-1] for line in render[report["mode"]](report))
