"""Exercise opt-in recency at the edit response, storage and list boundaries."""

import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_numerical_presentation import BrowserLoop, CellScreen, ROOT, load_keys, ui
from git_choices import GitEdit, reviewed_choices

if sys.platform.startswith("linux"):
    import favourites
    import main


LOG = ["git", "log"]
MARKER = "private-operand-93f8"


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux private directory required")
class RecentOptionsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.folder = self.home / ".local/state/cli-interactive-help-user"
        self.path = self.folder / "recent-options.json"
        env = patch.dict(os.environ, dict(HOME=temp.name, PATH="/usr/bin:/bin", LC_ALL="C.UTF-8",
                                         CLI_HELP_DISCOVERY="off", CLI_HELP_RECENT_OPTIONS="1"), clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.profile = json.loads((ROOT / "profiles/git-log.json").read_text())

    def invoke(self, *args, selection=None, line="git log --color", fail_flush=False):
        """Replace only the terminal UI, then inspect real validated protocol bytes and diagnostics."""
        out, err = io.BytesIO(), io.StringIO()
        stdout = io.StringIO()
        stdout.buffer = out
        if fail_flush:
            stdout.buffer = Mock(wraps=out)
            stdout.buffer.flush.side_effect = OSError("fixture")
        with patch.dict(os.environ, CLI_HELP_LINE=line + " '" + MARKER + "'", CLI_HELP_POINT=str(len(line))), \
                patch.object(main, "choose_option", return_value=selection) as choose, \
                patch.object(sys, "argv", ["cli-help", *args]), patch.object(sys, "stdout", stdout), \
                patch.object(sys, "stderr", err):
            code = main.main()
        if choose.called:
            self.keys = choose.call_args.args[1]
        self.assertNotIn(MARKER, err.getvalue())
        return code, out.getvalue()

    def test_emission_is_required_and_only_bundled_identities_survive(self):
        self.assertEqual(self.invoke("--bash"), (0, b""))
        self.assertIn("show_recent", self.keys)
        edit = GitEdit(("--color",), "auto")
        self.assertEqual(self.invoke("--zsh", selection=edit, fail_flush=True)[0], 1)
        self.assertEqual(self.invoke("--bash", selection={"flag": "--invalid"})[0], 1)
        for marks in (("--graph",), ("--graph", "--all")):
            self.assertEqual(self.invoke("--bash", line="git log ", selection=GitEdit(marks))[0], 0)
        self.assertFalse(self.folder.exists())
        code, data = self.invoke("--zsh", selection=edit)
        self.assertEqual((code, data), (0, f"21\0git log --color=auto '{MARKER}'\0".encode()))
        self.assertEqual(json.loads(self.path.read_text()), [{"command": LOG, "flag": "--color"}])
        self.assertEqual(self.folder.stat().st_mode & 0o777, 0o700)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        before = self.path.read_bytes()
        for mode in ("--doctor", "--explain"):
            with patch.object(favourites, "_read", side_effect=AssertionError):
                self.assertNotIn(MARKER.encode(), self.invoke(mode)[1])
        self.assertEqual(before, self.path.read_bytes())

    def test_disabled_custom_and_discovery_never_touch_recent_state(self):
        option = self.profile["categories"][0]["options"][0]
        custom = self.home / "custom"
        custom.mkdir()
        (custom / "replacement.json").write_text(json.dumps(self.profile))
        with patch.object(favourites, "_directory", side_effect=AssertionError):
            for settings in ({"CLI_HELP_RECENT_OPTIONS": "0"}, {"CLI_HELP_RECENT_OPTIONS": "true"},
                             {"CLI_HELP_PROFILES": str(custom)}):
                with patch.dict(os.environ, settings):
                    self.assertEqual(self.invoke("--bash", selection=option)[0], 0)
                    self.assertNotIn("show_recent", self.keys)
            discovered = dict(self.profile, discovery={"source": "fixture"})
            with patch.object(main, "find_context", return_value=Mock(profile=discovered)), \
                    patch.object(main, "insert_option", return_value=("edited", 6)):
                self.assertEqual(self.invoke("--zsh", selection=option)[0], 0)
                self.assertNotIn("show_recent", self.keys)
        self.assertFalse(self.folder.exists())

    def test_distinct_recency_eviction_and_independent_commands(self):
        for index in range(21):
            favourites.record_recent(LOG, f"--option-{index}")
        favourites.record_recent(["git", "show"], "--option-2")
        favourites.record_recent(LOG, "--option-2")
        expected = ["--option-2"] + [f"--option-{i}" for i in range(20, 0, -1) if i != 2]
        self.assertEqual(favourites.flags(LOG, recent=True), expected)
        self.assertEqual(favourites.flags(["git", "show"], recent=True), ["--option-2"])
        # Start exactly at the global bound without a thousand disk writes.
        rows = [{"command": ["tool", str(i)], "flag": "--flag"} for i in range(1000)]
        self.path.write_text(json.dumps(rows))
        favourites.record_recent(LOG, "--graph")
        self.assertEqual(json.loads(self.path.read_bytes()), [{"command": LOG, "flag": "--graph"}, *rows[:-1]])

    def test_clear_while_disabled_retains_favourites_and_other_paths(self):
        with patch.dict(os.environ, XDG_STATE_HOME=str(self.home / "state"), CLI_HELP_RECENT_OPTIONS="0"):
            self.assertEqual(self.invoke("--clear-all-recent-options")[0], 0)
            self.assertFalse((self.home / "state").exists())
            favourites.change(LOG, "--graph", save=True)
            favourites.record_recent(LOG, "--graph")
            favourites.record_recent(["git", "show"], "--graph")
            self.assertEqual(self.invoke("--clear-recent-options", "git", "log")[0], 0)
            self.assertEqual(favourites.flags(LOG, recent=True), [])
            self.assertEqual(favourites.flags(["git", "show"], recent=True), ["--graph"])
            self.assertEqual(self.invoke("--clear-all-recent-options")[0], 0)
            self.assertEqual(list((self.home / "state/cli-interactive-help-user").iterdir()), [])
            self.assertEqual(favourites.flags(LOG), ["--graph"])

    def test_storage_failures_preserve_successful_edit_and_private_data(self):
        edit = GitEdit(("--color",), "auto")
        expected = self.invoke("--bash", selection=edit)
        before = self.path.read_bytes()
        with favourites._directory(True, recent=True):
            self.assertEqual(self.invoke("--bash", selection=edit), expected)
            self.assertEqual(self.invoke("--clear-all-recent-options")[0], 1)
        with patch.dict(os.environ, XDG_STATE_HOME="relative"):
            self.assertEqual(self.invoke("--bash", selection=edit), expected)
        self.assertEqual(before, self.path.read_bytes())
        for data in (b"{", b"x" * (1024 * 1024 + 1), b'[{"value":"secret"}]'):
            self.path.write_bytes(data)
            self.assertEqual(self.invoke("--bash", selection=edit), expected)
            self.assertEqual(self.path.read_bytes(), data)
        self.assertEqual(self.invoke("--clear-all-recent-options")[0], 0)
        target = self.home / "untouched"
        target.write_bytes(before)
        self.path.symlink_to(target)
        self.assertEqual(self.invoke("--bash", selection=edit), expected)
        self.assertEqual(self.invoke("--clear-all-recent-options")[0], 1)
        self.assertTrue(self.path.is_symlink())
        self.assertEqual(target.read_bytes(), before)

    def test_open_snapshot_and_interleaved_session_updates(self):
        """An old list removes only its selected identity and refreshes from disk."""
        favourites.record_recent(LOG, "--graph")
        favourites.record_recent(LOG, "--color")
        panel = ui.OptionListPanel.open(self.profile, recent=True)
        browser = ui.Browser(self.profile)
        favourites.record_recent(LOG, "--all")
        favourites.record_recent(LOG, "--graph")
        panel.handle(browser, "toggle_favourite", "f", 11)
        self.assertEqual(panel.visible, ["--graph", "--all"])
        self.assertEqual(favourites.flags(LOG, recent=True), ["--graph", "--all"])
        self.assertEqual(panel.visible[panel.index], "--graph")
        before = self.path.read_bytes()
        with patch.object(favourites.os, "replace", side_effect=PermissionError):
            self.assertEqual(self.invoke("--bash", selection=GitEdit(("--color",), "never"))[0], 0)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(list(self.folder.iterdir()), [self.path])

    def list_frames(self, events, keys=None, width=60, guided=False):
        """Capture the real list, guide and underlying browser through a cancelled edit."""
        screen = CellScreen(16, width, list(events))
        frames = []
        screen.refresh = lambda: frames.append(screen.text())
        with patch.dict(os.environ, CLI_HELP_NARROW_MENU=str(int(guided))), BrowserLoop(screen):
            self.assertIsNone(ui.run_browser(screen, self.profile, "", keys or load_keys(), recent=True,
                                             choices=reviewed_choices(self.profile, (), ())))
        self.assertFalse(screen.keys)
        return frames

    def test_empty_and_missing_rows_offer_recovery_instead_of_edits(self):
        """Hints and the guide must agree on what can be done with no target."""
        for key in "RF":
            frames = self.list_frames(key + "?")
            self.assertIn("one option" if key == "R" else "press f", frames[1])
            self.assertIn("? keys", frames[1])
            for frame in frames[1:3]:
                self.assertNotIn("jump", frame.lower())
                self.assertNotIn("remove", frame.lower())
        self.assertFalse(self.path.exists())
        favourites.record_recent(LOG, "--graph")
        favourites.change(LOG, "--graph", save=True)
        for key in "RF":
            frames = self.list_frames(key + "/z\n?\x1b\x15")
            self.assertIn("F1 keys", frames[3])
            self.assertIn("Ctrl-U clear", frames[3])
            self.assertIn("clear", frames[4])
            for frame in frames[3:5]:
                self.assertIn("spellings only", frame)
                self.assertIn("descriptions and units", frame)
            for frame in frames[3:6]:
                self.assertNotIn("jump", frame.lower())
                self.assertNotIn("remove", frame.lower())
            self.assertIn("enter jump", frames[7])

    def test_recent_review_distinguishes_saving_from_removing(self):
        """Drawing guidance uses the existing snapshots and never saves on a jump."""
        favourites.record_recent(LOG, "--graph")
        before = self.path.read_bytes()
        for width, guided in ((60, True), (60, False), (79, True), (80, False)):
            with self.subTest(width=width, guided=guided), patch.object(
                    favourites, "flags", wraps=favourites.flags) as reads:
                frames = self.list_frames("R?\x1b\nq", width=width, guided=guided)
                self.assertEqual(reads.call_count, 2)
                self.assertIn("Enter to review", frames[1])
                self.assertIn("f to save if Unsaved", frames[1])
                self.assertIn("Remove from this list only", frames[2])
                self.assertIn("Unsaved", frames[4])
        self.assertEqual(favourites.flags(LOG), [])
        self.list_frames("R\nfq")
        self.assertEqual(favourites.flags(LOG), ["--graph"])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertNotIn("to save if Unsaved", self.list_frames("R")[1])
        self.list_frames("Rf")
        self.assertEqual(favourites.flags(LOG), ["--graph"])
        self.assertFalse(self.path.exists())

    def test_stale_and_remapped_list_controls(self):
        """Stale entries remain removable and printable help keys stay literal in search."""
        favourites.record_recent(LOG, "--graph")
        favourites.record_recent(LOG, "--gone")
        keys = dict(load_keys(), accept=["+"], toggle_favourite=["-"], search=[";"],
                    keyboard_help=["!", "f6"], clear_search=["~"])
        frames = self.list_frames(["R", "!", "\x1b", "-", ";", "!", ui.curses.KEY_F6, "\x1b", "\n"], keys)
        self.assertIn("[stale]", frames[1])
        self.assertIn("- remove", frames[1])
        self.assertIn("! keys", frames[1])
        self.assertNotIn("jump", frames[1])
        self.assertNotIn("Jump", frames[2])
        self.assertIn("+ to review, then - to save", frames[4])
        self.assertIn("Search: !", frames[6])
        self.assertIn("F6 keys", frames[6])
        self.assertIn("Filter spellings", frames[7])
        self.assertIn("~ clear", frames[9])
        del keys["toggle_favourite"]
        keys["keyboard_help"] = ["!"]
        frames = self.list_frames("R;", keys)
        self.assertNotIn("remove", frames[1])
        self.assertNotIn("to save", frames[1])
        self.assertNotIn("! keys", frames[2])

    def test_recent_guide_preserves_marks_and_unavailable_favourites(self):
        """A failed favourites read must not suggest saving or block recent review."""
        favourites.record_recent(LOG, "--graph")
        original = favourites.flags

        def unavailable(command, *, recent=False):
            if not recent:
                raise PermissionError
            return original(command, recent=True)

        with patch.object(favourites, "flags", side_effect=unavailable):
            frames = self.list_frames("xR?\x1b\nX\x03", width=100)
        self.assertNotIn("to save", frames[2])
        self.assertIn("Favourites unavailable", frames[5])
        self.assertIn("Review marked switches", frames[6])
        self.assertIn("--oneline", frames[6])

    def test_recent_list_remaps_filters_review_and_independent_removal(self):
        config = self.home / "keys.json"
        config.write_text(json.dumps({"keys": {"last": ["R"]}}))
        self.assertNotIn("show_recent", load_keys(config))
        config.write_text(json.dumps({"keys": {"show_recent": ["+"], "toggle_favourite": ["-"]}}))
        keys = load_keys(config)
        favourites.change(LOG, "--graph", save=True)
        favourites.record_recent(LOG, "--graph")
        favourites.record_recent(LOG, "--gone")
        for width in (60, 79, 80):
            frames = []
            screen = CellScreen(16, width, ["+", "/", "g", ui.curses.KEY_F1, "\x1b", "r", "\n", "\n", "\n"])
            screen.refresh = lambda: frames.append(screen.text())
            with BrowserLoop(screen):
                result = ui.run_browser(screen, self.profile, "--all", keys, recent=True)
            self.assertIn("Keyboard reference", "".join(frames))
            self.assertIn("[stale] --gone", "".join(frames))
            self.assertEqual(result["flag"], "--graph")
        screen = CellScreen(16, 80, list("+\n--\x1b\x1b"))
        with BrowserLoop(screen):
            self.assertIsNone(ui.run_browser(screen, self.profile, "", keys, recent=True))
        self.assertFalse(self.path.exists())
        self.assertEqual(favourites.flags(LOG), ["--graph"])
        with patch.object(favourites, "flags", side_effect=AssertionError), BrowserLoop(screen):
            screen.keys = list("+\x1b")
            self.assertIsNone(ui.run_browser(screen, self.profile, "", keys, preview=True, recent=True))
