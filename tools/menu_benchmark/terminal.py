"""Interleave fresh Bash or Zsh helpers and time their complete decoded frames."""

import codecs
import fcntl
import json
import os
import select
import shutil
import shlex
import struct
import subprocess
import sys
import tempfile
import termios
import time
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

report = Path(os.environ["MENU_BENCH_DIR"]).resolve()
old = report / "before"
oracle = Path(sys.argv[2]) if sys.argv[1:2] == ["--frames"] else old
sys.path[:0] = [str(oracle / part) for part in ("tests", "tools", "cli_help")]

import test_bash_pty as bash
import ui
from capture_readme_media import TerminalScreen, TerminalStream
from test_discovery import make_commands
from test_numerical_presentation import (
    CellScreen,
    first_option,
    specimen,
    synthetic_node,
)

cases = {
    "ffmpeg": "ffmpeg ",
    "map": "ffmpeg -map",
    "timeout": "ffmpeg -rw_timeout",
    "rsync": "rsync --ar",
    "fzf": "fzf ",
    "small": "git worktree remove ",
    "custom": "rsync ",
    "miss": "discover-tool --al",
    "hit": "discover-tool --al",
}
# Explicit cases start with an empty filter so each unit search is cold.
filters = {
    "filter-large": ("ffmpeg ", "a"),
    "filter-names": ("ffmpeg ", "a"),
    "filter-sparse": ("ffmpeg ", "bps"),
    "filter-bps": ("ffmpeg ", "bps"),
    "filter-ms": ("ffmpeg ", "ms"),
    "filter-bytes": ("ffmpeg ", "B/s"),
    "filter-literal": ("ffmpeg ", "-map"),
    "filter-equals": ("rsync ", "--exclude"),
    "filter-miss": ("ffmpeg ", "zzzz999"),
    "filter-small": ("git worktree remove ", "--force"),
}
# Keep the historical comparison usable with snapshots predating Git and favourites.
startup = os.environ.get("MENU_BENCH_STARTUP") == "1"
if startup:
    cases["color"] = "git log --color"
keys = ui.load_keys(None)


def frames(profile, query, apply_filter="", case=""):
    """Prepare the expected full-screen cells outside the measured helper."""
    if startup:
        from git_choices import reviewed_choices
        # U6 shares the saved-list panel with recent options. Older P2
        # snapshots still use the dedicated favourites panel.
        saved_panel = ui.OptionListPanel if hasattr(ui, "OptionListPanel") else ui.FavouritePanel
        browser = ui.Browser(profile, query, choices=reviewed_choices(profile, (), (), query))
    else:
        browser = ui.Browser(profile, query)
    # Match the helper's empty, readable store in each disposable data home.
    if hasattr(browser, "saved"):
        browser.saved = set()
    searching = False
    height, width = 24, 100
    steps = []

    def record(action, key, panel=None):
        """Append only transitions that produce distinguishable decoded cells."""
        window = CellScreen(height, width)
        if panel is None:
            ui.draw(window, browser, keys, searching)
        elif isinstance(panel, saved_panel):
            panel.draw(window, browser, keys)
        else:
            ui.draw_choices(window, browser, keys, panel)
        rows = [" " * width for _ in range(height)]
        for (row, column, _), text in window.cells.items():
            rows[row] = rows[row][:column] + text + rows[row][column + len(text) :]
        state = [row.rstrip() for row in rows]
        if steps and state == steps[-1][2]:
            return
        steps.append((action, key, state))

    record("open", None)
    if case in ("filter-large", "filter-names"):
        # Put the largest category on screen before typing. Include that
        # navigation in the replay, separately from the filter measurements.
        categories = profile["categories"]
        largest = max(range(len(categories)), key=lambda i: len(categories[i]["options"]))
        browser.move_category(largest)
        record("largest", "l" * largest)
        if case == "filter-names":
            browser.toggle_scope()
            browser.notice = "Names only."
            record("scope", "s")
            browser.notice = ""
    if case == "filter-sparse":
        searching = True
        record("editor", "/")
        browser.set_query("audio")
        record("audio", "audio")
        searching = False
        record("single", "\n")
        browser.fixed_query, browser.query = browser.query, ""
    if apply_filter:
        searching = True
        record("search", "&" if case == "filter-sparse" else "/")
        for index, char in enumerate(apply_filter, 1):
            browser.set_query(browser.query + char)
            record("last_key" if index == len(apply_filter) else f"key_{index}", char)
        searching = False
        record("apply", "\n")
        if case == "filter-sparse":
            for action, key in (("next", "n"), ("second", "n"), ("end", "n"), ("back", "N")):
                browser.notice = ""
                browser.move_match(1 if key == "n" else -1)
                record(action, key)
            return steps
        if len(profile["categories"]) > 1:
            direction = 1 if browser.category + 1 < len(profile["categories"]) else -1
            browser.move_category(direction)
            record("category", "l" if direction == 1 else "h")
            browser.move_category(-direction)
            record("return", "h" if direction == 1 else "l")
        searching = True
        record("reopen", "/")
        browser.set_query(apply_filter + "~")
        record("miss", "~")
        browser.set_query(apply_filter)
        record("repeat", "\x7f")
        searching = False
        record("reapply", "\n")
        return steps

    if startup:
        if query == "--color":
            entries = tuple(browser.choices.values(browser.current_option()).items())
            record("chooser", "v", ui.ChoicePanel(entries, flag=query))
            record("back", "q")
        record("favourites", "F", saved_panel([], {}))
        record("return", "q")
        if profile["command"] == ["ffmpeg"]:
            # Exercise the original selection before the search clears it.
            for level in ("Detailed", "Expanded", "Simple"):
                browser.level = level
                browser.reading_anchor = None
                browser.detail_offset = 0
                record(level, "D")
                if level == "Expanded" and browser.next_detail_offset:
                    browser.reading_anchor = None
                    browser.detail_offset = 1
                    record("expanded_scroll", "]")
    searching = True
    record("search", "/")
    browser.set_query("")
    record("clear", "\x15")
    for action, ch in [("first_key", "m"), ("second_key", "s"), ("no_match", "~")]:
        browser.set_query(browser.query + ch)
        record(action, ch)
    browser.set_query("")
    record("clear_long", "\x15")
    for ch in "'ms'":
        browser.set_query(browser.query + ch)
    record("rapid_formatter", "'ms'")
    browser.set_query("")
    record("clear_formatter", "\x15")
    browser.set_query("a")
    record("short_query", "a")
    if startup:
        for clear, action in (("clear_a", "units"), ("clear_bps", "units_repeat")):
            browser.set_query("")
            record(clear, "\x15")
            browser.set_query("bps")
            record(action, "bps")
    browser.set_query("")
    record("clear_short", "\x15")
    searching = False
    record("apply", "\n")
    if len(browser.options()) > 1:
        browser.move_option(1)
        record("row_in_current_category", "j")
    if browser.category + 1 < len(profile["categories"]):
        browser.move_category(1)
        record("next_category", "l")
    elif browser.category:
        browser.move_category(-1)
        record("previous_category", "h")
    if len(browser.options()) > 1:
        browser.move_option(1)
        record("next_row", "j")
    height, width = 16, 60
    record("shrink", (height, width))
    browser.detail_offset += 1
    record("scroll", "]")
    height, width = 24, 100
    record("grow", (height, width))
    return steps


def helper_pid(shell_pid):
    """Follow the single active widget through any Bash or Zsh subshells."""
    pid = shell_pid
    while True:
        children = Path(f"/proc/{pid}/task/{pid}/children").read_text().split()
        if len(children) != 1:
            raise AssertionError(f"Expected one child of {pid} before reaching Python, got {children}")
        pid = children[0]
        if Path(f"/proc/{pid}/exe").samefile("/usr/bin/python3"):
            return pid


def proc(pid):
    """Read helper memory in KiB, kernel CPU ticks and voluntary switches."""
    status = dict(line.split(":", 1) for line in Path(f"/proc/{pid}/status").read_text().splitlines())
    cpu = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return {k: int(status[k].split()[0]) for k in ("VmRSS", "VmHWM", "voluntary_ctxt_switches")} | {
        "user_ticks": int(cpu[11]),
        "system_ticks": int(cpu[12]),
    }


def timed(session, steps, idle=False, *, dismissal="q"):
    """Validate each decoded frame, time it from input and sample the live helper."""
    screen = TerminalScreen(100, 24)
    stream = TerminalStream(screen)
    decoder = codecs.getincrementaldecoder("utf8")()
    latencies = {}
    memory = {}
    result = {"ms": latencies, "memory": memory}
    for name, key, expected in steps:
        start = time.perf_counter_ns()
        if isinstance(key, (list, tuple)):
            fcntl.ioctl(session.fd, termios.TIOCSWINSZ, struct.pack("HHHH", *key, 0, 0))
            screen.resize(*key)
        else:
            session.send(session.trigger if key is None else key)
        while True:
            if not select.select([session.fd], [], [], 3)[0]:
                actual = [row.rstrip() for row in screen.display]
                raise AssertionError(
                    (
                        name,
                        [
                            (i, got, want)
                            for i, (got, want) in enumerate(zip(actual, expected))
                            if got != want
                        ][:5],
                    )
                )
            stream.feed(decoder.decode(os.read(session.fd, 65536)))
            decoded = [row.rstrip() for row in screen.display]
            if decoded == expected:
                latencies[name] = (time.perf_counter_ns() - start) / 1e6
                break
            if time.perf_counter_ns() - start > 5e9:
                raise AssertionError((name, decoded, expected))
        if name == "open":
            pid = helper_pid(session.pid)
            memory["first"] = proc(pid)
            if idle:
                before_idle = proc(pid)
                result["idle_start"] = time.monotonic_ns()
                time.sleep(10)
                after_idle = proc(pid)
                result["idle_end"] = time.monotonic_ns()
                result["idle"] = {k: after_idle[k] - v for k, v in before_idle.items()}
                memory["idle"] = after_idle
        if name == "short_query":
            memory["short"] = proc(pid)
    memory["navigation"] = proc(pid)
    memory["dismiss"] = proc(pid)
    session.finish(dismissal)
    return result


def start_zle(session, root, executable):
    """Replace the disposable Bash session with ZLE and retain the buffer snapshot protocol."""
    (session.folder / ".zshrc").write_text(
        "bindkey -e\nsource " + shlex.quote(str(root / "zsh/interactive-help.zsh")) + "\n"
        "PROMPT='__HELP_TEST_PROMPT__ '\n"
        "_snapshot() { printf '%s\\0%s\\0' \"$CURSOR\" \"$BUFFER\" > \"$HOME/snapshot\"; }\n"
        "zle -N _snapshot\nbindkey '^X^G' _snapshot\n"
    )
    session.send("exec " + shlex.quote(str(Path(executable).absolute())) + " -di\n")
    session.expect(b"__HELP_TEST_PROMPT__")


def main():
    """Warm both snapshots and alternate revision order for each selected case."""
    zsh = os.getenv("MENU_BENCH_ZSH")
    repeats = int(sys.argv[1])
    selected = sys.argv[2:] or list(cases)
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        _, probe, executed = make_commands(folder)
        custom = folder / "custom"
        custom.mkdir()
        profile = specimen({"ref": "amount"})
        profile["command"] = ["rsync"]
        profile["value_definitions"] = {"amount": synthetic_node()}
        first = first_option(profile)
        profile["categories"][0]["options"].append(dict(first, flag="--second"))
        (custom / "override.json").write_text(json.dumps(profile))
        for name in selected:
            line, apply_filter = filters[name] if name in filters else (cases[name], "")
            query = line.split(" ")[-1]
            discover = name in ("miss", "hit")
            env = {
                "CLI_HELP_DISCOVERY": "auto" if discover else "off",
                "PATH": str(folder / "bin") + ":/usr/bin:/bin",
                "CLI_HELP_PYTHON": "/usr/bin/python3",
                "PYTHONDONTWRITEBYTECODE": "1",
            }
            if name == "custom":
                env["CLI_HELP_PROFILES"] = str(custom)
            if discover:
                oracle_env = dict(env, HOME=str(folder), LC_ALL="C.UTF-8",
                                  CLI_HELP_CACHE_DIR=str(folder / "oracle-cache"))
                expected_profile = json.loads(
                    subprocess.check_output(
                        ["/usr/bin/python3", str(old / "cli_help/main.py"), "--discover", "discover-tool"],
                        env=oracle_env,
                    )
                )
            elif name == "custom":
                expected_profile = profile
            else:
                filename = {"small": "git-worktree-remove", "filter-small": "git-worktree-remove",
                            "color": "git-log"}.get(name, line.split()[0])
                expected_profile = json.loads((old / "profiles" / f"{filename}.json").read_text())
            # Draw each revision's expected screen with its own presentation code.
            steps = {}
            for variant in ("before", "after"):
                raw = subprocess.check_output(
                    [sys.executable, "-B", __file__, "--frames", str(report / variant), query, apply_filter, name],
                    input=json.dumps(expected_profile), text=True)
                steps[variant] = json.loads(raw)
            if (startup or apply_filter) and steps["before"] != steps["after"]:
                raise AssertionError(f"Comparison changed expected frames for {name}")
            with ExitStack() as scope:
                sessions = {}
                for variant, root in [("before", old), ("after", report / "after")]:
                    local = folder / (variant + "-" + name)
                    local.mkdir()
                    if os.getenv("STAGE1_INSTRUMENT"):
                        env.update(
                            CLI_HELP_PYTHON=str(Path(__file__).with_name("instrument.py").resolve()),
                            STAGE1_PHASES=str(report / f"phase-{variant}-{name}.jsonl"),
                        )
                    env.update(XDG_DATA_HOME=str(local / "data"), ZDOTDIR=str(local))
                    with patch.object(bash, "ROOT", root):
                        session = bash.BashSession(local, extra_environment=env)
                    scope.callback(session.close)
                    if zsh:
                        start_zle(session, root, zsh)
                    # Shell function catches an accidental dispatch of the pending command.
                    session.send(
                        line.split()[0]
                        + "() { echo invoked > "
                        + shlex.quote(str(session.executed))
                        + "; }\n"
                    )
                    session.expect(b"__HELP_TEST_PROMPT__")
                    sessions[variant] = session
                for i in range(repeats + 1):
                    for variant in ("before", "after") if i % 2 == 0 else ("after", "before"):
                        session = sessions[variant]
                        session.send("\x15" + line)
                        assert session.read_buffer() == (line, len(line))
                        if name == "miss":
                            shutil.rmtree(session.folder / "cache", ignore_errors=True)
                        probe.unlink(missing_ok=True)
                        sample = timed(session, steps[variant], idle=bool(os.getenv("STAGE1_IDLE")) and i > 0)
                        assert not session.executed.exists() and not executed.exists()
                        assert session.read_buffer() == (line, len(line))
                        if discover:
                            assert probe.exists() == (name == "miss" or i == 0), (name, i, probe.exists())
                        if i:
                            print(json.dumps(dict(shell="zsh" if zsh else "bash", case=name, pair=i,
                                                  revision=variant, **sample)), flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--frames"]:
        print(json.dumps(frames(json.load(sys.stdin), *sys.argv[3:])))
    else:
        main()
