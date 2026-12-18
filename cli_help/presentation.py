"""Read-only option text shared by the browser's list, details and search.

Numerical meaning is supplied exclusively by the shared formatter. These helpers
do not select installed-version variants, format inactive declarations, mutate
profiles, perform I/O or inspect a pending command.
"""

from dataclasses import dataclass
from functools import cached_property
from bash_builtins import focused_topic
from menu_units import PROSE_ALIAS_QUERIES, expanded_rules, prose_aliases, search_alias, unit_index
import re

from value_semantics import ValueContext, ValueSemanticsError, format_value_semantics


@dataclass(frozen=True)
class ValueText:
    """A compact lead, concise rules and original formatter text for search."""

    compact: str = ""
    lines: tuple[str, ...] = ()
    list_hint: str = ""
    notice: str = ""
    searchable_lines: tuple[str, ...] = ()
    nodes: tuple = ()
    aliases: frozenset = frozenset()
    group: tuple = ()

    @cached_property
    def expanded(self):
        """Prepare operational forms only when a selected option needs them."""
        return expanded_rules(self.nodes) if self.nodes else self.lines


@dataclass(frozen=True)
class OptionText:
    """Concise display text with original documentation retained for search."""

    compact: str
    details: tuple[str, ...]
    searchable: str
    list_hint: str = ""
    notice: str = ""
    summary: str = ""
    aliases: frozenset = frozenset()
    group: tuple = ()
    original: str = ""
    numerical: ValueText = ValueText()
    positional: ValueText = ValueText()
    positional_label: str = ""
    argument_rule: str = ""
    source_notes: tuple[str, ...] = ()

    @cached_property
    def prose_units(self):
        """Index explicit operational units on the first unit search in this open menu."""
        return prose_aliases(" ".join(terminal_prose(line) for line in self.original.splitlines()))

    def matches_unit(self, alias):
        """Use the same case-sensitive unit aliases for filtering and explanation."""
        return alias in self.aliases or (alias in PROSE_ALIAS_QUERIES and alias in self.prose_units)

    def match_reason(self, option, query):
        """Explain one selected result without exposing evidence or changing search order.

        Prefer the declaration and recognized units over incidental prose hits.
        Only the selected row needs the distinction between prose and source text.
        """
        needle = query.casefold()
        if needle in option["flag"].casefold():
            return "keyword" if option.get("kind") == "keyword" else "flag"
        if needle in option.get("argument", "").casefold():
            return "argument"
        if self.matches_unit(search_alias(query)):
            return "unit"
        if needle in self.summary.casefold():
            return "summary"
        source_hit = any(needle in note.casefold() for note in self.source_notes)
        for field in ("summary", "detail"):
            for line in option.get(field, "").splitlines():
                if needle not in line.casefold():
                    continue
                if needle in terminal_prose(line).casefold():
                    return "summary" if field == "summary" else "details"
                source_hit = True
        if any(needle in line.casefold() and needle in terminal_prose(line).casefold() for line in self.details):
            return "details"
        for value in (self.numerical, self.positional):
            for line in value.searchable_lines:
                if needle not in line.casefold():
                    continue
                if not line.startswith(("Applies to:", "Subject:")) and needle in terminal_prose(line).casefold():
                    return "details"
                source_hit = True
        # Legacy search joins adjacent fields with spaces, so a phrase can
        # match even when no single field contains the entire query.
        return "source" if source_hit else "across fields"

    @cached_property
    def prose(self):
        """Retain operational examples and release qualifications for the selected option."""
        paragraphs = []
        for line in self.original.splitlines():
            clean = terminal_prose(line)
            if clean:
                paragraphs.extend(_SENTENCE_BREAK.split(clean))
        return tuple(dict.fromkeys(part for part in paragraphs if part.rstrip(".") != self.summary.rstrip(".")))

    @cached_property
    def detailed(self):
        """Show a short example or distinguishing rule, with review warnings first."""
        warning = {"[review]": "Conflicting or incomplete guidance; verify before use.",
                   "[varies]": "Meaning varies by target; see Expanded.",
                   "[unverified]": "Value guidance is unverified."}.get(self.notice)
        sentences = list(self.prose)
        # Keep the short view within the behavior section when the next sentence
        # opens a separate reference section. Expanded retains both sections.
        if (len(sentences) > 1 and sentences[0].startswith("Behavior: ")
                and sentences[1].startswith(("Configuration: ", "Notes: ", "Example: "))):
            sentences = sentences[:1]
        if not sentences:
            sentences = [self.numerical.compact or self.argument_rule]
        return tuple(dict.fromkeys(s for s in (warning, *sentences[:2]) if s))[:2]

    @cached_property
    def expanded(self):
        """Expose complete operational guidance, scoped rules and original examples without citations."""
        lines = []
        if self.notice:
            lines.extend(self.detailed[:1])
        prose = list(self.prose)
        if self.notice == "[review]":
            prose = ["Reported guidance: " + part for part in prose]
        elif prose:
            lines.append(prose.pop(0))
        lines.extend(self.numerical.expanded)
        lines.extend(prose)
        if self.argument_rule:
            lines.append(self.argument_rule)
        if self.positional_label:
            lines.extend((self.positional_label, *self.positional.expanded))
        return tuple(clean for line in lines if (clean := terminal_prose(line)))



# These patterns remove documentation scaffolding, not arbitrary sentences or
# text after a fixed length. Unrecognized prose stays intact so constraints are
# not silently lost when imported help uses an unfamiliar wording.
_METADATA_LINE = re.compile(
    r"^(?:Source|Reference|Evidence|Investigation|Source qualification|"
    r"Reference scope|Numerical source|Shared documentation|Updated|Last updated|Release date|"
    r"Version|Copyright)\s*[:(]", re.I)
_BACKGROUND = re.compile(
    r"^(?:See\b|Refer to\b|For (?:more|further)\b|For example\b|Examples?\s*:|"
    r"Added in\b|Introduced in\b|Since version\b|New in\b|"
    r"Internally\b|Implemented (?:using|with)\b|Implementation (?:details?|notes?)\b|"
    r"(?:Last )?[Uu]pdated (?:on|in)\b|Released on\b|"
    r"Selecting this option\b|The cursor remains\b|Enter and quote\b|Combine with\b|"
    r"Other releases require verification\b)", re.I)
# Both heading forms require this final version component. Checking it first
# avoids scanning ordinary prose for every possible product name.
_RELEASE_END = re.compile(r"\.\d+(?:[a-z]\d*)?(?:\s+\([^)]*\))?(?: reference)?:")
_RELEASE_HEADING = re.compile(
    r"(?:^|(?<=; )|(?<=\. ))(?:[\w./-]+\s+){1,3}v?\d+(?:\.\d+){0,2}" + _RELEASE_END.pattern + r"\s*")
_RELEASE_PREFIX = re.compile(r"^(?:[\w.-]+\s+){0,3}v?\d+(?:\.\d+){1,3}(?:[a-z]\d*)?:\s*")
_VERSION_NOTE = re.compile(r"\s*\((?:added|introduced|since|version)\s+[^)]*\)", re.I)
_REFERENCE_SCOPE = re.compile(r"\bReference scope:.*$", re.I)
_PRODUCT_VERSION = re.compile(r"\s+in [A-Za-z][\w-]* v?\d+(?:\.\d+){1,3}\b")
_QUALIFIED_VERSION = re.compile(r"\s+v?\d+(?:\.\d+){1,3}(?= (?:date grammar|defaults|reference)\b)")
_EARLIER_RELEASES = re.compile(r"Releases before \d+(?:\.\d+)+ have ")
_VERSION_EXAMPLE = re.compile(r"\s+such as \d+[a-z]+(?:\d+[a-z]+)*")
_EXAMPLE_HEADING = re.compile(r"^(?:Examples?|Usage|Output)\s*:", re.I)
_SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


_CITATION = re.compile(r"(?:\s*[(\[]?(?:see(?: also)?|source|reference|documentation|manual)\s*[:=]?\s+https?://\S+|\[([^\]]+)\]\(https?://[^)]+\))", re.I)


def terminal_prose(text):
    """Remove citation scaffolding while retaining documented URL operands and literal examples."""
    line = text.strip()
    if _METADATA_LINE.match(line) or line.startswith(("http://", "https://", "```")):
        return ""
    if line.startswith("Delegated grammar:"):
        line = line.partition(";")[0]
    if "://" not in line:
        return line.strip()
    line = _CITATION.sub(lambda m: m.group(1) or "", line)
    line = re.sub(r"\s*\(https?://[^)]*\)|(?:read|see|consult) (?:the )?(?:guide|manual|docs) at https?://\S+",
                  "", line, flags=re.I)
    return line.strip()


def _strip_annotations(line):
    """Skip substitutions missing mandatory literals, preserving cleanup order."""
    if ":" in line and _RELEASE_END.search(line):
        line = _RELEASE_PREFIX.sub("", line)
        line = _RELEASE_HEADING.sub("", line)
    if "(" in line:
        line = _VERSION_NOTE.sub("", line)
    if ":" in line and "scope:" in line.casefold():
        line = _REFERENCE_SCOPE.sub("", line)
    if "." in line:
        if "in " in line:
            line = _PRODUCT_VERSION.sub("", line)
        if "date grammar" in line or "defaults" in line or "reference" in line:
            line = _QUALIFIED_VERSION.sub("", line)
        if "Releases before " in line:
            line = _EARLIER_RELEASES.sub("Other targets may have ", line)
    if "such as " in line:
        line = _VERSION_EXAMPLE.sub("", line)
    return line


def concise_description(text):
    """Remove recognizable provenance and examples; preserve operational prose.

    Wrapped help paragraphs are joined before sentence deduplication. Decimal
    values, paths, protocol versions and date *formats* are not date metadata.
    Nothing is evaluated, and the supplied source string is never modified.
    """
    paragraphs, current = [], []
    in_code = False
    in_examples = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if _EXAMPLE_HEADING.match(line):
            if current:
                paragraphs.append(" ".join(current))
                current = []
            in_examples = True
            continue
        if not line or _METADATA_LINE.match(line):
            if current:
                paragraphs.append(" ".join(current))
                current = []
            if _METADATA_LINE.match(line):
                in_examples = False
            continue
        if in_examples and re.match(r"^(?:Requires?|Must|Only|Cannot|Allowed|Valid|Range|Default)\b", line):
            in_examples = False
        if in_examples or line.startswith(("$ ", "> ", "https://", "http://")):
            continue
        current.append(_strip_annotations(line))
    if current:
        paragraphs.append(" ".join(current))
    sentences, seen = [], set()
    for paragraph in paragraphs:
        for sentence in _SENTENCE_BREAK.split(paragraph):
            sentence = sentence.strip()
            if sentence.endswith(".."):
                sentence = sentence[:-1]
            if not sentence or _BACKGROUND.match(sentence) or sentence == "Documented option":
                continue
            key = sentence.rstrip(".")
            if key not in seen:
                seen.add(key)
                sentences.append(sentence)
    return tuple(sentences)


def concise_value_lines(lines):
    """Keep value rules from the shared formatter, omitting audit scaffolding.

    Target-dependent alternatives remain separate, with an applicability warning
    and any platform/chip restrictions. Release identifiers stay in search only.
    Required arity is shown once by option_text; optional omission behavior stays.
    """
    result, seen = [], set()
    specials = {}

    def flush_specials():
        """Group identical sentinel meanings only within their value scope."""
        for (magnitude, meaning), syntaxes in specials.items():
            meaning = " ".join(concise_description(meaning))
            result.append(f"{magnitude} ({', '.join(syntaxes)}): {meaning}")
        specials.clear()

    for line in lines:
        if line.startswith(("Value variant ", "Component ")):
            flush_specials()
            # Repeated forms in different variants are not redundant: each set
            # belongs to its own applicability or positional component.
            seen.clear()
        if line.startswith(("Evidence:", "Investigation:", "Reference:", "Source qualification:",
                            "Subject:", "Option absent:", "Operand omitted: not accepted",
                            "Bare-number rule: not applicable")):
            continue
        special = re.fullmatch(r"Special input (.*), magnitude (.*?): (.*)", line)
        if special:
            syntax, magnitude, meaning = special.groups()
            specials.setdefault((magnitude, meaning), []).append(syntax)
            continue
        if line.startswith("Applies to:"):
            restrictions = re.findall(r"(?:platform|chip): [^;.]+", line)
            restrictions = [item for item in restrictions if "not verified" not in item]
            line = "Applicability unconfirmed" + ("; " + "; ".join(restrictions) if restrictions else "") + "."
        if line.startswith("Delegated grammar:"):
            line = line.split(";", 1)[0] + "."
        line = line.removeprefix("Input VALUE; ")
        line = re.sub(r"^(Input (\S+)); accepted tokens '\2'", r"\1", line)
        if line.startswith(("Value", "Component")):
            line = line.replace("; scoped)", ")").replace(" (scoped)", "")
            line = re.sub(r" \((?:source derived|unresolved|synthetic|not documented)\)(?=:)",
                          " (unverified)", line)
        for sentence in concise_description(line):
            if sentence not in seen:
                seen.add(sentence)
                result.append(sentence)
    flush_specials()
    return tuple(result)


def option_label(option):
    """Show the existing literal declaration without changing insertion fields."""
    separator = ("" if option.get("argument_style") == "attached_only" or option["flag"].endswith("=")
                 else "=" if option.get("argument_style") == "equals" else " ")
    label = option["flag"] + (separator + option["argument"] if option.get("argument") else "")
    return label + (" [keyword]" if option.get("kind") == "keyword" else "")


def _shared_value_key(metadata, context):
    """Identify an exact single-reference contract before reusing its validated text."""
    if (not isinstance(metadata, dict) or metadata.keys() != {"schema_version", "variants"}
            or type(metadata["schema_version"]) is not int or metadata["schema_version"] != 1
            or type(context.argument_count) is not int or type(context.value_optional) is not bool):
        return None
    variants = metadata["variants"]
    if not isinstance(variants, list) or len(variants) != 1:
        return None
    variant = variants[0]
    if not isinstance(variant, dict) or variant.keys() != {"ref"} or not isinstance(variant["ref"], str):
        return None
    return variant["ref"], context.argument_count, context.value_optional


def value_text(profile, entry, *, positional=False, shared_values=None):
    """Format optional active metadata safely, retaining all applicability variants.

    A missing optional field preserves legacy presentation. An invalid supplied
    field produces nonfatal guidance without exposing schema diagnostics as value
    instructions. Shared definitions and existing arity are passed unchanged.
    """
    field = "positional_value_semantics" if positional else "value_semantics"
    if field not in entry:
        return ValueText()
    group = profile.get("positional_group", {}) if positional else entry
    context = ValueContext(
        command=tuple(profile["command"]), option="<positional_group>" if positional else entry["flag"],
        pointer="/" + field,
        argument_count=group.get("argument_count", 1) if group.get("argument") else 0,
        value_optional=group.get("argument_optional", False),
    )
    # The caller owns this mapping for one unchanged profile during construction.
    key = _shared_value_key(entry[field], context) if shared_values is not None and not positional else None
    if key is not None and key in shared_values:
        return shared_values[key]
    nodes = []
    try:
        lines = format_value_semantics(entry[field], context=context,
                                       definitions=profile.get("value_definitions"), presentation=True, resolved=nodes)
    except (ValueSemanticsError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        return ValueText("Value guidance unavailable; review needed.", (
            "Value guidance unavailable; units have not been inferred.",
        ), notice="[review]")
    # Multiple scopes stay explicit even when the first explanation is clipped.
    compact = lines[0]
    list_hint = ""
    if compact.startswith(("Value:", "Value (")):
        heading, _, body = compact.partition(": ")
        qualifier = heading.removeprefix("Value").strip()
        # Remove only predictable presentation labels, retaining the bare-number
        # rule, every qualification and the complete unshortened meaning.
        body = "bare: " + body[len("bare numbers: "):] if body.startswith("bare numbers: ") else body
        compact = (qualifier + " " if qualifier else "") + body
        # Only value interpretation adds information worth a second list phrase.
        # Keep its entire qualification and meaning; the renderer may omit the
        # hint when it cannot fit, but must never truncate it into a partial rule.
        if body.startswith(("bare: ", "ordinary bare numbers not accepted")):
            list_hint = compact
    notice = "[unverified]" if ("not verified" in compact or any(
        line.startswith("Evidence: ") and line != "Evidence: verified." for line in lines)) else ""
    if any(line.startswith("Value variant 2") for line in lines):
        compact = "Value varies by applicability; see details."
        lines = ("Value varies by applicability; all documented alternatives follow. No target match is assumed.",) + lines
        list_hint, notice = "", "[varies]"
    aliases, group = unit_index(nodes)
    result = ValueText(compact, concise_value_lines(lines), list_hint, notice, tuple(lines), tuple(nodes), aliases, group)
    if key is not None:
        shared_values[key] = result
    return result


def _source_notes(profile, option):
    """Retain associated review evidence for search without activating alternatives."""
    document = profile.get("documentation")
    if not isinstance(document, dict):
        return (), False
    selected = []
    needs_review = False
    identity = option["flag"].rstrip("=")
    owners = document.get("semantic_sources", {})
    if isinstance(owners, dict):
        for key, label in ((identity, "Numerical source"), ("<positional_group>", "Repeated-value source")):
            if isinstance(owners.get(key), str):
                selected.append(label + ": " + owners[key])
    diagnostics = document.get("diagnostics")
    for note in diagnostics if isinstance(diagnostics, list) else ():
        if not isinstance(note, dict) or not isinstance(note.get("message"), str):
            continue
        at = str(note.get("option", "")).rstrip("=")
        if at in {identity, "<positional_group>"}:
            needs_review = True
            source = note.get("source") if isinstance(note.get("source"), str) else "unspecified source"
            selected.append(f"Source review ({source}): " + note["message"])
    alternatives = document.get("alternatives")
    for item in alternatives if isinstance(alternatives, list) else ():
        if not isinstance(item, dict):
            continue
        if str(item.get("option", "")).rstrip("=") in {identity, "<positional_group>"}:
            needs_review = True
            source = item.get("source") if isinstance(item.get("source"), str) else "an unspecified source"
            selected.append("Unselected numerical declaration from " + source
                            + "; retained for review, not applied as value guidance.")
    return tuple(selected), needs_review


def description_blocks(summary: str | tuple[str, ...], detail: str):
    """Join wrapped details with a raw summary or its already cleaned sentences."""
    summary = " ".join(concise_description(summary) if isinstance(summary, str) else summary)
    detail = " ".join(concise_description(detail))
    if summary and detail.startswith(summary) and (
            len(detail) == len(summary) or detail[len(summary)] in " .;:,!?"):
        return concise_description(detail)
    return concise_description(summary + "\n\n" + detail)


def option_text(profile, category, option, *, positional=None, shared_values=None):
    """Build concise details without changing stored evidence or legacy search."""
    numerical = value_text(profile, option, shared_values=shared_values)
    positional = value_text(profile, profile, positional=True) if positional is None else positional
    notes, needs_review = _source_notes(profile, option)
    lines = list(numerical.lines)
    if needs_review:
        lines.insert(0, "Conflicting or incomplete value guidance; verify before use.")
    # Review warnings precede ordinary prose even if active metadata is absent.
    lines.append("Option: " + option_label(option))
    summary_sentences = concise_description(option["summary"])
    description = description_blocks(summary_sentences, option.get("detail", ""))
    # A grammar copied verbatim into both metadata and prose is shown once.
    value_clauses = {clause.rstrip(".") for line in numerical.lines
                     for clause in line.split("; ")}
    for sentence in description:
        key = sentence.rstrip(".")
        if key not in value_clauses:
            lines.append(sentence)
    argument_rule = ""
    if option.get("argument"):
        label = "Optional argument: " if option.get("argument_optional") else "Argument required: "
        if option.get("argument_style") == "attached_only":
            label = "Optional attached argument: " if option.get("argument_optional") else "Attached argument required: "
        argument_rule = label.rstrip(": ") + "."
        lines.append(argument_rule)
    # Raw text and formatter evidence remain searchable for compatibility.
    legacy = option["flag"] + " " + option["summary"] + " " + option.get("detail", "")
    searchable = [legacy, option.get("argument", ""), *notes, *numerical.searchable_lines, *lines]
    repeated = ""
    if profile.get("positional_group"):
        group = profile["positional_group"]
        repeated = "Repeated value group (command-wide): " + group["argument"] + "."
        group_lines = (repeated, *positional.lines)
        lines.extend(group_lines)
        searchable.extend(group_lines)
        searchable.extend(positional.searchable_lines)
    compact = numerical.compact
    list_hint, notice = numerical.list_hint, numerical.notice
    if needs_review:
        compact = "Source review needed; " + (compact or "see details.")
        list_hint, notice = "", "[review]"
    summary = summary_sentences[0] if summary_sentences else ""
    source = option.get("detail", "")
    summary = terminal_prose(summary)
    if not summary:
        summary = next((text for line in source.splitlines() if (text := terminal_prose(line))), "")
        summary = summary or option.get("argument") or "Description unavailable"
    aliases = numerical.aliases | positional.aliases
    original = option["summary"] + "\n" + source
    if len(profile["command"]) == 2 and profile["command"][0] == "builtin":
        original = focused_topic(profile["command"][1], option_label(option), source) or original
    return OptionText(compact, tuple(lines), " ".join(searchable).casefold(), list_hint, notice, summary,
                      aliases, numerical.group if not notice else (), original, numerical, positional,
                      repeated, argument_rule, notes)
