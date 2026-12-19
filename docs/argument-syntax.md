# Explicit value forms and short-option bundles

[Documentation index](README.md) · [Profile schema](profiles-and-drivers.md) ·
[Invocation boundaries](invocation-and-structured-arguments.md)

Argument syntax is declared per profile option. It does not evaluate a shell,
validate an entire command, or change any fixed documentation request. Selecting
an option edits the pending buffer; values and operands are never dispatched.

## Protecting existing words

An active word that decodes to `--` is protected when any token follows,
including an empty quoted word. Quotes, escapes and tabs do not bypass the
check. A trailing `--` with only whitespace after it remains editable on the
token. After the separator, a completed delimiter ends option insertion.
A preceding option can instead consume `--` as its required value where
the grammar permits it, as in `git commit --message -- --a`.

When a bare name requires separate values and another word follows, the
browser conservatively protects the first word even for an incomplete group,
an empty string or a word beginning with a dash. It does not validate the
value. Only an ordinary row with the same name and required count can retain
that form. Acceptance keeps the exact token and moves past one separator.
A stored trailing `=` on a legacy row stays omitted in this case.

Ownership comes from profile and route declarations, including FFmpeg
stream-qualified and file-loaded names with a known base. Optional values,
equals-only and attached-only forms do not claim the next word. Existing
bundle and attached-payload restrictions still apply. A partial name such as FFmpeg’s `-c:` stays editable. A required option at
the end of the line with no separate value can still be replaced.
The Git chooser and marks also retain their own eligibility checks.

## Value forms

An option with one required or optional value can set `argument_style`:

| Value | Accepted spellings | Selection |
| --- | --- | --- |
| `separate` | `-n VALUE` or `--name VALUE` | Flag and a separator |
| `equals` | `--name=VALUE` or `-n=VALUE` | Flag followed by `=` |
| `attached` | `-nVALUE` and `-n VALUE` | Flag and a separator |
| `attached_only` | `-nVALUE`, including `-o'quoted directory'` | Flag with no following separator; type the value immediately |

The explicit styles require a flag, a nonempty display-only `argument`, and
`argument_count` of one. A flag ending in `=` requires style `equals` when a
style is specified. Styles cannot be combined with the legacy `attached` field.
Literal names can contain dotted segments, as in Go’s `-test.run` and Bun’s
`--tls-min-v1.2`. An attached-only literal can end in a colon. Selecting
`-t:` leaves the cursor immediately after the colon for the MSBuild target.
Omission retains the old grammar: separate and equals values, plus joined values
when `attached: true` is declared. Existing JSON does not acquire bundle support.
Explicit syntax profiles reject duplicate canonical names such as separate
`--name` and `--name=` definitions, which would otherwise hide each other's arity.

`argument_optional` describes whether the entire value can be omitted. It is
independent of optional components inside a required value, such as `HOST[:PORT]`.
A required value is not made optional by brackets inside its placeholder.
Explicit required values must be complete before another option is selected.
Separate negative numeric values are accepted; dash-leading nonnumeric values
must use a permitted attached form. Empty required attached values are rejected.
Optional values retain conservative behavior and do not consume arbitrary
following words. The separately documented `optional_value_kind` count grammar
remains unchanged.
An optional attached-only or equals-only value can be omitted with the bare
flag; when a value is present, it must use the declared attached form.

The [Git value chooser](usage.md#git-option-controls) requires the bundled
`git log` declaration for `--pretty` (FORMAT) or `--color` (WHEN) with one
optional equals-style argument. [git_choices.py](../cli_help/git_choices.py)
lists the bare forms, reviewed names and editable format prefixes.
Ordinary Enter still inserts `--pretty=` or `--color=`. The multi-selection review emits separate switch tokens in
mark order. Neither feature changes JSON value forms or short-option bundles.

## Bundles

`bundle: true` opts a single-character short flag into bundle recognition.
Every member must be declared. Boolean members can repeat; a required-value
member ends the bundle and consumes either the remaining payload or a following
value only when its own metadata permits that form. Optional-value members,
multi-value members, keywords, long names, and equals-only members cannot opt in.

For example, boolean `-a` and `-b`, plus required `-n` with style `attached`,
can represent `-abn5` or `-abn 5`. Style `separate` permits only the latter.
Style `attached_only` requires a remaining payload. An exact declared `-ab`
name takes precedence over splitting `-a` and `-b`. If two remaining declared
interpretations are possible, the token is rejected with `ambiguous_short_token`.
Unknown members and unknown completed options in an explicit-form/bundle profile
are rejected rather than assigned guessed arity.
Known value-taking members with missing attached payloads report
`option_value_required`; a value using a disallowed spelling reports
`unsupported_value_form`. Neither error reproduces the payload.

The bundled OpenSSH profile opts in only `-4`, `-6`, `-C`, `-q`, `-v`, and `-p`.
This permits `ssh -vCp22 -i` before the destination, including repeated `-v`.
It retains the destination and child-command boundary. The
[OpenSSH reference](https://man.openbsd.org/ssh.1) and captured manual establish
these flags; no SSH session is launched by the browser or its tests.

An existing bundle or attached payload is protected as a complete token. Help
cannot replace it from a cursor inside the payload, nor edit across positional,
`--`, or child-command boundaries. Literal quotes, whitespace, Unicode, suffixes,
and character cursor offsets outside the selected option remain preserved.

## 7-Zip extraction switches

The static `7z x` and `7zz x` profiles use `switch_syntax: "7zip"`. The editor
matches the longest declared switch name without regard to ASCII case. For
example, `-mmt2` selects the decoder thread property and leaves the number
attached. In `-o=dir`, the equals sign is part of the directory name. Selecting
`-o` or `-t` leaves the cursor directly after the switch, ready for its value.
Existing payloads such as `-o'café dir'` and `-tzip` are protected. Selecting
`--` allows a following archive or member name to begin with a dash or an
at-sign. [7-Zip extraction inventory and release qualifications](7zip-extraction-manual-coverage.md)

With the supplied drivers, `--explain` reports these extraction paths as
`profile_only`. Fixed discovery probes use `7z -h` and `7zz -h`. The browser
gets extraction rows from the profiles, and generic discovery skips
brace-attached declarations. [Versioned root-help captures](../tests/fixtures/7zip-extraction/root-help.json)

General short bundles, GCC comma-joined passthrough, placeholder stream selectors,
arbitrary expressions, and general shell parsing remain excluded. Declaring one
program's forms does not enable them for other programs or parent-driver options.
