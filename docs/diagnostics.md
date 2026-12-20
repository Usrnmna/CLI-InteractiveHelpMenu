# Passive diagnostics and troubleshooting

[Project overview](../README.md) · [Documentation index](README.md) ·
[Discovery and execution boundaries](discovery-and-safety.md)

Commands in this guide run from the repository root. `--doctor` and `--explain` emit JSON by
default. Use `--format text` for a readable summary or `--format json` for the
same structured report as the default. They do not invoke target programs, run documentation probes, write caches
or bytecode, change bindings, open a terminal browser, or edit pending input.
Filesystem configuration and existing cache envelopes are inspected read-only.
Executable availability does not establish executable versions or live operation.

For a redacted summary of local storage settings in the development checkout,
use `python3 -B cli_help/main.py --privacy-status`. This JSON-only mode skips
profiles, probes and private files. See [private list controls](usage.md#inspect-or-clear-saved-options)
for separate commands that intentionally disclose identities or erase entries.

## Readable reports

```bash
python3 cli_help/main.py --doctor --format text
CLI_HELP_DISCOVERY=off CLI_HELP_LINE='git log --pretty' CLI_HELP_POINT=16 \
  python3 cli_help/main.py --explain --format text
```

With the bundled configuration, the second command prints the following
summary. The checkout path is shortened here.

```text
Explain  ready  (context_valid)
Passive check. No command was run or edited.
Command  git log
Profile  bundled  /.../profiles/git-log.json
Route  built in
Discovery  off
Cache  disabled
The cursor position is valid for the available documentation.
```

For a rejected position, try `CLI_HELP_LINE='git log -- --all'` with the same
point. The `end_of_options` message suggests moving before `--`. If a setting
such as `CLI_HELP_ESCAPE_DELAY` is invalid, check the named setting with
`--doctor` before retrying. Optional tools and a missing interactive terminal
are listed separately from required dependencies. Cache age and identity
warnings describe existing evidence. Any suggested active lookup is a separate
operation that may invoke a program.

Text omits probe arguments and manual aliases. Control characters in displayed
paths are escaped. Review local paths and command names before sharing either
format. Use JSON for automation. Both formats return 1 for `attention_required`
from doctor or `rejected` from explain, 0 for other reported statuses, and 2
for invalid CLI arguments. [Collection inspection](collection-recovery.md#preview-collection-precedence)
also accepts `--format text` and has its own exit rules.

## Runtime and configuration inspection

```bash
python3 cli_help/main.py --doctor
```

For the [Linux Zsh adapter](installation.md#linux-zsh), use `--doctor --shell zsh`
to check `zsh` on PATH and `--explain --shell zsh` for the ZLE context rules.
Both accept `--format text`. These checks cannot establish the installed Zsh
version, active keymap, widget registration or terminal behavior. A
`bash_builtin_in_zsh` rejection means the name would use Bash help. Use an
explicit executable path if the external tool is intended. Diagnostics never
open or change the favourites or [recent options](usage.md#recent-options) files.

The default report identifies Python, Linux, UTF-8, curses, Bash, stty, and optional man
availability. Bash 4.4 or newer remains required; its version is not established
by this passive check. Terminal availability is informational, so redirected
diagnostic output remains supported. The selected profile, driver, key, and cache
locations are reported with configuration validity and discovery settings.
Other environment values and configuration file contents are omitted.
If the configured interpreter cannot start, the native launcher reports the
runtime role and operating-system error without echoing `CLI_HELP_PYTHON`.
The Bash adapter reports `interpreter_unavailable`, preserves pending input, and
directs inspection of `CLI_HELP_PYTHON` and `PATH` without reproducing their values.
These startup failures precede report generation. Both formats require a usable
interpreter.
`configuration.escape_delay_ms` reports the validated curses key-sequence delay;
invalid values produce `invalid_escape_delay` without reproducing the value.
The UTF-8 check examines the shell locale rather than Python UTF-8 mode. An ASCII
`C` locale remains incompatible even when Python's preferred encoding is UTF-8.
Unexpandable configuration home paths produce an attention/rejection report
instead of a traceback; selected paths can remain unexpanded in that report.

The supplied driver collection remains explicitly enabled:

```bash
export CLI_HELP_DRIVERS="$PWD/config/drivers.example"
python3 cli_help/main.py --doctor
```

No driver collection is automatically enabled or combined by diagnostic modes.
`configuration.driver_selection` reports `source` (`built_in` or
`CLI_HELP_DRIVERS`), the selected `directory`, the supplied directory's
availability, and `supplied_selected`. The latter is true only when that exact
directory is selected, including a symbolic-link spelling of it. Copies in a
combined custom collection remain custom selections; content is not used to
infer activation. Composition remains `built_in_then_one_directory`.
See [manual driver composition](profiles-and-drivers.md#activation-and-manual-composition)
for precedence, conflict rules, and preserving local changes.

## Explain a command context

In the development checkout, `--explain --request-fd 3` accepts the same
[bounded request](runtime-architecture.md#1-one-alt-h-request) as the updated
widgets. This Bash example uses a synthetic buffer and a character offset.

```bash
(
  unset CLI_HELP_LINE CLI_HELP_POINT
  sample="rsync 'example operand' --ar"
  builtin printf '%s\0%s\0' "${#sample}" "$sample" |
    python3 -B cli_help/main.py --explain --request-fd 3 3<&0 </dev/null
)
```

Direct calls without `--request-fd` retain `CLI_HELP_LINE` and `CLI_HELP_POINT`
for compatibility. Use synthetic examples only. Even though reports omit
operand values, environment input can be visible to other processes with
access to that environment. Never supply both transports.

The report includes the resolved documentation path, static-profile provenance
when available, discovery policy, relevant cache status, and a stable reason code.
`driver_selection` uses the same activation fields as `--doctor`. The `route`
object identifies `configured`, `built_in`, `generic`, `module_adapter`,
`profile_only`, or `unconfigured` provenance, its documentation selectors and driver positional
boundaries. `profile_only` permits an explicit static profile without inventing
an automatic discovery request. Its help array is empty and its manual is null;
when caching is enabled, cache status is `not_applicable` for that path.
An intermediate driver path with neither a profile nor its own help route is
`unconfigured`; recognizing the path does not establish usable documentation.
Configured routes include their JSON `file`; retained built-in
routes remain labelled built-in even when another route in that program is
overlaid. `global_options` identifies the overlay file and whether its global
arity is combined with built-in declarations. Static-profile provenance remains
separate: the selected profile can avoid discovery while the route still defines
context boundaries. Reports describe metadata, not live executable behavior.
Only recognized documentation selectors and resolved route words are retained
in `help_arguments`. Other fixed configured operands are shown as `<redacted>`;
`help_arguments_redacted` indicates substitution. Custom manual aliases are
also redacted unless they match the canonical executable or command-path manual,
with `manual_redacted` reporting that substitution. Redaction affects reports
only. Discovery retains its configured fixed requests and execution policy.
Configuration locations remain visible and require review before sharing.

Root pytest reports its mandatory `--help --noconftest` request and
`help_override: pytest_no_conftest`, including when a driver supplies another
declaration. Yarn run reports `help_arguments_pending_identity: true` because
its effective request depends on the existing active version check. Passive
inspection never performs that check.
The actual resolver and argument-position validator perform the inspection.
No alias, shell function, substitution, or pending option value is evaluated.

| Status | Meaning |
| --- | --- |
| `ready` | Available metadata permits the editable position; no insertion or execution occurred |
| `needs_discovery` | Fresh help, a static profile, or active executable-identity evidence is required |
| `metadata_unverified` | A cached candidate permits argument inspection, but its required identity request was not run |
| `rejected` | Configuration, syntax, cursor position, or an argument boundary prevents the context |

`ready` does not prove a complete command is valid. It can describe an ordinary
static profile without an installed executable. Cache inspection does not make
generated documentation authoritative. Module and vendor/version cache candidates
remain unverified until their normal active identity checks run.

A `ready` report with `option_value_protected` means browsing is available
but the final choice must preserve the option and its separate value. A
`rejected` report with `active_delimiter` stops before lookup, so command
and cache fields may be absent. Compare the two positions without opening
a browser or submitting either sample line.

```bash
CLI_HELP_LINE='rsync -- --delete' CLI_HELP_POINT=8 python3 -B cli_help/main.py --explain --format text
CLI_HELP_LINE='git log -n 10 HEAD' CLI_HELP_POINT=10 python3 -B cli_help/main.py --explain --shell zsh --format text
```

The first command returns status 1 and the second returns 0. Omit
`--format text` for the same reason codes in JSON.

Passive cache inspection reports age, TTL, source-warning count, and fixed warning
codes such as `source_timeout`, `source_unparsed`, and `manual_unavailable` without
printing cached descriptions or arbitrary probe output. Identity-dependent
lookups inspect at most 128 cache envelopes. `inspection_limited` indicates that
additional entries may exist; absence from that bounded inspection is not proof
that no matching entry exists.
Cache readers reject symbolic links and special files, including FIFOs. The
byte limit applies to actual reads as well as initial size metadata, so a growing
entry cannot cause an unbounded read. Rejected entries are treated as misses.

## Rejection codes and recovery

| Code | Interpretation and next step |
| --- | --- |
| `unsupported_option` | A global or parent option has unknown arity; inspect the driver declarations |
| `option_value_required` | Complete the preceding required argument; use an attached form for ambiguous dash-leading parent values |
| `unsupported_subcommand` | Add an explicit supported route or static profile |
| `cursor_in_operand`, `cursor_in_value` | Move to an empty argument or editable option name |
| `active_delimiter` | Move between two spaces before `--` to insert an option without replacing the delimiter |
| `option_value_protected` | Keep the same spelling or edit the option and its required values manually. A refused edit returns no replacement. |
| `end_of_options`, `child_argument_boundary` | Move before the delimiter or child-command region |
| `incomplete_quote`, `incomplete_escape` | Complete the literal shell word |
| `unsupported_shell_syntax` | Use a supported single simple command |
| `invalid_cursor` | Supply a valid character offset within the buffer |
| `invalid_executable` | Supply a literal executable name; malformed option-looking tokens are omitted before resolved metadata is reported |
| `discovery_required` | Obtain documentation through an explicit active lookup or a reviewed static profile |
| `identity_verification_required` | Normal auto discovery must verify module or executable identity |
| `discovery_disabled` | Supply an ordinary static profile or explicitly select another discovery mode |
| `configuration_invalid`, `inspection_failed` | Inspect selected files, permissions, and documented configuration constraints |

Unsupported tokens and their attached values are omitted from normal errors.
For example, an unrecognized `--token=...` global option reports unknown arity
without reproducing its value. The original pending command can still be visible
at the shell prompt. Preserving that buffer is separate from diagnostic output.

## Explicit active inspection and timing

An active lookup requires a separate invocation:

```bash
python3 cli_help/main.py --discover docker compose up --refresh
```

This command uses existing fixed documentation routes and may run the target
program's help request in auto mode. Only the executable and reviewed command
path belong in `--discover`; pending options, credentials, filenames, and child
commands must not be supplied. The result contains discovered documentation,
unlike the passive reports above.

The normal timeout remains two seconds per source. Cold ordinary lookups can
query help and a manual sequentially. Auto-mode Python module lookups check a
fixed version response before cache reuse; a cold lookup additionally obtains
module help. Guarded vendor/version routes also perform their identity request
before cache reuse. A warm cache therefore does not imply zero subprocesses for
these identity-dependent routes.

For an explicitly slower diagnostic lookup:

```bash
CLI_HELP_DISCOVERY_TIMEOUT=15 python3 cli_help/main.py --discover docker compose up --refresh
```

A result at this longer limit does not establish responsiveness at the normal
two-second limit. The timeout applies per request, rather than to the complete
browser-opening sequence. See [cache freshness](discovery-and-safety.md#cache-and-inspection)
for invalidation and refresh limits.

Exit status `0` means passive inspection completed, including an explicit
`needs_discovery` or `metadata_unverified` outcome. Status `1` means a rejected
context or runtime/configuration attention is required. Status `2` indicates
invalid CLI arguments. No diagnostic status establishes rendered terminal or
operational third-party compatibility.

## Collection consistency

`--check-collection DIRECTORY` inspects collection-owned metadata and evidence
without executing discovery, writing files, or altering locks. It is independent
of the pending buffer and personal configuration. Reports distinguish invalid
metadata from intentional unpaired collections, stale review evidence, and
uncertain lock ownership. [Collection inspection and explicit recovery](collection-recovery.md)
documents the JSON statuses, reason codes, bounds, privacy, and separate
snapshot-bound restoration action. Recovery is an explicit write operation;
it is not part of passive inspection or normal browser startup.
