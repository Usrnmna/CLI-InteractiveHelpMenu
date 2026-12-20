"""Exercise reviewed Git actions through the actual resolver, menu and edit boundary."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_numerical_presentation import BrowserLoop, CellScreen, ROOT, load_keys, ui
from core import HelpError, find_context, insert_option, load_profiles
from git_choices import GitEdit, reviewed_choices


class GitChoicesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundled = set()
        cls.profiles = load_profiles(ROOT / "profiles", bundled_commands=cls.bundled)

    def context(self, prefix, suffix=""):
        """Place the cursor exactly between two strings, before any quoted suffix."""
        return find_context(prefix + suffix, len(prefix), self.profiles, bundled_commands=self.bundled)

    def play(self, context, keys, width=80, guided=False, bindings=None, preview=False):
        """Record every rendered frame, then apply the actual result as a single edit."""
        screen = CellScreen(16, width, keys)
        self.frames = []
        screen.refresh = lambda: self.frames.append(screen.text())
        with BrowserLoop(screen), patch.dict(ui.os.environ, {"CLI_HELP_NARROW_MENU": str(int(guided))}):
            selected = ui.run_browser(screen, context.profile, context.query, bindings or load_keys(),
                                      preview, choices=context.choices)
        if selected is None:
            return context.line, context.point
        return insert_option(context, selected)

    def test_relationship_skips_operands_and_respects_resets_and_boundaries(self):
        for prior, suffix, status in (
            ("", "", "missing"), ("--porcelain ", "", "present"), ("", " --porcelain", "present"),
            ("--porcelain --porcelain ", "", "present"), ("--porcelain ", " --no-porcelain", "disabled"),
            ("--no-porcelain --porcelain ", "", "present"), ("--expire --porcelain ", "", "missing"),
            ("", " --expire --porcelain", "missing"), ("", " -- --porcelain", "missing"),
            ("", " --unknown --porcelain", "check the other arguments"),
        ):
            with self.subTest(prior=prior, suffix=suffix):
                ctx = self.context("git worktree list " + prior + "-z", suffix)
                hint, target = ctx.choices.relationship("-z")
                self.assertIn(status, hint)
                self.assertEqual(target, "--porcelain")
        with self.assertRaises(HelpError):
            self.context("git worktree list -- -z")

    def test_relationship_aliases_overrides_and_related_links(self):
        for prefix, suffix, flag, expected in (
            ("git log -g ", "", "--reverse", "Conflicts with -g (present)"),
            ("git log ", " --walk-reflogs", "--reverse", "Conflicts with --walk-reflogs (present)"),
            ("git log --no-walk=sorted ", "", "--do-walk", "present earlier"),
            ("git log ", " --do-walk", "--no-walk", "present later"),
            ("git log ", " -- -g", "--reverse", "Conflicts with -g / --walk-reflogs / --graph."),
            ("git -C '--reverse' log ", "", "--pretty", "Related --format="),
        ):
            ctx = self.context(prefix + flag, suffix)
            self.assertIn(expected, ctx.choices.relationship(flag)[0])
            self.assertNotIn("--reverse", ctx.choices.before)

    def test_relationship_jump_clears_filter_and_never_auto_inserts(self):
        ctx = self.context("git worktree list -z", ' "two café"')
        for width, guided in ((60, False), (60, True), (80, False)):
            with self.subTest(width=width, guided=guided):
                self.assertEqual(self.play(ctx, "r\x1b", width, guided), (ctx.line, ctx.point))
                self.assertIn("--porcelain", self.frames[-1])
                self.assertNotIn("Filter:", self.frames[-1])
                self.assertEqual(self.play(ctx, "\n", width, guided), (ctx.line, ctx.point + 1))
                self.assertEqual(self.play(ctx, "r\n", width, guided),
                                 ('git worktree list --porcelain "two café"', len("git worktree list --porcelain ")))
        self.play(ctx, "l\x1b", 60, True)
        self.assertIn("Requires --porcelain (missing)", self.frames[-1])
        self.play(ctx, "D\x1b")
        self.assertIn("Requires --porcelain (missing)", self.frames[-1])
        self.assertEqual(self.frames[-1].count("Requires --porcelain"), 1)
        self.assertIn("Each attribute ends with NUL", self.frames[-1])

    def test_relationship_actions_exclude_overrides_and_previews(self):
        ctx = self.context("git log --pretty")
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "git.json").write_text(json.dumps(ctx.profile))
            owned = set()
            profiles = load_profiles(ROOT / "profiles", Path(folder), bundled_commands=owned)
            custom = find_context(ctx.line, ctx.point, profiles, bundled_commands=owned)
            self.assertIsNone(custom.choices)
            self.assertIn(("git", "worktree", "list"), owned)
        self.assertIsNone(self.context("git stash list ").choices)
        self.play(ctx, "r\x1b", preview=True)
        self.assertIn("Filter: --pretty", self.frames[-1])
        self.assertNotIn("r jump", self.frames[-1])

    def test_mailmap_opposites_follow_the_last_unambiguous_switch(self):
        """Only reviewed spellings in option positions can supply an order-specific hint."""
        positive = ("--mailmap", "--use-mailmap")
        negative = ("--no-mailmap", "--no-use-mailmap")
        for flags, opposites in ((positive, negative), (negative, positive)):
            for flag, counterpart in zip(flags, opposites):
                with self.subTest(flag=flag):
                    prefix = "git log " + flag
                    ctx = self.context(prefix)
                    generic, target = ctx.choices.relationship(flag)
                    self.assertIn(counterpart, generic)
                    self.assertEqual(target, counterpart)
                    for other in opposites:
                        earlier = self.context(f"git log {other} {flag}")
                        self.assertEqual(earlier.choices.relationship(flag), (f"Overrides earlier {other}.", other))
                        later = self.context(prefix, f" {flag} {other} HEAD")
                        self.assertEqual(later.choices.relationship(flag),
                                         (f"Later {other} takes precedence.", other))
                        for suffix in (f" {other} {flag}", f" -- {other}", f" --unknown {other}",
                                       f" --grep '{other}'", f" {other} --unknown", f" {other}=private"):
                            context = self.context(prefix, suffix)
                            self.assertEqual(context.choices.relationship(flag), (generic, target))
                    literal = self.context(prefix, ' -- "café file"')
                    self.assertEqual(self.play(literal, "\n")[0], literal.line)
                    self.assertEqual(self.play(literal, "r\x1b"), (literal.line, literal.point))
                    self.assertIn(counterpart, self.frames[-1])
                    self.assertNotIn("Filter:", self.frames[-1])
                    self.assertEqual(self.play(literal, "r\n")[0], f'git log {counterpart} -- "café file"')
                    self.play(literal, "r\x1b", preview=True)
                    self.assertIn("Filter: " + flag, self.frames[-1])

    def test_matching_categories_preserve_the_git_batch_and_scope(self):
        """Ordinary category jumps leave the marked spelling for explicit review."""
        ctx = self.context("git log --graph")
        self.assertEqual(self.play(ctx, "x\x15s/--\nnN\x1b"), (ctx.line, ctx.point))
        for frame, category in zip(self.frames[-3:], ("Presentation", "Filtering", "Presentation")):
            self.assertIn("| " + category, frame)
            self.assertIn("Names · Filter: --", frame)
            self.assertIn("1 marked", frame)

    def test_mailmap_jumps_are_advisory_and_preserve_marks(self):
        """Relationship navigation never selects a batch or adds eligibility to a reset."""
        ctx = self.context("git log --use-mailmap")
        self.assertEqual(self.play(ctx, "xrx\x1b"), (ctx.line, ctx.point))
        self.assertIn("1 marked", self.frames[-2])
        self.assertIn("Only reviewed", self.frames[-1])
        existing = self.context("git log --mailmap --use-mailmap")
        self.play(existing, "x\x1b")
        self.assertIn("already on the line", self.frames[-1])
        self.play(ctx, "lq", 60, True)
        self.assertIn("--no-use-mailmap", self.frames[-1])
        self.assertIn("r jump", self.frames[-1])
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "git.json").write_text(json.dumps(ctx.profile))
            owned = set()
            profiles = load_profiles(ROOT / "profiles", Path(folder), bundled_commands=owned)
            self.assertIsNone(find_context(ctx.line, ctx.point, profiles, bundled_commands=owned).choices)
        self.assertIsNone(reviewed_choices(dict(ctx.profile, discovery={}), (), ()))

    def test_value_forms_and_exact_cursor_before_quoted_unicode(self):
        suffix = '  HEAD -- "two café 界"'
        ctx = self.context("git log --pretty", suffix)
        for width, guided in ((60, True), (79, False), (80, False), (100, False)):
            for i, value in enumerate(("", "oneline", "short", "medium", "full", "fuller", "format:", "tformat:")):
                with self.subTest(width=width, value=value):
                    line = "git log --pretty" + ("=" + value if value else "")
                    result = self.play(ctx, "v" + "j" * i + "\n", width, guided)
                    self.assertEqual(result, (line + suffix, len(line) + int(not value.endswith(":"))))
                    self.assertIn("choose layout", self.frames[0])
                    self.assertIn(line[8:], self.frames[-1])
        end = self.context("git log --prett")
        self.assertEqual(self.play(end, "v\n"), ("git log --pretty ", 17))
        self.assertEqual(self.play(ctx, "\n"), ("git log --pretty=" + suffix, 17))

    def test_color_preview_and_exact_cursor_before_quoted_unicode(self):
        """Exercise every reviewed spelling in both layouts and retain later overrides."""
        suffix = '  --no-color HEAD -- "two café 界"'
        prefix = "git log --no-color --color"
        ctx = self.context(prefix, suffix)
        for width, guided in ((60, True), (60, False), (79, True), (80, False), (100, False)):
            for i, value in enumerate(("", "auto", "always", "never")):
                with self.subTest(width=width, guided=guided, value=value):
                    literal = "--color" + ("=" + value if value else "")
                    result = self.play(ctx, "v" + "j" * i + "\n", width, guided)
                    line = "git log --no-color " + literal
                    self.assertEqual(result, (line + suffix, len(line) + 1))
                    self.assertIn("choose color", self.frames[0])
                    self.assertIn("Choose a color mode", self.frames[-1])
                    self.assertIn("Later --no-color takes precedence", self.frames[-1])
                    self.assertIn(literal, self.frames[-1].splitlines())
                    self.assertNotIn("café", "".join(self.frames))
        self.assertEqual(self.play(ctx, "\n"), (prefix + "=" + suffix, len(prefix) + 1))
        self.assertEqual(self.play(ctx, "vj\x1b\n"), (prefix + "=" + suffix, len(prefix) + 1))
        self.assertEqual(self.frames[0], self.frames[-1])
        for keys in ("vjq\x1b", "v\x03", "xq"):
            self.assertEqual(self.play(ctx, keys), (ctx.line, ctx.point))

    def test_later_color_advice_respects_boundaries_and_links(self):
        prefix = "git log --color"
        for suffix, later in (
            (" --no-color HEAD", "--no-color"),
            (" --color=never --no-color --color=auto", "--color=auto"),
            (" --no-color --color -- --no-color", "--color"),
            (" --color=always --color=never", "--color=never"),
            (" -- --no-color", ""), (" --author=--no-color", ""),
            (" --unknown --no-color", ""), (" --color=secret", ""),
            (" --no-color --unknown", ""), (" --color-moved", ""),
        ):
            with self.subTest(suffix=suffix):
                context = self.context(prefix, suffix)
                hint, link = context.choices.relationship("--color")
                if later:
                    self.assertIn(f"Later {later} takes precedence", hint)
                    self.assertEqual(link, "--no-color" if later == "--no-color" else "")
                else:
                    self.assertEqual((hint, link), ("", ""))
        self.assertEqual(self.context("git log --no-color --color").choices.relationship("--color"), ("", ""))
        context = self.context(prefix, " --no-color HEAD")
        self.assertEqual(self.play(context, "r\n")[0], "git log --no-color --no-color HEAD")
        self.play(context, "lq", 60, True)
        self.assertIn("Later --no-color", self.frames[-1])
        self.play(context, "vqq", preview=True)
        self.assertNotIn("takes precedence", "".join(self.frames))
        reverse = self.context("git log --no-color", " --color=auto")
        self.assertEqual(reverse.choices.relationship("--no-color")[1], "--color")

    def test_color_revalidates_flag_and_value_at_insertion(self):
        ctx = self.context("git log --color")
        row = next(o for c in ctx.profile["categories"] for o in c["options"] if o["flag"] == "--color")
        for changes in ({"argument_style": "separate"}, {"argument_count": 2}, {"argument_optional": False},
                        {"argument": "FORMAT"}, {"kind": "keyword"}, {"flag": "--color-moved"}):
            with patch.dict(row, changes), self.assertRaises(HelpError):
                insert_option(ctx, GitEdit(("--color",), "auto"))
        for edit in (GitEdit(("--color",)), GitEdit(("--color", "--all"), "auto"),
                     GitEdit(("--pretty",), "always"), GitEdit(("--color",), "format:"),
                     GitEdit(("--color",), "auto;echo"), GitEdit(("--color",), "AUTO")):
            with self.assertRaises(HelpError):
                insert_option(ctx, edit)
        self.assertEqual(self.play(ctx, "v\n", preview=True), ("git log --color=", 16))
        self.assertNotIn("choose color", self.frames[0])
        self.assertEqual(self.play(self.context("git log --color-moved"), "vq"),
                         ("git log --color-moved", len("git log --color-moved")))
        self.assertIn("No reviewed values", self.frames[-1])

    def test_value_rejection_and_cancellation(self):
        ctx = self.context("git log --pretty")
        for keys in ("vj\x1b\x1b", "v\x03", "v/xxq\x1b"):
            self.assertEqual(self.play(ctx, keys), (ctx.line, ctx.point))
        self.assertEqual(self.play(ctx, "vj\x1b\n"), ("git log --pretty=", 17))
        self.assertEqual(self.frames[0], self.frames[-1])
        self.play(self.context("git log --all"), "v\x1b")
        self.assertIn("No reviewed values", self.frames[-1])
        for value in ("", "oneline", "bad value", "oneline;echo", "format:%s", "$(date)", "full\0"):
            with self.assertRaises(HelpError):
                insert_option(self.context("git worktree list "), GitEdit(("--pretty",), value))
            if value not in ("", "oneline"):
                with self.assertRaises(HelpError):
                    insert_option(ctx, GitEdit(("--pretty",), value))
        with self.assertRaises(HelpError):
            self.context("git log --pretty=short")

    def test_value_list_unavailable_for_wrong_form_or_command(self):
        ctx = self.context("git log --pretty")
        row = next(o for c in ctx.profile["categories"] for o in c["options"] if o["flag"] == "--pretty")
        for changes in ({"argument_style": "separate"}, {"argument_count": 2}, {"argument_optional": False}):
            self.assertFalse(ctx.choices.values(dict(row, **changes)))
        self.assertFalse(self.context("git worktree list ").choices.values(row))
        self.assertEqual(self.play(ctx, "v\n", preview=True), ("git log --pretty=", 17))
        self.assertNotIn("choose layout", self.frames[0])

    def test_mark_review_undo_and_cancel(self):
        ctx = self.context("git log ")
        for keys in ("X\x1b", "xxXq", "xXxq", "xjxXqq", "xX\x03", "x/xXrv\x1bq"):
            self.assertEqual(self.play(ctx, keys), (ctx.line, ctx.point))
        self.assertIn("Search: xXrv", self.frames[-2])
        self.assertIn("1 marked", self.frames[-1])
        self.play(ctx, "Xq")
        self.assertIn("No marked switches", self.frames[-1])
        for keys in ("x\n\n", "xjxXjx\n", "xXqjxXjx\n"):
            self.assertEqual(self.play(ctx, keys), ("git log --oneline ", 18))
            self.assertIn("Review marked switches", self.frames[-1])
        self.assertEqual(self.play(ctx, "xxj\n"), ("git log --graph ", 16))
        self.assertNotIn("Review marked switches", self.frames[-1])

    def test_exact_jump_keeps_mark_and_shows_saved_destination(self):
        """Review the original mark after jumping to a saved cross-category row."""
        import favourites
        ctx = self.context("git log ")
        with tempfile.TemporaryDirectory() as home, patch.dict(ui.os.environ, XDG_DATA_HOME=home):
            favourites.change(["git", "log"], "-n", save=True)
            for width, guided in ((60, True), (60, False), (100, False)):
                keys = ("l" if guided else "") + "x/-n\neX\n"
                self.assertEqual(self.play(ctx, keys, width, guided), ("git log --oneline ", 18))
                self.assertIn("e exact", self.frames[-3])
                self.assertIn("Saved · f remove", self.frames[-2])
                self.assertIn("1 marked", self.frames[-2])
                self.assertIn("--oneline", self.frames[-1])

    def test_batch_across_categories_filters_and_narrow_layout(self):
        suffix = '  HEAD -- "résumé 界"'
        ctx = self.context("git log ", suffix)
        expected = "git log --oneline --graph --all"
        for width, guided in ((60, True), (60, False), (79, True), (80, True), (100, False)):
            keys = "lxjxhjl" if guided and width < 80 else "xjxl"
            result = self.play(ctx, keys + "jjjjxX\n", width, guided)
            self.assertEqual(result, (expected + suffix, len(expected) + 1))
            self.assertIn("--oneline --graph --all", self.frames[-1])
            self.assertNotIn("résumé", self.frames[-1])
            self.assertIn("3 marked", self.frames[-2])
            ctx2 = self.context("git log --all", suffix)
            result = self.play(ctx2, "x/\x15--oneline\nx\n\n", width, guided)
            self.assertEqual(result, ("git log --all --oneline" + suffix, 24))
            self.assertIn("--all --oneline", self.frames[-1])

    def test_rejected_mark_keeps_prior_selection_and_explains_why(self):
        for prefix, keys, message, expected in (
            ("--mailmap", "xjx", "alias is already marked", "--mailmap"),
            ("--graph", "x/\x15--reverse\n" + "l" * 12 + "x", "Cannot combine", "--graph"),
            ("--oneline", "xv", "Unmark switches", "--oneline"),
            ("", "xljx", "Only reviewed switches", "--oneline"),
        ):
            result = self.play(self.context("git log " + prefix), keys + "X\n", 60)
            self.assertIn(message, self.frames[-2])
            line = "git log " + expected + " "
            self.assertEqual(result, (line, len(line)))

    def test_protected_operand_across_direct_and_reviewed_edits(self):
        ctx = self.context("git log -n", " 10 'private 界'")
        with self.assertRaises(HelpError) as caught:
            self.play(ctx, "/\x15--oneline\n\n")
        self.assertEqual(caught.exception.code, "option_value_protected")
        self.assertNotIn("private", "".join(self.frames))
        for edit in (GitEdit(("--graph",)), GitEdit(("--pretty",), "short"), GitEdit(("--color",), "never")):
            with self.assertRaises(HelpError) as caught:
                insert_option(ctx, edit)
            self.assertEqual(caught.exception.code, "option_value_protected")
        with self.assertRaises(HelpError) as caught:
            self.context("git log --", " --graph")
        self.assertEqual(caught.exception.code, "active_delimiter")

    def test_custom_format_uses_shared_prompt_wording(self):
        self.play(self.context("git log --pretty", " HEAD"), "v\x1b\x1b")
        self.assertIn("Continue a custom format at the prompt", "".join(self.frames))

    def test_batch_checks_entire_edit_at_the_insertion_boundary(self):
        for prior, suffix, flags, message in (
            ("", "", (), "at least one"),
            ("", "", ("--all", "--all"), "already marked"),
            ("", "", ("--use-mailmap", "--mailmap"), "alias"),
            ("--use-mailmap ", "", ("--mailmap",), "already on the line"),
            ("", " --all", ("--all",), "already on the line"),
            ("--all --all ", "", ("--graph",), "already on the line"),
            ("-g ", "", ("--reverse",), "Cannot combine"),
            ("", " --reverse", ("--graph",), "Cannot combine"),
            ("", "", ("--graph", "--reverse"), "Cannot combine"),
            ("--merges ", "", ("--no-merges",), "Cannot combine"),
            ("", " --pretty=short", ("--oneline",), "Cannot combine"),
            ("", " --format=%s", ("--all",), "individual review"),
            ("", " --unknown", ("--all",), "boundaries"),
            ("", " -n", ("--all",), "boundaries"),
            ("", "", ("--graph", "--pretty"), "without values"),
            ("", "", ("--all", "--all;echo"), "reviewed switches"),
        ):
            with self.subTest(prior=prior, suffix=suffix, flags=flags):
                ctx = self.context("git log " + prior, suffix)
                with self.assertRaisesRegex(HelpError, message):
                    insert_option(ctx, GitEdit(flags))
        for prefix in ("git stash list ", "git worktree list "):
            with self.assertRaises(HelpError):
                insert_option(self.context(prefix), GitEdit(("--all",)))
        for prefix in ("git log --", "git log -n"):
            with self.assertRaises(HelpError):
                insert_option(self.context(prefix), GitEdit(("--pretty",), "short"))
        with self.assertRaises(HelpError):
            self.context("git log -n ")
        ctx = self.context("git -C 'répo' log --all --gr", '\t-- "--graph"')
        line = "git -C 'répo' log --all --graph --first-parent"
        self.assertEqual(insert_option(ctx, GitEdit(("--graph", "--first-parent"))),
                         (line + '\t-- "--graph"', len(line) + 1))

    def test_value_and_batch_shortcuts_remap_and_legacy_bindings(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "keys.json")
            path.write_text(json.dumps({"keys": {"down": ["x", "X", "r", "v"]}}))
            legacy = load_keys(path)
            path.write_text(json.dumps({"keys": {"related_option": ["R"], "choose_value": ["b"],
                                                  "mark_option": ["z"], "review_marks": ["Z"],
                                                  "accept": ["a"]}}))
            custom = load_keys(path)
        for action in ("related_option", "choose_value", "mark_option", "review_marks"):
            self.assertNotIn(action, legacy)
        ctx = self.context("git log ")
        self.assertEqual(self.play(ctx, "x\n", bindings=legacy), ("git log --graph ", 16))
        self.assertEqual(self.play(ctx, "zjzZa", bindings=custom), ("git log --oneline --graph ", 26))
        self.assertIn("Z review", self.frames[-2])
        self.assertIn("a apply", self.frames[-1])
        ctx = self.context("git log --format")
        self.assertEqual(self.play(ctx, "Rbja", bindings=custom), ("git log --pretty=oneline ", 25))
        self.assertIn("R jump", self.frames[0])
        self.assertIn("b choose layout", self.frames[1])
        color = self.context("git log --color")
        self.assertEqual(self.play(color, "bja", bindings=custom), ("git log --color=auto ", 21))
        self.assertIn("b choose color", self.frames[0])
        self.assertEqual(self.play(ctx, "xXq", preview=True), (ctx.line, ctx.point))
        self.assertNotIn("marked", self.frames[-1])

    def test_largest_batches_fit_and_guide_lists_real_bindings(self):
        ctx = self.context("git log ")
        for mode in ("--graph", "--reverse"):
            for alias in ("--mailmap", "--use-mailmap"):
                flags = ("--first-parent", "--no-merges", alias, mode, "--oneline", "--all")
                browser = ui.Browser(ctx.profile, choices=ctx.choices, marks=flags)
                panel = ui.ChoicePanel(browser.marked_rows())
                screen = CellScreen(16, 60)
                ui.draw_choices(screen, browser, load_keys(), panel)
                preview = screen.text().split("Insert\n")[1].split("Cursor")[0]
                self.assertEqual(" ".join(preview.split()), " ".join(flags))
                line = "git log " + " ".join(flags) + " "
                self.assertEqual(insert_option(ctx, panel.proposal(browser)), (line, len(line)))
        guide = dict(ui.keyboard_sections(browser, load_keys(), None, False, False))
        self.assertIn(("v", "Choose --pretty or --color"), guide["Git options"])
        self.assertEqual([key for key, _ in guide["Git options"]], ["r", "v", "x", "Shift+X"])
        self.assertIn(("Enter", "Review marked options"), guide["Accept or cancel"])
