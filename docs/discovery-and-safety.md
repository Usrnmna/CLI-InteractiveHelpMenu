# Discovery, subcommands, and execution boundaries

[Project overview](../README.md) · [Documentation index](README.md)

Commands in this guide are run from the repository root unless stated otherwise.

## Profile selection

```mermaid
flowchart TD
    C[Validated command context] --> P{Matching static profile?}
    P -->|Ordinary static profile| B[Browse help]
    P -->|Guarded profile| G{Identity verified and discovery successful?}
    G -->|Yes| B
    G -->|No| E
    P -->|No| M{Discovery mode}
    M -->|off| E[Diagnostic; pending command retained]
    M -->|Valid fresh matching cache in man or auto| B
    M -->|auto and builtin| U[Request the allowlisted Bash help topic]
    U -->|Options| B
    U -->|Usage only| E
    M -->|man and builtin| E
    M -->|man and external command| A[Read the fixed local manual]
    M -->|auto: cache miss or refresh| H[Applicable fixed help and manual sources]
    A --> T[Strip complete terminal sequences and parse descriptions]
    H --> T
    T --> S[Preserve source identity and section scope]
    S --> V[Validate applicable root declarations]
    S --> N[Retain nested or unassigned source context]
    V -->|Usable options| B
    A -->|Exact reviewed manual and provider| R[Read the matching Ubuntu declaration]
    H -->|Exact reviewed manual and provider| R
    V -->|No usable options on eligible Ubuntu root| R
    R -->|Selectable options or keywords| B
    R -->|Usage or provider mismatch| E
    V -->|Other unresolved source| E
```

Ordinary profiles open directly. Guarded profiles display their curated rows after successful discovery and identity verification. A cached ordinary discovery result can avoid new probes. See [which reference files are read](runtime-architecture.md#2-which-reference-files-are-read) for the sequence.

## Automatic help discovery

Discovery normally runs when no custom or bundled profile matches the resolved
command path. Vendor/version-guarded profiles also verify executable identity;
see [guarded forms](invocation-and-structured-arguments.md#names-versions-and-offline-use). It resolves the executable using the shell environment's `PATH`
or the literal executable path. Generic top-level discovery collects two sources;
a loaded driver can override these routes:

1. The resolved executable with **exactly one argument: `--help`**.
2. Its manual page through `man`, searching sections 1 and 8 with paging and
   hyphenation disabled.

Pending arguments, filenames, and option values are never passed to either
source. A line such as `cp private-source private-destination --v` causes
the separate probe `/usr/bin/cp --help`, not a copy operation. Selecting an item
still only changes `READLINE_LINE` and `READLINE_POINT`.

Each source has a default two-second timeout and a 512 KiB combined output limit.
Sources run without a shell, with stdin closed, in a temporary working directory.
The environment retains `PATH`, `HOME`, and `MANPATH`, with fixed plain-text
locale and pager settings; pending input and shell startup hooks are excluded.
Ansible playbook help/version probes use fixed `C.UTF-8` locale values because
current Ansible refuses a non-UTF-8 locale. Other probes retain the `C` locale.
Ordinary child processes in the probe's process group are terminated on timeout,
overflow, cancellation, and completion. One failed source does not prevent use
of the other source. Two sequential generic probes can each consume the configured timeout. A guarded route can also need an identity request, and parsing, profile loading and drawing add time before the first frame. [Runtime measurements](runtime-architecture.md#local-performance-baseline)

**Automatic discovery may execute the target program's help invocation.**
Arbitrary executables may ignore help requests, read configuration, or have startup
side effects. The process limits are not an operating-system sandbox. To obtain
documentation without invoking target programs, select man-only discovery:

```bash
export CLI_HELP_DISCOVERY=man
```

In `auto`, supported Bash builtins use a fixed help topic from a fresh Bash.
External commands use the documentation requests for their route. In `man`,
external commands use the fixed manual route and builtins give a Bash documentation
reference. In either mode, eligible external roots on Ubuntu 24.04 or 26.04
can use a packaged reference when installed documentation yields no menu.
For certain audited manuals, the executable provider, package revision and
rendered manual fingerprint select the reviewed declaration directly. In
`off`, browsing requires an applicable static profile. [Ubuntu sources and limits](ubuntu-coverage-audit.md#runtime-and-sources)

The parser recognizes common GNU-style flags, short/long aliases, multiline
descriptions, required `=VALUE` and uppercase argument placeholders, and optional
`[=VALUE]` forms. Lowercase argument types in separate declaration columns and
brace-delimited choice sets are also recognized. Documentation headings become
categories. Man descriptions are
merged with help-output descriptions, and every extracted option includes a
source label. ANSI styling and manual-page overstrikes are removed. Discovery inserts only validated literal flags. Descriptions and examples
cannot become shell code. Argument requirements and categories are inferred, not authoritative.
Unusual formatting, non-GNU flag syntax, and undocumented options may be missed.
Bracketed option groups in npm subcommand help are recognized within an explicit
options section. Usage and example sections are excluded. Multiword and
structured FFmpeg argument placeholders are retained when a separate description
column identifies the declaration. Concrete colon selectors such as `-c:v`
are supported. Unsupported joined syntax, such as GCC `-Wl,<options>`, and
unrecognized selector placeholders are omitted. The native FFmpeg short-help
and section-1 layouts distinguish optional stream selectors from the insertable
base spelling. FFprobe component declarations retain their owner, value type
and local defaults. [Media discovery audit](essential-media.md)

Executable help can appear on either standard output or standard error.
For manual pages, discovery parses the formatted page on standard output and
keeps typesetter warnings from interrupting declarations. Both streams count
toward the probe's output limit. Discovery normalizes CR, CRLF and LF line
endings. [Essential discovery sources and results](essential-discovery-audit.md)

Terminal sequences are removed before individual control characters are filtered.
The scanner handles ESC and Unicode C1 forms of CSI, OSC, DCS, SOS, PM and APC,
plus ESC character-set designators and single controls. ST terminates control
strings; BEL also terminates OSC, and CAN/SUB cancel strings. The sequence shapes
follow the [xterm control reference](https://invisible-island.net/xterm/ctlseqs/ctlseqs.html).
Ordinary Unicode, bracketed text, newlines and parsing tabs remain available.
The display layer uses the same sequence filter as a secondary defense; profile
validation continues to reject control characters in supplied profiles.

Malformed sequences have conservative recovery rules. Incomplete CSI/ESC syntax
is consumed only through its recognized parameters or intermediates. A control
string without a terminator before a line boundary, another ESC/C1 control or
end of input loses its introducer but retains ambiguous payload text. This can
leave literal payload fragments visible, but prevents damaged formatting from
discarding later option declarations. Scanning is linear in input length and
does not buffer pending payloads. This is not terminal emulation: cursor motion,
alternate character sets and screen rewriting are not reconstructed. Sequences
that are syntactically valid are removed even when their origin is ambiguous.

Additional supported formats include Wget's aligned aliases, pnpm's explicit
`--[no-]` shorthand, kubectl defaults, AWS parenthesized value types, jq name/value
pairs, and yt-dlp placeholders with an optional prefix and required remainder.
These are conservative format rules rather than complete command grammars.
An optional suffix after a required placeholder, such as `PATTERN[=PATH]`,
does not make the whole argument optional. Lowercase placeholders without a
separate declaration column, including some GNU find manual forms, can still
lack inferred argument requirements and need manual review.

Detached definitions retain their source, section and paragraph text. Exact
metavariable definitions and explicit option/alias references can associate that
text with applicable options; unmatched definitions remain shared documentation
with a review diagnostic. This preserves common numerical explanations without
guessing structured units. Source merges retain complementary text, qualified
semantic alternatives and the original review status. The
[numerical preservation reference](numerical-inventory/step4-preservation.md)
defines association, merge precedence, conflict diagnostics and limitations.
The [third-party compatibility guide](compatibility.md) records tested paths and
unsupported forms, including generic 7-Zip attached-value declarations. The
[explicit syntax guide](argument-syntax.md) describes the curated static subset;
it does not change generic discovery or its requests.

### AWS help excerpts

Complete AWS manuals use their Synopsis, Options and Global Options sections.
Some shortened captures put synopsis lines, typed declarations and example
commands together under `Options:`. In those excerpts the [AWS reader](../cli_help/discovery_cloud.py)
checks for a final block of repeated flags indented 14 spaces after the last
typed declaration indented seven spaces. A separate `Output:` line or at least
two double-quoted operands must support the interpretation as examples.
Unknown flags or ambiguous declarations in that block leave the excerpt with
the general reader.

The recognized block stays in shared documentation as unassigned text with its
source and starting line. It contributes no options, arguments or search terms.
For example, `aws s3 cp --exclude` still requires one pattern and retains the
syntax `[--exclude <value>]`. The trailing shell examples no longer appear in
Expanded. [Scope and verification](audit-history.md#s3-aws-description-boundaries)

### Automatic subcommand discovery

Automatic subcommand discovery uses the built-in Git, Docker and APT routes and any
loaded [JSON compatibility drivers](profiles-and-drivers.md#loadable-compatibility-drivers).
Other programs retain top-level discovery unless an explicit subcommand profile
exists. Arbitrary positional words are not inferred as executable subcommands.
In Bash, an allowlisted bare builtin or `builtin NAME` selects installed Bash help. The [Zsh adapter](usage.md#zsh-shortcuts) rejects these topics before discovery.
An absolute executable path or external prefix such as `env` selects the
external program. Executable lookup uses the literal path or `PATH`. Shell
aliases and functions are outside this lookup. [Invocation examples](invocation-and-structured-arguments.md#bash-builtins-and-external-programs)

If no usable options are found, a diagnostic is displayed and the pending input
is preserved. A custom JSON profile can supply the missing documentation.

Prefix and Python module resolution is described in
[invocation and structured arguments](invocation-and-structured-arguments.md).
The module adapter uses fixed internal routes, never executable substitution in
driver JSON. Version guards run before cache reuse. Normal pytest help suppresses
plugin autoload and conftest loading. Guarded vendor lookup adds its own bounded
version/root-help probe, so the ordinary two-source timing estimate does not apply
to those routes.

## Context-aware subcommand help

The command path is resolved from complete words before the cursor. Recognized
global options and their values are skipped when locating that path; they are
never forwarded to a help process. Cursor positions before a subcommand use
root help. Help for a resolved subcommand does not fall back to root options.

| Pending context | Dedicated discovery requests in `auto` mode |
| --- | --- |
| `git -C private-repo commit --` | `man git-commit` |
| `git -c user.name=private branch --` | `man git-branch` |
| `docker -H private-host run --` | `docker help run`, `man docker-run` |
| `docker --context private container run --` | `docker help container run`, `man docker-container-run` |
| `aws --profile private s3 cp --` with the included driver | `aws s3 cp help` |
| `terraform -chdir=private plan --` with the included driver | `terraform plan -help` |
| `docker compose up --` with the included driver | `docker compose up --help` |

These examples abbreviate the fixed man-renderer flags. Git subcommand discovery
uses direct manual lookups, avoiding action handlers and configured Git help
viewers. A local manual page is therefore required for dynamic Git subcommand
help. Built-in Docker routes use its dedicated help command; neither `docker run` nor
`docker exec` is launched by discovery. Included extension drivers can use an
exact declared command path followed by a help selector. This permits CLI-specific
help dispatch without forwarding pending arguments. The routes follow the documented
[Git manual naming](https://git-scm.com/docs/user-manual) and Docker's
[help-command implementation](https://github.com/docker/cli/blob/master/cli/cobra.go).
Program startup and configured plugin metadata handling remain subject to the
help-invocation limitations above; `CLI_HELP_DISCOVERY=man` avoids invoking Docker.

The built-in registry in [command_paths.py](../cli_help/command_paths.py) defines recognized paths
and global-option arity. It includes Git commands such as `commit`, `log`,
`branch`, `checkout`, `diff`, and `status`; Docker commands such as `run`, `exec`,
`ps`, and `inspect`; and selected nested paths under `container`, `image`,
`network`, `volume`, `context`, and `system`. The registry is a bounded set,
not automatic enumeration of all installed subcommands. Git aliases, Docker
Compose/Buildx plugin paths, and unknown paths require an explicit driver or JSON
profile. New drivers can be loaded without editing the built-in registry.

Recognized Git globals include `-C`, `-c`, `--git-dir`, `--work-tree`,
`--namespace`, `--config-env`, and pager/pathspec flags. Docker globals include
`--context`/`-c`, `--host`/`-H`, `--config`, `--log-level`/`-l`, TLS settings,
and `--debug`/`-D`. Long `--name=value` and attached short-option values are
accepted. An unknown global option, missing global value, or unknown adapted
command path produces a diagnostic before discovery.

Static profiles take precedence for the exact resolved path, including after
recognized global options. The bundled `git commit` and `git log` profiles remain
active without probes. Explicit inspection with `--discover git commit` obtains
the generated manual-based profile. An optional custom profile can replace a
bundled definition. A root profile does not mask a more specific subcommand.

For Docker `run`, `create`, and `exec` (including `container` forms), insertion is
allowed only before the image or container positional argument. For example,
`docker run --name demo --` accepts Docker options, while
`docker run alpine echo --` is rejected because that position belongs to the
container command. Unknown preceding flags and short-option bundles are rejected
in these contexts because their value arity is ambiguous. Help metadata may be
queried before this argument-position check; only the fixed help route is used.

## Cache and inspection

Generated profiles are stored under `$XDG_CACHE_HOME/cli-interactive-help`, or
`~/.cache/cli-interactive-help` when `XDG_CACHE_HOME` is unset. The default lifetime
is 24 hours. The cache key includes the full command path, fixed help route,
manual name, an explicitly declared manual scope, selected executable path and file identity, manual renderer
identity, discovery mode, timeout, and `MANPATH`.
Executable changes invalidate the lookup. Manual-page changes are picked up at
expiration or explicit refresh. Failed or missing sources are recorded in the
profile; a successful partial profile is cached to avoid repeated probes.
Parser-schema changes invalidate older entries. The cache TTL accepts integer
seconds from 0 through 604800; its default is 86400.

Parser revision 23 invalidates earlier discovery cache entries so previously
merged AWS examples cannot persist in generated profiles. This shared revision
applies to all discovery routes. Existing files expire through the normal cache
identity check. Saved or imported profiles remain unchanged.

Generation revision 13 retained the shared documentation, optional numerical
metadata, definition references and source applicability preserved by revision 12,
and invalidated older compound-operand and manual-association results. Cache reads and writes
structurally check supplied numerical metadata; legacy profiles and incomplete
but structurally valid semantics remain accepted. Numerical completeness is not
required for browsing. Old cache files are left intact and become misses through
the existing identity/version mechanism. No additional target probe is introduced.

The optional driver `manual_scope: "common_options"` limits a borrowed manual
to explicitly common/shared declarations. Source-specific options and nested
interactive-command sections remain accessible as unassigned documentation.
The bundled `git stash list` driver uses `stash_reflog` to scope the borrowed `git-log` manual to a reflog walk.
Requested command, source lookup, manual title and available request argv remain
separate provenance facts. Unscoped routes preserve legacy inferred behavior;
the field does not verify every source claim or installed version. The
[operand and association repair account](numerical-inventory/parser-association-repairs.md)
describes the generic boundaries, retained uncertainty and offline verification.

Merged numerical metadata must belong to a source with the selected operand
count, even when a scalar contract would pass structural validation for another
count. Mismatches retain inactive source evidence and review guidance. The
[Step 8 verification account](numerical-inventory/step8-verification.md) records
the reproduced defect, cache invalidation and passive integration coverage.

In auto mode, supported Python module lookups run a fixed `--version` request
through the selected interpreter before cache reuse. Pytest adds `--noconftest`
and disables plugin autoload for both version and help requests. A hash of this
response, virtual-environment configuration identity, and the probe HOME context
supplement interpreter identity. Changed
module versions and reported pip import locations invalidate cached help without
requiring an interpreter replacement. Raw version output is not saved in the
cache identity. Failed or unrecognized identity responses bypass cache reads and
writes while still attempting fresh help. Local edits that leave version output
unchanged remain subject to TTL or explicit refresh. Man-only mode retains system
manual semantics and never runs the interpreter; discovery-off performs no lookup.

Module version and help requests each use the normal two-second per-source limit.
A warm module cache still requires its identity request; an uncached module lookup
can consume two sequential request limits. Guarded vendor/version tools likewise
verify identity before cache reuse. Increasing the timeout for an explicit
diagnostic lookup does not establish responsiveness at the default timeout.

`--doctor` and `--explain` provide [passive diagnostics](diagnostics.md). They
inspect configuration and bounded existing cache entries without probes or writes,
report cache age and freshness limits, and omit pending operand values. A passive
module/vendor cache candidate is not evidence of current executable identity.

```bash
export CLI_HELP_DISCOVERY_TIMEOUT=3    # Seconds per source; allowed range: 0.05-30.
export CLI_HELP_CACHE_TTL=3600         # Seconds; zero disables caching.
export CLI_HELP_CACHE_DIR="$HOME/.cache/custom-cli-help"

python3 cli_help/main.py --discover cp
python3 cli_help/main.py --discover cp --refresh
python3 cli_help/main.py --discover git commit
python3 cli_help/main.py --discover docker run --refresh
python3 cli_help/main.py --discover docker container run
```

`--discover` prints the generated profile and source diagnostics as JSON. It
accepts only the executable and a supported documentation path, without pending
options or values. It performs discovery even when a static profile exists, which permits inspection
without modifying that profile. `--refresh` bypasses the read cache and replaces
the generated entry after success. `--list-commands` lists only static profiles;
it does not enumerate or probe all installed programs. `--check` validates
configuration without running discovery.

Cache writes are atomic. Expired, malformed, oversized, or schema-invalid cache
entries are ignored. Unavailable cache storage does not prevent discovery.
The [discovery implementation](../cli_help/discovery.py) includes a format generation in the cache identity (currently 18). After a generation change, earlier parsed entries cannot satisfy a lookup. Fresh results come from the documentation requests permitted by the selected mode. Imported and curated profile files are not rewritten; captured sources can
be re-imported to a separate file and reviewed using the
[manual import workflow](manual-import.md).
Requested command, actual manual and any explicit scope remain distinct cache
identity inputs. See [parser and source-association guarantees](numerical-inventory/parser-association-repairs.md)
for the corrected cases and limits.
Quoted example fragments and numeric preset-table rows are excluded from
declarations so they cannot override real optional-value metadata.
Numeric-range rejection occurs before alignment columns are split, including
double-space and tab-separated ranges.
Module freshness checks and the two-second source timeout remain unchanged.
Cache reads accept regular files only, reject symlinks and special files without
waiting on FIFO writers, and enforce the byte limit during reads. Passive cache
inspection uses the same reader and treats rejected entries as misses.

## Insertion behavior and prototype limits

An editable option token is replaced as a whole, including text after a cursor
position inside that token. Other arguments, quoting, and whitespace are
preserved. Insertion at an empty argument adds the selected option at the cursor.
Readline and ZLE supply character offsets in a UTF-8 locale. An active
`--` with a following word stops the request before discovery. A known
option with a required separate value permits browsing, then the final
selection is checked for [value preservation](argument-syntax.md#protecting-existing-words).
A refusal emits no edit and restores the original character cursor.

The bundled [Git actions](usage.md#git-option-controls) use a fixed list of
literal layouts and switches. No pending argument, search text or proposed
edit is sent to Git. The helper checks a marked batch again before applying
one replacement. Cancelling the menu discards the entire proposal.

This prototype accepts single simple commands with balanced quotes and ordinary
backslash escapes. It rejects pipelines, redirection, compound commands,
multiline input, shell substitutions, unclosed quotes, insertion into positional
arguments or `--option=value` tokens, and option insertion after `--`. A known
option that requires a separate value must receive that value before another
option can be inserted. Unknown options and general combined short flags are not
assigned guessed arity. Explicit styles and bundles use only their declared
forms, as specified in the [argument-syntax reference](argument-syntax.md).
An apparent payload attached to a known short value option is not an editable
option prefix, even when the captured help does not explicitly mark attachment.
This rejection protects values such as `sed -i.bak`; it does not add general
attached-value or short-bundle inference. Explicit selected-route arity can protect
inherited values omitted from leaf help without adding undocumented menu entries.

Command aliases, bare leading environment assignments, and arbitrary shell
grammar are not resolved. Bounded `sudo`, `env`, and `command` prefixes and
selected Python modules are supported as described in the
[invocation guide](invocation-and-structured-arguments.md). Absolute executable
paths are matched by basename. Git and Docker paths support the recognized
global options above. Other static command/subcommand definitions use the
longest contiguous literal path.

The browser does not execute the command under construction, source completion
scripts, or evaluate profile content. Help discovery follows the separate,
bounded invocation rules above. Both adapters launch the configured Python
helper and accept only a complete two-field edit response. Cancellation and
helper errors leave the pending buffer unchanged. The browser temporarily uses
the terminal's alternate screen; terminal state is restored on normal exit and
handled errors.
