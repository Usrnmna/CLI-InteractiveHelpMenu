"""Linux ZLE and Bash favourites on private tmux servers and disposable installs."""

import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_terminal_screen import HISTORY, ROOT, TMUX_AVAILABLE, TmuxShell


ZSH = os.environ.get("ZSH_TEST_BINARY") or shutil.which("zsh") or shutil.which("zsh-static")
PROMPT = "zle-test % "


@unittest.skipUnless(TMUX_AVAILABLE, "Linux tmux required")
class ShellFavouritesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.store = self.home / ".local/share/cli-interactive-help-user/favourites.json"
        self.environment = dict(PATH="/usr/bin:/bin", HOME=str(self.home), LC_ALL="C.UTF-8",
                                CLI_HELP_PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE="1")

    def script(self, name, *args, expected=0):
        """Run public lifecycle commands with HOME isolated and verify the exit status."""
        result = subprocess.run(["bash", str(ROOT / name), *args], env=self.environment,
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout

    def zle(self, setup="bindkey -e", installed=False, extra=()):
        """Replace a clean test shell with native ZLE using only a disposable startup file."""
        shell = TmuxShell(self.home)
        self.addCleanup(shell.close)
        rc = self.home / ".zshrc"
        if not installed:
            rc.write_text(setup + "\nsource " + shlex.quote(str(ROOT / "zsh/interactive-help.zsh")) + "\n")
        with rc.open("a") as out:
            out.write(
                "PROMPT='zle-test %% '; RPROMPT=''\n"
                "rsync() { print executed > \"$HOME/executed\"; }\n"
                "_snapshot() { printf '%s\\0%s\\0' \"$CURSOR\" \"$BUFFER\" > \"$HOME/buffer\"; }\n"
                "zle -N _snapshot\nbindkey '^X^G' _snapshot\n"
                "printf '\\033[H\\033[2J'\n")
        shell.text(shlex.join(["exec", "env", "-i", *[k + "=" + v for k, v in self.environment.items()],
                               "TERM=tmux-256color", "CLI_HELP_DISCOVERY=off", *extra,
                               str(Path(ZSH).absolute()), "-di"]))
        shell.keys("Enter")
        shell.wait_for(lambda state: PROMPT.rstrip() in state.cells[0])
        return shell

    def check_favourite(self, shell):
        """Save, cancel, reopen and jump from a different query before confirming an edit."""
        prefix = "rsync '界é' "
        suffix = " 'private operand'"
        line = prefix + "--ar" + suffix
        shell.text(line)
        shell.keys(*(["Left"] * len(suffix)))
        self.assertEqual(shell.read_buffer(), (line, len(prefix) + 4))
        shell.open_menu()
        shell.keys("f")
        shell.wait_for(lambda state: "Saved favourite." in "".join(state.cells))
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (line, len(prefix) + 4))
        self.assertEqual(json.loads(self.store.read_text()), [{"command": ["rsync"], "flag": "--archive"}])
        shell.keys("BSpace", "BSpace", "v")
        shell.open_menu()
        shell.keys("F")
        shell.wait_for(lambda state: "Favourites | rsync" in state.cells[0] and "--archive" in state.cells[2])
        shell.resize(60, 16)
        shell.keys("Enter")
        shell.wait_for(lambda state: "--archive" in state.selected_row)
        shell.keys("Enter")
        shell.wait_for(lambda state: not state.alternate)
        self.assertEqual(shell.read_buffer(), (prefix + "--archive" + suffix, len(prefix + "--archive ")))
        self.assertFalse(shell.executed.exists())

    def check_exact_jump(self, shell):
        """Compare a literal jump and ordinary navigation before a quoted operand."""
        prefix, suffix = "rsync ", " 'private 界'"
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        for key in ("e", "Down"):
            shell.open_menu()
            shell.keys("/")
            shell.text("--force")
            shell.keys("Enter")
            shell.wait_for(lambda s: "e exact" in s.cells[-2] and "--delete-missing-args" in s.selected_row)
            shell.keys(key)
            shell.wait_for(lambda s: s.selected_row.startswith("> --force ") and "e exact" not in s.cells[-2])
            if key == "e":
                shell.cancel()
                self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                shell.open_menu()
                shell.keys("/")
                shell.text("--force")
                shell.keys("Enter", "e")
            shell.keys("Enter")
            shell.wait_for(lambda s: not s.alternate)
            self.assertEqual(shell.read_buffer(), (prefix + "--force" + suffix, len(prefix + "--force ")))
            self.assertFalse(shell.executed.exists())
            shell.keys("Left", *(["BSpace"] * len("--force")))
            self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        shell.keys("C-e", "C-u")
        self.assertEqual(shell.read_buffer(), ("", 0))

    def test_bash_exact_jump(self):
        shell = TmuxShell(self.home)
        self.addCleanup(shell.close)
        self.check_exact_jump(shell)

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_concurrent_shells_request_the_displayed_action(self):
        """Keep two real menus open across the same save and removal."""
        shared = self.home / "shared"
        second = self.zle(extra=("XDG_DATA_HOME=" + str(shared),))
        folder = self.home / "bash"
        folder.mkdir()
        first = TmuxShell(folder)
        self.addCleanup(first.close)
        first.text("export XDG_DATA_HOME=" + shlex.quote(str(shared)))
        first.keys("Enter")
        for shell in (first, second):
            shell.text("rsync --ar")
            shell.resize(60, 16)
            shell.open_menu()
            shell.wait_for(lambda s: "Unsaved · f save" in s.cells[-2])
        store = shared / "cli-interactive-help-user/favourites.json"
        for status, expected in (("Saved · f remove", [{"command": ["rsync"], "flag": "--archive"}]),
                                 ("Unsaved · f save", [])):
            for shell in (first, second):
                shell.keys("f")
                shell.wait_for(lambda s: status in s.cells[-2])
                self.assertEqual(json.loads(store.read_text()), expected)
        for shell in (first, second):
            shell.cancel()
            self.assertEqual(shell.read_buffer(), ("rsync --ar", 10))
            self.assertFalse(shell.executed.exists())

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_private_pipe_and_discovery_in_both_widgets(self):
        """Inspect the helper's initial exec and a real child without saving the request."""
        helper = self.home / "helper"
        marker = "operand-DO-NOT-EXPORT"
        check = (f"#!{sys.executable}\nimport os, sys\nfrom pathlib import Path\n"
                 "for name in ('cmdline', 'environ'):\n"
                 "    data = Path('/proc/self', name).read_bytes()\n"
                 f"    assert {marker.encode()!r} not in data\n"
                 "    assert b'CLI_HELP_LINE=' not in data and b'CLI_HELP_POINT=' not in data\n")
        helper.write_text(check +
                          "assert sys.argv[-2:] == ['--request-fd', '3']\n"
                          "assert os.readlink('/proc/self/fd/3').startswith('pipe:')\n"
                          "assert not sys.stdin.buffer.read(1)\n"
                          "os.execv(sys.executable, [sys.executable, *sys.argv[1:]])\n")
        helper.chmod(0o700)
        probe = self.home / "pipe-check"
        probe.write_text(check +
                         "assert sys.argv[1:] == ['--help']\n"
                         "assert not Path('/proc/self/fd/3').exists()\n"
                         "print('Options:\\n  --alpha    Select the first item.')\n")
        probe.chmod(0o700)
        for zle in (False, True):
            with self.subTest(zle=zle):
                shell = self.zle() if zle else TmuxShell(self.home)
                try:
                    shell.text("export CLI_HELP_LINE=old CLI_HELP_POINT=2 CLI_HELP_DISCOVERY=auto "
                               'CLI_HELP_PYTHON="$HOME/helper" PATH="$HOME:$PATH" '
                               f'CLI_HELP_CACHE_DIR="$HOME/cache-{zle}"')
                    shell.keys("Enter")
                    prefix, suffix = "pipe-check 'é' --al", " '" + marker + "'"
                    shell.text(prefix + suffix)
                    shell.keys(*(["Left"] * len(suffix)))
                    state = shell.open_menu()
                    self.assertIn("--alpha", state.selected_row)
                    self.assertNotIn(marker, "".join(state.cells))
                    shell.cancel()
                    self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                finally:
                    shell.close()

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_move_and_narrow_across_shells_and_resize(self):
        """A confirmed placement survives menu cancellation. Search never executes the line."""
        self.store.parent.mkdir(mode=0o700, parents=True)
        rows = [{"command": ["rsync"], "flag": flag} for flag in ("--verbose", "--archive")]
        self.store.write_text(json.dumps(rows))
        self.store.chmod(0o600)
        prefix, suffix = "rsync 'é' --ar", " 'private operand'"
        for zle in (False, True):
            with self.subTest(zle=zle):
                shell = self.zle(extra=("CLI_HELP_NARROW_MENU=1",)) if zle else TmuxShell(self.home)
                try:
                    shell.text(prefix + suffix)
                    shell.keys(*(["Left"] * len(suffix)))
                    shell.open_menu()
                    shell.keys("F")
                    if not zle:
                        shell.keys("Down", "T")
                        shell.wait_for(lambda s: "save order" in s.cells[-1])
                        for width in (79, 80, 60):
                            state = shell.resize(width, 16)
                            self.assertIn("Preview placement", state.cells[1])
                            self.assertTrue(state.cells[2].startswith("> --archive"))
                        self.assertEqual(json.loads(self.store.read_text()), rows)
                        shell.keys("Enter")
                        shell.wait_for(lambda s: "Order saved." in s.cells[-3])
                        shell.keys("F")
                        shell.cancel()
                        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                    else:
                        shell.wait_for(lambda s: s.cells[2].startswith("> --archive"))
                        shell.keys("/", "t", "r", "e", "e", "Enter", "s")
                        shell.wait_for(lambda s: "Matches summary" in s.cells[-3])
                        shell.keys("Enter")
                        shell.wait_for(lambda s: "--archive" in s.selected_row)
                        shell.keys("/", "-", "-", "a", "r", "Enter", "s")
                        shell.wait_for(lambda s: "Names" in s.cells[2])
                        shell.keys("s", "&", "t", "r", "e", "e")
                        shell.wait_for(lambda s: "--ar & tree" in s.cells[2])
                        self.assertIn("--ar & tree", shell.resize(60, 16).cells[2])
                        shell.keys("Enter")
                        shell.wait_for(lambda s: "Filter: --ar & tree" in s.cells[2])
                        shell.keys("Enter")
                        shell.wait_for(lambda s: not s.alternate)
                        edited = "rsync 'é' --archive"
                        self.assertEqual(shell.read_buffer(), (edited + suffix, len(edited) + 1))
                    self.assertEqual(json.loads(self.store.read_text()), rows[::-1])
                    self.assertFalse(shell.executed.exists())
                finally:
                    shell.close()

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_filter_tail_and_matching_categories_in_both_shells(self):
        """Read the final typed cells before and after resize, then jump without accepting an edit."""
        setup = 'ffmpeg() { printf executed > "$HOME/executed"; }'
        suffix = " 'private operand'"
        query = "x" * 55 + "éZ"
        for zle in (False, True):
            with self.subTest(zle=zle):
                shell = self.zle("bindkey -e\n" + setup, extra=("CLI_HELP_NARROW_MENU=1",)) if zle else TmuxShell(self.home)
                try:
                    if not zle:
                        shell.text(setup)
                        shell.keys("Enter")
                    shell.text("ffmpeg " + suffix)
                    shell.keys(*(["Left"] * len(suffix)))
                    shell.open_menu()
                    shell.keys("/", "a", "u", "d", "i", "o", "Enter", "&")
                    shell.text(query)
                    shell.wait_for(lambda s: s.cells[2] == "Search: audio & " + query)
                    state = shell.resize(60, 16)
                    self.assertIn("Search: … & …", state.cells[2])
                    self.assertTrue(state.cells[2].endswith("éZ"))
                    shell.keys("BSpace")
                    shell.wait_for(lambda s: s.cells[2].endswith("é"))
                    shell.keys("C-u", "b", "p", "s", "Enter", "n")
                    shell.wait_for(lambda s: "Alternate spellings" in s.cells[1] and
                                   "Filter: audio & bps" in s.cells[2])
                    state = shell.resize(80, 20)
                    self.assertIn("Category 12/42", state.cells[1])
                    shell.keys("n", "n")
                    shell.wait_for(lambda s: "Category 14/42" in s.cells[1] and "No later" in s.cells[-2])
                    shell.keys("N", "/", "n", "N", "Escape")
                    shell.wait_for(lambda s: "Category 12/42" in s.cells[1] and "audio & bps" in s.cells[2])
                    shell.cancel()
                    self.assertEqual(shell.read_buffer(), ("ffmpeg " + suffix, 7))
                    self.assertFalse(shell.executed.exists())
                finally:
                    shell.close()

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_mailmap_guidance_and_literal_jump_in_both_shells(self):
        """Navigate a later conflicting alias before a quoted path and leave it intact."""
        setup = 'git() { printf executed > "$HOME/executed"; }'
        prefix, suffix = "git log --mailmap", ' --no-use-mailmap HEAD -- "café file"'
        for zle in (False, True):
            with self.subTest(zle=zle):
                shell = self.zle("bindkey -e\n" + setup) if zle else TmuxShell(self.home)
                try:
                    if not zle:
                        shell.text(setup)
                        shell.keys("Enter")
                    shell.text(prefix + suffix)
                    shell.keys(*(["Left"] * len(suffix)))
                    shell.open_menu()
                    shell.wait_for(lambda s: "Later --no-use-mailmap takes precedence." in " ".join(s.cells))
                    shell.keys("r")
                    shell.wait_for(lambda s: s.selected_row.startswith("> --no-use-mailmap") and
                                   "Filter:" not in s.cells[2])
                    shell.cancel()
                    self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                    shell.open_menu()
                    shell.keys("r", "Enter")
                    shell.wait_for(lambda s: not s.alternate)
                    edited = "git log --no-use-mailmap"
                    self.assertEqual(shell.read_buffer(), (edited + suffix, len(edited) + 1))
                    self.assertFalse(shell.executed.exists())
                finally:
                    shell.close()

    def test_bash_favourite_midline(self):
        shell = TmuxShell(self.home)
        self.addCleanup(shell.close)
        self.check_favourite(shell)

    def check_edit_boundaries(self, shell, remap):
        """Check both refusals and a control without ever submitting a pending line."""
        shortcut = ("Escape", "H" if remap else "h")
        shell.text("git() { printf executed > \"$HOME/executed\"; }")
        shell.keys("Enter")
        if not remap:
            shell.text("printf 'HISTORY-%03d\\n' {1..80}")
            shell.keys("Enter")
        shell.wait_for(lambda state: state.history_markers() == HISTORY)
        if remap:
            shell.resize(79, 18)
        for prefix, suffix in (("rsync --", " --delete"), ("git log --", " --graph"),
                               ("git log -n", " 10 HEAD"), ("rsync --ar", ' "private 界" dest')):
            line = prefix + suffix
            shell.text(line)
            shell.keys(*(["Left"] * len(suffix)))
            self.assertEqual(shell.read_buffer(), (line, len(prefix)))
            expected = (line, len(prefix))
            if prefix.endswith("--"):
                shell.keys(*shortcut)
                shell.wait_for(lambda s: "active_delimiter" in "".join(s.cells))
            else:
                shell.open_menu(shortcut)
                if remap:
                    shell.resize(80, 20)
                if prefix.endswith("-n"):
                    shell.keys("/", "C-u")
                    shell.text("--oneline")
                    shell.keys("Enter")
                    shell.wait_for(lambda s: "--oneline" in s.selected_row)
                else:
                    expected = ("rsync --archive" + suffix, len("rsync --archive "))
                shell.keys("Enter")
                restored = shell.wait_for(lambda s: not s.alternate)
                if prefix.endswith("-n") and not remap:
                    self.assertIn("option_value_protected", "".join(restored.cells))
            self.assertEqual(shell.read_buffer(), expected)
            self.assertEqual(shell.capture().history_markers(), HISTORY)
            self.assertFalse(shell.executed.exists())
            shell.keys("C-e", "C-u")
            self.assertEqual(shell.read_buffer(), ("", 0))

    def test_readline_edit_boundaries(self):
        shell = TmuxShell(self.home)
        self.addCleanup(shell.close)
        self.check_edit_boundaries(shell, False)
        shell.text(r"cli_help_unbind; CLI_HELP_KEY='\eH'; cli_help_bind")
        shell.keys("Enter")
        self.check_edit_boundaries(shell, True)

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_zle_git_color_preview_accept_and_cancel(self):
        """Compare preview cells with the literal ZLE edit before a quoted suffix."""
        shell = self.zle('bindkey -e\ngit() { print executed > "$HOME/executed"; }')
        prefix, suffix = "git log --color", '  HEAD -- "résumé 界"'
        for index, value in enumerate(("", "=auto", "=always", "=never", None)):
            shell.keys("C-a", "C-k")
            shell.text(prefix + suffix)
            shell.keys(*(["Left"] * len(suffix)))
            shell.open_menu()
            shell.keys("v")
            shell.wait_for(lambda s: "Choose a color mode" in s.cells[0])
            if value is None:
                shell.keys("Down", "q", "q")
                expected = (prefix + suffix, len(prefix))
            else:
                if index:
                    shell.keys(*(["Down"] * index))
                shell.wait_for(lambda s: "--color" + value in [cell.strip() for cell in s.cells])
                shell.keys("Enter")
                expected = (prefix + value + suffix, len(prefix + value) + 1)
            shell.wait_for(lambda s: not s.alternate)
            self.assertEqual(shell.read_buffer(), expected)
            self.assertFalse(shell.executed.exists())

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_zle_edit_boundaries(self):
        shell = self.zle()
        self.check_edit_boundaries(shell, False)
        shell.text("cli_help_unbind; CLI_HELP_ZSH_KEY=H; bindkey -M emacs -r '^[H'; cli_help_bind")
        shell.keys("Enter")
        self.check_edit_boundaries(shell, True)

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_favourite_shared_between_independent_sessions(self):
        """Save in Bash, resolve and remove in Zsh, then verify in a fresh Bash."""
        first = TmuxShell(self.home)
        try:
            first.text("rsync --ar")
            first.open_menu()
            first.keys("f")
            first.wait_for(lambda s: "Saved favourite." in "".join(s.cells))
            first.cancel()
            self.assertEqual(first.read_buffer(), ("rsync --ar", 10))
        finally:
            first.close()
        second = self.zle()
        second.text("rsync --v")
        second.open_menu()
        second.keys("F")
        second.wait_for(lambda s: s.cells[2].startswith("> --archive "))
        second.keys("Enter")
        second.wait_for(lambda s: "--archive" in s.selected_row)
        second.keys("F")
        second.wait_for(lambda s: s.cells[2].startswith("> --archive "))
        second.keys("f")
        second.wait_for(lambda s: "Removed favourite." in "".join(s.cells))
        second.keys("F")
        second.cancel()
        self.assertEqual(second.read_buffer(), ("rsync --v", 9))
        second.close()
        last = TmuxShell(self.home)
        self.addCleanup(last.close)
        last.text("rsync --ar")
        last.open_menu()
        last.keys("F")
        last.wait_for(lambda s: "No favourites for this command." in s.cells[2])
        last.keys("F")
        last.cancel()
        self.assertEqual(last.read_buffer(), ("rsync --ar", 10))
        self.assertFalse(last.executed.exists())

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_filtered_favourites_and_recent_git_edits_across_shells(self):
        """Use both lists across a resize, then inspect the actual private store and both editors."""
        recent = self.home / ".local/state/cli-interactive-help-user/recent-options.json"
        suffix = '  --no-color HEAD -- "private-93f8 界"'
        setup = 'export CLI_HELP_RECENT_OPTIONS=1; git() { printf executed > "$HOME/executed"; }'
        for zle in (False, True):
            with self.subTest(zle=zle):
                shell = self.zle("bindkey -e\n" + setup, extra=("CLI_HELP_NARROW_MENU=1",)) if zle else TmuxShell(self.home)
                try:
                    if not zle:
                        shell.text(setup)
                        shell.keys("Enter")
                    prefix = "git log --graph" if zle else "git log --color"
                    shell.text(prefix + suffix)
                    shell.keys(*(["Left"] * len(suffix)))
                    shell.open_menu()
                    if not zle:
                        shell.keys("R")
                        shell.wait_for(lambda s: "one option" in s.cells[3] and "? keys" in s.cells[-1]
                                       and "remove" not in s.cells[-1] and "jump" not in s.cells[-1])
                        shell.keys("R")
                        shell.keys("f")
                        shell.wait_for(lambda state: "Saved favourite." in "".join(state.cells))
                        self.assertFalse(recent.exists())
                    for key in (("F", "R") if zle else ("F",)):
                        shell.keys(key, "/", "c", "o", "l", "?")
                        shell.wait_for(lambda s: "Search: col?" in s.cells[1] and "F1 keys" in s.cells[-1])
                        shell.resize(79, 16)
                        shell.wait_for(lambda s: "spellings only" in s.cells[2] and "Enter, then s" in s.cells[3])
                        shell.keys("F1")
                        shell.wait_for(lambda s: "Keyboard reference" in s.cells[0])
                        shell.resize(60, 16)
                        shell.keys("Escape", "BSpace", "Enter")
                        shell.wait_for(lambda s: "--color" in s.cells[2] and "1 total" in s.cells[-3]
                                       and "Ctrl-U clear" in s.cells[-1] and "f remove" in s.cells[-1])
                        shell.resize(80, 24)
                        shell.wait_for(lambda s: "Filter: col" in s.cells[1] and "? keys" in s.cells[-1])
                        shell.resize(60, 16)
                        shell.keys("s", "/")
                        shell.text("x" * 55 + "Z")
                        shell.wait_for(lambda s: "All fields · Search: …" in s.cells[1] and s.cells[1].endswith("Z"))
                        shell.keys("Escape")
                        shell.wait_for(lambda s: "All fields · Filter: col" in s.cells[1] and "--color" in s.cells[2])
                        shell.keys("Enter")
                        shell.wait_for(lambda s: any("> --color=WHEN" in row for row in s.cells))
                    if zle:
                        shell.keys("Right")
                    shell.wait_for(lambda s: "Later --no-color" in " ".join(s.cells))
                    shell.keys("v", "Down")
                    shell.wait_for(lambda s: "Later --no-color takes precedence." in s.cells[-7]
                                   and "--color=auto" in [cell.strip() for cell in s.cells])
                    shell.keys("Enter")
                    shell.wait_for(lambda s: not s.alternate)
                    self.assertEqual(shell.read_buffer(), ("git log --color=auto" + suffix, 21))
                    self.assertFalse(shell.executed.exists())
                    entries = [{"command": ["git", "log"], "flag": "--color"}]
                    self.assertEqual(json.loads(recent.read_bytes()), entries)
                    self.assertEqual(json.loads(self.store.read_bytes()), entries)
                    before = recent.stat().st_ino
                    shell.keys("C-a", "C-k")
                    shell.text("git log --graph")
                    shell.open_menu()
                    shell.keys("R", "/", "q", "Escape")
                    shell.wait_for(lambda s: "Recent options" in s.cells[0] and "--color" in s.cells[2])
                    shell.cancel("C-c")
                    self.assertEqual(shell.read_buffer(), ("git log --graph", 15))
                    self.assertEqual(recent.stat().st_ino, before)
                finally:
                    shell.close()

    def zsh_installer(self):
        """Select the verified first build for package runs, or the checkout otherwise."""
        candidate = os.environ.get("CLI_HELP_TEST_RELEASE_DIR")
        if candidate:
            from test_release_snapshot import verify_candidate
            directory = Path(candidate).resolve(strict=True)
            verify_candidate(directory)
            return [next(directory.glob("*.run")), "install"]
        return ["install.sh"]

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_installed_zsh_favourites_and_lifecycle(self):
        install = self.zsh_installer()
        self.script(*install, "--shell", "zsh")
        self.assertFalse((self.home / ".bashrc").exists())
        self.script(*install, "--shell", "zsh")
        shell = self.zle(installed=True)
        self.check_exact_jump(shell)
        self.check_favourite(shell)
        recent = self.home / ".local/state/cli-interactive-help-user/recent-options.json"
        self.assertFalse(recent.exists())
        shell.keys("C-a", "C-k")
        shell.text("export CLI_HELP_RECENT_OPTIONS=1")
        shell.keys("Enter")
        shell.text("rsync --ar")
        shell.open_menu()
        shell.keys("Enter")
        shell.wait_for(lambda state: not state.alternate)
        self.assertEqual(shell.read_buffer(), ("rsync --archive ", 16))
        history = recent.read_bytes()
        self.assertEqual(json.loads(history), [{"command": ["rsync"], "flag": "--archive"}])
        startup = (self.home / ".zshrc").read_bytes()
        saved = self.store.read_bytes()
        prefix = self.home / ".local/share/cli-interactive-help"
        # Reuse the staged runtime as an incoming distribution with one new adapter.
        incoming = self.home / "incoming"
        shutil.copytree(prefix, incoming)
        adapter = Path("zsh/interactive-help.zsh")
        with (incoming / adapter).open("a") as stream:
            stream.write("\n# Updated widget fixture.\n")
        self.script(incoming / "update.sh")
        self.assertEqual((prefix / adapter).read_bytes(), (incoming / adapter).read_bytes())
        self.assertEqual((self.home / ".zshrc").read_bytes(), startup)
        self.assertEqual(self.store.read_bytes(), saved)
        self.assertEqual(recent.read_bytes(), history)
        self.script("uninstall.sh")
        self.assertEqual(recent.read_bytes(), history)
        self.assertNotIn("interactive-help", (self.home / ".zshrc").read_text())
        self.assertFalse((self.home / ".local/share/cli-interactive-help").exists())
        self.assertEqual(self.store.read_bytes(), saved)

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_zle_cancel_resize_ctrl_c_and_rebind(self):
        """An alternate key in vi insertion mode preserves multibyte text and scrollback."""
        shell = self.zle("bindkey -v\nCLI_HELP_ZSH_KEY=H\nbindkey -M viins -r '^[H'")
        line = "rsync 'é é 界' --ar"
        before = shell.pending(line)
        shell.open_menu(("Escape", "H"))
        shell.resize(59, 15)
        shell.wait_for(lambda s: "Resize" in s.cells[0])
        shell.resize(100, 24)
        shell.cancel("C-c")
        self.assertEqual(shell.read_buffer(), (line, len(line)))
        self.assertEqual(shell.capture().history_markers(), before.history_markers())
        shell.open_menu(("Escape", "H"))
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (line, len(line)))
        self.assertFalse(self.store.exists())
        self.assertFalse(shell.executed.exists())

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_conflict_restore_idempotence_and_later_binding(self):
        """Exercise the real ZLE keymap, including a user override after binding."""
        setup = (
            "bindkey -e\nbindkey '^[h' end-of-line\n"
            "source " + shlex.quote(str(ROOT / "zsh/interactive-help.zsh")) + "\n"
            "bindkey '^[h' > \"$HOME/maps\"\n"
            "bindkey '^[h' run-help\ncli_help_bind\ncli_help_bind\nbindkey '^[h' >> \"$HOME/maps\"\n"
            "cli_help_unbind\nbindkey '^[h' >> \"$HOME/maps\"\n"
            "cli_help_bind\nbindkey '^[h' beginning-of-line\ncli_help_unbind\nbindkey '^[h' >> \"$HOME/maps\"")
        self.zle(setup)
        self.assertEqual([line.split()[-1] for line in (self.home / "maps").read_text().splitlines()],
                         ["end-of-line", "cli-interactive-help", "run-help", "beginning-of-line"])

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_bad_responses_never_replace_the_buffer(self):
        """Exercise the checkout's Emacs insertion map with a disposable helper."""
        self.check_replies(installed=False, key="h")

    @unittest.skipUnless(ZSH, "Linux Zsh required")
    def test_installed_vi_replies_preserve_pending_edit(self):
        """Exercise the installed widget on a remapped vi insertion key."""
        (self.home / ".zshrc").write_text("bindkey -v\nCLI_HELP_ZSH_KEY=H\nbindkey -M viins -r '^[H'\n")
        self.script(*self.zsh_installer(), "--shell", "zsh")
        self.check_replies(installed=True, key="H")

    def check_replies(self, *, installed, key):
        """Check exact reply framing and character offsets without submitting the pending line."""
        helper = self.home / "fixture helper"
        shell = self.zle(installed=installed, extra=["CLI_HELP_PYTHON=" + str(helper)])
        prefix, suffix = "rsync café --ar", ' "two 界"'
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        for result in (":", r"printf '1\0x'", r"printf '1\0x\0extra\0'", r"printf '99\0x\0'",
                       r"printf '1\0x\0'; exit 1", r"printf '1\0x\nmore\0'", r"printf '1\0x\rmore\0'",
                       r"printf '1\0x\0\0'", r"printf '2\0界\0'", r"printf '1\0x\0tail'",
                       r"printf '1\0x\0\n'", r"printf '1\0x\0\n\n'"):
            with self.subTest(result=result):
                helper.write_text("#!/bin/sh\n" + result + "\n")
                helper.chmod(0o700)
                shell.keys("Escape", key)
                self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        edited = "rsync café --archive"
        helper.write_text(f"#!/bin/sh\nprintf '{len(edited)}\\0{edited}{suffix}\\0'\n")
        shell.keys("Escape", key)
        self.assertEqual(shell.read_buffer(), (edited + suffix, len(edited)))
        self.assertFalse(shell.executed.exists())

    def test_zsh_startup_directory_and_shell_selection(self):
        """A Zsh install preserves Bash and other startup bytes even on repeated installs."""
        directory = self.home / "dot files"
        directory.mkdir()
        self.environment["ZDOTDIR"] = str(directory)
        rc = directory / ".zshrc"
        rc.write_bytes(b"# retained")
        prefix = self.home / "custom '$()"
        self.script("install.sh", "--shell", "zsh", "--prefix", prefix)
        self.assertIn("zsh/interactive-help.zsh", rc.read_text())
        self.script("install.sh", "--prefix", prefix, "--rc-file", rc, expected=1)
        self.script("uninstall.sh", "--prefix", prefix)
        self.assertEqual(rc.read_bytes(), b"# retained")
        self.assertFalse((self.home / ".bashrc").exists())
        self.script("install.sh", "--shell", "zsh", "--no-rc")
        self.assertEqual(rc.read_bytes(), b"# retained")
        self.script("uninstall.sh")

    def test_zsh_explicit_external_path_uses_external_documentation(self):
        line = "/usr/bin/echo "
        env = dict(self.environment, CLI_HELP_LINE=line, CLI_HELP_POINT=str(len(line)))
        result = subprocess.run([sys.executable, str(ROOT / "cli_help/main.py"), "--explain", "--shell", "zsh"],
                                env=env, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result)
        report = json.loads(result.stdout)
        self.assertEqual(report["resolved_command"], ["echo"])
        self.assertEqual(report["code"], "discovery_required")
        self.assertEqual(report["route"]["kind"], "generic")

    def test_zsh_refuses_bash_builtin_help_and_unsafe_context(self):
        """Passive and interactive entry points reject before a probe or terminal open."""
        result = subprocess.run([sys.executable, str(ROOT / "cli_help/main.py"), "--doctor", "--shell", "zsh"],
                                env=self.environment, text=True, capture_output=True, timeout=10)
        checks = {item["name"]: item for item in json.loads(result.stdout)["checks"]}
        self.assertTrue(checks["zsh"]["required"])
        self.assertNotIn("bash", checks)
        self.assertNotIn("stty", checks)
        for line, code in (("cd ", "bash_builtin_in_zsh"), ("builtin printf ", "bash_builtin_in_zsh"),
                           ("rsync $(private) --", "unsupported_shell_syntax")):
            env = dict(self.environment, CLI_HELP_LINE=line, CLI_HELP_POINT=str(len(line)))
            for args in (["--explain", "--shell", "zsh"], ["--zsh"]):
                res = subprocess.run([sys.executable, str(ROOT / "cli_help/main.py"), *args],
                                     env=env, text=True, capture_output=True, timeout=10)
                self.assertEqual(res.returncode, 1)
                self.assertIn(code, res.stdout + res.stderr)
                self.assertNotIn("private", res.stdout + res.stderr)
        self.assertFalse(self.store.exists())
