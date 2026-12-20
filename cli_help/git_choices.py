"""Reviewed Git menu actions for bundled profiles. Never retain operand text."""

from dataclasses import dataclass

from arguments import option_tokens, required_separate_count
from errors import HelpError


WORKTREES = ("git", "worktree", "list")
LOG = ("git", "log")
# Stable literal forms in the reviewed git-log manuals. The empty value
# denotes bare --pretty, distinct from the normal direct insertion --pretty=.
PRETTY = {
    "": "Use the default medium layout",
    "oneline": "Commit ID and subject",
    "short": "Author and subject",
    "medium": "Author, date and message",
    "full": "Author, committer and message",
    "fuller": "Both identities and both dates",
    "format:": "Continue a custom format at the prompt",
    "tformat:": "Custom format with a record terminator",
}
COLOR = {
    "": "Force color even when redirected",
    "auto": "Use color on a terminal",
    "always": "Force color even when redirected",
    "never": "Suppress color",
}
COLOR_SWITCHES = {"--no-color", "--color", *("--color=" + mode for mode in COLOR if mode)}
MAILMAP_OPPOSITES = {
    "--mailmap": "--no-mailmap", "--use-mailmap": "--no-use-mailmap",
    "--no-mailmap": "--mailmap", "--no-use-mailmap": "--use-mailmap",
}
REVIEWED_VALUES = {"--pretty": ("FORMAT", PRETTY), "--color": ("WHEN", COLOR)}

# Only reviewed, operand-free effects can participate in a batch. Keep
# aliases literal in the preview but compare their common effect for duplicates.
MARKABLE = frozenset(("--oneline", "--graph", "--all", "--first-parent", "--no-merges",
                       "--reverse", "--mailmap", "--use-mailmap"))
ALIASES = {"--use-mailmap": "--mailmap", "-g": "--walk-reflogs"}
CONFLICTS = (
    ("--reverse", "--graph"), ("--reverse", "--walk-reflogs"),
    ("--graph", "--no-walk"), ("--merges", "--no-merges"),
    ("--mailmap", "--no-mailmap"), ("--mailmap", "--no-use-mailmap"),
    ("--oneline", "--pretty"), ("--oneline", "--format"),
)


@dataclass(frozen=True)
class GitEdit:
    """A menu proposal. Only checked literal spellings may cross into the buffer."""

    flags: tuple[str, ...]
    value: str | None = None


@dataclass(frozen=True)
class GitChoices:
    """Option spellings on either side of the editable token, excluding its value."""

    command: tuple[str, ...]
    before: tuple[str, ...]
    after: tuple[str, ...]
    uncertain: bool
    protected_token: bool
    later_color: str = ""

    def check_marks(self, rows, flags):
        """Reject a whole batch on ambiguous boundaries, repeats or conflicting effects."""
        if self.command != LOG or not flags:
            raise HelpError("Mark at least one reviewed git log switch.")
        if self.uncertain or self.protected_token:
            raise HelpError("Check argument boundaries or use an empty position.")
        existing = self.before + self.after
        seen = set()
        for flag in flags:
            row = rows.get(flag)
            if flag not in MARKABLE or not row or row.get("argument") or row.get("kind", "flag") != "flag":
                raise HelpError("Only reviewed switches without values can be marked.")
            effect = ALIASES.get(flag, flag)
            if effect in seen:
                raise HelpError("This switch or an alias is already marked.")
            seen.add(effect)
        for flag in existing:
            effect = ALIASES.get(flag, flag)
            if effect in seen:
                raise HelpError("This switch or an alias is already on the line.")
            seen.add(effect)
        for first, second in CONFLICTS:
            if first in seen and second in seen:
                raise HelpError(f"Cannot combine {first} with {second}.")
        if any(flag not in MARKABLE for flag in existing):
            raise HelpError("Other switches on the line need individual review.")

    def values(self, option):
        """Match the exact optional argument declaration before offering literal values."""
        if self.command != LOG or self.protected_token or not option:
            return {}
        reviewed = REVIEWED_VALUES.get(option["flag"])
        if (reviewed and option.get("kind", "flag") == "flag" and option.get("argument") == reviewed[0]
                and option.get("argument_optional") is True and option.get("argument_count", 1) == 1
                and option.get("argument_style") == "equals"):
            return reviewed[1]
        return {}

    def replacement(self, profile, edit):
        """Check the proposal against the active rows and return text and cursor attachment."""
        if tuple(profile["command"]) != self.command or "discovery" in profile:
            raise HelpError("The active profile does not support this edit.")
        rows = {row["flag"]: row for category in profile["categories"] for row in category["options"]}
        if edit.value is None:
            self.check_marks(rows, edit.flags)
            return " ".join(edit.flags), False
        if len(edit.flags) == 1 and edit.value in self.values(rows.get(edit.flags[0])):
            text = edit.flags[0] + ("=" + edit.value if edit.value else "")
            return text, edit.value in ("format:", "tformat:")
        raise HelpError("Choose a reviewed value for this option.")

    def mailmap_relationship(self, flag):
        """Link the opposing spelling, using line order only for unambiguous option positions."""
        counterpart = MAILMAP_OPPOSITES[flag]
        if not self.uncertain and not self.protected_token:
            later = next((word for word in reversed(self.after) if word in MAILMAP_OPPOSITES), None)
            earlier = next((word for word in reversed(self.before) if word in MAILMAP_OPPOSITES), None)
            # A later synonym restores the selected effect even if an opposite intervenes.
            last = later or earlier
            if last and last.startswith("--no-") == counterpart.startswith("--no-"):
                if later:
                    return f"Later {later} takes precedence.", later
                return f"Overrides earlier {earlier}.", earlier
        names = "recorded" if counterpart.startswith("--no-") else "canonical"
        return f"Use {counterpart} for {names} names.", counterpart

    def relationship(self, flag):
        """Describe the effect of inserting this flag here and name its related row."""
        existing = self.before + self.after
        if self.command == WORKTREES:
            if flag == "-z":
                modes = [f for f in existing if f in ("--porcelain", "--no-porcelain")]
                if self.uncertain:
                    state = "check the other arguments"
                elif modes and modes[-1] == "--porcelain":
                    state = "present"
                elif modes:
                    state = "disabled by --no-porcelain"
                else:
                    state = "missing"
                return f"Requires --porcelain ({state}).", "--porcelain"
            if flag == "--porcelain":
                later = [f for f in self.after if f in ("--porcelain", "--no-porcelain")]
                if later and later[-1] == "--no-porcelain":
                    return "Check later --no-porcelain before using -z.", "-z"
                return "Related -z uses NUL between fields.", "-z"
        if self.command == LOG:
            if flag in MAILMAP_OPPOSITES:
                return self.mailmap_relationship(flag)
            # Report active modes in command order. Unknown words can hide a
            # reset or an operand, so limit uncertain cases to general guidance.
            if self.uncertain:
                existing = ()
            if (flag in ("--color", "--no-color") and self.later_color
                    and not self.uncertain and not self.protected_token):
                target = self.later_color.partition("=")[0]
                return f"Later {self.later_color} takes precedence.", target if target != flag else ""
            walk = [f for f in existing if f in ("--no-walk", "--do-walk")]
            later = [f for f in self.after if f in ("--no-walk", "--do-walk")]
            if flag in ("--reverse", "-g", "--walk-reflogs"):
                others = ("-g", "--walk-reflogs", "--graph") if flag == "--reverse" else ("--reverse",)
                hit = next((other for other in others if other in existing), None)
                message = "Conflicts with " + (hit or " / ".join(others))
                return message + (" (present)." if hit else "."), hit or others[0]
            if flag == "--graph":
                if "--reverse" in existing:
                    return "Conflicts with --reverse (present).", "--reverse"
                if walk and walk[-1] == "--no-walk":
                    return "Conflicts with --no-walk (present).", "--no-walk"
                return "Conflicts with --no-walk or --reverse.", "--no-walk"
            if flag == "--do-walk":
                if not self.uncertain and later and later[-1] == "--no-walk":
                    return "Check later --no-walk before overriding.", "--no-walk"
                if walk and walk[-1] == "--no-walk":
                    return "Overrides --no-walk (present earlier).", "--no-walk"
                return "Overrides an earlier --no-walk.", "--no-walk"
            if flag == "--no-walk":
                if not self.uncertain and later and later[-1] == "--do-walk":
                    return "Overridden by --do-walk (present later).", "--do-walk"
                if "--graph" in existing:
                    return "Conflicts with --graph (present).", "--graph"
                return "A later --do-walk overrides this choice.", "--do-walk"
            if flag == "--pretty":
                return "Related --format= requires an attached layout.", "--format="
            if flag == "--format=":
                return "Related --pretty can omit the layout.", "--pretty"
        return "", ""


def _switches(words, options):
    """Read declared Git options until --, skipping their operands and flagging ambiguity."""
    flags = []
    color = ""
    remaining = 0
    for word in words:
        if remaining:
            remaining -= 1
            continue
        if word == "--":
            break
        if not word.startswith("-"):
            continue
        # A documented reset can affect -z without having an insertable row.
        if word == "--no-porcelain" and "--porcelain" in options:
            flags.append(word)
            continue
        try:
            parsed = option_tokens(word, options)
        except HelpError:
            return tuple(flags), True, ""
        if not parsed:
            return tuple(flags), True, ""
        for name, option, attached in parsed:
            if attached and not option.get("argument"):
                return tuple(flags), True, ""
            # Keep only reviewed literal modes. Never echo an arbitrary payload.
            if name in ("--color", "--no-color"):
                color = word if word in COLOR_SWITCHES else ""
            flags.append(name)
            if option.get("argument") and not option.get("argument_optional"):
                remaining = option.get("argument_count", 1) - int(attached)
    return tuple(flags), bool(remaining), color


def reviewed_choices(profile, before, after, query=""):
    """Scope assistance to the two reviewed paths and known option spellings."""
    command = tuple(profile["command"])
    if command not in (WORKTREES, LOG) or "discovery" in profile:
        return None
    options = {row["flag"].rstrip("="): row for category in profile["categories"] for row in category["options"]}
    left, left_unknown, _ = _switches(before, options)
    right, right_unknown, later_color = _switches(after, options)
    # Replacing a value-taking flag could orphan its following operand.
    protected = query == "--" or bool(required_separate_count(options.get(query, {})))
    return GitChoices(command, left, right, left_unknown or right_unknown, protected, later_color)
