"""Render captured descriptions in a private terminal without target discovery."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from test_discovery import ROOT
from discovery import build_profile
from core import validate_profile
from presentation import concise_description
from test_terminal_screen import TMUX_AVAILABLE, TmuxShell


CASES = (
    ("git commit", "-m", "Use the given <msg>"),
    ("docker run", "-e", "Set environment variables"),
    ("curl", "-H", "Pass custom header(s) to server"),
    ("terraform plan", "-var", "Set a value for one of the input variables"),
    ("kubectl logs", "-c", "Print the logs of this container"),
    ("ffmpeg", "-y", "overwrite output files"),
    ("aws s3 cp", "--exclude", "Exclude all files or objects from the"),
)


@unittest.skipUnless(TMUX_AVAILABLE, "Captured-description screen checks require Linux and tmux")
class CapturedDescriptionScreenTests(unittest.TestCase):
    def test_aws_copy_expanded_through_last_page(self):
        """Read every page from the complete normalized menu and cancel before a quoted operand."""
        captures = json.loads((ROOT / "tests/fixtures/help/captured.json").read_text(encoding="utf-8"))
        profile = build_profile(["aws", "s3", "cp"], [("captured fixture", captures["aws s3 cp"]["text"])])
        folder = tempfile.TemporaryDirectory(prefix="cli-help-aws-screen-")
        self.addCleanup(folder.cleanup)
        profiles = Path(folder.name) / "profiles"
        profiles.mkdir()
        (profiles / "aws.json").write_text(json.dumps(profile), encoding="utf-8")
        shell = TmuxShell(folder.name, profile_directory=profiles)
        self.addCleanup(shell.close)
        shell.text("aws() { rsync; }; export CLI_HELP_SCROLL_SUMMARIES=0")
        shell.keys("Enter")
        shell.resize(60, 16)
        for flag, phrase in (("--include", "Use of Exclude and Include Filters"),
                             ("--exclude", "matches the specified pattern."),
                             ("--recursive", "the specified directory or prefix.")):
            with self.subTest(flag=flag):
                shell.keys("C-e", "C-u")
                prefix, suffix = "aws s3 cp " + flag, ' "café path"'
                shell.text(prefix + suffix)
                shell.keys(*(["Left"] * len(suffix)))
                state = shell.expanded_menu()
                rows = []
                while True:
                    self.assertTrue(state.selected_row.startswith("> " + flag), state.cells)
                    first, last, total = state.detail_range
                    # The last page can overlap the preceding one.
                    rows.extend(state.detail_body[len(rows) - first + 1:])
                    if last == total:
                        break
                    shell.keys("Space")
                    state = shell.wait_for(lambda s: s.detail_range[0] > first)
                shell.cancel()
                self.assertEqual(shell.read_buffer(), (prefix + suffix, len(prefix)))
                self.assertFalse(shell.executed.exists())
                body = " ".join(" ".join(rows).split())
                self.assertIn(phrase, body)
                self.assertIn("Syntax: [" + flag + (" <value>]" if flag != "--recursive" else "]"), body)
                self.assertEqual("Argument required." in body, flag != "--recursive")
                for fragment in ("Output:", "\\", '"*"', "Documented option", "Source:"):
                    self.assertNotIn(fragment, body)

    def test_opening_description_and_spacing_survive_real_rendering(self):
        """Check actual cells, narrow/wide redraws and cancellation for seven families."""
        captures = json.loads((ROOT / "tests/fixtures/help/captured.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(prefix="cli-help-description-screen-") as folder:
            profiles = Path(folder) / "profiles"
            profiles.mkdir()
            expected = {}
            for command, flag, opening in CASES:
                profile = build_profile(command.split(), [("captured fixture", captures[command]["text"])])
                category = next(c for c in profile["categories"] if any(o["flag"] == flag for o in c["options"]))
                option = next(o for o in category["options"] if o["flag"] == flag)
                self.assertTrue(option["summary"].startswith(opening))
                expected[command] = concise_description(option["summary"])[0]
                # Isolate selection while retaining the real captured declaration,
                # description, continuation paragraphs and source attribution.
                selected = deepcopy(profile)
                selected["categories"] = [{**category, "options": [option]}]
                validate_profile(selected, Path("captured-fixture.json"))
                (profiles / (command.replace(" ", "-") + ".json")).write_text(json.dumps(selected), encoding="utf-8")
            shell = TmuxShell(folder, profile_directory=profiles)
            try:
                for command, flag, opening in CASES:
                    with self.subTest(command=command):
                        shell.keys("C-u")
                        pending = command + " --partial"
                        shell.text(pending)
                        # The supplied partial token has no matches; clear it in
                        # the browser, without changing the pending shell buffer.
                        shell.open_menu()
                        shell.keys("C-u")
                        for width, height in ((160, 40), (60, 16), (100, 24), (160, 40)):
                            state = shell.resize(width, height)
                            self.assertIn("OPTIONS", state.cells[3])
                            self.assertIn(opening[:10], state.cells[4])
                            if width == 160:
                                visible = "\n".join(state.cells)
                                self.assertNotIn("Source:", visible)
                                if expected[command] in state.selected_row:
                                    self.assertEqual(visible.count(expected[command]), 1)
                                else:
                                    # Clipped Simple prose remains reachable in the selected pane.
                                    self.assertIn(opening, " ".join(state.detail_body))
                        shell.cancel()
                        self.assertEqual(shell.read_buffer(), (pending, len(pending)))
                        shell.open_menu()
                        shell.cancel()
                        self.assertEqual(shell.read_buffer(), (pending, len(pending)))
                        self.assertFalse(shell.executed.exists())
            finally:
                shell.close()


if __name__ == "__main__":
    unittest.main()
