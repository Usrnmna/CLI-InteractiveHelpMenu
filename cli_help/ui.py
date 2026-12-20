"""Curses browser with independently scrollable categories, options, and details."""

from copy import copy
import curses
from dataclasses import dataclass, field
from itertools import zip_longest
import math
import os
import re
from pathlib import Path
import time
import unicodedata

from core import HelpError, read_json
from git_choices import GitChoices, GitEdit, LOG, MARKABLE
from menu_units import search_alias
from presentation import option_label, option_text, terminal_prose, value_text
from terminal_text import strip_terminal_sequences


DEFAULT_KEYS = {
    "up": ["up", "k"], "down": ["down", "j"],
    "page_up": ["pageup"], "page_down": ["pagedown"],
    "first": ["home"], "last": ["end"],
    "previous_category": ["left", "h"], "next_category": ["right", "l"],
    "focus": ["tab"], "accept": ["enter"], "cancel": ["esc", "ctrl-c", "q"],
    "search": ["/"], "clear_search": ["ctrl-u"], "jump_exact": ["e"],
    "next_match": ["n"], "previous_match": ["N"],
    "toggle_scope": ["s"], "refine_search": ["&"],
    "detail_up": ["["], "detail_down": ["]"], "detail_page": ["space"], "cycle_detail": ["D"],
    "toggle_summary_scroll": ["m"], "keyboard_help": ["?", "f1"],
    "related_option": ["r"], "choose_value": ["v"],
    "mark_option": ["x"], "review_marks": ["X"],
    "toggle_favourite": ["f"], "show_favourites": ["F"], "show_recent": ["R"],
    "favourite_up": ["K"], "favourite_down": ["J"],
    "favourite_first": ["T"], "favourite_last": ["B"],
}

FAVOURITE_MOVES = {"favourite_up": "up", "favourite_down": "down",
                   "favourite_first": "first", "favourite_last": "last"}

NAMED_KEYS = {
    "up": curses.KEY_UP, "down": curses.KEY_DOWN,
    "left": curses.KEY_LEFT, "right": curses.KEY_RIGHT,
    "pageup": curses.KEY_PPAGE, "pagedown": curses.KEY_NPAGE,
    "home": curses.KEY_HOME, "end": curses.KEY_END,
    "space": " ", "f1": curses.KEY_F1, "f6": curses.KEY_F6, "tab": "\t", "enter": "\n", "esc": "\x1b",
    "ctrl-c": "\x03", "ctrl-u": "\x15",
}


def load_keys(path: Path | None = None) -> dict:
    """Merge optional action bindings and reject ambiguous or unusable controls."""
    bindings = {action: list(keys) for action, keys in DEFAULT_KEYS.items()}
    if path:
        document = read_json(path)
        if not isinstance(document, dict) or set(document) != {"keys"} or not isinstance(document["keys"], dict):
            raise HelpError("The key configuration requires a single 'keys' object.")
        for action, keys in document["keys"].items():
            if action not in bindings:
                raise HelpError(f"Unknown key action: {action}")
            bindings[action] = keys
        # Preserve older configurations that already use ? for search.
        if "keyboard_help" not in document["keys"]:
            bindings["keyboard_help"] = [
                key for key in DEFAULT_KEYS["keyboard_help"]
                if not any(isinstance(values, list) and key in values for values in document["keys"].values())
            ]
        # Keep older configurations that already use a new optional shortcut.
        for action in ("toggle_summary_scroll", "related_option", "choose_value", "mark_option", "review_marks",
                       "toggle_favourite", "show_favourites", "show_recent", "jump_exact",
                       "next_match", "previous_match", "toggle_scope", "refine_search", *FAVOURITE_MOVES):
            if action not in document["keys"] and any(
                    isinstance(values, list) and bindings[action][0] in values for values in document["keys"].values()):
                del bindings[action]
        if "cycle_detail" not in document["keys"]:
            occupied = {key for action, values in bindings.items() if action != "cycle_detail"
                        and isinstance(values, list) for key in values if isinstance(key, str)}
            fallback = next((key for key in ("D", "V", "f6") if key not in occupied), None)
            if not fallback:
                raise HelpError("Configure a free key for cycle_detail (D, V and F6 are occupied).")
            bindings["cycle_detail"] = [fallback]
        if "detail_page" not in document["keys"]:
            occupied = {NAMED_KEYS.get(k, k) for action, values in bindings.items() if action != "detail_page"
                        and isinstance(values, list) for k in values if isinstance(k, str)}
            for candidate in ("space", "P", "f6"):
                if NAMED_KEYS.get(candidate, candidate) not in occupied:
                    bindings["detail_page"] = [candidate]
                    break
            else:
                # Older configurations can already own every suggested key.
                del bindings["detail_page"]
    used = set()
    for action, keys in bindings.items():
        if not isinstance(keys, list) or not keys:
            raise HelpError(f"{action} requires at least one key.")
        for key in keys:
            if not isinstance(key, str) or not (key in NAMED_KEYS or len(key) == 1 and key.isprintable()):
                raise HelpError(f"Unsupported key name: {key!r}")
            value = NAMED_KEYS.get(key, key)
            if value in ("\x1b", "\x03") and action != "cancel":
                raise HelpError("Esc and Ctrl-C are reserved for cancellation.")
            if value in used:
                raise HelpError(f"A key is assigned to more than one action: {key}")
            used.add(value)
    return bindings


@dataclass
class Browser:
    """Maintain navigation state independently of terminal drawing."""

    profile: dict
    query: str = ""
    category: int = 0
    selected: int = 0
    detail_offset: int = 0
    focus: str = "options"
    level: str = "Simple"
    accent: int = 0
    section_color: int = 0
    key_color: int = 0
    guided: bool = False
    scroll_summaries: bool = True
    summary_field: tuple | None = field(default=None, init=False, repr=False)
    compact_page: str | None = None
    choices: GitChoices | None = None
    recent: bool = False
    notice: str = ""
    marks: tuple[str, ...] = ()
    saved: set[str] | None = field(default=None, init=False, repr=False)
    _exact: tuple[int, int] | None = field(default=None, init=False, repr=False)
    names_only: bool = field(default=False, init=False)
    fixed_query: str = field(default="", init=False)
    _resolved_query: tuple | None = field(default=None, init=False, repr=False)
    next_detail_offset: int = field(default=0, init=False)
    reading_anchor: tuple | None = field(default=None, init=False, repr=False)
    reading_end: bool = field(default=False, init=False, repr=False)
    detail_size: tuple | None = field(default=None, init=False, repr=False)
    _text: dict = field(default_factory=dict, init=False, repr=False)

    def __post_init__(self):
        """Build fresh text for this read-only profile and highlight the pending token."""
        positional = value_text(self.profile, self.profile, positional=True)
        shared_values = {}
        for category in self.profile["categories"]:
            for option in category["options"]:
                self._text[id(option)] = option_text(self.profile, category, option, positional=positional,
                                                     shared_values=shared_values)
        if self.query:
            self.category, self.selected = self._resolve_query(opening=True)

    def _resolve_query(self, *, opening=False) -> tuple[int, int]:
        """Cache the case-sensitive jump target and return the opening selection.

        Only opening uses prefix and prose fallbacks. Search editing defers
        this scan until the filter is applied. Row indices are filter-relative.
        """
        self._resolved_query = self.query, self.fixed_query, self.names_only
        first_match = prefix = with_equals = None
        equals_spelling = self.query + "="
        spellings = (self.query, equals_spelling)
        for category, group in enumerate(self.profile["categories"]):
            # Applying a filter only needs a jump target. Avoid computing unit
            # aliases in unrelated categories, but count all filtered matches
            # before a candidate to get its actual position on screen.
            if not opening and not any(item["flag"] in spellings for item in group["options"]):
                continue
            for row, option in enumerate(self.options(category)):
                flag = option["flag"]
                if flag == self.query:
                    self._exact = (category, row)
                    return self._exact
                if with_equals is None and flag == equals_spelling:
                    with_equals = (category, row)
                if prefix is None and flag.startswith(self.query):
                    prefix = (category, row)
                if first_match is None:
                    first_match = (category, row)
        self._exact = with_equals
        return with_equals or prefix or first_match or (0, 0)

    def exact_destination(self):
        """Offer only a distinct literal row, independent of category focus."""
        if self.query:
            if (self.query, self.fixed_query, self.names_only) != self._resolved_query:
                self._resolve_query()
            if self._exact != (self.category, self.selected):
                return self._exact
        return None

    def jump_exact(self):
        """Focus a literal match without editing the filter, marks or shell line."""
        destination = self.exact_destination()
        if destination:
            self.category, self.selected = destination
            self.focus = "options"
            self.detail_offset = 0
            self.reading_anchor = None
            if self.guided and self.compact_page != "details":
                self.compact_page = "options"

    def options(self, category=None):
        """Recheck the fixed phrase first. Unit aliases can add rows as a term grows."""
        category = self.category if category is None else category
        rows = self.profile["categories"][category]["options"]
        if self.fixed_query:
            rows = self.matching(rows, self.fixed_query)
            if not rows:
                return rows
        if self.query:
            return self.matching(rows, self.query)
        return rows if self.fixed_query else rows.copy()

    def category_count(self, index, current):
        """Use the current draw's rows for the selected category, scanning other visible counts on demand."""
        if not self.query and not self.fixed_query:
            return ""
        rows = current if index == self.category else self.options(index)
        return f" ({len(rows)})"

    def matching(self, rows, term):
        """Keep profile order and avoid preparing prose aliases for a names-only scan."""
        query = term.casefold()
        if self.names_only:
            return [option for option in rows if query in option["flag"].casefold()]
        alias = search_alias(term)
        matches = []
        for option in rows:
            view = self.text(option)
            if query in view.searchable or view.matches_unit(alias):
                matches.append(option)
        return matches

    def toggle_scope(self):
        """Switch both terms together and retain a still-visible selection."""
        current = self.options()
        selected = current[self.selected] if current else None
        self.names_only = not self.names_only
        self.set_query(self.query)
        if selected:
            self.selected = next((i for i, row in enumerate(self.options()) if row is selected), 0)

    def clear_filter(self):
        """Restore ordinary single-phrase search when leaving or clearing the filter."""
        self.fixed_query = ""
        self.names_only = False
        self.set_query("")

    def filter_label(self, searching, width):
        """Show the active search scope and the end of the editable phrase."""
        label = "Search: " if searching else "Filter: "
        if self.names_only:
            label = "Names · " + label
        return filter_prompt(label, self.query, width, self.fixed_query)

    @property
    def prose_query(self):
        """Keep summary and detail emphasis within the current search scope."""
        return "" if self.names_only else self.query

    def text(self, option):
        """Return the same derived explanation used by list, details and search."""
        return self._text[id(option)]

    def relationship(self, option):
        """Resolve a reviewed hint to a real row, even outside the current filter."""
        if not self.choices or not option:
            return "", None
        hint, target = self.choices.relationship(option["flag"])
        if target:
            for ci, category in enumerate(self.profile["categories"]):
                for oi, row in enumerate(category["options"]):
                    if row["flag"] == target:
                        return hint, (ci, oi)
        return hint, None

    def current_option(self):
        """Return the highlighted option only when the Options or Details pane owns input."""
        if self.focus == "options":
            options = self.options()
            if options:
                return options[self.selected]
        return None

    def follow_related(self, option):
        """Leave the current filter and read the related row without applying it."""
        _, destination = self.relationship(option)
        if destination:
            self.clear_filter()
            self.category, self.selected = destination

    def load_favourites(self):
        """Take a read-only snapshot on interactive open or explicit refresh."""
        from favourites import flags
        try:
            self.saved = set(flags(self.profile["command"]))
        except (OSError, ValueError, RuntimeError):
            self.saved = None

    def favourite(self, action):
        """Change only an explicitly selected option or open the saved list read-only."""
        from favourites import change
        try:
            if action == "show_favourites":
                panel = OptionListPanel.open(self.profile)
                self.saved = set(panel.flags)
                return panel
            selected = self.current_option()
            if not selected:
                self.notice = "Select an option first."
            elif self.saved is None:
                # Recovery must show the newly readable state before any edit.
                self.load_favourites()
                if self.saved is None:
                    self.notice = FAVOURITE_ERROR
            else:
                flag = selected["flag"]
                save = flag not in self.saved
                self.saved = set(change(self.profile["command"], flag, save=save))
                self.notice = "Saved favourite." if save else "Removed favourite."
        except (OSError, ValueError, RuntimeError):
            self.saved = None
            self.notice = FAVOURITE_ERROR
        return None

    def toggle_mark(self):
        """Keep marks in selection order. Refuse an invalid addition without losing earlier marks."""
        option = self.current_option()
        if not option:
            self.notice = "Select an option first."
            return
        flag = option["flag"]
        if flag in self.marks:
            self.marks = tuple(item for item in self.marks if item != flag)
            return
        proposed = self.marks + (flag,)
        try:
            self.choices.replacement(self.profile, GitEdit(proposed))
        except HelpError as error:
            self.notice = str(error)
        else:
            self.marks = proposed

    def marked_rows(self):
        """Recover each marked row's own summary for review, independent of the filter."""
        rows = {o["flag"]: o for c in self.profile["categories"] for o in c["options"]}
        return tuple((flag, self.text(rows[flag]).summary) for flag in self.marks)

    def visible_summary(self, option, text, row, column, width, focused):
        """Register the exact on-screen summary field only when enabled and truncated."""
        visible = ellipsize_cells(text, width)
        if focused and self.scroll_summaries:
            clean = display_text(text)
            if visible != clean:
                self.summary_field = (id(option), row, column, width, clean)
        return visible

    def move_category(self, amount):
        self.category = max(0, min(len(self.profile["categories"]) - 1, self.category + amount))
        self.selected = self.detail_offset = 0
        self.leave_reading_position()

    def move_match(self, direction):
        """Visit the first populated category in the given direction without wrapping."""
        if not self.query or self.focus != "options":
            return
        stop = len(self.profile["categories"]) if direction > 0 else -1
        for index in range(self.category + direction, stop, direction):
            if self.options(index):
                self.move_category(index - self.category)
                return
        self.notice = "No later matching category." if direction > 0 else "No earlier matching category."

    def move_option(self, amount):
        self.selected = max(0, min(max(0, len(self.options()) - 1), self.selected + amount))
        self.detail_offset = 0
        self.leave_reading_position()

    def set_query(self, query):
        """Edit the active phrase and find the first matching category if needed."""
        self.query = query
        self.selected = self.detail_offset = 0
        self.leave_reading_position()
        if not self.options():
            for index in range(len(self.profile["categories"])):
                if index != self.category and self.options(index):
                    self.category = index
                    break

    def leave_reading_position(self):
        """Discard the previous option's phrase when navigation starts a new reading context."""
        self.reading_anchor = None
        if self.compact_page == "details":
            self.compact_page = "options"

    def position_details(self, lines, body, size):
        """Reflow the current phrase into view, retaining it through a resize round trip."""
        offset = self.detail_offset
        last = max(0, len(lines) - body)
        if self.reading_anchor is not None and self.detail_size != size:
            source, point = self.reading_anchor
            best = -1
            for index, row in enumerate(lines):
                for origin, start in row.positions:
                    if origin == source and best < start <= point:
                        offset, best = index, start
            if self.reading_end:
                # A reader on the final page keeps the final line and the return-to-top control.
                offset = last
            if best == -1:
                self.reading_anchor = None
        self.detail_size = size
        self.detail_offset = offset = min(max(0, offset), last)
        self.next_detail_offset = min(offset + body, last) if offset < last else 0
        if self.reading_anchor is None:
            self.reading_end = offset == last and last > 0
            # Read down the leftmost column. A spacer anchors to the next visible phrase.
            self.reading_anchor = next((row.positions[0] for row in lines[offset:offset + body]
                                        if row.text.strip() and row.positions), None)
        return offset


def display_text(value: str) -> str:
    """Strip terminal sequences before suppressing other controls and surrogates."""
    return "".join(char if char.isprintable() else " " for char in strip_terminal_sequences(value))


def cell_width(character):
    """Measure ordinary Unicode cells; ambiguous-width and emoji clusters remain terminal-dependent."""
    if unicodedata.category(character) in {"Mn", "Me"}:
        return 0
    return 2 if unicodedata.east_asian_width(character) in {"W", "F"} else 1


def clip_cells(text, width):
    """Keep complete base/combining characters inside a cell budget."""
    result, used = [], 0
    for char in display_text(text):
        size = cell_width(char)
        if used + size > width:
            break
        if size or result:
            result.append(char)
            used += size
    return "".join(result)


def ellipsize_cells(text, width):
    """Make clipping explicit; full declarations and explanations remain in details."""
    text = display_text(text)
    if sum(cell_width(char) for char in text) <= width:
        return text
    return clip_cells(text, max(0, width - 1)) + ("…" if width > 0 else "")


def filter_prompt(label, query, width, fixed=""):
    """Fit a search prompt in one row, shortening the fixed phrase before the active one.

    At the minimum menu width there is room for the label and both omission
    marks. Only the displayed text changes. Keep combining marks with their base.
    """
    query = display_text(query)
    available = width - sum(map(cell_width, label))
    length = sum(map(cell_width, query))
    if fixed:
        prefix = ellipsize_cells(fixed, max(1, available - length - 3)) + " & "
        label += prefix
        available -= sum(map(cell_width, prefix))
    if length <= available:
        return label + query
    start = 0
    while start < len(query) and (length > available - 1 or not cell_width(query[start])):
        length -= cell_width(query[start])
        start += 1
    return label + "…" + query[start:]


def summary_windows(text, width):
    """Yield successive clipped views, keeping combining marks with each base character."""
    text = display_text(text)
    remaining = sum(map(cell_width, text))
    start = 0
    while remaining > width - 1 and start < len(text):
        remaining -= cell_width(text[start])
        start += 1
        while start < len(text) and not cell_width(text[start]):
            start += 1
        if remaining <= width - 1:
            yield "…" + text[start:], True
            return
        yield "…" + clip_cells(text[start:], width - 2) + "…", False


class SummaryScroll:
    """Schedule one horizontal pass for the active field and repaint only its cells."""

    def __init__(self):
        self.target = None
        self.deadline = None
        self.frames = None
        self.visible = ""
        self.query = ""

    def select(self, target, now, query=""):
        """Restart after a changed selection or layout, measured from its opening frame."""
        self.query = query
        if target == self.target:
            return
        self.target = target
        self.visible = ""
        self.deadline = None
        self.frames = None
        if target:
            _, _, _, width, text = target
            self.frames = summary_windows(text, width)
            self.deadline = now + 2.0

    def paint(self, screen):
        """Restore the visible slice after a full draw or paint a single timed step."""
        _, row, column, width, _ = self.target
        padding = width - sum(map(cell_width, self.visible))
        write(screen, row, column, self.visible + " " * padding, width, curses.A_REVERSE)
        emphasize_matches(screen, row, column + 1, self.visible[1:].removesuffix("…"), self.query, curses.A_REVERSE)

    def tick(self, screen, now):
        """Advance a due frame once and stop polling the animation after the last slice."""
        if self.deadline is not None and now >= self.deadline:
            self.visible, finished = next(self.frames)
            self.paint(screen)
            screen.refresh()
            self.deadline = None if finished else now + 0.25


def wrap_cells(text, width):
    """Wrap normalized paragraphs by terminal cells, splitting long words safely."""
    lines, current, used = [], [], 0
    for char in display_text(text).expandtabs():
        size = cell_width(char)
        if used + size > width:
            split = max((index for index, value in enumerate(current) if value.isspace()), default=-1)
            if split >= 0:
                lines.append("".join(current[:split]).rstrip())
                current = current[split + 1:]
            else:
                lines.append("".join(current))
                current = []
            used = sum(cell_width(value) for value in current)
        if (current or not char.isspace()) and (size or current):
            current.append(char)
            used += size
    if current:
        lines.append("".join(current).rstrip())
    return lines or [""]


def escape_delay():
    """Validate an explicit slow-terminal override while retaining the 40 ms default."""
    try:
        delay = int(os.environ.get("CLI_HELP_ESCAPE_DELAY", "40"))
    except ValueError:
        raise HelpError("CLI_HELP_ESCAPE_DELAY requires 20-1000 milliseconds.", "invalid_escape_delay") from None
    if not 20 <= delay <= 1000:
        raise HelpError("CLI_HELP_ESCAPE_DELAY requires 20-1000 milliseconds.", "invalid_escape_delay")
    return delay


def write(screen, row, column, text, width, attribute=0):
    """Clip text and tolerate resize races and wide characters at terminal edges."""
    try:
        clipped = clip_cells(text, max(0, width))
        screen.addnstr(row, column, clipped, len(clipped), attribute)
    except curses.error:
        pass


def emphasize_matches(screen, row, column, text, query, attribute=0):
    """Style complete literal hits in one sanitized, visible field without rewriting its cells.

    Case folding can expand one character into several. Map each folded position
    to its original cell range, including both cells of wide glyphs and the base
    of a combining mark. The row marker and clipping indicators are outside text.
    """
    if not query:
        return
    needle = query.casefold()
    folded = text.casefold()
    index = folded.find(needle)
    if index < 0:
        return
    cells = []
    start = end = column
    for char in text:
        size = cell_width(char)
        if size:
            start, end = end, end + size
        cells.extend([(start, end)] * len(char.casefold()))
    while index >= 0:
        left = cells[index][0]
        right = cells[index + len(needle) - 1][1]
        try:
            if right > left:
                screen.chgat(row, left, right - left, attribute | curses.A_BOLD | curses.A_UNDERLINE)
        except curses.error:
            # A resize may invalidate the previous draw before the next poll.
            return
        index = folded.find(needle, index + len(needle))


def draw_match_rule(screen, row, column, width, browser, option):
    """Use the existing divider for a selected match reason without displacing the count."""
    reason = ""
    if option and (browser.query or browser.fixed_query):
        view = browser.text(option)
        fields = [view.match_reason(option, term) for term in (browser.fixed_query, browser.query) if term]
        reason = " Matches " + " + ".join(fields) + " "
        if len(reason.strip()) > width and len(fields) == 2:
            reason = " " + " + ".join(fields) + " "
    if not reason:
        write(screen, row, column, "━" * width, width)
        return
    if len(reason) + 2 > width:
        write(screen, row, column, reason.strip(), width, curses.A_BOLD | browser.section_color)
        return
    write(screen, row, column, "━", 1)
    write(screen, row, column + 1, reason, len(reason), curses.A_BOLD | browser.section_color)
    remaining = width - len(reason) - 1
    write(screen, row, column + 1 + len(reason), "━" * remaining, remaining)


def option_label_width(category, budget):
    """Reserve a stable declaration column and at least half the row for prose.

    Measure the whole category so scrolling and filtering cannot shift columns.
    The marker and two-cell gap use four cells outside the declaration budget.
    """
    longest = max(sum(cell_width(c) for c in display_text(option_label(option)))
                  for option in category["options"])
    return min(longest, 40, (budget - 4) // 2, max(12, budget * 2 // 5))


# Sidebar names for bundled headings that lose their distinguishing words at 60 columns.
# The full profile name remains the category identity and is always available above the list.
_SHORT_CATEGORIES = {
    "Files and selection": "File selection", "Help and components": "Help & parts",
    "Formats and mapping": "Formats & maps", "Seeking and timestamps": "Seek & time",
    "Input rate and output limits": "Rates & limits", "Filters and bitstreams": "Stream filters",
    "Video and frame timing": "Frame timing", "Audio and subtitles": "Audio & subs",
    "Encoding and hardware": "Encoding & HW", "Progress and diagnostics": "Progress & logs",
    "Alternate spellings": "Aliases", "Inverse switches": "Inverse flags",
    "Codec parameters": "Codec settings", "Container and I/O parameters": "Container I/O",
    "Audio codec options": "Audio codecs", "Subtitle and other codec options": "Other codecs",
    "Container-specific options": "Containers", "Capture and output devices": "Capture/output",
    "Shared component options": "Shared options", "Optional media formats": "Extra formats",
    "Windows capture devices": "Windows capture", "DeckLink capture and playback": "DeckLink",
    "Apple and Android devices": "Mobile devices", "Additional protocol options": "More protocols",
    "Archive and member selection": "Archive members", "Archive input and decoded data": "Archive input",
    "Build inputs and stages": "Build stages", "Build mounts and networking": "Mounts & net",
    "Cache and registries": "Cache/registry", "Certificate checking": "Cert checks",
    "Certificate output": "Cert output", "Certificate printing": "Cert printing",
    "Certificate trust output": "Trust output", "Console and resource controls": "Console/limits",
    "Existing files and output paths": "Files & paths", "Expression permissions": "Expr access",
    "Extended certificate": "Cert details", "Extraction and replacement": "Extract/replace",
    "Filesystems and devices": "FS & devices", "Formatting and decoration": "Display format",
    "Image metadata and output": "Image output", "Images and registries": "Images/registry",
    "Input and integration": "Input & setup", "Links, ownership and stream names": "Links & owners",
    "Networking and namespaces": "Net/namespaces", "Ownership and timestamps": "Owners & times",
    "Process and lifecycle": "Process cycle", "Resource limits and namespaces": "Limits & scopes",
    "Selection and patterns": "Select/patterns", "Software bills of materials": "SBOM",
    "Additional reflogs and paths": "Reflogs & paths", "Ancestry and ordering": "Ancestry/order",
    "Environment and metadata": "Env & metadata", "Filtering and ordering": "Filter/order",
    "Matching and sorting": "Match & sort", "Optional codec builds A–M": "Extra codecs A–M",
    "Optional codec builds N–Z": "Extra codecs N–Z", "Merge comparisons": "Merge diffs",
    "Container selection": "Container", "Protocol and version": "Protocol/ver.",
    "Change summaries": "Change summary", "Change detection": "Detect changes",
    "Comparison rules": "Compare rules", "Borders and labels": "Borders/labels",
    "Prompt and headers": "Prompt/headers", "Digest selectors": "Digest types",
    "Queries and output": "Queries/output", "Users and security": "Users/security",
    "Contents and usage": "Contents/usage",
    "Actions and history": "Actions/history", "Test binary flags": "Test args",
    "Runtime and security": "Runtime/secure",
}


def category_label(name, budget):
    """Keep short names intact, then prefer a meaningful alias before cell-safe clipping."""
    if sum(map(cell_width, name)) <= budget:
        return name
    short = _SHORT_CATEGORIES.get(name, name)
    short = short.replace(" and ", " & ").replace(" options", "").replace("Additional command", "More flags")
    short = short.replace("Video codecs ", "V. codecs ").replace("Extra codecs ", "Extra codec ")
    return ellipsize_cells(short.strip() or name, budget)


LEVELS = ("Simple", "Detailed", "Expanded")


def menu_colors():
    """Choose distinct readable pairs for declarations, headings and keyboard hints.

    A reported terminal background keeps its native appearance. With no reliable
    report, give only the accented text an explicit background for contrast.
    """
    plain = (0, 0, 0)
    if os.environ.get("NO_COLOR"):
        return plain
    try:
        if not curses.has_colors() or curses.COLORS < 8:
            return plain
        report = os.environ.get("COLORFGBG", "").rsplit(";", 1)[-1]
        background = curses.COLOR_BLACK
        pair_background = background
        try:
            curses.use_default_colors()
        except curses.error:
            pass  # Explicit pairs remain usable on terminals without default colors.
        else:
            if report.isascii() and report.isdigit() and len(report) <= 3 and int(report) < curses.COLORS:
                background = int(report)
                pair_background = -1

        def luminance(index):
            """Convert the reported RGB channels to relative luminance."""
            rgb = [channel / 1000 for channel in curses.color_content(index)]
            linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
            return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))

        bg = luminance(background)
        # Each role takes the next unused color that meets text contrast.
        candidates = (curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_GREEN,
                      curses.COLOR_BLUE, curses.COLOR_MAGENTA, curses.COLOR_RED,
                      curses.COLOR_WHITE, curses.COLOR_BLACK)
        styles = []
        for candidate in candidates:
            fg = luminance(candidate)
            if (max(bg, fg) + 0.05) / (min(bg, fg) + 0.05) < 4.5:
                continue
            pair = len(styles) + 1
            if pair >= curses.COLOR_PAIRS:
                break
            curses.init_pair(pair, candidate, pair_background)
            styles.append(curses.color_pair(pair))
            if len(styles) == 3:
                break
        return tuple(styles) + plain[len(styles):]
    except (AttributeError, ValueError, curses.error):
        return plain


def key_label(keys, action):
    """Use terminal glyphs for named arrows and preserve custom key spellings."""
    key = keys[action][0]
    return {"up": "↑", "down": "↓", "left": "←", "right": "→", "space": "Space", " ": "Space"}.get(key, key)


def key_pair(keys, first, second):
    """Join a familiar glyph pair, or separate custom bindings for legibility."""
    a, b = key_label(keys, first), key_label(keys, second)
    return a + b if (a, b) in {("↑", "↓"), ("←", "→"), ("[", "]")} else a + "/" + b


def detail_page_hint(browser, keys):
    """Offer one page action, or the configured line controls for legacy bindings."""
    if "detail_page" in keys:
        return key_label(keys, "detail_page"), "next" if browser.next_detail_offset else "top"
    return key_pair(keys, "detail_up", "detail_down"), "scroll"


def reference_label(key):
    """Format one configured key, distinguishing shifted letters and named keys."""
    if len(key) == 1 and "A" <= key <= "Z":
        return "Shift+" + key
    return {"up": "↑", "down": "↓", "left": "←", "right": "→", " ": "Space",
            "pageup": "PageUp", "pagedown": "PageDown", "ctrl-c": "Ctrl-C",
            "ctrl-u": "Ctrl-U"}.get(key, key.capitalize() if key in NAMED_KEYS else key)


def help_bindings(keys, searching):
    """Exclude printable characters and fixed editing keys during search."""
    return [name for name in keys["keyboard_help"] if not searching or (
        name in NAMED_KEYS and name not in ("space", "enter", "ctrl-u"))]


def keyboard_sections(browser, keys, page, preview, searching, panel=None):
    """Describe the effective controls for the current pane, compact page or search."""
    def labels(action):
        return " ".join(map(reference_label, keys[action]))

    def pair(first, second):
        return labels(first) + " / " + labels(second)

    navigation = [
        (pair("up", "down"), "Move up / down"),
        (pair("page_up", "page_down"), "Previous / next list page"),
        (pair("first", "last"), "First / last item"),
    ]
    if panel:
        if searching:
            title = "Filter all fields" if panel.all_fields else "Filter spellings"
            return [(title, [("Enter / Esc", "Apply / restore the previous list"),
                                          ("Backspace / Ctrl-U", "Delete / clear text"),
                                          ("Ctrl-C", "Cancel the entire menu")])]
        moves = [(labels(action), "Move " + direction) for action, direction in FAVOURITE_MOVES.items()
                 if action in keys and not panel.recent and not panel.query and len(panel.flags) > 1]
        if panel.moving:
            return [("Move favourite", moves + [(labels("accept"), "Save placement once"),
                                               ("Esc", "Discard placement"),
                                               ("Ctrl-C", "Cancel the entire menu")])]
        actions = [(labels("search"), "Filter all fields" if panel.all_fields else "Filter spellings only"),
                   (labels("clear_search"), "Clear filter")]
        if "toggle_scope" in keys and panel.flags:
            actions.append((labels("toggle_scope"), "Search spellings only" if panel.all_fields
                            else "Include descriptions and units"))
        if panel.selected_flag in panel.locations:
            actions.append((labels("accept"), "Jump to the option for review"))
        if panel.visible and "toggle_favourite" in keys:
            actions.append((labels("toggle_favourite"), "Remove from this list only"))
        if panel.can_save_after_jump(browser, keys):
            sequence = " then ".join(reference_label(keys[k][0]) for k in ("accept", "toggle_favourite"))
            actions.append((sequence, "Review, then save if Unsaved"))
        actions.extend([("Esc", "Close this list"), ("Ctrl-C", "Cancel the entire menu")])
        sections = [(panel.title, actions)]
        if len(panel.visible) > 1:
            sections.append(("Navigation", navigation))
        if moves:
            sections.append(("Preview placement", moves))
        return sections
    if page == "details":
        navigation = [(pair("previous_category", "focus"), "Back to Options")]
    elif page == "categories":
        navigation.append((pair("next_category", "focus"), "Open Options"))
    elif page == "options":
        navigation.extend([(pair("previous_category", "focus"), "Back to Categories"),
                           (labels("next_category"), "Open Details")])
    else:
        navigation.extend([(pair("previous_category", "next_category"), "Previous / next category"),
                           (labels("focus"), "Switch Categories and Options")])

    filtering = [(labels("search"), "Edit filter"),
                 (labels("clear_search"), "Clear applied filter"),
                 ("Enter / Esc", "Apply search / restore previous view"),
                 ("Backspace / Ctrl-U", "In search, delete / clear text")]
    if "jump_exact" in keys:
        filtering.append((labels("jump_exact"), "Jump to exact flag after applying"))
    reading = [(labels("cycle_detail"), "Simple → Detailed → Expanded")]
    if "toggle_summary_scroll" in keys:
        motion = "on" if browser.scroll_summaries else "off"
        reading.append((labels("toggle_summary_scroll"), f"Toggle summary motion ({motion})"))
    reading.append((pair("detail_up", "detail_down"), "Scroll Details up / down one line"))
    if "detail_page" in keys:
        reading.append((labels("detail_page"), "Next Details page, then back to top"))

    categories = page == "categories" or (not page and browser.focus == "categories")
    if browser.query and not searching and not categories and page != "details":
        for action, direction in (("next_match", "Next"), ("previous_match", "Previous")):
            if action in keys:
                navigation.append((labels(action), direction + " matching category"))
    accept = ("Open Options" if categories else "Inspect selected option" if preview else
              "Review marked options" if browser.marks else "Insert selected option")
    cancel = dict.fromkeys([*keys["cancel"], "esc", "ctrl-c"])
    finish = [(labels("accept"), accept),
              (" ".join(map(reference_label, cancel)), "Cancel menu outside search"),
              (" ".join(map(reference_label, help_bindings(keys, searching))), "Open or close this guide")]
    # Narrow Details has no search editor. During editing, show fixed keys first.
    if searching:
        filtering = filtering[2:] + filtering[:2]
    filters = ("Filtering" if page != "details" else "Filtering from Options", filtering)
    move = ("Navigation", navigation)
    sections = [filters, move] if searching else [move, filters]
    sections.extend([("Reading", reading), ("Accept or cancel", finish)])
    narrowing = []
    if "toggle_scope" in keys:
        narrowing.append((labels("toggle_scope"), "Search all fields" if browser.names_only else "Search names only"))
    if "refine_search" in keys and not browser.fixed_query:
        narrowing.append((labels("refine_search"), "Add a second phrase after applying"))
    if narrowing:
        sections.append(("After applying a filter", narrowing))
    if not preview:
        favourites = [(labels(action), label) for action, label in (
            ("toggle_favourite", "Save or remove the highlighted option"),
            ("show_favourites", "Show favourites for this command")) if action in keys]
        if favourites:
            sections.append(("Favourites", favourites))
        if browser.recent:
            sections.append(("Recent options", [(labels("show_recent"), "Review recent options for this command")]))
    if browser.choices:
        actions = []
        if "related_option" in keys:
            actions.append((labels("related_option"), "Show linked row and clear filter"))
        if browser.choices.command == LOG and "choose_value" in keys:
            actions.append((labels("choose_value"), "Choose --pretty or --color"))
        if browser.choices.command == LOG and "mark_option" in keys:
            actions.append((labels("mark_option"), "Mark or unmark a reviewed switch"))
            if "review_marks" in keys:
                actions.append((labels("review_marks"), "Review marks in insertion order"))
        if actions:
            sections.append(("Git options", actions))
    if page:
        # The narrow header may clip either name. Use the guide's existing
        # wrapping and paging so long titles never displace a choice or phrase.
        sections.append(("Current location", [
            ("Command", " ".join(browser.profile["command"])),
            ("Category", browser.profile["categories"][browser.category]["name"]),
        ]))
    return sections


def draw_keyboard_help(screen, browser, keys, preview, searching, index, panel=None):
    """Page complete shortcut groups where possible and clamp the page after resize.

    Only the guide is drawn. The underlying browser and its reading anchor stay
    untouched until the next normal frame. Return the visible page and page count.
    """
    height, width = screen.getmaxyx()
    screen.erase()
    if height < 16 or width < 60:
        write(screen, 0, 0, "Resize to at least 60 columns x 16 rows. Esc closes help.", width - 1)
        screen.refresh()
        return index, index + 1
    page = browser.compact_page if browser.guided and width < 80 else None
    context = "Search" if searching else (page or browser.focus).capitalize()
    if panel:
        context = panel.title
    capacity = height - 4
    column = 22
    pages = [[]]
    for title, bindings in keyboard_sections(browser, keys, page, preview, searching, panel):
        lines = []
        for names, description in bindings:
            shortcuts = wrap_cells(names, column - 3)
            meanings = wrap_cells(description, width - column - 1)
            lines.extend(zip_longest(shortcuts, meanings, fillvalue=""))
        if pages[-1] and len(pages[-1]) + 1 + len(lines) > capacity:
            pages.append([])
        pages[-1].append((title, None))
        for line in lines:
            if len(pages[-1]) == capacity:
                pages.append([(title, None)])
            pages[-1].append(line)

    index = min(index, len(pages) - 1)
    counter = f"{index + 1}/{len(pages)}"
    write(screen, 0, 0, "Keyboard reference · " + context, width - len(counter) - 2, curses.A_BOLD)
    write(screen, 0, width - len(counter) - 1, counter, len(counter))
    for row in (1, height - 2):
        write(screen, row, 0, "━" * (width - 1), width - 1)
    for row, (label, meaning) in enumerate(pages[index], 2):
        if meaning is None:
            write(screen, row, 0, label, width - 1, curses.A_BOLD | browser.section_color)
        else:
            write(screen, row, 1, label, column - 2, curses.A_BOLD | browser.key_color)
            write(screen, row, column, meaning, width - column - 1)
    hints = [("Esc", "close")]
    if len(pages) > 1:
        paging = "/".join(reference_label(keys[k][0]) for k in ("page_up", "page_down"))
        hints.append((paging, "pages"))
    hints.append(("Ctrl-C", "cancel menu"))
    draw_hints(screen, height - 1, width - 1, hints, browser.key_color)
    screen.refresh()
    return index, len(pages)


def draw_controls(screen, row, width, browser, keys, searching, preview, scrolling):
    """Fit whole key hints by priority, leaving a gutter between neighboring actions."""
    if searching:
        hints = [("enter", "apply"), ("esc", "restore")]
    else:
        accept = ("open" if browser.focus == "categories" else "inspect" if preview else
                  "review" if browser.marks else "insert")
        hints = [(key_pair(keys, "up", "down"), "move"), (keys["accept"][0], accept),
                 (keys["cancel"][0], "cancel")]
        if scrolling:
            hints.append(detail_page_hint(browser, keys))
        hints.extend([(key_pair(keys, "previous_category", "next_category"), "category"),
                      (keys["search"][0], "search"), (keys["focus"][0], "focus")])
    draw_hints(screen, row, width, hints, browser.key_color, help_bindings(keys, searching))


def draw_hints(screen, row, width, hints, color, shortcuts=()):
    """Reserve the right edge for the guide, then fit whole hints in priority order."""
    if shortcuts:
        shortcut = reference_label(shortcuts[0])
        label = shortcut + " keys"
        size = sum(map(cell_width, label))
        write(screen, row, width - size, label, size)
        write(screen, row, width - size, shortcut, size, curses.A_BOLD | color)
        width -= size + 2
    x = 0
    for key, action in hints:
        label = (key + " " + action).rstrip()
        size = sum(map(cell_width, label))
        if x + size <= width:
            write(screen, row, x, label, size)
            write(screen, row, x, key, size, curses.A_BOLD | color)
            x += size + 3


def shared_note(browser, options, budget):
    """Name the selected option's verified unit group only if the full scope fits."""
    key = browser.text(options[browser.selected]).group
    if not key or len(options) < 2:
        return "", ()
    members = [option["flag"] for option in options if browser.text(option).group == key]
    if len(members) < 2:
        return "", ()
    unit = "bits/second (bps)" if key[0] == "bps" else key[0]
    subject = "/".join(members) + ": bare N in " if len(members) < len(options) else "Bare values in "
    note = subject + unit
    return (note, key) if sum(map(cell_width, note)) <= budget else ("", ())


def row_summary(view, group):
    """Remove only the explicit unit that is already visible above this row."""
    summary = view.summary
    if group and view.group == group:
        suffix = re.escape(group[0])
        equivalents = {"bps": r"bits?/(?:s|sec(?:ond)?s?)|bits? per second",
                       "B/s": r"bytes?/(?:s|second)|bytes? per second",
                       "s": "seconds?", "ms": "milliseconds?", "µs": "microseconds?",
                       "ns": "nanoseconds?", "min": "minutes?", "h": "hours?",
                       "Hz": "hertz", "MHz": "megahertz", "fps": "frames per second", "°": "degrees?"}
        if group[0] in equivalents:
            suffix += "|" + equivalents[group[0]]
        unit = "(?:" + suffix + ")"
        # Remove only a complete trailing unit clause. Keep examples and qualifiers intact.
        summary = re.sub(rf"\s+(?:\((?:(?:bare (?:rate|values?) )?in )?{unit}\)|(?:measured )?in {unit})[.]?$",
                         "", summary) or summary
        summary = re.sub(r"^Set the target (.* bitrate)$", r"Set \1", summary)
    elif view.group:
        unit = view.group[0]
        if (unit not in summary.split() and not re.search(r"\b(?:bits?|bytes?|seconds?|degrees?|baud|percent|rows|columns|hertz)\b", summary, re.I)
                and unit not in summary.strip("().").split()):
            summary += " (" + unit + ")"
    return (view.notice + " " if view.notice else "") + summary


@dataclass
class DetailRow:
    """Visible text plus cell-positioned emphasis, shared by color and monochrome."""
    text: str = ""
    highlights: list = field(default_factory=list)
    bitrate: bool = False
    # Each occupied column contributes a source paragraph and character offset.
    positions: list = field(default_factory=list)


@dataclass
class DetailEntry:
    """A list entry with its literal, unstyled explanation and scoped notes."""
    prefix: str
    literal: str
    explanation: str
    kind: str
    notes: list = field(default_factory=list)
    occurrence: int = 0


def detail_entry(line, bitrate, value_list):
    """Recognize the formatter's list rows and explicitly separated option declarations."""
    if bitrate:
        match = re.fullmatch(r"(.+?)\s{2,}(N(?: × [\d,.]+)?)", line)
        if match:
            return DetailEntry("", match[1], line[len(match[1]):], "conversion")
    if line.startswith("Input ") and (" · " in line or re.fullmatch(r"Input [A-Z][A-Z_0-9|\[\].+-]*", line)):
        name, separator, explanation = line[6:].partition(" · ")
        return DetailEntry("Input ", name, separator + explanation, "value")
    if line.startswith("Special input ") and ": " in line:
        name, separator, explanation = line[14:].partition(": ")
        literal, comma, qualification = name.partition(", ")
        return DetailEntry("Special input ", literal, comma + qualification + separator + explanation, "special")
    if value_list:
        match = re.fullmatch(r"([^\s:]+)(: |\s{2,})(.+)", line)
        if match:
            return DetailEntry("", match[1], match[2] + match[3], "literal")
    match = re.fullmatch(r"(-{1,2}[\w][\w.=-]*(?: [A-Z][A-Z_0-9]*)?)(\s{2,}|: )(.+)", line)
    if match:
        return DetailEntry("", match[1], match[2] + match[3], "option")
    return None


def wrapped_parts(source, width):
    """Yield each rendered fragment and its starting character in the source paragraph."""
    offset = 0
    for part in wrap_cells(source, width):
        start = source.index(part, offset)
        yield part, start
        offset = start + len(part)


def note_rows(source, width, indent=""):
    """Track a qualification through wrapping inside a column or across the full pane."""
    for part, start in wrapped_parts(source[0], width - len(indent)):
        yield DetailRow(indent + part, positions=[(source, start)])


def wrapped_entry(entry, width, accent):
    """Wrap one entry within its column and emphasize only the literal's cells."""
    text = entry.prefix + entry.literal + entry.explanation
    literal_start = len(entry.prefix)
    literal_end = literal_start + len(entry.literal)
    style = curses.A_BOLD | accent if entry.kind == "option" else curses.A_UNDERLINE
    rows = []
    for line, start in wrapped_parts(text, width):
        offset = start + len(line)
        first, last = max(start, literal_start), min(offset, literal_end)
        highlights = []
        if first < last:
            highlights.append((sum(map(cell_width, text[start:first])), text[first:last], style))
        rows.append(DetailRow(line, highlights, entry.kind == "conversion", [((text, entry.occurrence), start)]))
    for note in entry.notes:
        rows.extend(note_rows(note, width, "  "))
    return rows


def list_rows(entries, width, accent):
    """Choose the widest useful column count and balance contiguous whole entries by height."""
    gutter = 3
    # Use at least three entries per column and leave room for a short explanation.
    for count in range(min(3, max(1, len(entries) // 3)), 0, -1):
        stride = (width + gutter) // count
        column_width = stride - gutter
        if count > 1 and column_width < 30:
            continue
        blocks = [wrapped_entry(entry, column_width, accent) for entry in entries]
        height = sum(map(len, blocks))
        if count == 1:
            return [row for block in blocks for row in block]
        # Allow occasional wrapping. Extra lines beyond half the entry count cost too much height.
        if height - len(entries) > max(2, len(entries) // 2):
            continue
        columns = []
        index = 0
        for remaining in range(count, 0, -1):
            column = []
            target = height / remaining
            while index < len(entries) - remaining + 1:
                block = blocks[index]
                if remaining > 1 and column and abs(len(column) - target) <= abs(len(column) + len(block) - target):
                    break
                column.extend(block)
                index += 1
            columns.append(column)
            height -= len(column)
        rows = [DetailRow() for _ in range(max(map(len, columns)))]
        for col, column in enumerate(columns):
            for row, cell in zip(rows, column):
                start = stride * col
                row.text += " " * (start - sum(map(cell_width, row.text))) + cell.text
                row.highlights.extend((start + x, word, attr) for x, word, attr in cell.highlights)
                row.bitrate |= cell.bitrate
                row.positions.extend(cell.positions)
        return rows


_DETAIL_HEADING = re.compile(
    r"^(?:Value(?: variant \d+)?(?: \([^)]+\))?|Component [^:]+|"
    r"[A-Za-z][\w-]*(?: [A-Za-z][\w-]*){0,3}):(?=\s|$)")
_DETAIL_TERM = re.compile(
    r"(?<![\w/-])--?[A-Za-z][\w-]*|(?<!\w)\$?[A-Z][A-Z_0-9]+\b|"
    r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])|"
    r"\b(?:[Dd]efault|[Rr]equires?|[Ee]xit status|If|Unless)\b")


def prose_rows(line, width, accent, section_color, heading, occurrence):
    """Wrap once and overlay section titles and technical terms at terminal-cell offsets."""
    spans = []
    end = len(heading)
    if heading:
        spans.append((0, end, curses.A_BOLD | section_color))
    for match in _DETAIL_TERM.finditer(line, end):
        spans.append((*match.span(), curses.A_UNDERLINE | accent))
    span_index = 0
    for part, start in wrapped_parts(line, width):
        offset = start + len(part)
        highlights = []
        while span_index < len(spans):
            left, right, style = spans[span_index]
            if left >= offset:
                break
            first, last = max(start, left), min(offset, right)
            if first < last:
                highlights.append((sum(map(cell_width, line[start:first])), line[first:last], style))
            if right > offset:
                break
            span_index += 1
        yield DetailRow(part, highlights, positions=[((line, occurrence), start)])


def layout_details(lines, width, accent, section_color=0):
    """Flow adjacent entries as a list. Full-width headings and prose delimit each list."""
    rows = []
    index = 0
    # A layout may prepend a summary or move notes below a table. Occurrence
    # numbers distinguish repeated source paragraphs without using visual rows.
    sources = []
    occurrences = {}
    for raw in lines:
        text = display_text(raw)
        occurrence = occurrences.get(text, 0)
        sources.append((text, occurrence))
        occurrences[text] = occurrence + 1
    bitrate = value_list = False
    while index < len(lines):
        line, occurrence = sources[index]
        entry = detail_entry(line, bitrate, value_list)
        index += 1
        if entry is None:
            bitrate = line == "Input             Result (bps)"
            value_list = line.casefold() in {"values:", "accepted values:", "accepted suffixes:", "choices:"}
            label = _DETAIL_HEADING.match(line)
            heading = line if bitrate or line.endswith(":") else label[0] if label else ""
            # Keep list/table headers attached to their entries. Separate prose
            # sections and complete paragraphs while leaving source hard wraps together.
            if rows and rows[-1].text and (
                    label and not value_list or
                    not heading and rows[-1].text.endswith((".", "!", "?")) and len(line.split()) >= 5):
                rows.append(DetailRow())
            rows.extend(prose_rows(line, width, accent, section_color, heading, occurrence))
            continue
        entry.occurrence = occurrence
        entries = [entry]
        while index < len(lines):
            text, occurrence = sources[index]
            following = detail_entry(text, bitrate, value_list)
            if not following or following.kind != entry.kind:
                break
            following.occurrence = occurrence
            entries.append(following)
            index += 1
        # Single-form qualifications belong to that literal, including when a column breaks.
        # Keep shared qualifications spanning several forms below the complete list.
        if entry.kind in {"value", "conversion"}:
            names = {}
            for item in entries:
                # Repeated spellings can have different descriptions. A shared note stays full-width.
                names[item.literal] = None if item.literal in names else item
            shared = []
            while index < len(lines):
                note_line = sources[index][0]
                name, separator, _ = note_line.partition(": ")
                if not separator:
                    break
                if names.get(name) is not None:
                    names[name].notes.append(sources[index])
                elif name in names or (", " in name and all(word in names for word in name.split(", "))):
                    shared.append(sources[index])
                else:
                    break
                index += 1
            rows.extend(list_rows(entries, width, accent))
            rows.extend(row for note in shared for row in note_rows(note, width))
        else:
            rows.extend(list_rows(entries, width, accent))
        bitrate = value_list = False
    return rows


def draw_title(screen, browser, keys, preview, width):
    """Show the command and the effective level binding within the available cells."""
    key = key_label(keys, "cycle_detail")
    if len(key) == 1 and "A" <= key <= "Z":
        key = "Shift+" + key
    command = " ".join(browser.profile["command"])
    prefix = "Help preview | " if preview else "Interactive help | "
    binding = browser.level + "   " + key
    hint = binding + " change view"
    hint_width = sum(map(cell_width, hint))
    if not preview:
        prefix_room = width - hint_width - 1 - sum(map(cell_width, command))
        if len(prefix) > prefix_room:
            prefix = "Help | " if prefix_room >= len("Help | ") else ""
        if prefix_room < 0:
            hint = binding
            hint_width = sum(map(cell_width, hint))
    hint_start = width - hint_width
    title_width = hint_start - 1
    write(screen, 0, 0, ellipsize_cells(prefix + command, title_width), title_width,
          curses.A_BOLD | browser.section_color)
    write(screen, 0, hint_start, hint, hint_width)
    write(screen, 0, hint_start, browser.level, len(browser.level), curses.A_BOLD)
    write(screen, 0, hint_start + len(browser.level) + 3, key, sum(map(cell_width, key)),
          curses.A_BOLD | (browser.key_color or browser.accent))


def level_guidance(view, level):
    """Read the selected explanation lazily in both layouts."""
    if level == "Expanded":
        return view.expanded
    if level == "Detailed":
        return view.detailed
    return ()


def option_guidance(browser, selected, keys):
    """Keep relationships visible in Details without adding them to the search text."""
    hint, destination = browser.relationship(selected)
    lines = level_guidance(browser.text(selected), browser.level)
    if not hint:
        return lines
    # A status such as "Requires --porcelain (present)." already includes
    # the profile's opening sentence. Keep the remaining explanation intact.
    if lines and lines[0] == hint.partition(" (")[0] + ".":
        lines = lines[1:]
    if destination and "related_option" in keys:
        hint += "  " + key_label(keys, "related_option") + " jump"
    return (hint, *lines)


def draw_option_row(screen, browser, item, row, column, width, fw, selected, searching, group=()):
    """Draw a declaration and summary with independent selection, motion and match styles."""
    flag = ellipsize_cells(option_label(item), fw)
    summary_column = column + fw + 4
    summary = browser.visible_summary(item, row_summary(browser.text(item), group), row, summary_column,
                                      width - fw - 4, selected and browser.focus == "options" and not searching)
    attr = curses.A_REVERSE if selected else 0
    marker = (">" if selected else " ") + ("*" if item["flag"] in browser.marks else " ")
    text = marker + flag + " " * (fw - sum(map(cell_width, flag)) + 2) + summary
    write(screen, row, column, text, width, attr)
    flag_attr = attr if selected else curses.A_BOLD | browser.accent
    if not selected:
        write(screen, row, column + 2, flag, fw, flag_attr)
    declaration = flag.removesuffix("…")
    if browser.names_only:
        declaration = declaration[:len(item["flag"])]
    emphasize_matches(screen, row, column + 2, declaration, browser.query, flag_attr)
    emphasize_matches(screen, row, summary_column, summary.removesuffix("…"), browser.prose_query, attr)


def draw_detail_line(screen, row, line, width, query):
    """Keep the existing section and term styling, emphasizing visible filter hits last."""
    write(screen, row, 0, line.text, width)
    for column, word, attr in line.highlights:
        write(screen, row, column, word, width - column, attr)
    emphasize_matches(screen, row, 0, line.text, query)


def draw_compact_path(screen, browser, width, options):
    """Keep the path and position intact, clipping only the category by cell width.

    Categories counts categories. Options and Details count the same filtered
    rows, including an empty result while editing the query.
    """
    categories = browser.profile["categories"]
    page = browser.compact_page
    path = "Categories"
    if page == "categories":
        index, total = browser.category, len(categories)
    else:
        path += " › Options"
        if page == "details":
            path += " › Details"
        index, total = browser.selected, len(options)
    count = f"{index + 1 if total else 0}/{total}"
    name = categories[browser.category]["name"]
    # Separate the category from the path even when both say "Options".
    room = width - len(path) - len(count) - 5
    location = ellipsize_cells(name, room) + " · " + count
    size = sum(map(cell_width, location))
    write(screen, 1, 0, path, len(path), curses.A_BOLD | browser.section_color)
    write(screen, 1, width - size, location, size, curses.A_BOLD)


def draw_compact(screen, browser, keys, searching, preview):
    """Show one step of category selection, option selection or reading below 80 columns."""
    height, width = screen.getmaxyx()
    width -= 1
    page = browser.compact_page
    categories = browser.profile["categories"]
    category = categories[browser.category]
    options = browser.options()
    selected = options[browser.selected] if options else None
    draw_title(screen, browser, keys, preview, width)
    draw_compact_path(screen, browser, width, options)
    # Align the editor with split view. Keep the divider between the two
    # reverse-video fields without moving the first option or Details line.
    show_query = page != "details" and (searching or browser.query or browser.names_only)
    if show_query:
        write(screen, 2, 0, browser.filter_label(searching, width), width,
              curses.A_REVERSE if searching else 0)
    draw_match_rule(screen, 3 if show_query else 2, 0, width, browser,
                    selected if page != "categories" else None)
    start, stop = 4, height - 3
    capacity = (stop - start + 1) // 2
    key = lambda action: keys[action][0]
    back = key_label(keys, "previous_category")
    forward = key_label(keys, "next_category")
    move = key_pair(keys, "up", "down")
    accept = "inspect" if preview else "review" if browser.marks else "insert"
    if page == "details":
        heading = option_label(selected) if selected else category["name"]
        visible = ellipsize_cells(heading, width)
        write(screen, start - 1, 0, visible, width, curses.A_BOLD | browser.accent)
        if selected:
            emphasize_matches(screen, start - 1, 0, visible.removesuffix("…"), browser.query, browser.accent)
            view = browser.text(selected)
            paragraphs = list(option_guidance(browser, selected, keys))
            if not paragraphs:
                paragraphs = [view.summary]
            elif view.summary not in paragraphs:
                paragraphs = [view.summary, "", *paragraphs]
            if visible != heading:
                paragraphs.insert(0, heading)
        else:
            paragraphs = [terminal_prose(category.get("description", ""))]
            if browser.profile.get("positional_group"):
                paragraphs.append("Repeated value group: " + browser.profile["positional_group"]["argument"])
        lines = layout_details(paragraphs, width, browser.accent, browser.section_color)
        body = stop - start
        last = max(0, len(lines) - body)
        offset = browser.position_details(lines, body, (width + 1, height))
        if last:
            counter = f"Lines {offset + 1}–{offset + body}/{len(lines)}"
            if sum(map(cell_width, visible)) + 2 + len(counter) <= width:
                write(screen, start - 1, width - len(counter), counter, len(counter))
        for row, line in enumerate(lines[offset:offset + body], start):
            draw_detail_line(screen, row, line, width, browser.prose_query if selected else "")
        hints = [(back, "back")]
        if last:
            hints.append(detail_page_hint(browser, keys))
        if selected:
            hints.append((key("accept"), accept))
    else:
        picking = page == "categories"
        entries = categories if picking else options
        index = browser.category if picking else browser.selected
        first = max(0, min(len(entries) - capacity, index - (capacity - 1) // 2))
        fw = option_label_width(category, width) if options and not picking else 0
        for i, item in enumerate(entries[first:first + capacity], first):
            row = start + 2 * (i - first)
            if not picking:
                draw_option_row(screen, browser, item, row, 0, width, fw, i == index, searching)
                continue
            count = browser.category_count(i, options)
            name = ellipsize_cells(item["name"], width - 2 - len(count))
            text = ("> " if i == index else "  ") + name + count
            write(screen, row, 0, text, width, curses.A_REVERSE if i == index else 0)
            if i != index:
                write(screen, row, 2, name, width - 2, curses.A_BOLD | browser.section_color)
        if not entries:
            write(screen, start, 0, "No matches. Clear the filter or go back.", width)
        hints = [(move, "move" if picking or width >= 65 else "")]
        if picking:
            hints.append((forward, "options"))
        else:
            hints.extend([(back, "back"), (forward, "details")])
            if selected:
                hints.append((key("accept"), accept))
    hints.append((key("cancel"), "exit"))
    if page != "details":
        hints.append((key("search"), "find"))
    if searching:
        hints = [("enter", "apply"), ("esc", "restore")]
    write(screen, height - 2, 0, "━" * width, width)
    draw_hints(screen, height - 1, width, hints, browser.key_color, help_bindings(keys, searching))
    return capacity, selected if browser.focus == "options" else None


def draw_action_bar(screen, browser, keys, preview, option):
    """Use the separator above the footer for reviewed actions and short feedback."""
    height, width = screen.getmaxyx()
    if height < 16 or width < 60:
        return
    hints = []
    if browser.choices and not browser.marks and "choose_value" in keys and browser.choices.values(option):
        kind = "color" if option["flag"] == "--color" else "layout"
        hints.append(key_label(keys, "choose_value") + " choose " + kind)
    if (option and browser.choices and browser.choices.command == LOG
            and "mark_option" in keys and option["flag"] in MARKABLE):
        label = " unmark" if option["flag"] in browser.marks else " mark"
        hints.append(key_label(keys, "mark_option") + label)
    if browser.marks and ("review_marks" in keys or browser.focus == "options"):
        review = "review_marks" if "review_marks" in keys else "accept"
        hints.append(f"{key_label(keys, review)} review ({len(browser.marks)} marked)")
    if "jump_exact" in keys and browser.exact_destination():
        hints.insert(0, key_label(keys, "jump_exact") + " exact")
    if option and not preview and ("toggle_favourite" in keys or "show_favourites" in keys):
        if browser.saved is None:
            hints.insert(0, "Favourites unavailable")
        else:
            saved = option["flag"] in browser.saved
            status = "Saved" if saved else "Unsaved"
            if "toggle_favourite" in keys:
                status += " · " + key_label(keys, "toggle_favourite") + (" remove" if saved else " save")
            hints.insert(0, status)
    if not preview and "show_favourites" in keys:
        hints.append(key_label(keys, "show_favourites") + " favourites")
    if browser.recent:
        hints.append(key_label(keys, "show_recent") + " recent")
    # Keep transient feedback first and omit shortcuts that would be truncated.
    message = browser.notice
    for hint in hints:
        candidate = message + "  " + hint if message else hint
        if sum(map(cell_width, candidate)) < width:
            message = candidate
    if message:
        write(screen, height - 2, 0, ellipsize_cells(message, width - 1).ljust(width - 1),
              width - 1, curses.A_BOLD | browser.key_color)


FAVOURITE_ERROR = "Favourites unavailable. Check private storage and file format."
RECENT_ERROR = "Recent options unavailable. Check private storage and file format."


@dataclass
class OptionListPanel:
    """Filter exact identities for one command without changing the underlying browser."""

    flags: list[str]
    locations: dict[str, tuple[int, int]]
    recent: bool = False
    index: int = 0
    opened: float = field(default_factory=time.monotonic)
    notice: str = ""
    query: str = ""
    origin: tuple[str, int] | None = None
    all_fields: bool = False
    move_origin: int | None = None
    visible: list[str] = field(init=False)

    def __post_init__(self):
        self.visible = self.flags

    @property
    def title(self):
        return "Recent options" if self.recent else "Favourites"

    @property
    def selected_flag(self):
        """Return the highlighted spelling, including stale rows, or None for an empty view."""
        return self.visible[self.index] if self.visible else None

    @property
    def moving(self):
        return self.move_origin is not None

    def can_save_after_jump(self, browser, keys):
        """Use the browser's existing snapshot without reading either store during redraw."""
        return (self.recent and "toggle_favourite" in keys and self.selected_flag in self.locations
                and browser.saved is not None and self.selected_flag not in browser.saved)

    @classmethod
    def open(cls, profile, *, recent=False):
        """Resolve current definitions independently of both filters and the old row order."""
        from favourites import flags
        locations = {item["flag"]: (ci, oi) for ci, category in enumerate(profile["categories"])
                     for oi, item in enumerate(category["options"])}
        command = profile["command"]
        return cls(flags(command, recent=True) if recent else flags(command), locations, recent)

    def option(self, browser, flag):
        """Resolve only a current spelling, independent of the browser's own filter."""
        ci, oi = self.locations[flag]
        return browser.profile["categories"][ci]["options"][oi]

    def filter_rows(self, browser, query, preferred=None):
        """Preserve the selected spelling if visible and otherwise select the first match."""
        if preferred is None and self.visible:
            preferred = self.visible[self.index]
        self.query = query
        needle = query.casefold()
        if not query:
            self.visible = self.flags
        elif not self.all_fields:
            self.visible = [flag for flag in self.flags if needle in flag.casefold()]
        else:
            alias = search_alias(query)
            self.visible = []
            for flag in self.flags:
                if needle in flag.casefold():
                    self.visible.append(flag)
                elif flag in self.locations:
                    view = browser.text(self.option(browser, flag))
                    if needle in view.searchable or view.matches_unit(alias):
                        self.visible.append(flag)
        self.index = self.visible.index(preferred) if preferred in self.visible else 0

    def edit_filter(self, browser, key):
        """Treat printable shortcuts as text. Escape restores the exact pre-edit selection."""
        if key in ("\n", "\r", curses.KEY_ENTER):
            self.origin = None
        elif key == "\x1b":
            query, index = self.origin
            self.filter_rows(browser, query)
            self.index = index
            self.origin = None
        elif key in ("\x7f", "\b", curses.KEY_BACKSPACE):
            self.filter_rows(browser, self.query[:-1])
        elif key == "\x15":
            self.filter_rows(browser, "")
        elif isinstance(key, str) and key.isprintable():
            self.filter_rows(browser, self.query + key)

    def preview_move(self, action):
        """Reorder a copy only on the first real movement. Never hold a lock in the UI."""
        if self.query:
            self.notice = "Clear the filter before moving a favourite."
            return
        if len(self.flags) < 2:
            return
        last = len(self.flags) - 1
        target = {"favourite_up": max(0, self.index - 1), "favourite_down": min(last, self.index + 1),
                  "favourite_first": 0, "favourite_last": last}[action]
        if target != self.index:
            if not self.moving:
                self.move_origin = self.index
                self.visible = self.flags.copy()
            self.visible.insert(target, self.visible.pop(self.index))
            self.index = target

    def finish_move(self, browser, save):
        """Save a placement once or discard it. Refresh conflicts by spelling, never by row."""
        from favourites import move
        flag = self.selected_flag
        origin = self.move_origin
        self.move_origin = None
        self.visible = self.flags
        if not save or self.index == origin:
            self.index = origin
            return
        try:
            self.flags, matched = move(browser.profile["command"], flag, self.index, self.flags)
        except (OSError, ValueError, RuntimeError):
            self.index = origin
            self.notice = "Move failed. Check storage or retry."
            return
        self.visible = self.flags
        browser.saved = set(self.flags)
        self.index = self.flags.index(flag) if flag in self.flags else 0
        self.notice = "Order saved." if matched else "List changed. Refreshed without moving."

    def remove(self, browser, flag):
        """Refresh from the locked update so concurrent changes cannot reverse the requested removal."""
        from favourites import change, clear_recent
        command = browser.profile["command"]
        try:
            if self.recent:
                self.flags = clear_recent(command, flag)
            else:
                self.flags = change(command, flag, save=False)
                browser.saved = set(self.flags)
        except (OSError, ValueError, RuntimeError):
            if not self.recent:
                browser.saved = None
            self.notice = RECENT_ERROR if self.recent else FAVOURITE_ERROR
            return
        # Prefer the next surviving neighbour, even if earlier rows disappeared.
        candidates = self.visible[self.index + 1:] + self.visible[:self.index][::-1]
        retained = set(self.flags)
        self.filter_rows(browser, self.query, next((name for name in candidates if name in retained), None))
        self.notice = "Removed recent option." if self.recent else "Removed favourite."

    def handle(self, browser, action, key, rows):
        """Return True to stay in the list. Jump only to a live row and never insert here."""
        self.notice = ""
        if self.origin is not None:
            self.edit_filter(browser, key)
        elif action in FAVOURITE_MOVES and not self.recent:
            self.preview_move(action)
        elif self.moving:
            if key == "\x1b" or action in ("cancel", "accept"):
                self.finish_move(browser, action == "accept")
        elif key == "\x1b" or action in ("cancel", "show_recent" if self.recent else "show_favourites"):
            return False
        elif action == "search":
            self.origin = (self.query, self.index)
        elif action == "toggle_scope" and self.flags:
            self.all_fields = not self.all_fields
            self.filter_rows(browser, self.query)
        elif action == "clear_search":
            self.all_fields = False
            self.filter_rows(browser, "")
        elif self.visible:
            flag = self.selected_flag
            if action == "accept":
                if flag not in self.locations:
                    self.notice = "Stale entry. This spelling is absent from the current menu."
                    return True
                browser.clear_filter()
                browser.category, browser.selected = self.locations[flag]
                browser.focus = "options"
                browser.compact_page = "options" if browser.guided else None
                return False
            if action == "toggle_favourite":
                self.remove(browser, flag)
            else:
                offsets = {"up": -1, "down": 1, "page_up": -rows, "page_down": rows,
                           "first": -len(self.visible), "last": len(self.visible)}
                self.index = max(0, min(len(self.visible) - 1, self.index + offsets.get(action, 0)))
        return True

    def controls(self, keys):
        """Prioritize recovery on narrow screens and offer edits only for visible rows."""
        if self.origin is not None:
            return [("Enter", "apply"), ("Esc", "restore"), ("Ctrl-U", "clear")]
        if self.moving:
            return [(reference_label(keys["accept"][0]), "save order"), ("Esc", "discard")]
        hints = [("Esc", "back")]
        if self.query:
            hints.append((reference_label(keys["clear_search"][0]), "clear"))
        if self.selected_flag in self.locations:
            hints.append((key_label(keys, "accept"), "jump"))
        if self.visible and "toggle_favourite" in keys:
            hints.append((key_label(keys, "toggle_favourite"), "remove" if self.query else "remove here"))
        if self.flags:
            hints.append((key_label(keys, "search"), "filter"))
            if "toggle_scope" in keys:
                hints.append((key_label(keys, "toggle_scope"), "names" if self.all_fields else "all fields"))
        if len(self.visible) > 1:
            hints.append((key_pair(keys, "up", "down"), "move"))
        return hints

    def draw(self, screen, browser, keys):
        """Keep the selected spelling and stale state visible at the minimum size."""
        height, width = screen.getmaxyx()
        screen.erase()
        width -= 1
        if height < 16 or width < 59:
            write(screen, 0, 0, "Resize to 60 columns x 16 rows. Esc goes back.", width)
            screen.refresh()
            return
        title = self.title + " | " + " ".join(browser.profile["command"])
        write(screen, 0, 0, ellipsize_cells(title, width), width, curses.A_BOLD | browser.section_color)
        editing = self.origin is not None
        if self.moving:
            write(screen, 1, 0, "Preview placement · order not yet saved", width, curses.A_BOLD)
        elif editing or self.query or self.all_fields:
            label = ("All fields · " if self.all_fields else "") + ("Search: " if editing else "Filter: ")
            write(screen, 1, 0, filter_prompt(label, self.query, width), width, curses.A_BOLD)
        else:
            write(screen, 1, 0, "━" * width, width)
        rows = height - 5
        start = max(0, min(self.index - rows // 2, len(self.visible) - rows))
        for index in range(start, min(start + rows, len(self.visible))):
            flag = self.visible[index]
            if flag in self.locations:
                item = self.option(browser, flag)
                label = flag + "  " + display_text(item["summary"])
            else:
                label = "[stale] " + flag
            selected = index == self.index
            text = ("> " if selected else "  ") + label
            write(screen, 2 + index - start, 0, ellipsize_cells(text, width), width,
                  curses.A_REVERSE if selected else 0)
        if not self.flags:
            write(screen, 2, 0, f"No {self.title.lower()} for this command.", width)
            if self.recent:
                write(screen, 3, 0, "Insert one option from this menu to record it here.", width)
                write(screen, 4, 0, "Saving a favourite alone does not add it.", width)
            elif "toggle_favourite" in keys:
                key = key_label(keys, "toggle_favourite")
                write(screen, 3, 0, f"Go back and press {key} on an option to save it.", width)
        elif not self.visible:
            if self.all_fields:
                write(screen, 2, 0, "No matches in this list. Stale rows match by name only.", width)
            else:
                write(screen, 2, 0, "No matches. This filter checks spellings only.", width)
                if "toggle_scope" in keys:
                    prefix = "Enter, then " if editing else ""
                    key = key_label(keys, "toggle_scope")
                    recovery = f"{prefix}{key} to include descriptions and units here."
                else:
                    back = "Esc twice" if editing else "Esc"
                    recovery = f"{back}, then {key_label(keys, 'search')} to search descriptions and units."
                write(screen, 3, 0, recovery, width)
        count = f"{self.index + 1 if self.visible else 0} of {len(self.visible)}"
        if self.query or editing:
            count += f" · {len(self.flags)} total"
        if self.query and self.all_fields and self.visible:
            reason = "spelling"
            if self.selected_flag in self.locations:
                option = self.option(browser, self.selected_flag)
                reason = browser.text(option).match_reason(option, self.query)
            count += " · Matches " + reason
        status = f"{self.notice}  {count}" if self.notice else count
        write(screen, height - 3, 0, ellipsize_cells(status, width), width, curses.A_BOLD)
        # Reuse the divider so guidance never reduces list or page capacity.
        if editing:
            scope = "all fields" if self.all_fields else "spelling"
            guidance = f"Filter by {scope}. Printable shortcuts enter text."
        elif not self.recent and not self.query and len(self.flags) > 1:
            moves = [f"{key_label(keys, action)} {direction}" for action, direction in FAVOURITE_MOVES.items()
                     if action in keys]
            guidance = "Move favourite · " + "  ".join(moves) if moves else "━" * width
        elif self.can_save_after_jump(browser, keys):
            accept = reference_label(keys["accept"][0])
            toggle = key_label(keys, "toggle_favourite")
            guidance = f"{accept} to review, then {toggle} to save if Unsaved."
        else:
            guidance = "━" * width
        write(screen, height - 2, 0, guidance, width)
        draw_hints(screen, height - 1, width, self.controls(keys), browser.key_color, help_bindings(keys, editing))
        screen.refresh()


@dataclass
class ChoicePanel:
    """Pause the browser while choosing a value or reviewing an ordered batch."""

    entries: tuple[tuple[str, str], ...]
    flag: str = ""
    index: int = 0
    opened: float = field(default_factory=time.monotonic)

    def proposal(self, browser):
        """Use the same immutable proposal for the preview and final replacement."""
        if browser.marks:
            return GitEdit(browser.marks)
        return GitEdit((self.flag,), self.entries[self.index][0])

    def navigate(self, browser, action):
        """Move within the visible list or remove a mark, closing on the last removal."""
        if action == "mark_option" and browser.marks:
            browser.marks = browser.marks[:self.index] + browser.marks[self.index + 1:]
            self.entries = browser.marked_rows()
        elif action in ("first", "page_up", "last", "page_down"):
            self.index = 0 if action in ("first", "page_up") else len(self.entries) - 1
        elif action in ("up", "down"):
            self.index += 1 if action == "down" else -1
        self.index = max(0, min(len(self.entries) - 1, self.index))


def draw_choices(screen, browser, keys, panel):
    """Draw a bounded list and the exact proposed Git spelling, without exposing the line."""
    height, width = screen.getmaxyx()
    screen.erase()
    if height < 16 or width < 60:
        write(screen, 0, 0, "Resize to 60 columns x 16 rows. Esc goes back.", width - 1)
        screen.refresh()
        return
    width -= 1
    title = "Choose a color mode" if panel.flag == "--color" else "Choose a layout"
    if browser.marks:
        title = "Review marked switches"
    write(screen, 0, 0, "Git log | " + title, width, curses.A_BOLD | browser.section_color)
    write(screen, 1, 0, "━" * width, width)
    for row, (name, meaning) in enumerate(panel.entries):
        prefix = "> " if row == panel.index else "  "
        label = prefix + (name or "(bare)").ljust(18 if browser.marks else 12) + meaning
        write(screen, row + 2, 0, ellipsize_cells(label, width), width,
              curses.A_REVERSE if row == panel.index else 0)
    text, joined = browser.choices.replacement(browser.profile, panel.proposal(browser))
    if panel.flag == "--color":
        hint, _ = browser.choices.relationship(panel.flag)
        if hint:
            write(screen, height - 7, 0, hint, width, curses.A_BOLD)
    write(screen, height - 6, 0, "Insert", width, curses.A_BOLD | browser.section_color)
    for row, line in enumerate(wrap_cells(text, width)):
        write(screen, height - 5 + row, 0, line, width, curses.A_BOLD)
    note = "Continue typing after the colon." if joined else "Cursor moves past the option separator."
    write(screen, height - 3, 0, note, width)
    write(screen, height - 2, 0, "━" * width, width)
    hints = [(key_pair(keys, "up", "down"), "move")]
    if browser.marks:
        hints.append((key_label(keys, "mark_option"), "unmark"))
    hints.extend([(key_label(keys, "accept"), "apply" if browser.marks else "insert"),
                  ("Esc", "back"), ("Ctrl-C", "cancel")])
    draw_hints(screen, height - 1, width, hints, browser.key_color)
    screen.refresh()


def draw(screen, browser: Browser, keys, searching=False, preview=False, scroll=None):
    """Present a complete frame, retaining the current slice on unrelated redraws."""
    capacity, option = draw_frame(screen, browser, keys, searching, preview)
    if not searching:
        draw_action_bar(screen, browser, keys, preview, option)
    if scroll and scroll.target == browser.summary_field and scroll.visible:
        scroll.paint(screen)
    screen.refresh()
    if scroll:
        scroll.select(browser.summary_field, time.monotonic(), browser.prose_query)
    return capacity


def draw_frame(screen, browser: Browser, keys, searching, preview):
    """Return the page capacity and focused row for this draw only."""
    height, width = screen.getmaxyx()
    browser.summary_field = None
    screen.erase()
    if height < 16 or width < 60:
        write(screen, 0, 0, "Resize to at least 60 columns x 16 rows; Esc cancels.", width - 1)
        return 1, None
    if browser.guided and width < 80:
        if not browser.compact_page:
            if browser.focus == "categories" or (not browser.query and len(browser.profile["categories"]) > 1):
                browser.compact_page = "categories"
            else:
                browser.compact_page = "options"
        browser.focus = "categories" if browser.compact_page == "categories" else "options"
        return draw_compact(screen, browser, keys, searching, preview)
    # Remember the narrow reading screen over a wide resize. Wide navigation
    # still determines which pane has focus when the terminal shrinks again.
    if browser.guided:
        if browser.focus == "categories":
            browser.compact_page = "categories"
        elif browser.compact_page != "details" or searching:
            browser.compact_page = "options"
    left = min(26, width // 3)
    budget = width - left - 1
    category = browser.profile["categories"][browser.category]
    options = browser.options()
    level = browser.level
    option = options[browser.selected] if options else None
    view = browser.text(option) if option else None
    note, group = shared_note(browser, options, budget) if view else ("", ())
    fw = option_label_width(category, budget)
    description_width = budget - fw - 4
    label = option_label(option) if option else ""
    detail = []
    clipped_label = False
    if view:
        summary = row_summary(view, group)
        clipped_label = ellipsize_cells(label, fw) != label
        detail.extend(option_guidance(browser, option, keys))
        if ellipsize_cells(summary, description_width) != summary:
            detail.append(summary)
        # A reader may be on the compact pane's introductory summary when the
        # wide list has enough room to display it inline. Keep that phrase in Details.
        if (browser.guided and browser.compact_page == "details" and view.summary not in detail
                and (level == "Simple" or browser.reading_anchor and browser.reading_anchor[0][0] == view.summary)):
            detail.insert(0, view.summary)
        if clipped_label and sum(map(cell_width, label)) > width - 22:
            detail.insert(0, label)
    else:
        detail.append(terminal_prose(category.get("description", "")))
        if browser.profile.get("positional_group"):
            detail.append("Repeated value group: " + browser.profile["positional_group"]["argument"])
    category_title = f"Category {browser.category + 1}/{len(browser.profile['categories'])} | " + category["name"]
    if sum(map(cell_width, category_title)) > width - 1:
        detail.insert(0, category["name"])
    if browser.focus == "categories":
        detail = [category["name"], terminal_prose(category.get("description", "")),
                  terminal_prose(browser.profile["description"])]
    lines = layout_details([line for line in detail if line], width - 1, browser.accent, browser.section_color)
    top = 4 + bool(note)
    # Reserve at least two selectable rows at minimum size.
    available = height - 2 - top
    body_cap = available - 4
    if level == "Expanded":
        body_cap = min(body_cap, max(6, height // 2 - 1))
    if level == "Simple":
        body_cap = min(body_cap, 1)
    elif level == "Detailed":
        body_cap = min(body_cap, 3)
    body = min(len(lines), body_cap)
    header = bool(body or (clipped_label and browser.focus == "options"))
    end = height - 2 - body - header
    slots = end - top
    capacity = (slots + 1) // 2
    first = max(0, min(len(options) - capacity, browser.selected - (capacity - 1) // 2))

    draw_title(screen, browser, keys, preview, width - 1)
    write(screen, 1, 0, ellipsize_cells(category_title, width - 1), width - 1)
    if searching or browser.query or browser.names_only:
        write(screen, 2, 0, browser.filter_label(searching, width - 1),
              width - 1, curses.A_REVERSE if searching else 0)
    count = f"{browser.selected + 1 if options else 0}/{len(options)}"
    for x, pane, span in ((0, "categories", left - 3), (left, "options", budget - len(count) - 1)):
        name = pane.upper() + (" *" if browser.focus == pane else "")
        write(screen, 3, x, name, span, curses.A_BOLD | browser.section_color)
        rule = span - len(name) - 1
        draw_match_rule(screen, 3, x + len(name) + 1, rule, browser, option if pane == "options" else None)
    write(screen, 3, width - len(count) - 1, count, len(count))
    if note:
        write(screen, 4, left, note, budget)
        emphasize_matches(screen, 4, left, note, browser.prose_query)
    start = max(0, browser.category - capacity + 1)
    for index, c in enumerate(browser.profile["categories"][start:start + capacity], start):
        y = top + (index - start) * 2
        selected = index == browser.category
        name = c["name"]
        count = browser.category_count(index, options)
        name_budget = left - 5 - len(count)
        text = ("> " if selected else "  ") + category_label(name, name_budget) + count
        write(screen, y, 0, text, left - 3, (curses.A_BOLD | browser.section_color) if selected else 0)
    for i, item in enumerate(options[first:first + capacity], first):
        y = top + (i - first) * 2
        draw_option_row(screen, browser, item, y, left, budget, fw, i == browser.selected, searching, group)
    if not options:
        write(screen, top, left, "No matches. Clear the filter or change category.", budget)
    offset = browser.position_details(lines, body, (width, height))
    if header:
        counter = f"Lines {offset + 1}–{offset + body}/{len(lines)}" if body < len(lines) else ""
        header_width = width - len(counter) - 2
        page = lines[offset:offset + body]
        heading = category["name"] if browser.focus == "categories" else label or category["name"]
        # Keep conversion units visible when scrolling past their table heading.
        if offset and page and page[0].bitrate:
            heading = "Result (bps)"
        option_heading = option and browser.focus == "options" and heading == label
        heading = ellipsize_cells(heading, header_width - 3)
        write(screen, end, 0, heading + " " + "─" * max(0, header_width - sum(map(cell_width, heading)) - 1),
              header_width, curses.A_BOLD)
        if option_heading and browser.accent:
            write(screen, end, 0, heading, header_width, curses.A_BOLD | browser.accent)
        if option_heading:
            emphasize_matches(screen, end, 0, heading.removesuffix("…"), browser.query, browser.accent)
        if counter:
            write(screen, end, width - 1 - len(counter), counter, len(counter))
        for y, line in enumerate(page, end + 1):
            draw_detail_line(screen, y, line, width - 1, browser.prose_query if browser.focus == "options" and option else "")
    write(screen, height - 2, 0, "━" * (width - 1), width - 1)
    draw_controls(screen, height - 1, width - 1, browser, keys, searching, preview, body < len(lines))
    for y in range(3, end):
        write(screen, y, left - 2, "│", 1)
    return capacity, option if browser.focus == "options" else None


def run_browser(screen, profile, query, keys, preview=False, *, choices=None, recent=False):
    """Run a modal selector; return an option or None without accepting a shell line."""
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    curses.raw()
    screen.keypad(True)
    curses.set_escdelay(escape_delay())
    actions = {NAMED_KEYS.get(key, key): action for action, names in keys.items() for key in names}
    if "\n" in actions:
        actions["\r"] = actions["\n"]
        actions[curses.KEY_ENTER] = actions["\n"]
    browser = Browser(profile, query, guided=os.environ.get("CLI_HELP_NARROW_MENU") == "1",
                      choices=None if preview else choices, recent=recent and not preview and "show_recent" in keys)
    if not preview and ("toggle_favourite" in keys or "show_favourites" in keys):
        browser.load_favourites()
    browser.accent, browser.section_color, browser.key_color = menu_colors()
    scroll = SummaryScroll()
    browser.scroll_summaries = os.environ.get("CLI_HELP_SCROLL_SUMMARIES", "1") == "1"
    search_origin = None
    guide_page = None
    panel = None
    drawn_size = None
    while True:
        # A helper launched through Bash process substitution may not receive
        # the foreground shell's resize signal. Poll the controlling terminal
        # so resizing remains reliable even when SIGWINCH is not delivered.
        size = os.get_terminal_size(0)
        geometry = (size.lines, size.columns)
        if geometry != screen.getmaxyx():
            curses.resizeterm(*geometry)
            drawn_size = None
        if geometry != drawn_size:
            if guide_page is not None:
                editing = panel.origin is not None if panel else search_origin is not None
                guide_page, guide_count = draw_keyboard_help(
                    screen, browser, keys, preview, editing, guide_page, panel)
            elif isinstance(panel, OptionListPanel):
                panel.draw(screen, browser, keys)
            elif panel:
                draw_choices(screen, browser, keys, panel)
            else:
                rows = draw(screen, browser, keys, search_origin is not None, preview, scroll)
            drawn_size = geometry
        if not panel and guide_page is None and scroll.deadline is not None:
            scroll.tick(screen, time.monotonic())
        # Keep polling geometry while waiting for the next animation frame.
        wait = 150
        if not panel and guide_page is None and scroll.deadline is not None:
            wait = min(wait, max(1, math.ceil((scroll.deadline - time.monotonic()) * 1000)))
        screen.timeout(wait)
        try:
            key = screen.get_wch()
        except curses.error:
            # A timeout leaves the frame and its paging capacity valid.
            continue
        drawn_size = None
        if key == curses.KEY_RESIZE:
            continue
        action = actions.get(key)
        if key == "\x03":
            return None
        browser.notice = ""
        if guide_page is not None:
            # Consume all guide input here. In particular, accept never reaches
            # the menu, and a paused summary resumes on the same slice.
            if key == "\x1b" or action in ("cancel", "keyboard_help"):
                guide_page = None
                if not panel and scroll.deadline is not None:
                    scroll.deadline += time.monotonic() - guide_opened
            elif action in ("page_down", "down"):
                guide_page = min(guide_page + 1, guide_count - 1)
            elif action in ("page_up", "up"):
                guide_page = max(guide_page - 1, 0)
            elif action == "detail_page":
                guide_page = (guide_page + 1) % guide_count
            continue
        if panel:
            if (geometry[0] < 16 or geometry[1] < 60) and key != "\x1b":
                continue
            if isinstance(panel, OptionListPanel):
                editing_text = panel.origin is not None and isinstance(key, str) and key.isprintable()
                if action == "keyboard_help" and not editing_text:
                    guide_page, guide_opened = 0, time.monotonic()
                    continue
                if panel.handle(browser, action, key, geometry[0] - 5):
                    continue
            elif key != "\x1b" and action != "cancel":
                if action == "accept":
                    return panel.proposal(browser)
                panel.navigate(browser, action)
                if panel.entries:
                    continue
            if scroll.deadline is not None:
                scroll.deadline += time.monotonic() - panel.opened
            panel = None
            continue
        if search_origin is not None:
            if key in ("\n", "\r", curses.KEY_ENTER):
                if browser.fixed_query and not browser.query:
                    browser.query, browser.fixed_query = browser.fixed_query, ""
                search_origin = None
            elif key == "\x1b":
                # Redraw at the current size using the original reading anchor.
                browser, scroll = search_origin
                search_origin = None
            elif key in ("\x7f", "\b", curses.KEY_BACKSPACE):
                browser.set_query(browser.query[:-1])
            elif key == "\x15":
                browser.set_query("")
            elif isinstance(key, str) and key.isprintable():
                browser.set_query(browser.query + key)
            elif action == "keyboard_help":
                guide_page, guide_opened = 0, time.monotonic()
            continue
        if action == "cancel" or key == "\x1b":
            return None
        if screen.getmaxyx()[0] < 16 or screen.getmaxyx()[1] < 60:
            continue
        if action == "keyboard_help":
            guide_page, guide_opened = 0, time.monotonic()
            continue
        if action == "toggle_summary_scroll":
            browser.scroll_summaries = not browser.scroll_summaries
            continue
        if action == "cycle_detail":
            browser.reading_anchor = None
            browser.level = LEVELS[(LEVELS.index(browser.level) + 1) % len(LEVELS)]
            browser.detail_offset = 0
            continue
        page = browser.compact_page if geometry[1] < 80 else None
        if browser.recent and action == "show_recent":
            try:
                panel = OptionListPanel.open(browser.profile, recent=True)
            except (OSError, ValueError, RuntimeError):
                browser.notice = RECENT_ERROR
            continue
        if not preview and action in ("toggle_favourite", "show_favourites"):
            panel = browser.favourite(action)
            continue
        if action == "jump_exact":
            browser.jump_exact()
            continue
        if action in ("next_match", "previous_match"):
            if page != "details":
                browser.move_match(1 if action == "next_match" else -1)
            continue
        if action == "related_option":
            browser.follow_related(browser.current_option())
            continue
        log_actions = browser.choices and browser.choices.command == LOG
        if action == "mark_option" and log_actions:
            browser.toggle_mark()
            continue
        if (action == "review_marks" and log_actions or
                action == "accept" and browser.marks and browser.focus == "options"):
            if browser.marks:
                panel = ChoicePanel(browser.marked_rows())
            else:
                browser.notice = "No marked switches to review."
            continue
        if action == "choose_value" and log_actions:
            if browser.marks:
                browser.notice = "Unmark switches before choosing a value."
                continue
            if browser.choices.protected_token:
                browser.notice = "Use an empty position for a reviewed value."
                continue
            option = browser.current_option()
            entries = tuple(browser.choices.values(option).items())
            if entries:
                panel = ChoicePanel(entries, flag=option["flag"])
            else:
                browser.notice = "No reviewed values here. Select --pretty or --color."
            continue
        if page:
            if action in ("focus", "previous_category", "next_category", "accept"):
                if action == "accept" and page != "categories":
                    if browser.options():
                        return browser.options()[browser.selected]
                    continue
                if action == "previous_category" or (action == "focus" and page != "categories"):
                    destination = "options" if page == "details" else "categories"
                elif page == "categories":
                    destination = "options"
                else:
                    destination = "details"
                if destination == page:
                    continue
                # A trip back to Options and straight into the same explanation
                # keeps the reading position. Moving the selection resets it.
                if "categories" in (page, destination) or not browser.detail_offset:
                    browser.reading_anchor = None
                    browser.detail_offset = 0
                browser.compact_page = destination
                browser.focus = "categories" if destination == "categories" else "options"
                continue
            if page == "details" and action not in ("detail_up", "detail_down", "detail_page"):
                continue
        move = browser.move_category if browser.focus == "categories" else browser.move_option
        if action in ("up", "down", "page_up", "page_down", "first", "last"):
            move({"up": -1, "down": 1, "page_up": -rows, "page_down": rows, "first": -1000000, "last": 1000000}[action])
        elif action == "previous_category":
            browser.move_category(-1)
        elif action == "next_category":
            browser.move_category(1)
        elif action == "focus":
            browser.focus = "categories" if browser.focus == "options" else "options"
        elif action in ("detail_up", "detail_down", "detail_page"):
            if page and page != "details":
                continue
            browser.reading_anchor = None
            if browser.guided and page is None and browser.focus == "options":
                browser.compact_page = "details"
            if action == "detail_page":
                browser.detail_offset = browser.next_detail_offset
            else:
                browser.detail_offset += 1 if action == "detail_down" else -1
        elif action == "clear_search":
            browser.clear_filter()
        elif action == "toggle_scope":
            browser.toggle_scope()
            browser.notice = "Names only." if browser.names_only else "All fields."
        elif action in ("search", "refine_search"):
            if action == "refine_search" and (not browser.query or browser.fixed_query):
                browser.notice = "Apply one phrase first." if not browser.query else "Two phrases already applied."
                continue
            # Edit a copy before changing focus. Navigation values are immutable,
            # so the read-only profile and prepared option text can stay shared.
            search_origin = browser, scroll
            browser = copy(browser)
            if action == "refine_search":
                browser.fixed_query, browser.query = browser.query, ""
            scroll = SummaryScroll()
            if page:
                browser.compact_page = "options"
                browser.focus = "options"
        elif action == "accept":
            if browser.focus == "categories":
                browser.focus = "options"
            elif browser.options():
                return browser.options()[browser.selected]
