"""Verify explicit per-user saves and exact profile resolution in both menu layouts."""

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_numerical_presentation import BrowserLoop, CellScreen, load_keys, run_browser, ui
from core import HelpError, find_context, insert_option

if sys.platform.startswith("linux"):
    import favourites


COMMAND = ["fixture", "list"]


def profile(*groups):
    """Build distinct categories with no persistent data other than command and spelling."""
    return {"command": COMMAND, "description": "Private fixture",
            "categories": [{"name": f"Group {i}", "options": [
                {"flag": flag, "summary": "Private summary"} for flag in flags]}
                for i, flags in enumerate(groups)]}


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux state directory required")
class FavouriteTests(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.home = Path(private.name)
        environment = patch.dict(os.environ, HOME=str(self.home), XDG_DATA_HOME="", CLI_HELP_NARROW_MENU="0")
        environment.start()
        self.addCleanup(environment.stop)
        self.folder = self.home / ".local/share/cli-interactive-help-user"
        self.path = self.folder / "favourites.json"
        self.frames = []

    def menu(self, events, document=None, query="", width=80, keys=None, preview=False):
        """Replay real action dispatch and retain every painted frame."""
        screen = CellScreen(16, width, list(events))
        screen.refresh = lambda: self.frames.append(screen.text())
        with BrowserLoop(screen):
            return run_browser(screen, document or profile(["--one", "--two="]), query, keys or load_keys(), preview)

    def test_displayed_action_survives_concurrent_changes(self):
        """Two menus with the same snapshot cannot undo one another's intent."""
        document = profile(["--one", "--two"])
        first, other = ui.Browser(document), ui.Browser(document)
        for save in (True, False):
            for browser in (first, other):
                browser.load_favourites()
            first.favourite("toggle_favourite")
            favourites.change(COMMAND, "--two", save=True)
            before = self.path.stat().st_ino
            other.favourite("toggle_favourite")
            self.assertEqual(self.path.stat().st_ino, before)
            self.assertEqual("--one" in favourites.flags(COMMAND), save)
            self.assertIn("--two", other.saved)

    def test_status_follows_selection_panel_and_remaps(self):
        keys = dict(load_keys(), toggle_favourite=["+"], show_favourites=["="])
        favourites.change(COMMAND, "--two=", save=True)
        for width in (60, 79, 80, 100, 120):
            with self.subTest(width=width), patch.dict(os.environ, CLI_HELP_NARROW_MENU="1"):
                self.frames.clear()
                self.menu("j\x1b", width=width, keys=keys)
                self.assertIn("Unsaved · + save", self.frames[0])
                self.assertIn("Saved · + remove", self.frames[1])
                self.assertIn("= favourites", self.frames[1])
                self.assertIn("? keys", self.frames[1])
        self.menu("j=+\x1b\x1b", keys=keys)
        self.assertIn("Unsaved · + save", self.frames[-1])

    def test_reads_once_and_skips_previews_and_disabled_controls(self):
        with patch.object(favourites, "flags", wraps=favourites.flags) as read:
            self.menu("fF\x1b", preview=True)
            keys = {k: v for k, v in load_keys().items() if "favourite" not in k}
            self.menu("jfF\x1b", keys=keys)
            read.assert_not_called()
            self.menu("jk/one\n\x1b")
            read.assert_called_once_with(COMMAND)
        self.assertFalse(self.folder.exists())

    def test_unavailable_status_recovers_without_guessing_action(self):
        browser = ui.Browser(profile(["--one"]))
        favourites.change(COMMAND, "--one", save=True)
        with patch.object(favourites, "flags", side_effect=PermissionError):
            self.menu("\x1b")
            self.assertIn("Favourites unavailable", self.frames[0])
            browser.load_favourites()
        browser.favourite("toggle_favourite")
        self.assertEqual(browser.saved, {"--one"})
        self.assertEqual(favourites.flags(COMMAND), ["--one"])

    def test_favourite_cannot_detach_an_existing_operand(self):
        document = profile(["--one", "--two"])
        document["categories"][0]["options"][0]["argument"] = "VALUE"
        favourites.change(COMMAND, "--two", save=True)
        prefix = "fixture list --one"
        context = find_context(prefix + " 'private 界'", len(prefix), [document])
        selected = self.menu("F\n\n", document, context.query)
        self.assertEqual(selected["flag"], "--two")
        with self.assertRaises(HelpError) as caught:
            insert_option(context, selected)
        self.assertEqual(caught.exception.code, "option_value_protected")
        self.assertNotIn("private 界", "".join(self.frames) + self.path.read_text())

    def test_explicit_toggle_private_modes_and_separation(self):
        self.menu("F\x1b\x1b")
        self.assertFalse(self.folder.exists())
        self.menu("f\x1b", query="--two")
        self.assertEqual(json.loads(self.path.read_bytes()), [{"command": COMMAND, "flag": "--two="}])
        self.assertEqual(self.folder.stat().st_mode & 0o777, 0o700)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(favourites.flags(["fixture"]), [])
        with patch.dict(os.environ, HOME=str(self.home / "other")):
            self.assertEqual(favourites.flags(COMMAND), [])
        with patch.dict(os.environ, XDG_DATA_HOME=str(self.home / "data")):
            favourites.change(COMMAND, "--one", save=True)
            self.assertEqual(favourites.flags(COMMAND), ["--one"])
        self.menu("f\x1b", query="--two")
        self.assertEqual(favourites.flags(COMMAND), [])

    def test_exact_jump_after_reordering_and_filter_restore(self):
        self.menu("jf\x1b")
        changed = profile(["--two", "--new"], ["--two=", "--one"])
        for width in (60, 79, 80, 120):
            with self.subTest(width=width), patch.dict(os.environ, CLI_HELP_NARROW_MENU="1"):
                self.assertIs(self.menu("F\n\n", changed, "--new", width), changed["categories"][1]["options"][0])
                self.assertEqual(self.menu("F\x1b\n", changed, "--new", width)["flag"], "--new")
                self.assertIsNone(self.menu("F\x03", changed, "--new", width))

    def test_missing_flag_is_stale_and_cannot_insert(self):
        self.menu("jf\x1b")
        self.assertIsNone(self.menu("F\nf\x1b\x1b", profile(["--two"])))
        self.assertTrue(any("[stale] --two=" in frame for frame in self.frames))
        self.assertTrue(any("Stale entry" in frame for frame in self.frames))
        self.assertEqual(favourites.flags(COMMAND), [])

    def test_long_list_paging_and_remove_preserve_other_commands(self):
        rows = [f"--item-{i}" for i in range(27)]
        for flag in rows:
            favourites.change(COMMAND, flag, save=True)
        favourites.change(["other"], "--other", save=True)
        result = self.menu(["F", ui.curses.KEY_NPAGE, ui.curses.KEY_END, "f", "\n", "\n"],
                           profile(rows), width=60)
        self.assertEqual(result["flag"], rows[-2])
        self.assertEqual(favourites.flags(["other"]), ["--other"])
        self.assertEqual(favourites.flags(COMMAND), rows[:-1])
        favourites.change(COMMAND, rows[-1], save=False)
        self.assertEqual(favourites.flags(COMMAND), rows[:-1])

    def test_filter_middle_and_escape_in_both_layouts(self):
        """Reach item 13 by typing two digits and applying the filter."""
        rows = [f"--item-{i}" for i in range(27)]
        for flag in rows:
            favourites.change(COMMAND, flag, save=True)
        keys = dict(load_keys(), search=[";"], show_favourites=["="])
        for width, guided in ((60, False), (60, True), (79, True), (80, False)):
            with self.subTest(width=width, guided=guided), patch.dict(os.environ, CLI_HELP_NARROW_MENU=str(int(guided))):
                self.frames.clear()
                result = self.menu("=;13\n;q\x1b\n\n", profile(rows), rows[5], width, keys)
                self.assertEqual(result["flag"], rows[13])
                self.assertTrue(any("1 of 1" in frame and "27 total" in frame for frame in self.frames))
                self.assertTrue(any("No matches" in frame for frame in self.frames))
                self.assertEqual(self.menu("=;13\n\x1b\n", profile(rows), rows[5], width, keys)["flag"], rows[5])
        self.assertEqual(favourites.flags(COMMAND), rows)

    def test_filter_removal_stale_and_concurrent_refresh(self):
        for flag in ("--one", "--two", "--two="):
            favourites.change(COMMAND, flag, save=True)
        document = profile(["--one", "--two="])
        original = favourites.change

        def concurrent(command, flag, *, save):
            original(COMMAND, "--two-other", save=True)
            original(COMMAND, "--one", save=False)
            return original(command, flag, save=save)

        with patch.object(favourites, "change", side_effect=concurrent):
            result = self.menu("F/two\n\nf\n\n", document)
        self.assertEqual(result["flag"], "--two=")
        self.assertIn("Stale entry", "".join(self.frames))
        self.assertIn("[stale] --two-other", "".join(self.frames))
        self.assertEqual(favourites.flags(COMMAND), ["--two=", "--two-other"])

    def test_no_writes_in_search_preview_or_categories(self):
        self.menu("/fF\x1b\x1b")
        self.menu("fF\x1b", preview=True)
        self.menu("\tf\x1b")
        self.menu("f\x1b", query="--absent")
        self.assertFalse(self.folder.exists())

    def test_remaps_legacy_keys_and_reference(self):
        config = self.home / "keys.json"
        config.write_text(json.dumps({"keys": {"last": ["f"], "first": ["F"]}}))
        keys = load_keys(config)
        self.assertNotIn("toggle_favourite", keys)
        self.assertNotIn("show_favourites", keys)
        config.write_text(json.dumps({"keys": {"toggle_favourite": ["+"], "show_favourites": ["="]}}))
        keys = load_keys(config)
        self.assertEqual(self.menu("+=\n\n", keys=keys)["flag"], "--one")
        labels = dict(ui.keyboard_sections(ui.Browser(profile(["--one"])), keys, None, False, False))
        self.assertEqual([key for key, _ in labels["Favourites"]], ["+", "="])
        self.assertNotIn("Favourites", dict(ui.keyboard_sections(ui.Browser(profile(["--one"])), keys, None, True, False)))

    def test_invalid_storage_is_untouched_and_browsing_remains_usable(self):
        self.folder.mkdir(mode=0o700, parents=True)
        for raw in (b"{broken", b'["private"]', b"x" * (favourites.LIMIT + 1),
                    b'[{"command":["x"],"flag":"\\u001b"}]', b'[{"command":["x"],"flag":"--x","value":1}]'):
            with self.subTest(size=len(raw)):
                self.path.write_bytes(raw)
                self.path.chmod(0o600)
                self.frames.clear()
                self.assertEqual(self.menu("fF\n")["flag"], "--one")
                self.assertIn("Favourites unavailable", self.frames[-1])
                self.assertEqual(self.path.read_bytes(), raw)

    def test_foreign_shared_and_symlinked_state_rejected(self):
        self.menu("f\x1b")
        before = self.path.read_bytes()
        with patch.object(favourites.os, "geteuid", return_value=os.getuid() + 1):
            self.assertRaises(ValueError, favourites.flags, COMMAND)
        self.path.chmod(0o644)
        self.assertRaises(ValueError, favourites.change, COMMAND, "--one", save=True)
        self.path.chmod(0o600)
        other = self.home / "elsewhere"
        self.path.rename(other)
        self.path.symlink_to(other)
        self.menu("f\x1b")
        self.assertEqual(other.read_bytes(), before)
        self.assertTrue(self.path.is_symlink())
        self.folder.rename(self.home / "moved")
        self.folder.symlink_to(self.home / "moved")
        self.assertRaises(OSError, favourites.flags, COMMAND)

    def test_write_failure_or_busy_lock_retains_original_bytes(self):
        self.menu("f\x1b")
        before = self.path.read_bytes()
        with patch.object(favourites.os, "replace", side_effect=PermissionError):
            self.assertEqual(self.menu("jf\n")["flag"], "--two=")
        self.assertEqual(list(self.folder.iterdir()), [self.path])
        with favourites._directory(True):
            self.assertRaises(BlockingIOError, favourites.change, COMMAND, "--one", save=True)
        self.folder.chmod(0o500)
        try:
            if os.geteuid():
                self.menu("jf\x1b")
        finally:
            self.folder.chmod(0o700)
        self.assertEqual(self.path.read_bytes(), before)
        with patch.dict(os.environ, XDG_DATA_HOME="relative"):
            self.assertRaises(ValueError, favourites.change, COMMAND, "--one", save=True)
