"""Verify real Bash/curses screen cells and scrollback with isolated tmux servers."""

from dataclasses import dataclass
from itertools import count
from pathlib import Path
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
PROMPT = "screen-test $ "
WRAPPED_LINE = 'rsync "' + "wrapped-path-" * 17 + '" --ar'
HISTORY = tuple(f"HISTORY-{index:03}" for index in range(1, 81))
TMUX_AVAILABLE = sys.platform.startswith("linux") and shutil.which("tmux") is not None


@dataclass(frozen=True)
class ScreenState:
    """Rendered cells, history, and zero-based cursor coordinates at one instant."""

    columns: int
    rows: int
    x: int
    y: int
    alternate: int
    cells: tuple
    history: tuple

    @property
    def selected_row(self):
        """Read the highlighted option in the right pane, independent of its row."""
        left = min(26, self.columns // 3)
        return next((row[left:] for row in self.cells if row[left:].startswith("> ")), "")

    @property
    def detail_body(self):
        """Locate the selected pane using its visible rule, independent of the screen height."""
        divider = next((i for i, line in enumerate(self.cells) if "──" in line), None)
        return () if divider is None else self.cells[divider + 1:-2]

    @property
    def detail_range(self):
        """Read the displayed scroll counter or the bounds of a fully visible pane."""
        for line in self.cells:
            match = re.search(r"Lines (\d+)–(\d+)/(\d+)$", line)
            if match:
                return tuple(map(int, match.groups()))
        count = len(self.detail_body)
        return (1, count, count)

    def history_markers(self):
        """Return numbered output independently of viewport reflow and height."""
        return tuple(line for line in self.history + self.cells if line in HISTORY)


class TmuxShell:
    """Own a private tmux socket and shell; never attach to an existing server."""

    _socket_ids = count()

    def __init__(self, folder, runtime=None, profile_directory=None):
        self.folder = Path(folder)
        runtime = Path(runtime) if runtime is not None else ROOT
        # Bash and Zsh tests can reuse a home while the previous server exits.
        self.socket = self.folder / f"tmux-{next(self._socket_ids)}.sock"
        self.buffer_file = self.folder / "buffer"
        self.executed = self.folder / "executed"
        config = self.folder / "tmux.conf"
        config.write_text("set -g status off\nset -g history-limit 10000\n"
                          "set -g default-terminal tmux-256color\n")
        self.command = ["tmux", "-S", str(self.socket), "-f", str(config)]
        self.environment = {"PATH": "/usr/bin:/bin", "HOME": str(self.folder),
                            "LC_ALL": "C.UTF-8", "TERM": "tmux-256color"}
        rcfile = self.folder / "bashrc"
        rcfile.write_text(
            f"PS1={shlex.quote(PROMPT)}; PS2='> '; set +o history\n"
            + "source " + shlex.quote(str(runtime / "bash/interactive-help.bash")) + "\n"
            + "rsync() { printf executed > " + shlex.quote(str(self.executed)) + "; }\n"
            + "tar() { printf executed > " + shlex.quote(str(self.executed)) + "; }\n"
            + "grep() { printf executed > " + shlex.quote(str(self.executed)) + "; }\n"
            + "ls() { printf executed > " + shlex.quote(str(self.executed)) + "; }\n"
            + "ssh() { printf executed > " + shlex.quote(str(self.executed)) + "; }\n"
            + "scp() { ssh; }\nsftp() { ssh; }\n"
            + "_screen_snapshot() { printf '%s\\0%s\\0' \"$READLINE_POINT\" \"$READLINE_LINE\" > "
            + shlex.quote(str(self.buffer_file)) + "; }\n"
            + "bind -x '\"\\C-x\\C-g\":_screen_snapshot'\n"
            + "printf '\\033[H\\033[2J'\n"
        )
        environment = [
            "env", "-i", "PATH=/usr/bin:/bin", "TERM=tmux-256color", "LC_ALL=C.UTF-8",
            "HOME=" + str(self.folder), "INPUTRC=/dev/null", "CLI_HELP_DISCOVERY=off",
            "CLI_HELP_PYTHON=" + sys.executable, "PYTHONDONTWRITEBYTECODE=1",
        ]
        if profile_directory is not None:
            environment.append("CLI_HELP_PROFILES=" + str(profile_directory))
        # --norc also suppresses the system interactive startup file. Bootstrap
        # only the inspected test rcfile, before any pending input is supplied.
        shell = shlex.join(environment + ["/bin/bash", "--noprofile", "--norc", "-i"])
        try:
            self.tmux("new-session", "-d", "-s", "screen-test", "-x", "100", "-y", "24", shell)
            self.text("source " + shlex.quote(str(rcfile)))
            self.keys("Enter")
            self.wait_for(lambda state: state.cells[0] == PROMPT.rstrip())
        except BaseException:
            self.close()
            raise

    def tmux(self, *arguments, check=True):
        """Run one bounded command against this test's private server."""
        return subprocess.run(self.command + list(arguments), check=check,
                              capture_output=True, text=True, timeout=5, env=self.environment).stdout

    def close(self):
        """Stop the private server without accepting any pending command."""
        self.tmux("kill-server", check=False)

    def text(self, value):
        """Type literal text; control keys must use keys()."""
        self.tmux("send-keys", "-t", "screen-test:0.0", "-l", "--", value)

    def keys(self, *keys):
        self.tmux("send-keys", "-t", "screen-test:0.0", *keys)

    def capture(self):
        """Read tmux's rendered cells and complete retained history, not raw ANSI."""
        values = self.tmux("display-message", "-p", "-t", "screen-test:0.0",
                           "#{pane_width},#{pane_height},#{cursor_x},#{cursor_y},#{alternate_on}")
        columns, rows, x, y, alternate = map(int, values.strip().split(","))
        lines = tuple(self.tmux("capture-pane", "-p", "-S", "-", "-t", "screen-test:0.0").splitlines())
        return ScreenState(columns, rows, x, y, alternate, lines[-rows:], lines[:-rows])

    def wait_for_option(self, height, selection, divider, panel, counter, *, applied=None):
        """Check a fixed-size redraw only after its filter, row and detail page agree."""
        row, text = selection
        deadline = time.monotonic() + 8
        while True:
            cells = self.tmux("capture-pane", "-p", "-t", "screen-test:0.0").splitlines()
            if (len(cells) == height and (applied is None or cells[2] == applied) and cells[row].endswith(text) and
                    (divider is None or (cells[divider].endswith(counter) and cells[divider + 1:-2] == panel))):
                return
            if time.monotonic() >= deadline:
                raise AssertionError(f"Incomplete frame for {text!r}: {cells!r}")
            time.sleep(0.005)

    def wait_for(self, predicate):
        """Require matching terminal state to remain stable across redraw polling."""
        deadline = time.monotonic() + 8
        previous = None
        stable_since = time.monotonic()
        while time.monotonic() < deadline:
            current = self.capture()
            if current != previous or not predicate(current):
                stable_since = time.monotonic()
            elif time.monotonic() - stable_since >= 0.2:
                return current
            previous = current
            time.sleep(0.05)
        raise AssertionError(f"Terminal did not settle: {current!r}")

    def pending(self, line, bottom=True):
        """Position pending input after numbered output, or at the top control row."""
        if bottom:
            self.text("printf 'HISTORY-%03d\\n' {1..80}")
            self.keys("Enter")
            self.wait_for(lambda state: state.history_markers() == HISTORY and state.y == 23)
        self.text(line)
        return self.wait_for(lambda state: "--ar" in "".join(state.cells))

    def expanded_menu(self):
        """Open the actual selector and request its complete operational explanation."""
        self.open_menu()
        self.keys("D", "D")
        return self.wait_for(lambda state: "Expanded" in state.cells[0])

    def find_detail(self, phrase):
        """Read successive overlapping pages until the phrase is visible or scrolling ends."""
        state = self.capture()
        if "Expanded" not in state.cells[0]:
            self.keys(*(["D"] if "Detailed" in state.cells[0] else ["D", "D"]))
            state = self.wait_for(lambda s: "Expanded" in s.cells[0])
        while phrase not in " ".join(" ".join(state.detail_body).split()):
            first, last, total = state.detail_range
            if last >= total:
                raise AssertionError((phrase, state.cells))
            self.keys(*(["]"] * max(1, last - first - 1)))
            state = self.wait_for(lambda s: s.detail_range[0] > first)
        return state

    def verify_option(self, screen, browser, keys):
        """Compare a known split-view selection with tmux and return its expected scroll counter."""
        from test_numerical_presentation import draw
        draw(screen, browser, keys)
        height, width = screen.getmaxyx()
        left = min(26, width // 3)
        selection, = [(r, v.rstrip()) for (r, c, _), v in screen.cells.items()
                      if c == left and v.startswith("> ")]
        divider = next((r for (r, c, _), v in screen.cells.items() if c == 0 and "─" in v), None)
        panel = [] if divider is None else [screen.cells[r, 0, 0].rstrip()
                                           for r in range(divider + 1, height - 2)]
        counter = next((v for v in screen.cells.values() if re.fullmatch(r"Lines \d+–\d+/\d+", v)), "")
        applied = "Filter: " + browser.query if browser.query else None
        self.wait_for_option(height, selection, divider, panel, counter, applied=applied)
        return counter

    def verify_profile(self, profile, *, choices=None):
        """Check every real selected row and every Expanded page against its formatted content."""
        from test_numerical_presentation import Browser, CellScreen, load_keys
        browser = Browser(profile, level="Expanded", choices=choices)
        state = self.expanded_menu()
        screen = CellScreen(state.rows, state.columns)
        keys = load_keys()
        for ci, category in enumerate(profile["categories"]):
            if ci:
                self.keys("Right")
            browser.category = ci
            for index, option in enumerate(category["options"]):
                if index:
                    self.keys("Down")
                browser.selected = index
                browser.detail_offset = 0
                while True:
                    counter = self.verify_option(screen, browser, keys)
                    if not counter:
                        break
                    first, last, total = map(int, re.findall(r"\d+", counter))
                    if last == total:
                        break
                    step = min(last - first + 1, total - last)
                    browser.detail_offset += step
                    self.keys(*(["]"] * step))

    def open_menu(self, keys=("Escape", "h")):
        self.keys(*keys)
        # Narrow titles may use all remaining cells for the command path.
        return self.wait_for(lambda state: state.alternate == 1 and
                             re.search(r"\b(?:Simple|Detailed|Expanded)   \S", state.cells[0]))

    def cancel(self, key="Escape"):
        self.keys(key)
        return self.wait_for(lambda state: state.alternate == 0)

    def resize(self, columns, rows):
        self.tmux("resize-window", "-t", "screen-test:0", "-x", str(columns), "-y", str(rows))
        # Curses polls dimensions every 150 ms; allow at least one polling cycle.
        time.sleep(0.2)
        return self.wait_for(lambda state: (state.columns, state.rows) == (columns, rows))

    def read_buffer(self):
        """Inspect Readline only after visual assertions: bind -x itself redraws."""
        self.buffer_file.unlink(missing_ok=True)
        self.keys("C-x", "C-g")
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if self.buffer_file.exists():
                fields = self.buffer_file.read_bytes().split(b"\0")
                if len(fields) == 3:
                    return fields[1].decode(), int(fields[0])
            time.sleep(0.02)
        raise AssertionError("Readline buffer snapshot was not completed")


class FixedFrameTests(unittest.TestCase):
    def test_partial_row_retries_and_times_out(self):
        """Require every part of a variable-height frame before accepting the capture."""
        shell = Mock()
        frame = "\n".join(["Title", "Category 1/1", "Filter: find", "OPTIONS *", "> -f  Find",
                           "-f ─── Lines 1–1/2", "Find files.", "footer", "keys"])
        expected = (9, (4, "> -f  Find"), 5, ["Find files."], "Lines 1–1/2")
        for partial in (frame.replace("Filter:", "Search:"), frame.replace("Filter: find", "Filter: fin"),
                        frame.replace("> -f", "> -x"), frame.replace("  Find", "  Hide"),
                        frame.replace("Find files.", "Other."), frame.replace("1–1/2", "2–2/2")):
            with self.subTest(frame=partial):
                shell.tmux.side_effect = [partial, frame]
                with patch.object(time, "sleep") as pause:
                    TmuxShell.wait_for_option(shell, *expected, applied="Filter: find")
                    pause.assert_called_once()
                shell.tmux.side_effect = [partial]
                with patch.object(time, "monotonic", side_effect=[0, 9]):
                    with self.assertRaisesRegex(AssertionError, "Incomplete frame"):
                        TmuxShell.wait_for_option(shell, *expected, applied="Filter: find")



class TerminalTestCase(unittest.TestCase):
    def start(self):
        """Register cleanup before returning an isolated interactive shell."""
        folder = tempfile.TemporaryDirectory(prefix="cli-help-screen-")
        self.addCleanup(folder.cleanup)
        shell = TmuxShell(folder.name)
        self.addCleanup(shell.close)
        return shell

    def pending_yq(self, columns, rows, version="4.54.3"):
        """Enable the example driver and record each permitted probe in a private shell."""
        shell = self.start()
        probe_log = shell.folder / "yq-probes"
        executable = shell.folder / "yq"
        capture = ROOT / "tests/fixtures/yq" / (version + "-eval-help.txt")
        version_reply = "echo " + shlex.quote(f"yq (https://github.com/mikefarah/yq/) version v{version}")
        help_reply = "cat " + shlex.quote(str(capture))
        if version == "kislyuk":
            version_reply = "echo 'yq 3.4.3'"
        elif directory := os.environ.get("YQ_TEST_BINDIR"):
            binary = shlex.quote(str(Path(directory).resolve() / ("yq-" + version)))
            version_reply = "exec " + binary + " --version"
            help_reply = "exec " + binary + " eval --help"
        executable.write_text(
            "#!/bin/sh\n" + 'echo "$*" >> ' + shlex.quote(str(probe_log)) + "\n"
            + 'if [ "$#" = 1 ] && [ "$1" = --version ]; then ' + version_reply + "\n"
            + 'elif [ "$#" = 2 ] && [ "$1" = eval ] && [ "$2" = --help ]; then ' + help_reply + "\n"
            + "else echo executed > " + shlex.quote(str(shell.executed)) + "; exit 1; fi\n")
        executable.chmod(0o700)
        shell.text("export CLI_HELP_DISCOVERY=auto CLI_HELP_DRIVERS=" + shlex.quote(str(ROOT / "config/drivers.example"))
                   + " PATH=" + shlex.quote(str(shell.folder)) + ':"$PATH"')
        shell.keys("Enter")
        shell.wait_for(lambda state: state.cells[state.y] == PROMPT.rstrip())
        shell.resize(columns, rows)
        prefix, suffix = "yq eval ", " first.yml second.yml"
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        return shell, prefix, suffix, probe_log


@unittest.skipUnless(TMUX_AVAILABLE, "Rendered-screen tests require Linux and tmux")
class OptionsLayoutTests(TerminalTestCase):
    def test_shared_home_has_independent_tmux_servers(self):
        """A delayed cleanup from one shell must never terminate its successor."""
        first = self.start()
        second = TmuxShell(first.folder)
        self.addCleanup(second.close)
        first.close()
        second.text("rsync --ar")
        self.assertEqual(second.read_buffer(), ("rsync --ar", 10))

    def test_search_escape_restores_transfer_then_the_pending_edit(self):
        """Compare every menu cell before and after the rsync category change."""
        for guided in (0, 1):
            with self.subTest(guided=guided):
                shell = self.start()
                shell.text(f"export CLI_HELP_NARROW_MENU={guided} CLI_HELP_SCROLL_SUMMARIES=0")
                shell.keys("Enter")
                shell.resize(79, 24)
                prefix, suffix = "rsync ", ' "café path"'
                shell.text(prefix + suffix)
                shell.keys(*(["Left"] * len(suffix)))
                before = shell.open_menu()
                self.assertTrue(any(row.startswith("> Transfer") for row in before.cells))
                shell.text("/zz")
                shell.wait_for(lambda s: "Search: zz" in s.cells and any("> --fuzzy" in row for row in s.cells))
                shell.keys("Escape")
                after = shell.wait_for(lambda s: "Search: zz" not in s.cells)
                self.assertEqual(after.cells, before.cells)
                shell.cancel()
                self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                shell.open_menu()
                shell.text("/zz")
                shell.wait_for(lambda s: "Search: zz" in s.cells)
                shell.cancel("C-c")
                self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                self.assertFalse(shell.executed.exists())

    def test_search_escape_restores_category_focus_after_growing(self):
        """Down must still move categories after cancelling in the split view."""
        shell = self.start()
        shell.text("export CLI_HELP_NARROW_MENU=1")
        shell.keys("Enter")
        shell.resize(79, 24)
        shell.text("rsync ")
        shell.open_menu()
        shell.text("/zz")
        shell.wait_for(lambda s: "Search: zz" in s.cells)
        shell.resize(80, 24)
        shell.keys("Escape", "Down")
        shell.wait_for(lambda s: s.cells[1].startswith("Category 2/"))
        shell.cancel()
        self.assertEqual(shell.read_buffer(), ("rsync ", 6))
        self.assertFalse(shell.executed.exists())

    def test_openssh_forwarding_and_recursive_copy_guidance(self):
        """Distinguish forwarding direction and each transfer client's symlink policy."""
        cases = (("ssh", "remote listener", "-R", "remote SOCKS proxy."),
                 ("scp", "symbolic links", "-r", "their targets can be copied too."),
                 ("sftp", "symbolic links", "-r", "skip symbolic links encountered during traversal."))
        for command, query, flag, guidance in cases:
            with self.subTest(command=command):
                shell = self.start()
                prefix, suffix = command + " ", " destination"
                shell.text(prefix + suffix)
                shell.keys(*(["Left"] * len(suffix)))
                shell.resize(60, 16)
                for action in ("Escape", "Enter"):
                    menu = shell.open_menu()
                    self.assertEqual(menu.cells[2].rstrip(), "")
                    shell.keys("/")
                    shell.text(query)
                    shell.keys("Enter")
                    found = shell.wait_for(lambda state: state.cells[2] == "Filter: " + query)
                    self.assertIn("> " + flag + " ", found.cells[4])
                    shell.find_detail(guidance)
                    shell.cancel(action)
                    if action == "Escape":
                        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                self.assertEqual(shell.read_buffer(), (prefix + flag + suffix, len(prefix + flag) + 1))
                self.assertFalse(shell.executed.exists())

    def test_ls_allocated_space_search_and_midline_hide_insertion(self):
        """Read the sparse-file distinction and insert a pattern flag before an operand."""
        shell = self.start()
        prefix, suffix = "ls ", " 'existing dir'"
        shell.resize(180, 48)
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        initial = shell.open_menu()
        self.assertIn("except the . and .. entries", " ".join(initial.cells))
        initial = shell.resize(60, 16)
        self.assertEqual(initial.cells[2].rstrip(), "")
        self.assertIn("> --all ", initial.cells[4])
        shell.keys("/")
        shell.text("allocated")
        shell.keys("Enter")
        found = shell.wait_for(lambda state: state.cells[2] == "Filter: allocated")
        self.assertIn("> --size ", found.cells[4])
        self.assertNotIn("little allocated space.", " ".join(found.cells[:-3]))
        shell.find_detail("large file length but little allocated space.")
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))

        shell.open_menu()
        shell.keys("/")
        shell.text("--hide=")
        shell.keys("Enter")
        shell.wait_for(lambda state: "> --hide=PATTERN" in state.cells[4])
        shell.cancel("Enter")
        inserted = prefix + "--hide="
        self.assertEqual(shell.read_buffer(), (inserted + suffix, len(inserted)))
        self.assertFalse(shell.executed.exists())

    def test_grep_context_search_scroll_and_midline_edit(self):
        """Find context guidance by meaning and insert only its option spelling."""
        shell = self.start()
        prefix, suffix = "grep --c", " needle input.txt"
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        initial = shell.open_menu()
        self.assertIn("> --count", initial.cells[4])
        shell.keys("/", "C-u")
        shell.text("group separator")
        shell.keys("Enter")
        found = shell.wait_for(lambda state: state.cells[2] == "Filter: group separator")
        self.assertIn("> --context=LINES", found.cells[4])
        shell.resize(60, 16)
        shell.find_detail("With -o, grep omits context lines.")
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        shell.open_menu()
        shell.keys("Down")
        shell.wait_for(lambda state: any("> --context=" in row for row in state.cells))
        shell.cancel("Enter")
        inserted = "grep --context="
        self.assertEqual(shell.read_buffer(), (inserted + suffix, len(inserted)))
        self.assertFalse(shell.executed.exists())

    def test_tar_directory_scope_search_cancel_and_insertion(self):
        """Find the archive-path exception at minimum size and edit a midline option."""
        shell = self.start()
        prefix, suffix = "tar --dir", " member.txt"
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        shell.open_menu()
        shell.keys("/", "C-u")
        shell.text("original working directory")
        shell.keys("Enter")
        wide = shell.wait_for(lambda state: "--directory=DIR" in state.cells[4])
        self.assertIn("Change directory for following file names", wide.cells[4])
        shell.resize(60, 16)
        narrow = shell.find_detail("original working directory.")
        self.assertIn("archive path given to -f", " ".join(narrow.detail_body))
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        shell.open_menu()
        shell.cancel("Enter")
        completed = "tar --directory="
        self.assertEqual(shell.read_buffer(), (completed + suffix, len(completed)))
        self.assertFalse(shell.executed.exists())

    def test_rsync_preview_and_deletion_guidance_is_readable(self):
        """Read the actual Details pane, including the last page at minimum size."""
        shell = self.start()
        cases = (("--dry-run", "Preview changes without writing files",
                  "Use --itemize-changes to list proposed changes.", "real run."),
                 ("--delete", "Delete destination files absent from the source",
                  "Sender I/O errors stop deletions unless --ignore-errors is set.",
                  "Preview with --dry-run and --itemize-changes."))
        for flag, summary, guidance, last_line in cases:
            with self.subTest(flag=flag):
                pending = "rsync " + flag
                shell.keys("C-u")
                shell.text(pending)
                shell.open_menu()
                wide = shell.resize(120, 40)
                self.assertIn(summary, wide.cells[4])
                shell.find_detail(guidance)
                shell.resize(60, 16)
                shell.find_detail(last_line)
                shell.cancel()
                self.assertEqual(shell.read_buffer(), (pending, len(pending)))
                self.assertFalse(shell.executed.exists())

    def test_bundled_descriptions_survive_resize_and_literal_insertion(self):
        """Check actual cells with static profiles and leave each command pending."""
        shell = self.start()
        cases = (("rsync --ex", "Exclude", "rsync --exclude="),
                 ("ls --co", "Control", "ls --color="),
                 ("grep --reg", "Specify", "grep --regexp="),
                 ("tar --fi", "Specify", "tar --file="))
        for pending, summary_start, inserted in cases:
            with self.subTest(command=pending.split()[0]):
                shell.keys("C-u")
                shell.text(pending)
                shell.open_menu()
                for columns, rows in ((60, 16), (100, 24), (160, 32), (60, 16)):
                    state = shell.resize(columns, rows)
                    self.assertIn("OPTIONS", state.cells[3])
                    self.assertIn(summary_start, state.cells[4])
                    self.assertNotIn("(scoped)", state.cells[4])
                shell.cancel()
                self.assertEqual(shell.read_buffer(), (pending, len(pending)))
                shell.open_menu()
                shell.cancel("Enter")
                self.assertEqual(shell.read_buffer(), (inserted, len(inserted)))
                self.assertFalse(shell.executed.exists())
                shell.resize(100, 24)


@unittest.skipUnless(TMUX_AVAILABLE, "Rendered-screen tests require Linux and tmux")
class ScreenTests(TerminalTestCase):
    def test_top_and_bottom_cancellation_restore_cells_cursor_and_history(self):
        for bottom in (False, True):
            for line in ("rsync --ar", WRAPPED_LINE):
                for cancel_key in ("Escape", "C-c"):
                    with self.subTest(bottom=bottom, wrapped=line == WRAPPED_LINE, key=cancel_key):
                        shell = self.start()
                        before = shell.pending(line, bottom)
                        if bottom:
                            self.assertEqual(before.y, 23)
                        menu = shell.open_menu()
                        self.assertIn("enter insert", menu.cells[-1])
                        self.assertEqual(shell.cancel(cancel_key), before)
                        shell.open_menu()
                        self.assertEqual(shell.cancel(), before)
                        self.assertEqual(shell.read_buffer(), (line, len(line)))
                        self.assertFalse(shell.executed.exists())

    def test_insertion_across_bottom_margin_preserves_scrollback(self):
        shell = self.start()
        # End three columns before the margin; --archive adds six characters.
        line = 'rsync "' + "x" * (97 - len(PROMPT) - len('rsync "" --ar')) + '" --ar'
        before = shell.pending(line)
        self.assertEqual((before.x, before.y), (97, 23))
        shell.open_menu()
        shell.keys("Enter")
        after = shell.wait_for(lambda state: state.alternate == 0)
        expected = line[:-4] + "--archive "
        self.assertEqual(after.history_markers(), HISTORY)
        self.assertEqual("".join(after.cells[-2:]), (PROMPT + expected).rstrip())
        self.assertEqual((after.x, after.y), (3, 23))
        self.assertEqual(shell.read_buffer(), (expected, len(expected)))
        self.assertFalse(shell.executed.exists())

    def test_resize_below_minimum_and_back_restores_primary_screen(self):
        shell = self.start()
        before = shell.pending(WRAPPED_LINE)
        shell.open_menu()
        small = shell.resize(40, 10)
        self.assertIn("Resize to at least", small.cells[0])
        restored = shell.resize(100, 24)
        self.assertIn("Interactive help", restored.cells[0])
        self.assertEqual(shell.cancel(), before)
        self.assertFalse(shell.executed.exists())


@unittest.skipUnless(TMUX_AVAILABLE, "Rendered-screen tests require Linux and tmux")
class WrappedResizeTests(TerminalTestCase):
    """Verify stable redisplay and exact input after shrinking wrapped commands."""

    def setUp(self):
        self.shell = self.start()
        self.shell.pending(WRAPPED_LINE)
        self.shell.open_menu()
        resized = self.shell.resize(60, 16)
        self.assertIn("Interactive help", resized.cells[0])
        self.first_exit = self.shell.cancel()
        self.shell.open_menu()
        self.second_exit = self.shell.cancel()
        # Buffer and execution checks are independent of rendered comparisons.
        self.assertEqual(self.first_exit.history_markers(), HISTORY)
        self.assertEqual(self.second_exit.history_markers(), HISTORY)
        self.assertEqual(self.shell.read_buffer(), (WRAPPED_LINE, len(WRAPPED_LINE)))
        self.assertFalse(self.shell.executed.exists())

    def test_wrapped_shrink_reopen_preserves_rendered_screen(self):
        """Readline redraw after a size change remains stable on reopening."""
        self.assertEqual(self.second_exit, self.first_exit)

    def test_ctrl_l_recovers_one_prompt_and_retains_scrollback(self):
        self.shell.keys("C-l")
        recovered = self.shell.wait_for(lambda state: state.cells[0].startswith(PROMPT))
        expected = PROMPT + WRAPPED_LINE
        expected_rows = tuple(expected[index:index + 60] for index in range(0, len(expected), 60))
        self.assertEqual(recovered.cells[:len(expected_rows)], expected_rows)
        self.assertTrue(all(not line for line in recovered.cells[len(expected_rows):]))
        self.assertEqual((recovered.x, recovered.y), (len(expected) % 60, len(expected_rows) - 1))
        self.assertEqual(recovered.history_markers(), HISTORY)
        self.assertEqual(self.shell.read_buffer(), (WRAPPED_LINE, len(WRAPPED_LINE)))
        self.assertFalse(self.shell.executed.exists())


@unittest.skipUnless(TMUX_AVAILABLE, "Rendered-screen tests require Linux and tmux")
class ResizeBindingTests(TerminalTestCase):
    def test_resize_with_custom_binding_unicode_midline_and_rebound_control_l(self):
        for accept in (False, True):
            with self.subTest(accept=accept):
                shell = self.start()
                shell.text("CLI_HELP_KEY='\\C-x\\C-h'; cli_help_bind; bind '\"\\C-l\":forward-char'")
                shell.keys("Enter")
                shell.wait_for(lambda state: state.cells[state.y] == PROMPT.rstrip())
                prefix = 'rsync "日本 café ' + 'wrapped-' * 25 + '" --ar'
                suffix = ' "target dir"'
                shell.pending(prefix + suffix)
                shell.keys(*(["Left"] * len(suffix)))
                shell.open_menu(("C-x", "C-h"))
                shell.resize(60, 16)
                after = shell.cancel("Enter" if accept else "C-c")
                expected_prefix = prefix[:-4] + '--archive ' if accept else prefix
                expected = expected_prefix + (suffix[1:] if accept else suffix)
                # Recovery invokes the function directly, independent of the
                # user's Ctrl-L binding, and retains all earlier output.
                self.assertTrue(after.cells[0].startswith(PROMPT))
                self.assertEqual(sum(PROMPT in row for row in after.cells), 1)
                self.assertEqual(after.history_markers(), HISTORY)
                if accept:
                    # Insertion leaves point at the quoted positional token;
                    # reopen from the preceding option, an editable location.
                    shell.keys("Left")
                    after = shell.wait_for(lambda state: state.alternate == 0)
                shell.open_menu(("C-x", "C-h"))
                self.assertEqual(shell.cancel(), after)
                self.assertEqual(shell.read_buffer(), (expected, len(expected_prefix) - int(accept)))
                self.assertFalse(shell.executed.exists())


@unittest.skipUnless(TMUX_AVAILABLE, "Rendered-screen tests require Linux and tmux")
class UbuntuCoverageScreenTests(TerminalTestCase):
    def test_apt_manual_search_levels_and_midline_insertion(self):
        """Search installed APT guidance, then cancel and insert at the same quoted operand."""
        with patch.object(sys, "path", [str(ROOT / "cli_help"), *sys.path]):
            from ubuntu_reference import ubuntu_edition
        if not ubuntu_edition() or not Path("/usr/bin/apt").is_file():
            self.skipTest("Requires a supported Ubuntu APT installation")
        shell = self.start()
        shell.text("export CLI_HELP_DISCOVERY=auto")
        shell.keys("Enter")
        shell.resize(60, 16)
        prefix, suffix = "apt install --pur", " 'graphviz'"
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        for close in ("Escape", "Enter"):
            shell.open_menu()
            shell.keys("/", "C-u")
            shell.text("asterisk")
            shell.keys("Enter")
            simple = shell.wait_for(lambda s: s.selected_row.startswith("> --purge "))
            self.assertIn("Simple", simple.cells[0])
            shell.keys("D")
            detailed = shell.wait_for(lambda s: "Detailed" in s.cells[0])
            self.assertIn("asterisk", " ".join(detailed.detail_body))
            expanded = shell.find_detail("home directories")
            self.assertTrue(expanded.selected_row.startswith("> --purge "))
            shell.cancel(close)
            if close == "Escape":
                self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
            else:
                self.assertEqual(shell.read_buffer(), ("apt install --purge" + suffix, len("apt install --purge ")))

    def test_builtin_midline_cancel_and_insert(self):
        """Keep the exact builtin flag selected while an earlier prose match stays reachable."""
        shell = self.start()
        shell.text("export CLI_HELP_DISCOVERY=auto")
        shell.keys("Enter")
        shell.wait_for(lambda state: state.cells[state.y] == PROMPT.rstrip())
        prefix, suffix = "builtin cd -P", " 'saved directory'"
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        for key in ("Escape", "Enter"):
            frame = shell.open_menu()
            self.assertIn("  -L ", frame.cells[4])
            self.assertTrue(frame.selected_row.startswith("> -P "), frame.cells)
            shell.cancel(key)
            self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix) + (key == "Enter")))
        # Accepting -P moved the cursor past the existing separator. Reopen on the flag.
        shell.keys("Left")
        shell.open_menu()
        shell.keys("Up")
        shell.wait_for(lambda state: state.selected_row.startswith("> -L "))
        shell.cancel("Enter")
        self.assertEqual(shell.read_buffer(), ("builtin cd -L" + suffix, len("builtin cd -L ")))
        self.assertFalse(shell.executed.exists())
