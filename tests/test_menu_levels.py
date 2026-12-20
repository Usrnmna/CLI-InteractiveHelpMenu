"""Check the three viewports against the approved FFmpeg layout and actual input units."""
import json
import tempfile
import time
from pathlib import Path
import unittest
from unittest.mock import patch
from test_functional_matrix import BrowserLoop
from test_numerical_presentation import Browser, CellScreen, ROOT, draw, load_keys
from test_terminal_screen import TerminalTestCase, TMUX_AVAILABLE, TmuxShell
import presentation
import ui
from ui import category_label


DETAILS_PATH = "Categories › Options › Details"


class MenuLevelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = json.loads((ROOT / "profiles/ffmpeg.json").read_text())

    def test_filter_keeps_active_suffix_and_complete_search(self):
        """Clip the fixed term first, never split a base and accent or match the clipped text."""
        query = "x" * 53 + "界e\u0301Z"
        browser = Browser(self.profile, guided=True)
        browser.fixed_query = "audio"
        browser.set_query(query)
        for names in (False, True):
            browser.names_only = names
            for width in (100, 79, 60, 80, 100):
                screen = CellScreen(16, width)
                for editing in (True, False):
                    capacity = draw(screen, browser, load_keys(), searching=editing)
                    label, = [text for (r, c, _), text in screen.cells.items() if (r, c) == (2, 0)]
                    self.assertTrue(label.startswith(("Names · " if names else "") +
                                                     ("Search: " if editing else "Filter: ")))
                    self.assertTrue(label.endswith("界e\u0301Z"), label)
                    self.assertIn("… & …" if width == 60 else " & ", label)
                    self.assertIn("No matches", screen.text())
                    self.assertGreater(capacity, 0)
                    self.assertEqual((browser.fixed_query, browser.query), ("audio", query))
        browser.fixed_query = "a" * 90
        browser.set_query("last")
        self.assertTrue(browser.filter_label(True, 59).endswith("… & last"))
        browser.fixed_query = ""
        browser.names_only = False
        browser.set_query("e\u0301" * 55 + "Z")
        self.assertEqual(browser.filter_label(True, 59), "Search: …" + "e\u0301" * 49 + "Z")

    def test_filtered_category_steps_stop_on_first_hit_and_keep_state(self):
        """Scan in order, skipping empty groups without counting or wrapping at the edge."""
        browser = Browser(self.profile)
        browser.fixed_query = "audio"
        browser.set_query("bps")
        self.assertEqual(browser.category, 1)
        browser.detail_offset = 4
        with patch.object(browser, "options", wraps=browser.options) as scan:
            browser.move_match(1)
            self.assertEqual([c.args[0] for c in scan.call_args_list], list(range(2, 12)))
        self.assertEqual((browser.category, browser.selected, browser.detail_offset), (11, 0, 0))
        browser.move_match(1)
        browser.detail_offset = 2
        browser.move_match(1)
        self.assertEqual((browser.category, browser.detail_offset), (13, 2))
        self.assertIn("No later", browser.notice)
        for index in (11, 1, 1):
            browser.move_match(-1)
            self.assertEqual(browser.category, index)
        self.assertIn("No earlier", browser.notice)
        self.assertEqual((browser.fixed_query, browser.query), ("audio", "bps"))
        browser.fixed_query = ""
        for index in (11, 13, 23, 25, 25):
            browser.move_match(1)
            self.assertEqual(browser.category, index)

    def test_filtered_category_keys_and_remaps(self):
        """Both layouts keep exact jumps, ordinary arrows and literal search keys available."""
        doc = {"command": ["sample"], "categories": [
            {"name": name, "options": [{"flag": flag, "summary": summary}]} for name, flag, summary in
            (("First", "--a", "find nN"), ("Empty", "--b", "other"),
             ("Third", "find", "nN"), ("Last", "--find", "nN"))]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "keys.json")
            path.write_text(json.dumps({"keys": {"last": ["n"], "first": ["N"]}}))
            self.assertTrue({"next_match", "previous_match"}.isdisjoint(load_keys(path)))
            path.write_text(json.dumps({"keys": {"next_match": ["%"], "previous_match": ["!"]}}))
            remapped = load_keys(path)
        for guided, width in ((False, 80), (True, 60)):
            for keys, forward, back in ((load_keys(), "n", "N"), (remapped, "%", "!")):
                script = "/find\n" + forward * 2 + back * 2 + "e/nN\x1b\n"
                screen = CellScreen(16, width, script)
                frames = []
                screen.refresh = lambda: frames.append(screen.text())
                with BrowserLoop(screen), patch.dict(ui.os.environ, CLI_HELP_NARROW_MENU=str(int(guided))):
                    choice = ui.run_browser(screen, doc, "", keys)
                self.assertEqual(choice["flag"], "find")
                for frame, name in zip(frames[6:12], ("First", "Third", "Last", "Third", "First", "Third")):
                    self.assertIn(name + " · " if guided else "| " + name, frame)
                self.assertIn("Search: findnN", frames[-2])
                self.assertIn("Filter: find", frames[-1])
        for query in ("--a", "absent"):
            browser = Browser(doc, query)
            browser.names_only = True
            browser.move_match(1)
            self.assertEqual(browser.category, 0)
            self.assertIn("No later", browser.notice)

    def test_navigation_help_and_scope_follow_the_active_pane(self):
        """Only a filtered Options pane offers category jumps, including custom bindings."""
        browser = Browser(self.profile)
        keys = load_keys()
        keys["next_match"] = ["%", "n"]
        del keys["previous_match"]

        def navigation(page=None, editing=False):
            return dict(ui.keyboard_sections(browser, keys, page, False, editing))["Navigation"]

        action = ("% n", "Next matching category")
        self.assertNotIn(action, navigation())
        browser.set_query("bps")
        for page in (None, "options"):
            self.assertIn(action, navigation(page))
            self.assertFalse(any("Previous matching" in text for _, text in navigation(page)))
            self.assertNotIn(action, navigation(page, True))
        self.assertNotIn(action, navigation("details"))
        self.assertNotIn(action, navigation("categories"))
        browser.focus = "categories"
        self.assertNotIn(action, navigation())
        browser.move_match(1)
        self.assertEqual(browser.category, 1)

        # Moving an ordinary step can still land on an empty category.
        browser.move_category(1)
        self.assertEqual((browser.category, browser.options()), (2, []))
        browser.focus = "options"
        browser.move_match(1)
        self.assertEqual(browser.category, 11)
        browser.clear_filter()
        with patch.object(browser, "options", side_effect=AssertionError("unfiltered scan")):
            browser.move_match(-1)

    def test_long_filter_keeps_matching_hidden_prefix_and_restores_on_escape(self):
        """Rows sharing the visible tail remain distinct after clearing and restoring a filter."""
        suffix = "z" * 54 + "Z"
        query = "keep" + suffix
        doc = {"command": ["sample"], "categories": [{"name": "Flags", "options": [
            {"flag": "--wrong", "summary": "omit" + suffix}, {"flag": "--right", "summary": query}]}]}
        screen = CellScreen(16, 60, "/" + query + "\n/\x15nN\x1b\n")
        with BrowserLoop(screen):
            choice = ui.run_browser(screen, doc, "", load_keys())
        self.assertEqual(choice["flag"], "--right")
        self.assertIn("Filter: …", screen.text())
        self.assertIn("Matches summary", screen.text())
        self.assertNotIn("--wrong", screen.text())

    def test_filtered_draw_reuses_selected_rows_only_until_the_next_frame(self):
        """Each frame matches its own selected category once, including after a resize or edit."""
        browser = Browser(self.profile, guided=True)
        keys = load_keys()
        browser.fixed_query = "audio"
        for term, width in (("bp", 100), ("bps", 100), ("bps", 60), ("absent", 60), ("bp", 80)):
            browser.set_query(term)
            browser.compact_page = "options"
            screen = CellScreen(16, width)
            rows = self.profile["categories"][browser.category]["options"]
            with patch.object(browser, "matching", wraps=browser.matching) as match:
                draw(screen, browser, keys)
            self.assertEqual([c.args[1] for c in match.call_args_list if c.args[0] is rows], ["audio"])
            self.assertIn("Filter: audio & " + term, screen.text())
            if browser.options():
                self.assertIn(browser.options()[0]["flag"], screen.text())
            else:
                self.assertIsNone(browser.current_option())

    def test_exact_jump_preserves_order_and_uses_literal_case(self):
        """A literal outranks its equals form, while prose and prefixes never jump."""
        document = {"command": ["sample"], "categories": [
            {"name": "First", "options": [{"flag": flag, "summary": "see -v and list"}
                                          for flag in ("-V", "list=", "--other")]},
            {"name": "Second", "options": [{"flag": flag, "summary": "see list"}
                                           for flag in ("-v", "list", "--out=")]}]}
        browser = Browser(document)
        for query, flag in (("-v", "-v"), ("-V", "-V"), ("list", "list"), ("--out", "--out=")):
            browser.category = 0
            browser.set_query(query)
            before = [browser.options(i) for i in range(2)]
            browser.jump_exact()
            self.assertEqual(browser.current_option()["flag"], flag)
            self.assertEqual(browser.query, query)
            self.assertEqual(before, [browser.options(i) for i in range(2)])
            self.assertIsNone(browser.exact_destination())
        for query in ("", "see", "--o", "missing", "LIST"):
            browser.set_query(query)
            browser.detail_offset = 3
            before = vars(browser).copy()
            browser.jump_exact()
            for key in ("query", "selected", "category", "detail_offset", "focus"):
                self.assertEqual(getattr(browser, key), before[key])
        browser = Browser(self.profile)
        browser.set_query("bps")
        self.assertIsNone(browser.exact_destination())

    def test_applied_unit_lookup_skips_unrelated_prose(self):
        """Looking for a jump must not index off-screen prose on a unit miss."""
        for query in ("bps", "ms", "B/s"):
            with self.subTest(query=query):
                browser = Browser(self.profile)
                browser.set_query(query)
                screen = CellScreen(24, 100)
                keys = load_keys()
                draw(screen, browser, keys, searching=True)
                selection = browser.category, browser.selected
                with patch.object(presentation, "prose_aliases", wraps=presentation.prose_aliases) as aliases:
                    draw(screen, browser, keys)
                    browser.jump_exact()
                    draw(screen, browser, keys)
                    self.assertEqual(aliases.call_count, 0)
                self.assertEqual((browser.category, browser.selected), selection)
                self.assertNotIn("e exact", screen.text())

    def test_refinement_rechecks_the_fixed_phrase_for_each_unit_edit(self):
        """A longer alias can match rows absent from the preceding prefix."""
        browser = Browser(self.profile)

        def rows():
            return [row["flag"] for i in range(len(self.profile["categories"])) for row in browser.options(i)]

        browser.set_query("audio")
        candidates = rows()
        browser.set_query("bp")
        prefix = rows()
        browser.set_query("bps")
        hits = rows()
        self.assertEqual((len(candidates), len(prefix), len(hits)), (207, 18, 9))
        self.assertFalse(set(prefix).intersection(hits))
        browser.fixed_query = "audio"
        expected = [flag for flag in candidates if flag in hits]
        self.assertEqual(len(expected), 6)
        for query in ("bp", "bps", "bp", "bps", "bits per second"):
            browser.set_query(query)
            self.assertEqual(rows(), [flag for flag in candidates if flag in prefix] if query == "bp" else expected)
        browser.toggle_scope()
        with patch.object(ui, "search_alias", side_effect=AssertionError):
            self.assertFalse(rows())
        browser.clear_filter()
        self.assertFalse(browser.names_only or browser.fixed_query or browser.query)
        self.assertEqual(len(rows()), 1759)

    def test_scope_and_fixed_phrase_invalidate_filtered_jump_positions(self):
        document = {"command": ["test"], "categories": [
            {"name": "One", "options": [{"flag": "--prefix", "summary": "Select --out"},
                                        {"flag": "--out", "summary": "Other"}]},
            {"name": "Two", "options": [{"flag": "--out=", "summary": "Select destination"}]}]}
        browser = Browser(document)
        browser.set_query("--out")
        self.assertEqual(browser.exact_destination(), (0, 1))
        browser.toggle_scope()
        self.assertIsNone(browser.exact_destination())
        self.assertEqual(browser.current_option()["flag"], "--out")
        browser.toggle_scope()
        self.assertEqual(browser.selected, 1)
        browser.fixed_query = "select"
        browser.set_query("--out")
        self.assertEqual(browser.exact_destination(), (1, 0))
        browser.toggle_scope()
        self.assertIsNone(browser.exact_destination())
        self.assertIsNone(browser.current_option())

    def test_two_phrase_edit_restore_remaps_and_literal_shortcuts(self):
        """Check live frames during a miss, backspace, cancellation and empty refinement."""
        document = {"command": ["test"], "categories": [
            {"name": "One", "options": [{"flag": "--a", "summary": "audio companion"},
                                        {"flag": "--b", "summary": "audio bits per second"}]}]}
        with tempfile.TemporaryDirectory() as folder:
            config = Path(folder, "keys.json")
            config.write_text(json.dumps({"keys": {"up": ["s"], "down": ["&"]}}))
            legacy = load_keys(config)
            self.assertTrue({"toggle_scope", "refine_search"}.isdisjoint(legacy))
            config.write_text(json.dumps({"keys": {"toggle_scope": ["%"], "refine_search": ["+"]}}))
            keys = load_keys(config)
        for width, guided in ((60, "0"), (60, "1"), (79, "1"), (80, "0")):
            with self.subTest(width=width), patch.dict(ui.os.environ, CLI_HELP_NARROW_MENU=guided):
                events = "j+s&%+K\x1b+bpx\x7fs\n/\x15\x1b\n"
                screen = CellScreen(16, width, events)
                frames = []
                screen.refresh = lambda: frames.append(screen.text())
                with BrowserLoop(screen):
                    choice = ui.run_browser(screen, document, "audio", keys)
                self.assertEqual(choice["flag"], "--b")
                self.assertIn("audio & s&%+K", frames[7])
                self.assertEqual(frames[1], frames[8])
                self.assertIn("Filter: audio & bps", frames[-1])
                self.assertIn("summary + unit", frames[-1])
                self.assertIn("No matches", frames[12])
                screen = CellScreen(16, width, "%+a\n/\x15\n\n")
                with BrowserLoop(screen):
                    choice = ui.run_browser(screen, document, "--", keys)
                self.assertEqual(choice["flag"], "--a")
                self.assertIn("Names · Filter: --", screen.text())

    def test_unit_spelling_uses_filtered_position_and_clears_stale_destination(self):
        """Count prose matches before a literal and prefer it over an earlier equals form."""
        profile = {"command": ["sample"], "categories": [
            {"name": "First", "options": [{"flag": "--rate", "summary": "Rate in bits per second"},
                                          {"flag": "bps=", "summary": "Fallback"}]},
            {"name": "Second", "options": [{"flag": "--other", "summary": "Unrelated"},
                                           {"flag": "--output", "summary": "Output in bits per second"},
                                           {"flag": "bps", "summary": "Literal"}]}]}
        browser = Browser(profile)
        browser.set_query("bps")
        self.assertEqual(browser.exact_destination(), (1, 1))
        browser.set_query("ms")
        self.assertIsNone(browser.exact_destination())
        browser.set_query("bps")
        browser.jump_exact()
        self.assertEqual(browser.current_option()["flag"], "bps")
        self.assertEqual([row["flag"] for row in browser.options()], ["--output", "bps"])
        self.assertEqual(Browser(profile, "bps").current_option()["flag"], "bps")

    def test_remapped_jump_in_narrow_details_and_cancelled_search(self):
        """A remapped shortcut stays printable during search and works after restore."""
        document = json.loads((ROOT / "profiles/rsync.json").read_text())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "keys.json")
            path.write_text(json.dumps({"keys": {"last": ["e"]}}))
            self.assertNotIn("jump_exact", load_keys(path))
            path.write_text(json.dumps({"keys": {"jump_exact": ["o"]}}))
            keys = load_keys(path)
        for width, guided in ((60, True), (79, True), (60, False), (80, False), (120, False)):
            details = "l" if guided else ""
            events = "/--force\n/no\x1b" + details + "o\n"
            frames = []
            screen = CellScreen(16, width, events)
            screen.refresh = lambda: frames.append(screen.text())
            with BrowserLoop(screen), patch.dict(ui.os.environ, CLI_HELP_NARROW_MENU=str(int(guided))):
                selected = ui.run_browser(screen, document, "", keys)
            self.assertEqual(selected["flag"], "--force")
            self.assertIn("o exact", frames[-2])
            self.assertNotIn("o exact", frames[-1])
            self.assertIn("Matches", frames[-1])
            self.assertIn(DETAILS_PATH if guided else "Filter: --force", frames[-1])
        guide = dict(ui.keyboard_sections(Browser(document), keys, "details", False, False))
        self.assertIn(("o", "Jump to exact flag after applying"), guide["Filtering from Options"])

    def test_keyboard_help_defaults_and_legacy_bindings(self):
        """The example matches the defaults and an older question mark binding wins."""
        self.assertEqual(load_keys(ROOT / "config/keys.example.json"), load_keys())
        self.assertEqual(load_keys()["keyboard_help"], ["?", "f1"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "keys.json")
            path.write_text(json.dumps({"keys": {"search": ["?"], "last": ["m"]}}))
            keys = load_keys(path)
            self.assertEqual(keys["keyboard_help"], ["f1"])
            self.assertNotIn("toggle_summary_scroll", keys)
            screen = CellScreen(24, 80, ["?", "b", "p", "s", "\n", ui.curses.KEY_F1, "\x1b", "\n"])
            with BrowserLoop(screen):
                selected = ui.run_browser(screen, self.profile, "", keys)
            self.assertIn("Filter: bps", screen.text())
            self.assertIsNotNone(selected)
            path.write_text(json.dumps({"keys": {"keyboard_help": ["j"]}}))
            with self.assertRaises(ui.HelpError):
                load_keys(path)

    def test_keyboard_help_remaps_and_wraps_all_aliases(self):
        """Exercise narrow pages with wide aliases, fixed search editing and preview wording."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "keys.json")
            path.write_text(json.dumps({"keys": {
                "keyboard_help": ["界", "f6"], "accept": ["a"], "cycle_detail": ["V"],
                "search": ["s"], "clear_search": ["x"], "detail_up": ["{"], "detail_down": ["}"],
                "page_down": ["n"], "toggle_summary_scroll": ["M"], "detail_page": ["p"],
                "up": list("0123456789") + ["up", "北"], "cancel": ["z"]}}))
            keys = load_keys(path)
        browser = Browser(self.profile)
        screen = CellScreen(16, 60)
        pages = []
        page = 0
        while True:
            current, count = ui.draw_keyboard_help(screen, browser, keys, True, False, page)
            self.assertEqual(current, page)
            pages.append(screen.text())
            page += 1
            if page == count:
                break
        self.assertGreater(count, 1)
        text = "\n".join(pages)
        for label in ("界", "F6", "北", "Shift+V", "Shift+M", "Ctrl-U", "Enter", "Inspect",
                      "Esc", "Ctrl-C", "PageUp", "Backspace", "{", "}", "Filtering", "Reading"):
            self.assertIn(label, text)
        for label in ("Shift+D", "Space", "Insert", "PageDown"):
            self.assertNotIn(label, text)
        self.assertEqual(ui.draw_keyboard_help(screen, browser, keys, True, False, 999)[0], count - 1)

    def test_keyboard_help_cannot_navigate_or_accept_the_underlying_menu(self):
        """Guide keys are modal, including custom open, close and page controls."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "keys.json")
            path.write_text(json.dumps({"keys": {"keyboard_help": ["!"], "page_down": ["n"],
                                                 "page_up": ["p"], "accept": ["a"]}}))
            keys = load_keys(path)
        self.assertNotIn("next_match", keys)
        for guided, setup in (("0", ""), ("1", ""), ("1", "l")):
            with self.subTest(guided=guided, setup=setup):
                frames = []
                screen = CellScreen(16, 60, setup + "!nnaD/mpp!a")
                screen.refresh = lambda: frames.append(screen.text())
                with BrowserLoop(screen), patch.dict(ui.os.environ, {"CLI_HELP_NARROW_MENU": guided}):
                    selected = ui.run_browser(screen, self.profile, "-b:v", keys)
                self.assertEqual(selected["flag"], "-b:v")
                self.assertIn("! keys", frames[0])
                first = len(setup) + 1
                self.assertNotEqual(frames[first], frames[first + 1])
                self.assertIn("Accept or cancel", "\n".join(frames[first + 1:first + 3]))
                self.assertEqual(frames[len(setup)], frames[-1])

    def test_keyboard_help_labels_follow_focus_and_optional_actions(self):
        """A category opens Options. A preview inspects. Missing actions stay absent."""
        keys = load_keys()
        browser = Browser(self.profile, guided=True)
        screen = CellScreen(32, 60)
        for page, phrase in (("categories", "Open Options"), ("options", "Insert"),
                             ("details", "Back to Options")):
            browser.compact_page = page
            ui.draw_keyboard_help(screen, browser, keys, False, False, 0)
            for expected in (page.capitalize(), phrase, "Shift+D", "Space", "[", "]"):
                self.assertIn(expected, screen.text())
        del keys["detail_page"], keys["toggle_summary_scroll"]
        ui.draw_keyboard_help(screen, browser, keys, False, False, 0)
        self.assertNotIn("Space", screen.text())
        self.assertNotIn("motion", screen.text())

    def test_keyboard_help_pauses_summary_motion(self):
        """Time spent in the guide must not advance the summary or paint over the guide."""
        profile = {"command": ["sample"], "categories": [{"name": "One", "options": [
            {"flag": "-x", "summary": "A long description that extends beyond the available width."}]}]}
        screen = CellScreen(16, 60)
        now = 0
        frames = []
        screen.refresh = lambda: frames.append(screen.text())

        def input_at_deadlines():
            nonlocal now
            now, key = next(events)
            if key is None:
                raise ui.curses.error()
            return key

        events = iter([(1, "?"), (10, None), (11, "\x1b"), (11.9, None), (12, None), (13, "q")])
        screen.get_wch = input_at_deadlines
        with BrowserLoop(screen), patch.object(ui.time, "monotonic", lambda: now), patch.dict(
                ui.os.environ, {"CLI_HELP_SCROLL_SUMMARIES": "1", "CLI_HELP_NARROW_MENU": "0"}):
            self.assertIsNone(ui.run_browser(screen, profile, "", load_keys()))
        self.assertEqual(len(frames), 4)
        self.assertIn("Keyboard reference", frames[1])
        self.assertEqual(frames[0], frames[2])
        self.assertIn("… long description", frames[3])

    def test_keyboard_help_printable_only_binding_stays_literal_in_search(self):
        """A remapped guide key cannot intercept typed text or advertise an inactive key."""
        keys = load_keys()
        keys["keyboard_help"] = ["!"]
        screen = CellScreen(16, 60, "/!\x1b!q\x1b")
        frames = []
        screen.refresh = lambda: frames.append(screen.text())
        with BrowserLoop(screen):
            self.assertIsNone(ui.run_browser(screen, self.profile, "", keys))
        self.assertIn("Search: !", frames[2])
        self.assertNotIn("! keys", frames[2])
        self.assertIn("Keyboard reference", frames[4])
        self.assertEqual(frames[0], frames[-1])

    def test_match_reason_follows_selection_in_both_layouts(self):
        """The same filter can find different fields, even when a citation is hidden."""
        rows = [{"flag": "--needle", "summary": "Choose a format."},
                {"flag": "--path", "argument": "NEEDLE", "summary": "Choose a path."},
                {"flag": "--record", "summary": "Record a Needle."},
                {"flag": "--long", "summary": "More information.", "detail": "Find the needle here."},
                {"flag": "--manual", "summary": "Read more.", "detail": "Source: https://needle.example/doc"}]
        profile = {"command": ["sample"], "description": "Example", "categories": [{"name": "Find", "options": rows}]}
        for guided in (False, True):
            browser = Browser(profile, "nEeDle", guided=guided)
            screen = CellScreen(16, 60)
            self.assertEqual(browser.options(), rows)
            for index, reason in enumerate(("flag", "argument", "summary", "details", "source")):
                with self.subTest(guided=guided, reason=reason):
                    browser.selected = index
                    draw(screen, browser, load_keys(), searching=True)
                    self.assertIn("Matches " + reason, screen.text())
                    self.assertNotIn("needle.example", screen.text())
                    self.assertIn("> " + rows[index]["flag"], screen.text())
            browser.set_query("missing")
            draw(screen, browser, load_keys())
            self.assertNotIn("Matches ", screen.text())
            browser.set_query("--needle choose")
            draw(screen, browser, load_keys())
            self.assertIn("Matches across fields", screen.text())
            self.assertFalse(screen.styles)
            browser.set_query("")
            draw(screen, browser, load_keys())
            self.assertNotIn("Matches ", screen.text())
            self.assertFalse(screen.styles)

    def test_match_reason_for_aliases_and_hidden_numerical_sources(self):
        """Explain aliases without making symbol matching case-insensitive."""
        rsync = json.loads((ROOT / "profiles/rsync.json").read_text())
        screen = CellScreen(16, 60)
        for profile, query, reason in ((rsync, "KiB/s", "unit"), (self.profile, "bps", "unit"),
                                       (rsync, "3.4.1", "source"), (rsync, "--ar", "flag")):
            browser = Browser(profile, query, guided=True)
            for page in ("options", "details"):
                with self.subTest(query=query, page=page):
                    browser.compact_page = page
                    draw(screen, browser, load_keys())
                    self.assertIn("Matches " + reason, screen.text())
                    self.assertNotIn("https://", screen.text())

    def test_match_cells_follow_casefold_expansion_and_combining_marks(self):
        """A doubled sharp S and a zero-width accent must not shift the next match."""
        row = {"flag": "--x", "summary": "界Straße e\u0301lan Straße"}
        profile = {"command": ["sample"], "categories": [{"name": "One", "options": [row]}]}
        style = ui.curses.A_REVERSE | ui.curses.A_BOLD | ui.curses.A_UNDERLINE
        for guided, column in ((False, 27), (True, 7)):
            for query, spans in (("STRASSE", [(2, 6), (14, 6)]), ("ss", [(6, 1), (18, 1)]),
                                 ("界", [(0, 2)]), ("\u0301", [(9, 1)]), ("LAN", [(10, 3)])):
                with self.subTest(guided=guided, query=query):
                    screen = CellScreen(16, 60)
                    draw(screen, Browser(profile, query, guided=guided), load_keys())
                    self.assertEqual(screen.styles, [(4, column + x, size, style) for x, size in spans])
                    self.assertIn(row["summary"], screen.text())

    def test_match_in_a_scrolling_summary_only_marks_visible_cells(self):
        """A clipped occurrence gains emphasis when it scrolls into view."""
        row = {"flag": "--x", "summary": "A deliberately long explanation of the final match"}
        profile = {"command": ["sample"], "categories": [{"name": "One", "options": [row]}]}
        screen = CellScreen(16, 60)
        browser = Browser(profile, "MATCH")
        scroll = ui.SummaryScroll()
        draw(screen, browser, load_keys(), scroll=scroll)
        self.assertIn("Matches summary", screen.text())
        self.assertFalse(any(y == 4 for y, *_ in screen.styles))
        while scroll.deadline is not None:
            screen.styles.clear()
            scroll.tick(screen, scroll.deadline)
        style = ui.curses.A_REVERSE | ui.curses.A_BOLD | ui.curses.A_UNDERLINE
        self.assertEqual(screen.styles, [(4, 54, 5, style)])
        draw(screen, browser, load_keys(), scroll=scroll)
        self.assertIn((4, 54, 5, style), screen.styles)

    def test_match_styles_do_not_change_the_marker_or_page_capacity(self):
        """Check clipped labels, visible prose, unselected rows and the minimum size."""
        profile = {"command": ["sample"], "categories": [{"name": "One", "options": [
            {"flag": "--a-very-long-option-needle", "summary": "First.", "detail": "Use the needle here."},
            {"flag": "--needle", "summary": "Another needle."}]}]}
        browser = Browser(profile, "needle", level="Expanded")
        screen = CellScreen(16, 60)
        capacity = draw(screen, browser, load_keys())
        self.assertIn("Matches flag", screen.text())
        self.assertIn("…", screen.selected_row())
        self.assertFalse(any(row == 4 for row, *_ in screen.styles))
        self.assertTrue(any(row > 6 for row, *_ in screen.styles))
        self.assertTrue(any(row == 6 and col == 24 for row, col, *_ in screen.styles))
        browser.set_query("")
        self.assertEqual(draw(screen, browser, load_keys()), capacity)
        self.assertFalse(screen.styles)

    def test_match_reason_for_prose_unit_and_keyword(self):
        """A prose alias can match without a visible unit symbol."""
        profile = {"command": ["sample"], "categories": [{"name": "One", "options": [
            {"flag": "start", "kind": "keyword", "summary": "Wait several milliseconds."}]}]}
        browser = Browser(profile, "ms")
        screen = CellScreen(16, 60)
        draw(screen, browser, load_keys())
        self.assertIn("Matches unit", screen.text())
        self.assertFalse(screen.styles)
        browser.set_query("MS")
        self.assertEqual(browser.options(), [])
        browser.set_query("STA")
        draw(screen, browser, load_keys())
        self.assertIn("Matches keyword", screen.text())

    def test_search_escape_restores_initial_and_applied_filters(self):
        """Cancel a replacement search, then accept or move from the previous nonzero row."""
        profile = json.loads((ROOT / "profiles/rsync.json").read_text())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "keys.json")
            path.write_text(json.dumps({"keys": {"search": ["?"]}}))
            keys = load_keys(path)
        for guided in ("0", "1"):
            for query, setup, replacement, follow, expected in (
                ("--force", "", "\x15zz", "", "--force"),
                ("--force", "", "", "", "--force"),
                ("--force", "", "x", "j", "--no-force"),
                ("", "?zz\nj", "\x15no-such-result", "", "--no-fuzzy"),
                ("--force", "", "\x15", "", "--force"),
            ):
                with self.subTest(guided=guided, query=query, replacement=replacement):
                    screen = CellScreen(16, 60, setup + "?" + replacement + "\x1b" + follow + "\n")
                    with BrowserLoop(screen), patch.dict(ui.os.environ, {"CLI_HELP_NARROW_MENU": guided}):
                        option = ui.run_browser(screen, profile, query, keys)
                    self.assertEqual(option["flag"], expected)
                    self.assertIn("Filter: " + (query or "zz"), screen.text())

    def test_stream_codecs_at_both_sizes(self):
        browser = Browser(self.profile)
        browser.category, browser.selected = 1, 4
        keys = load_keys()
        for width, height, counts in ((80, 24, (9, 7, 3)), (60, 16, (5, 3, 2))):
            for level, count in zip(("Simple", "Detailed", "Expanded"), counts):
                browser.level = level
                screen = CellScreen(height, width)
                self.assertEqual(draw(screen, browser, keys), count)
                self.assertIn(level, screen.text())
                self.assertIn("bps", screen.text())
                if level == "Expanded":
                    self.assertIn("Result (bps)", screen.text())

    def test_semantic_matches_are_independent_of_viewport(self):
        browser = Browser(self.profile, "bps")
        self.assertEqual([o["flag"] for o in browser.options(1)], ["-b:v", "-b:a"])
        self.assertNotIn("-bufsize", [o["flag"] for o in browser.options(13)])
        for name, flag, query in (("ss", "--info", "bps"), ("scp", "-l", "bps"),
                                  ("rsync", "--bwlimit=", "KiB/s"), ("go-test", "-timeout", "microseconds"),
                                  ("go-test", "-timeout", "MICROSECONDS"),
                                  ("esptool-write-flash", "--flash-freq", "MHz")):
            profile = json.loads((ROOT / f"profiles/{name}.json").read_text())
            browser = Browser(profile, query)
            self.assertIn(flag, [o["flag"] for i in range(len(profile["categories"])) for o in browser.options(i)])

    def test_citation_free_levels_and_semantic_prose_search(self):
        from test_numerical_presentation import read_expanded, specimen
        profile = specimen(summary="Set a bandwidth. Source: https://example.org/bps",
                           detail="Use --endpoint https://service.test/api. Read the guide at https://manual.test/guide")
        browser = Browser(profile)
        for level in ui.LEVELS:
            browser.level = level
            screen = CellScreen(16, 60)
            draw(screen, browser, load_keys())
            self.assertNotIn("example.org", screen.text())
            self.assertNotIn("manual.test", screen.text())
        text, _ = read_expanded(browser)
        self.assertIn("https://service.test/api", text)
        self.assertNotIn("manual.test", text)
        self.assertNotIn("example.org", text)
        option = profile["categories"][0]["options"][0]
        self.assertNotIn("bps", browser.text(option).prose_units)
        option["detail"] = "Report bytes per second and milliseconds, with a second column in b/s."
        browser = Browser(profile)
        self.assertTrue({"bps", "B/s", "ms"} <= browser.text(option).prose_units)

    def test_unit_prose_preserves_boundaries_case_and_unicode_matches(self):
        """Rate symbols are case-sensitive, but unit words follow the Unicode regex."""
        aliases = presentation.prose_aliases
        for rate in ("bps", "Gb/s", "kbits/sec", "BİTS per second", "bıt/s"):
            with self.subTest(rate=rate):
                self.assertIn("bps", aliases(rate))
        for text in ("B/s", "BPS", "https://example.org/bps", "subseconds", "Mbpsx", "kilobytecode"):
            with self.subTest(text=text):
                self.assertEqual(aliases(text), set())
        self.assertEqual(aliases("ſeconds, mınutes, MİNUTES, Kilobytes"), {"s", "min", "kB"})
        self.assertEqual(aliases("MiLLiSeconds, megabytes per second, frames per second"),
                         {"ms", "MB/s", "fps"})

    def test_palette_uses_three_distinct_readable_roles_and_honors_no_color(self):
        colors = [(0, 0, 0), (700, 0, 0), (0, 800, 0), (900, 900, 0),
                  (0, 0, 700), (550, 0, 550), (0, 800, 800), (1000, 1000, 1000)]
        with patch.object(ui.curses, "has_colors", return_value=True), \
                patch.object(ui.curses, "COLORS", 8, create=True), \
                patch.object(ui.curses, "COLOR_PAIRS", 8, create=True), \
                patch.object(ui.curses, "use_default_colors"), \
                patch.object(ui.curses, "color_content", side_effect=colors.__getitem__), \
                patch.object(ui.curses, "color_pair", side_effect=lambda index: index), \
                patch.object(ui.curses, "init_pair") as init:
            for report, bg, choices in (("7;0", -1, [6, 3, 2]), ("0;7", -1, [4, 5, 1]),
                                        ("", 0, [6, 3, 2]), ("999", 0, [6, 3, 2])):
                with self.subTest(report=report), patch.dict(ui.os.environ, {"COLORFGBG": report, "NO_COLOR": ""}):
                    init.reset_mock()
                    self.assertEqual(ui.menu_colors(), (1, 2, 3))
                    self.assertEqual([call.args for call in init.call_args_list],
                                     [(i, fg, bg) for i, fg in enumerate(choices, 1)])
            with patch.dict(ui.os.environ, {"NO_COLOR": "1"}):
                init.reset_mock()
                self.assertEqual(ui.menu_colors(), (0, 0, 0))
                init.assert_not_called()

    def test_split_lists_share_the_baseline_and_leave_gutters(self):
        browser = Browser(self.profile)
        browser.category, browser.selected = 1, 4
        for height, width in ((16, 60), (24, 80), (40, 160)):
            left = min(26, width // 3)
            screen = CellScreen(height, width)
            draw(screen, browser, load_keys())
            rows = [(y, x, v) for (y, x, _), v in screen.cells.items() if v.startswith(("> ", "  "))]
            names = [y for y, x, _ in rows if x == 0]
            flags = [y for y, x, _ in rows if x == left]
            self.assertEqual(names[0], flags[0])
            self.assertEqual(names, list(range(names[0], names[-1] + 1, 2)))
            self.assertEqual(flags, list(range(flags[0], flags[-1] + 1, 2)))
            self.assertTrue(all(sum(map(ui.cell_width, v)) <= left - 3 for _, x, v in rows if x == 0))
            self.assertEqual(screen.cells[height - 2, 0, 0], "━" * (width - 1))
            self.assertIn("↑↓ move", screen.text())

    def test_short_details_have_no_paging_hint_and_custom_space_is_preserved(self):
        profile = {"command": ["short"], "description": "Short command", "categories": [{
            "name": "General", "options": [{"flag": "-v", "summary": "Print version"}]}]}
        browser = Browser(profile, guided=True)
        screen = CellScreen(16, 60)
        draw(screen, browser, load_keys())
        self.assertEqual(browser.compact_page, "options")
        browser.compact_page = "details"
        draw(screen, browser, load_keys())
        self.assertNotIn("Space", screen.text())
        self.assertIn("Print version", screen.text())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "keys.json"
            path.write_text(json.dumps({"keys": {"accept": [" "]}}))
            keys = load_keys(path)
            self.assertEqual(keys["accept"], [" "])
            self.assertEqual(keys["detail_page"], ["P"])

    def test_narrow_path_requires_opt_in_and_stops_at_eighty_columns(self):
        """Each open reads the current setting, including after it is removed."""
        profile = {"command": ["sample"], "categories": [{"name": "General", "options": [
            {"flag": "--version", "summary": "Show version."}]}]}
        for setting in ("1", "0", "yes", None):
            for width in (60, 79, 80):
                with self.subTest(setting=setting, width=width), patch.dict(ui.os.environ):
                    if setting is None:
                        ui.os.environ.pop("CLI_HELP_NARROW_MENU", None)
                    else:
                        ui.os.environ["CLI_HELP_NARROW_MENU"] = setting
                    screen = CellScreen(16, width, ["\n"])
                    with BrowserLoop(screen):
                        option = ui.run_browser(screen, profile, "", load_keys())
                    self.assertEqual(option["flag"], "--version")
                    compact = setting == "1" and width < 80
                    self.assertEqual("Categories › Options" in screen.text(), compact)
                    self.assertEqual("OPTIONS *" in screen.text(), not compact)

    def test_narrow_path_retains_count_and_list_space_during_search(self):
        """Long filters and zero hits must leave the current location readable."""
        profile = json.loads((ROOT / "profiles/rsync.json").read_text())
        browser = Browser(profile, "--bwlimit", guided=True)
        keys = load_keys()
        for width, height, capacity in ((60, 16, 5), (79, 24, 9)):
            screen = CellScreen(height, width)
            for query, count in (("--", "1/38"), ("界" * 70, "0/0")):
                browser.set_query(query)
                for editing in (True, False):
                    self.assertEqual(draw(screen, browser, keys, searching=editing), capacity)
                    self.assertIn("Categories › Options", screen.text())
                    self.assertIn("Network · " + count, screen.text())
                    label = screen.cells[2, 0, ui.curses.A_REVERSE if editing else 0]
                    prefix = "Search: " if editing else "Filter: "
                    self.assertTrue(label.startswith(prefix))
                    if count == "0/0":
                        available = width - 1 - len(prefix + "…")
                        self.assertEqual(label, prefix + "…" + "界" * (available // 2))
                        self.assertIn("No matches", screen.text())
                    else:
                        self.assertIn("Matches flag", screen.text())
                        self.assertIn("> --compress", screen.text())

    def test_narrow_path_wraps_clipped_titles_in_reference(self):
        """The last words of long titles remain accessible even in a preview."""
        command = ["longcommand", "part" * 20, "command-end"]
        category = "界e\u0301" * 40 + " category-end"
        flag = "--" + "x" * 51
        profile = {"command": command, "categories": [{"name": category, "options": [
            {"flag": flag, "summary": "Long text", "detail": "Long text " * 90}]}]}
        browser = Browser(profile, guided=True, compact_page="details", level="Detailed")
        screen = CellScreen(16, 60)
        keys = load_keys()
        draw(screen, browser, keys, preview=True)
        self.assertIn(DETAILS_PATH, screen.text())
        self.assertIn("… · 1/1", screen.text())
        self.assertEqual(screen.cells[3, 0, ui.curses.A_BOLD], flag)
        self.assertNotIn("Lines ", screen.text())
        self.assertIn("Space next", screen.text())
        self.assertNotIn("command-end", screen.text())
        self.assertNotIn("category-end", screen.text())
        pages = []
        while True:
            index, count = ui.draw_keyboard_help(screen, browser, keys, True, False, len(pages))
            pages.append(screen.text())
            if index + 1 == count:
                break
        full = "".join("".join(pages).split())
        self.assertIn("".join(command), full)
        self.assertIn(category.replace(" ", ""), full)

    def test_level_hint_shows_shift_and_respects_remapped_keys(self):
        profile = {"command": ["example"], "description": "Example", "categories": [{
            "name": "General", "options": [{"flag": "-v", "summary": "Show version"}]}]}
        for width in (60, 80, 200):
            for binding, label in (("D", "Shift+D"), ("V", "Shift+V"), ("v", "v"), ("f6", "f6")):
                keys = load_keys()
                keys["cycle_detail"] = [binding]
                screen = CellScreen(24, width)
                browser = Browser(profile, guided=True)
                browser.key_color = 17
                draw(screen, browser, keys)
                self.assertIn("Simple   " + label + " change view", screen.text())
                hint = "Simple   " + label + " change view"
                start = width - 1 - len(hint)
                self.assertEqual(screen.cells[0, start, 0], hint)
                self.assertEqual(screen.cells[0, start + len("Simple   "), ui.curses.A_BOLD | 17], label)
                self.assertNotIn("motion", screen.text())

    def test_command_title_yields_its_prefix_before_clipping_the_path(self):
        """Keep the path and effective level binding visible in split and narrow layouts."""
        cases = (
            (80, "git stash push", "Interactive help | git stash push", " change view"),
            (60, "git stash push", "Help | git stash push", " change view"),
            (60, "git some longer subcommand", "git some longer subcommand", " change view"),
            (60, "tool example-界界界 long subcommand", "tool example-界界界 long subcommand", ""),
        )
        profile = {"description": "Title test", "categories": [{"name": "Options", "options": [
            {"flag": "-v", "summary": "Show version"}]}]}
        for width, command, title, suffix in cases:
            for guided in (False, True):
                for level in ui.LEVELS:
                    with self.subTest(width=width, command=command, guided=guided, level=level):
                        browser = Browser(dict(profile, command=command.split()), guided=guided)
                        browser.level = level
                        screen = CellScreen(16, width)
                        draw(screen, browser, load_keys())
                        self.assertEqual(screen.cells[0, 0, ui.curses.A_BOLD], title)
                        hint = level + "   Shift+D" + suffix
                        self.assertEqual(screen.cells[0, width - 1 - len(hint), 0], hint)

    def test_motion_deadline_unicode_and_final_frame(self):
        screen = CellScreen(16, 60)
        motion = ui.SummaryScroll()
        field = (1, 4, 24, 5, "界e\u0301ABCDE")
        motion.select(field, 10)
        motion.tick(screen, 11.999)
        self.assertFalse(screen.cells)
        motion.tick(screen, 12)
        self.assertEqual(screen.cells[4, 24, ui.curses.A_REVERSE], "…e\u0301AB…")
        motion.select(field, 12.1)
        self.assertEqual(motion.deadline, 12.25)
        motion.tick(screen, 12.25)
        motion.tick(screen, 12.5)
        self.assertEqual(screen.cells[4, 24, ui.curses.A_REVERSE], "…BCDE")
        self.assertIsNone(motion.deadline)
        motion.select((2, *field[1:]), 17)
        self.assertEqual(motion.deadline, 19)
        self.assertEqual(motion.visible, "")

    def test_motion_requires_a_clipped_focused_summary(self):
        profile = {"command": ["scroll"], "description": "Geometry", "categories": [{
            "name": "General", "options": [{"flag": "--a", "summary": "A" * 120},
                                           {"flag": "--b", "summary": "Short text"}]}]}
        keys = load_keys()
        for guided in (False, True):
            browser = Browser(profile, guided=guided)
            screen = CellScreen(16, 60)
            self.assertTrue(browser.scroll_summaries)
            draw(screen, browser, keys)
            width = browser.summary_field[3]
            text = browser.summary_field[4]
            self.assertGreater(len(text), width)
            draw(screen, browser, keys, searching=True)
            self.assertIsNone(browser.summary_field)
            browser.move_option(1)
            draw(screen, browser, keys)
            self.assertIsNone(browser.summary_field)
            browser.move_option(-1)
            browser.focus = browser.compact_page = "categories"
            draw(screen, browser, keys)
            self.assertIsNone(browser.summary_field)

    def test_existing_m_binding_takes_precedence(self):
        with tempfile.TemporaryDirectory() as folder:
            config = Path(folder) / "keys.json"
            config.write_text(json.dumps({"keys": {"last": ["m"]}}))
            keys = load_keys(config)
            self.assertEqual(keys["last"], ["m"])
            self.assertNotIn("toggle_summary_scroll", keys)
            config.write_text(json.dumps({"keys": {"last": ["m"], "toggle_summary_scroll": ["M"]}}))
            self.assertEqual(load_keys(config)["toggle_summary_scroll"], ["M"])

    def test_bundled_categories_fit_and_remain_distinct_at_minimum_width(self):
        for path in sorted((ROOT / "profiles").glob("*.json")):
            with self.subTest(path=path.name):
                categories = json.loads(path.read_text())["categories"]
                labels = [category_label(category["name"], 15) for category in categories]
                self.assertTrue(all("…" not in label for label in labels), labels)
                self.assertEqual(len(labels), len(set(labels)), labels)



@unittest.skipUnless(TMUX_AVAILABLE, "Rendered menu checks require Linux and tmux")
class TerminalMenuLevelTests(TerminalTestCase):
    def test_narrow_path_edit_resize_and_retrace_details(self):
        """Change width mid-query, then retrace a wrong turn without losing the page."""
        shell = self.start()
        shell.text("export CLI_HELP_NARROW_MENU=1 CLI_HELP_SCROLL_SUMMARIES=0")
        shell.keys("Enter")
        shell.resize(60, 16)
        prefix, suffix = "rsync ", ' "café path"'
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        shell.open_menu()
        shell.keys(*(["Down"] * 6))
        shell.text("/--bw")
        editing = shell.wait_for(lambda s: s.cells[2] == "Search: --bw")
        self.assertRegex(editing.cells[1], r"^Categories › Options +Network · 1/\d+$")
        self.assertEqual(shell.resize(80, 24).cells[2], "Search: --bw")
        shell.text("limit")
        shell.wait_for(lambda s: s.cells[2] == "Search: --bwlimit")
        self.assertEqual(shell.resize(79, 24).cells[2], "Search: --bwlimit")
        shell.keys("Enter", "Right", "D", "D")
        shell.wait_for(lambda s: "Expanded" in s.cells[0] and s.cells[1].startswith(DETAILS_PATH))
        opening = shell.resize(60, 16)
        self.assertRegex(opening.cells[3], r"^--bwlimit=RATE +Lines 1–9/\d+$")
        shell.keys("Space")
        reading = shell.wait_for(lambda s: s.detail_range[0] > 1)
        shell.keys("Left")
        options = shell.wait_for(lambda s: s.cells[2] == "Filter: --bwlimit")
        self.assertTrue(any(row.startswith("> --bwlimit=RATE") for row in options.cells))
        shell.keys("Space", "Right")
        shell.wait_for(lambda s: s.cells == reading.cells)
        shell.keys("Left", "Left")
        shell.wait_for(lambda s: s.cells[1].startswith("Categories  ") and s.cells[2] == "Filter: --bwlimit")
        shell.keys("Right", "Right")
        shell.wait_for(lambda s: s.cells == opening.cells)
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        self.assertFalse(shell.executed.exists())

    def test_keyboard_help_preserves_reading_across_resize_and_never_inserts(self):
        """Page the guide over a filtered explanation, then restore the pending edit."""
        shell = self.start()
        shell.text("export CLI_HELP_NARROW_MENU=1 CLI_HELP_SCROLL_SUMMARIES=0 NO_COLOR=1")
        shell.keys("Enter")
        shell.resize(60, 16)
        prefix, suffix = "rsync --bwlimit", ' "café path"'
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        shell.open_menu()
        shell.keys("Right", "D", "D", "]", "]")
        before = shell.wait_for(lambda s: s.cells[1].startswith(DETAILS_PATH) and "Expanded" in s.cells[0])
        shell.text("?")
        first = shell.wait_for(lambda s: "Keyboard reference" in s.cells[0])
        self.assertIn("Details", first.cells[0])
        self.assertIn("PageDown", first.cells[-1])
        shell.keys("PageDown")
        shell.wait_for(lambda s: "Accept or cancel" in s.cells)
        shell.keys("Enter")
        self.assertIn("Keyboard reference", shell.resize(80, 24).cells[0])
        self.assertIn("Keyboard reference", shell.resize(79, 24).cells[0])
        self.assertIn("Keyboard reference", shell.resize(60, 16).cells[0])
        shell.keys("Escape")
        shell.wait_for(lambda s: s.cells == before.cells)
        shell.keys("Left")
        shell.wait_for(lambda s: s.cells[2] == "Filter: --bwlimit")
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        self.assertFalse(shell.executed.exists())

    def test_keyboard_help_search_keeps_printable_input_and_cancel_state(self):
        """Use F1 in a live edit and return to the same search and opening selection."""
        shell = self.start()
        shell.text("rsync --force")
        before = shell.open_menu()
        self.assertIn("? keys", before.cells[-1])
        shell.keys("/", "C-u")
        shell.text("?qmD")
        editing = shell.wait_for(lambda s: s.cells[2] == "Search: ?qmD")
        self.assertIn("F1 keys", editing.cells[-1])
        shell.keys("F1")
        shell.wait_for(lambda s: "Keyboard reference" in s.cells[0] and "Search" in s.cells[0])
        shell.keys("F1")
        shell.wait_for(lambda s: s.cells == editing.cells)
        shell.keys("Escape")
        shell.wait_for(lambda s: s.cells == before.cells)
        shell.text("?")
        shell.wait_for(lambda s: "Keyboard reference" in s.cells[0])
        shell.cancel("C-c")
        self.assertEqual(shell.read_buffer(), ("rsync --force", len("rsync --force")))
        self.assertFalse(shell.executed.exists())

    def test_match_reason_survives_resize_and_inserts_only_the_flag(self):
        """Read the monochrome underline in tmux and switch from a flag to a unit match."""
        shell = self.start()
        shell.text("export NO_COLOR=1 CLI_HELP_NARROW_MENU=1 CLI_HELP_SCROLL_SUMMARIES=0")
        shell.keys("Enter")
        prefix, suffix = "rsync --ar", ' "café path"'
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        frame = shell.open_menu()
        self.assertIn("Matches flag", frame.cells[3])
        self.assertTrue(frame.selected_row.startswith("> --archive "))
        for width in (79, 60, 80):
            frame = shell.resize(width, 16)
            self.assertIn("Matches flag", frame.cells[3])
            styled = shell.tmux("capture-pane", "-ep", "-t", "screen-test:0.0")
            self.assertRegex(styled, r"\x1b\[(?:\d+;)*4(?:;\d+)*m--ar\x1b")
        shell.keys("/", "C-u")
        shell.text("KiB/s")
        shell.wait_for(lambda s: s.cells[2] == "Search: KiB/s" and "Matches unit" in s.cells[3])
        shell.keys("Enter")
        shell.wait_for(lambda s: s.cells[2] == "Filter: KiB/s" and "Matches unit" in s.cells[3])
        shell.resize(60, 16)
        shell.keys("Right")
        details = shell.wait_for(lambda s: s.cells[1].startswith(DETAILS_PATH))
        self.assertIn("Matches unit", details.cells[2])
        self.assertTrue(details.cells[3].startswith("--bwlimit=RATE"))
        shell.cancel("Enter")
        self.assertEqual(shell.read_buffer(), ("rsync --bwlimit=" + suffix, len("rsync --bwlimit=")))
        self.assertFalse(shell.executed.exists())

    def test_search_escape_preserves_final_page_after_resize(self):
        """A reader at the end can still use Space to return to the top after reflow."""
        shell = self.start()
        shell.resize(80, 24)
        shell.text("rsync --bwlimit")
        shell.open_menu()
        shell.keys("D", "D", *(["]"] * 60))
        shell.wait_for(lambda s: "Space top" in s.cells[-1])
        shell.keys("/", "C-u")
        shell.text("no-such-result")
        shell.wait_for(lambda s: any("No matches" in row for row in s.cells))
        shell.resize(79, 16)
        shell.keys("Escape")
        last = shell.wait_for(lambda s: "Space top" in s.cells[-1])
        self.assertEqual(last.detail_range[1], last.detail_range[2])
        self.assertTrue(last.selected_row.startswith("> --bwlimit=RATE"))
        shell.keys("Space")
        shell.wait_for(lambda s: s.detail_range[0] == 1 and "Space next" in s.cells[-1])
        shell.cancel()
        self.assertEqual(shell.read_buffer(), ("rsync --bwlimit", len("rsync --bwlimit")))
        self.assertFalse(shell.executed.exists())

    def test_search_escape_reflows_reading_position_before_paging_and_insertion(self):
        """Compare cancellation with an uninterrupted resize from the same reading phrase."""
        shell = self.start()
        shell.text("export CLI_HELP_NARROW_MENU=1 CLI_HELP_SCROLL_SUMMARIES=0")
        shell.keys("Enter")
        shell.resize(160, 40)
        prefix, suffix = "rsync --bwlimit", ' "café path"'
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        shell.open_menu()
        shell.keys("D", "D", *(["]"] * 5))
        wide = shell.wait_for(lambda s: s.detail_range[0] == 6 and "supported" in s.detail_body[0])
        narrow = shell.resize(60, 16)
        self.assertIn("fractions are supported", narrow.cells[4])
        self.assertEqual(shell.resize(160, 40).cells, wide.cells)
        shell.keys("/", "C-u", "z", "z")
        shell.wait_for(lambda s: "Search: zz" in s.cells)
        for width, height in ((80, 24), (79, 24), (60, 16)):
            self.assertIn("Search: zz", shell.resize(width, height).cells)
        shell.keys("Escape")
        restored = shell.wait_for(lambda s: s.cells[1].startswith(DETAILS_PATH))
        self.assertEqual(restored.cells, narrow.cells)
        shell.keys("Space")
        shell.wait_for(lambda s: s.cells[4] != restored.cells[4] and s.cells[3].startswith("--bwlimit=RATE"))
        shell.cancel("Enter")
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix) + 1))
        self.assertFalse(shell.executed.exists())

    def test_initial_highlight_survives_layout_changes_and_midline_insertion(self):
        """Accept the highlighted equals row without detaching the separate value."""
        shell = self.start()
        shell.text("export CLI_HELP_NARROW_MENU=1")
        shell.keys("Enter")
        prefix, suffix = "rsync --bwlimit", ' "café path"'
        shell.text(prefix + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        wide = shell.open_menu()
        self.assertTrue(wide.selected_row.startswith("> --bwlimit=RATE"), wide.cells)
        for width, height in ((79, 24), (60, 16), (80, 24)):
            frame = shell.resize(width, height)
            rows = (frame.selected_row,) if width >= 80 else frame.cells
            self.assertTrue(any(row.startswith("> --bwlimit=RATE") for row in rows), frame.cells)
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
        shell.resize(60, 16)
        narrow = shell.open_menu()
        self.assertTrue(any(row.startswith("> --bwlimit=RATE") for row in narrow.cells), narrow.cells)
        shell.cancel("Enter")
        self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix) + 1))
        self.assertFalse(shell.executed.exists())

    def test_ffmpeg_views_and_search_at_both_sizes(self):
        """Drive the real Bash shortcut and verify selection, layout and cancellation."""
        shell = self.start()
        shell.text("ffmpeg ")
        for width, height, counts in ((80, 24, (9, 7, 3)), (60, 16, (5, 3, 2))):
            shell.resize(width, height)
            shell.open_menu()
            shell.keys("Right", *(["Down"] * 4))
            for mode, capacity in zip(("Simple", "Detailed", "Expanded"), counts):
                if mode != "Simple":
                    shell.keys("D")
                frame = shell.wait_for(lambda s: mode in s.cells[0] and any("> -b:v BITRATE" in r for r in s.cells))
                self.assertIn("Stream codecs", frame.cells[1])
                left = min(26, width // 3)
                rows = [row[left:] for row in frame.cells if row[left:].startswith(("  -", "> -"))]
                self.assertEqual(len(rows), capacity, frame.cells)
                self.assertIn("bits/second (bps)", "\n".join(frame.cells))
                if mode == "Expanded":
                    self.assertIn("Result (bps)", "\n".join(frame.cells))
            shell.keys("/", "b", "p", "s", "Enter")
            shell.wait_for(lambda s: s.cells[2] == "Filter: bps" and "1/2" in s.cells[3])
            shell.keys("D")
            shell.wait_for(lambda s: "Simple" in s.cells[0] and "1/2" in s.cells[3])
            shell.cancel()
            self.assertEqual(shell.read_buffer(), ("ffmpeg ", len("ffmpeg ")))

    def test_guided_narrow_flow_and_single_key_details_paging(self):
        """Visit each real narrow pane and both width boundaries with a pending Bash line."""
        shell = self.start()
        shell.text("export CLI_HELP_NARROW_MENU=1")
        shell.keys("Enter")
        shell.resize(60, 16)
        pending = "rsync "
        shell.text(pending)
        frame = shell.open_menu()
        self.assertIn("Simple   Shift+D change view", frame.cells[0])
        self.assertRegex(frame.cells[1], r"^Categories +Transfer · 1/\d+$")
        self.assertIn("↑↓ move", frame.cells[-1])
        self.assertNotIn("Space", frame.cells[-1])
        shell.keys("D")
        shell.wait_for(lambda s: "Detailed" in s.cells[0] and s.cells[1].startswith("Categories"))
        shell.keys(*(["Down"] * 6), "Right", "/", "C-u")
        shell.text("--")
        shell.keys("Enter", "Down")
        for level in ("Detailed", "Expanded", "Simple"):
            if level != "Detailed":
                shell.keys("D")
            options = shell.wait_for(lambda s: level in s.cells[0] and s.cells[2] == "Filter: --")
            self.assertRegex(options.cells[1], r"^Categories › Options +Network · 2/38$")
            self.assertTrue(any("> --bwlimit=RATE" in row for row in options.cells))
        shell.keys("Right")
        simple = shell.wait_for(lambda s: "Simple" in s.cells[0] and s.cells[1].startswith(DETAILS_PATH))
        self.assertRegex(simple.cells[1], r"^Categories › Options › Details +Network · 2/38$")
        self.assertIn("Limit bandwidth", simple.cells[4])
        self.assertNotIn("For transfers", " ".join(simple.cells))
        shell.keys("D")
        detailed = shell.wait_for(lambda s: "Detailed" in s.cells[0] and s.cells[1].startswith(DETAILS_PATH))
        self.assertIn("For transfers", " ".join(detailed.cells))
        self.assertNotIn("Input N ·", " ".join(detailed.cells))
        shell.keys("D")
        frame = shell.wait_for(lambda s: "Expanded" in s.cells[0] and "--bwlimit=RATE" in s.cells[3]
                               and "Space next" in s.cells[-1])
        opening = frame.cells[4:-3]
        seen = []
        while "Space next" in frame.cells[-1]:
            body = frame.cells[4:-3]
            seen.extend(body)
            shell.keys("Space")
            frame = shell.wait_for(lambda s: s.cells[4:-3] != body)
            self.assertLess(len(seen), 200)
        seen.extend(frame.cells[4:-3])
        self.assertIn("granularity", " ".join(seen))
        self.assertIn("Space top", frame.cells[-1])
        shell.keys("Space")
        shell.wait_for(lambda s: s.cells[4:-3] == opening)
        for width in (79, 80, 160, 60):
            state = shell.resize(width, 24)
            self.assertEqual("OPTIONS" in state.cells[3], width >= 80)
        self.assertTrue(state.cells[1].startswith(DETAILS_PATH))
        shell.keys("D")
        shell.wait_for(lambda s: "Simple" in s.cells[0] and s.cells[1].startswith(DETAILS_PATH)
                       and "Limit bandwidth" in s.cells[4])
        shell.keys("Left")
        options = shell.wait_for(lambda s: "Simple" in s.cells[0] and s.cells[2] == "Filter: --")
        self.assertIn("2/38", options.cells[1])
        self.assertTrue(any("> --bwlimit=RATE" in row for row in options.cells))
        shell.keys("Left")
        shell.wait_for(lambda s: any("> Network" in row for row in s.cells))
        shell.cancel()
        self.assertEqual(shell.read_buffer(), (pending, len(pending)))
        shell.keys("C-u")
        suffix = " 'untouched file'"
        shell.text("rsync --arch" + suffix)
        shell.keys(*(["Left"] * len(suffix)))
        shell.open_menu()
        shell.keys("Right", "Enter")
        shell.wait_for(lambda s: s.alternate == 0)
        self.assertEqual(shell.read_buffer(), ("rsync --archive" + suffix, len("rsync --archive ")))
        self.assertFalse(shell.executed.exists())

    def test_wide_detail_scroll_opens_same_phrase_in_narrow_details(self):
        """Reflow a multi-column qualification and restore its reading position on return."""
        shell = self.start()
        shell.text("export CLI_HELP_NARROW_MENU=1")
        shell.keys("Enter")
        shell.resize(160, 40)
        shell.text("rsync ")
        shell.open_menu()
        shell.keys(*(["Right"] * 6), "Down", "D", "D", *(["]"] * 5))
        before = shell.wait_for(lambda s: s.detail_range[0] == 6 and "supported" in s.detail_body[0])
        after = shell.resize(60, 16)
        self.assertTrue(after.cells[1].startswith(DETAILS_PATH))
        self.assertTrue(after.cells[3].startswith("--bwlimit=RATE"))
        self.assertIn("fractions are supported", after.cells[4])
        self.assertEqual(shell.resize(160, 40).detail_body, before.detail_body)
        shell.cancel()
        self.assertEqual(shell.read_buffer(), ("rsync ", 6))

    def test_alt_h_scrolls_only_the_highlighted_summary(self):
        """Check default motion, the static override, and the unlisted keyboard toggle through Bash."""
        shell = self.start()
        shell.resize(60, 16)
        pending = "rsync "
        for guided in (False, True):
            with self.subTest(guided=guided):
                if guided:
                    shell.text("export CLI_HELP_NARROW_MENU=1 CLI_HELP_SCROLL_SUMMARIES=0")
                    shell.keys("Enter")
                shell.text(pending)
                shell.open_menu()
                navigation = ["Down"] * 6 + ["Right"] if guided else ["Right"] * 6
                shell.keys(*navigation, "Down")
                opening = shell.wait_for(lambda state: any("> --bwlimit=RATE" in line for line in state.cells))
                row = next(i for i, v in enumerate(opening.cells) if "> --bwlimit=RATE" in v)
                column = opening.cells[row].index("Limit bandwidth"[:8])
                self.assertTrue(opening.cells[row].endswith("…"))
                self.assertNotIn("motion", opening.cells[-1])
                if guided:
                    time.sleep(2.1)
                    self.assertEqual(shell.capture().cells, opening.cells)
                    shell.keys("m")
                # Observe the moving field in raw captures without requiring an animated frame to settle.
                start = time.monotonic()
                while time.monotonic() - start < 5:
                    cells = shell.capture().cells
                    if cells[row][column:].startswith("…"):
                        break
                    time.sleep(.04)
                self.assertTrue(cells[row][column:].startswith("…"))
                self.assertEqual(cells[row][:column], opening.cells[row][:column])
                self.assertEqual(cells[:row] + cells[row+1:-1], opening.cells[:row] + opening.cells[row+1:-1])
                shell.keys("m")
                stopped = shell.wait_for(lambda state: state.cells[row] == opening.cells[row])
                self.assertEqual(stopped.cells[-1], opening.cells[-1])
                time.sleep(2.1)
                self.assertEqual(shell.capture().cells, stopped.cells)
                shell.cancel()
                self.assertEqual(shell.read_buffer(), (pending, len(pending)))
                shell.keys("C-u")
                self.assertFalse(shell.executed.exists())

    def test_complete_custom_category_reachable_at_both_sizes(self):
        """Navigate to a clipped category and read its original words through the last line."""
        title = "Discovery and diagnostic options for an unusually long category with a distinctive ending"
        with tempfile.TemporaryDirectory() as directory:
            profile_dir = Path(directory) / "profiles"
            profile_dir.mkdir()
            profile = {"command": ["longcategory"], "description": "Test category navigation",
                       "categories": [{"name": name, "options": [{"flag": f"--info{index}", "summary": "Show status"}]}
                                      for index, name in enumerate(("Start", title))]}
            (profile_dir / "longcategory.json").write_text(json.dumps(profile))
            shell = TmuxShell(directory, profile_directory=profile_dir)
            try:
                shell.text("longcategory ")
                for width, height in ((80, 24), (60, 16)):
                    shell.resize(width, height)
                    shell.open_menu()
                    shell.keys("Right")
                    state = shell.wait_for(lambda s: "Category 2/2" in s.cells[1])
                    self.assertIn("…", state.cells[1])
                    for level in ("Simple", "Detailed", "Expanded"):
                        if level != "Simple":
                            shell.keys("D")
                            state = shell.wait_for(lambda s: level in s.cells[0])
                        rendered = list(state.detail_body)
                        while title not in " ".join(rendered):
                            start, end, total = state.detail_range
                            self.assertLess(end, total, state.cells)
                            shell.keys("]")
                            state = shell.wait_for(lambda s: s.detail_range[0] > start)
                            rendered.append(state.detail_body[-1])
                        self.assertIn(title, " ".join(rendered))
                    shell.cancel()
            finally:
                shell.close()
