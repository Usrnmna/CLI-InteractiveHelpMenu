# Source architecture, validation, and compatibility evidence

[Project overview](../README.md) · [Documentation index](README.md) · [Current proposals](development-recommendations.md) · [Completed development](completed-development.md)

Commands in this guide are run from the repository root unless stated otherwise.

## Runtime components and data flow

The [terminal runtime diagrams](runtime-architecture.md) show the Bash and Zsh adapters, the
Python process boundary, how JSON profiles and drivers are resolved, how the
browser handles input and resizing, and which costs the local baseline measures.
The [discovery and safety guide](discovery-and-safety.md) covers subprocess
execution, parsing, and caching in more detail. The
[collection workflow diagram](README.md#help-collection-workflows) covers the
separate import, scan, and review tools.

## Source layout and validation

The [terminal media capture guide](assets/README.md) describes the README images,
their execution checks, and the optional regeneration dependencies.

| Path | Responsibility |
| --- | --- |
| [install.sh](../install.sh), [update.sh](../update.sh), [uninstall.sh](../uninstall.sh), [scripts/installation.py](../scripts/installation.py) | Per-user runtime ownership, updates preserving local edits, and managed shell startup registration/removal |
| [review-update.sh](../review-update.sh), [scripts/update_review.py](../scripts/update_review.py) | Update conflict comparison, explicit file choices, retained merge drafts, and backed-up saves |
| [scripts/guided_merge.py](../scripts/guided_merge.py) | Byte-preserving acceptance or rejection of changed line blocks |
| [update-from-github.sh](../update-from-github.sh), [scripts/release_update.py](../scripts/release_update.py) | GitHub release selection, bounded verified downloads, safe extraction, managed upgrades, and guided review routing |
| [native/cli_help.c](../native/cli_help.c), [scripts/build_release.py](../scripts/build_release.py) | Native convenience launcher and versioned installer/archive/checksum generation |
| [bash/interactive-help.bash](../bash/interactive-help.bash) | Readline shortcut and buffer update |
| [zsh/interactive-help.zsh](../zsh/interactive-help.zsh) | ZLE registration, binding restoration and checked buffer updates |
| [cli_help/favourites.py](../cli_help/favourites.py) | Separate favourites and opt-in recent option identities, exact inspection and erasure, locked placement checks and atomic updates |
| [cli_help/core.py](../cli_help/core.py) | Profile validation, literal context parsing, insertion |
| [cli_help/git_choices.py](../cli_help/git_choices.py) | [Bundled Git controls](usage.md#git-option-controls), relationship hints, reviewed layouts and validation of ordered switch selections |
| [cli_help/arguments.py](../cli_help/arguments.py) | Explicit value spellings and opt-in short bundle interpretation |
| [cli_help/invocation.py](../cli_help/invocation.py) | Bounded prefix grammar and immutable Python module routes with original token offsets |
| [cli_help/command_paths.py](../cli_help/command_paths.py) | Explicit subcommand paths, global-option arity, fixed help routes |
| [cli_help/bash_builtins.py](../cli_help/bash_builtins.py) | Fixed Bash help topics, documented synonyms and usage guidance |
| [cli_help/ubuntu_packaging.py](../cli_help/ubuntu_packaging.py), [APT edition tables](../cli_help/apt_editions.py) | APT verbs and dpkg actions with edition-specific operand boundaries |
| [cli_help/ubuntu_reference.py](../cli_help/ubuntu_reference.py) | Per-edition lookup, provider revisions and exact-manual overrides for eligible Ubuntu roots |
| [cli_help/drivers.py](../cli_help/drivers.py) | Validated JSON driver loading and built-in route overlays |
| [cli_help/manual_import.py](../cli_help/manual_import.py) | Manual rendering, profile generation, and manual-only driver import |
| [cli_help/bulk_scan.py](../cli_help/bulk_scan.py) | Executable inventory, bulk manual imports, and checkpointed diagnostic reports |
| [cli_help/review.py](../cli_help/review.py) | Interactive scan review, draft editing, help preview, and backed-up saves |
| [cli_help/review_forms.py](../cli_help/review_forms.py) | Guided option, category, and driver forms with validation before draft updates |
| [cli_help/collection.py](../cli_help/collection.py) | Passive collection consistency, bounded evidence, and explicit guarded review-backup restoration |
| [cli_help/discovery.py](../cli_help/discovery.py) | Bounded help/man probes, parsing, merging, and cache |
| [cli_help/diagnostics.py](../cli_help/diagnostics.py), [cli_help/errors.py](../cli_help/errors.py) | Passive configuration/context reports, bounded cache inspection, and safe reason-coded errors |
| [cli_help/ui.py](../cli_help/ui.py), [cli_help/menu_units.py](../cli_help/menu_units.py) | Three-level curses browser, category labels and full titles, unit-aware search, navigation and key bindings |
| [cli_help/value_semantics.py](../cli_help/value_semantics.py), [cli_help/presentation.py](../cli_help/presentation.py) | Shared numerical contract validation, pure explanation formatting and accessible list/details/search text |
| [cli_help/authoring.py](../cli_help/authoring.py) | Numerical metadata preservation and review of potentially stale declarations across authoring workflows |
| [cli_help/main.py](../cli_help/main.py) | One-use request pipe, terminal attachment, Bash and Zsh response protocol and passive privacy settings |
| [profiles/](../profiles/) | Editable command documentation |
| [config/keys.example.json](../config/keys.example.json) | Complete browser key configuration example |
| [config/drivers.example/](../config/drivers.example/) | Loadable third-party compatibility drivers |
| [tests/](../tests/) | Core contracts and Bash and Zsh pseudoterminal interactions |
| [tools/capture_readme_media.py](../tools/capture_readme_media.py) | Actual PTY captures, public terminal media, and local capture provenance |

### Maintenance boundaries

| Component | Focus when touching this code |
| --- | --- |
| [discovery.py](../cli_help/discovery.py) | Keep source recognition, association, merging and caching distinguishable. Follow existing provider-specific readers when a format has its own grammar. Verify generic fallbacks against neighboring tools. |
| [ui.py](../cli_help/ui.py) | Keep selection and search state in the browser. Share navigation decisions where both layouts behave alike. Check compact and split rendering separately. |
| [value_semantics.py](../cli_help/value_semantics.py) | Retain one source of numerical validation and formatting. Exercise display, search, import and review paths when a rule changes. |

Prefer small changes alongside the relevant feature. Preserve unrelated behavior and existing public interfaces. Review any proposed change to module ownership or architecture separately.

### Validation environment

Run validation from Linux x86_64 or WSL with Bash, Python 3.10 or newer, GCC,
Git, Zsh 5.9+ and tmux installed. GCC, Git, and tmux are test dependencies; installed runtime
packages do not require those test tools:

```bash
bash tests/run.sh
```

### Prepared offline audits

Use the [offline audit runner](../tests/offline_audit.py) for a repeatable
three-target verification. It wraps [the existing sandbox](#isolated-local-debugging)
and its ordinary unsharded suite. The shorter [impacted selection](test-selection-plan.md#4-add-explicit-selection-for-local-audits)
remains available for mapped edits.

1. Prepare the host and local Noble images as described below. Stage the
   reviewed Ubuntu amd64 package inputs and executables at the relative paths
   in [fixtures.json](../tests/sandbox/fixtures.json). Use the common section
   plus `host` or `noble`. The latter covers both Noble interpreters. Match
   SHA-256 and octal modes, including the static Zsh executable. Binaries,
   package archives and reports stay local under `tests/reports/`.
2. Supply each new, untracked source with `--include relative/path` in every
   invocation until tracked. The runner includes the pinned fixtures itself.
   It compares the archived bytes and modes, flags unresolved sources and
   probes the OS, shell, interpreter and tools in a disposable sandbox. A
   failed input check stops before any suite launch. No image is built or
   pulled. The default check creates no persistent report.
3. Run from the repository root as an ordinary user. Repeat for `host`,
   `noble310` and `noble312`. If rootless Podman needs a user service,
   prefix the Noble command with `systemd-run --user --same-dir --quiet --wait --pipe -p Type=exec`.

```bash
target=host
args=(--target "$target")
python3 -IB tests/offline_audit.py "${args[@]}"
python3 -IB tests/offline_audit.py "${args[@]}" --run --selected test_offline_audit test_timed_unittest
python3 -IB tests/offline_audit.py "${args[@]}" --run
```

Each `--run` preflights its own snapshot and reuses that archive and the
inspected container image ID. The [fixture loader](../tests/sandbox/fixtures.bash)
runs only inside the private filesystem. Never source or run it on the host.
The suite writes [timing events](test-selection-plan.md#2-time-the-actual-full-suite)
and the host records `events.jsonl` and `summary.json` in a new ignored
`tests/reports/timing/` directory. Redirect stdout and stderr to a separate
log to keep the ordinary transcript. Verify the ordered IDs, outcomes,
fixture results, skip reasons, duration and both exit codes against it.

#### Exact package inputs

To qualify an existing build, pass both directories on every preflight, run
and comparison. Omit both for ordinary checkout tests. Use real directories
inside this checkout, without symlinks. Run once per target as described above.

```bash
args=(--target host --release-dir dist/candidate-v0.7.0-alpha-r4
      --historical-dir releases/v0.1.1-alpha)
python3 -IB tests/offline_audit.py "${args[@]}" --run
# Set events to the printed timing report for this target.
python3 -IB tests/offline_audit.py "${args[@]}" --compare "$events"
```

The candidate directory must contain exactly the [eleven build outputs](release-candidate.md#final-source-and-package-checks).
Only the v0.1.1-alpha Linux installer and its checksum are needed from the
historical directory. The plan records both paths under `packages` and the
file digests and modes under `fixtures`. Before launching tests the sandbox
checks the candidate against its archived source, verifies package contents
and checksums, and checks the historical installer against a fixed digest.
A stale build, incorrect executable bit or missing fixture stops the run.

The runner sets `CLI_HELP_TEST_RELEASE_DIR` and `CLI_HELP_TEST_HISTORICAL_DIR`
inside the sandbox for validation and testing. A full package run requires
the [listed cases](../tests/offline_audit.py) for manifest agreement,
both upgrade paths and installed Bash and Zsh to pass. A skipped required
case invalidates the result. A focused run only checks selected cases and
cannot establish full coverage.

#### Interrupted or changed runs

Set `events` to the reported `events.jsonl` path. Inspect a stream even when
an interruption prevented the final summary. Compare a completed full run
with the same target and includes before retaining it.

```bash
python3 -IB tests/offline_audit.py --summary "$events"
python3 -IB tests/offline_audit.py "${args[@]}" --compare "$events"
```

A partial stream, missing exit, duplicate or unmatched test, fixture-level
outcome or nonzero suite exit cannot qualify a run. Review ordinary case skips
against expected coverage even when the command succeeds. Comparison checks
the target, snapshot digest, package paths, fixture set, environment banner and container
identity. It rejects focused runs. On the host, also account for changes to
system packages outside the recorded tool versions. Restart interrupted
targets and repeat affected runs after shared input changes. The runner never
reuses individual cases or suppresses a requested test run.

### Isolated local debugging

[The local sandbox runner](../tests/run_sandbox.py) runs the same suite against
a writable copy of the current tracked working-tree files, including edits and
deletions. Each run gets a fresh home, temporary storage, process namespace
and isolated network. The real checkout, home directory, service sockets and
USB devices are outside the test filesystem. Tests can start their own Bash,
tmux, compiler and fixture processes. Output and exit status return to the
calling terminal. Temporary files disappear on exit.

On an x86_64 Ubuntu host with Bubblewrap and the dependencies above, run as an
ordinary user. The default uses the host's read-only `/usr`, including its
system Python and Readline. These commands run the full suite and the focused
vi rebinding regression, respectively.

```bash
python3 -I tests/run_sandbox.py
python3 -I tests/run_sandbox.py -- python3 -m unittest discover -s tests \
  -p test_bash_pty.py -k rebinding_between_keymaps -v
```

For local iproute2, yq or fzf edits, compare the snapshot with a Git commit or tree. Use the same target, base and includes for both commands. The first prints the JSON plan after the sandbox version banner. The second prints the plan, runs the usual preflight, and executes its tests in discovery order.

```bash
python3 -I tests/run_sandbox.py --target host --suite impacted --base HEAD --explain
python3 -I tests/run_sandbox.py --target host --suite impacted --base HEAD
```

The report includes changed paths, the snapshot digest, required fixtures, reasons per test and any fallback to full discovery. An unmapped or shared change requires a full run on each target listed. Each invocation runs one target. Include both pinned yq binaries for yq, the Noble client archive for iproute2 on Noble or the [target-specific fzf executable](test-selection-plan.md#fzf-selection) for fzf. Markdown changes also require Lychee inside the sandbox. See the [fixture paths, fallback rules and pilot evidence](test-selection-plan.md#4-add-explicit-selection-for-local-audits). Use `CLI_HELP_TEST_TIMING=1` to retain event records or pass a custom command after `--` for individual checks.

The runner uses the Git index to enumerate paths and reads each path from the working tree. A staged file with later unstaged edits contributes its current bytes. Missing tracked files are omitted. Use one `--include PATH` **before** `--` per required untracked file, including new modules, tests, Markdown inventories read by tests and ignored package fixtures or setup scripts. Paths must be checkout-relative regular files with real parent directories. Review the inputs before including private or generated files. [Snapshot implementation](../tests/run_sandbox.py)

Redirect output on the host to keep a log under the ignored report tree:

```bash
mkdir -p tests/reports
python3 -I tests/run_sandbox.py > tests/reports/sandbox.log 2>&1
```

The two [Ubuntu 24.04 image targets](../tests/sandbox/Containerfile) use
rootless Podman. Preparation downloads Ubuntu packages and, for Python 3.10,
builds the checksum-verified CPython source inside the image. The Python 3.12
target uses Ubuntu's system interpreter. Preparation uses an empty build
context. The images persist in the local user's Podman store for offline use.

```bash
python3 -I tests/run_sandbox.py --target noble310 --prepare
python3 -I tests/run_sandbox.py --target noble312 --prepare
python3 -I tests/run_sandbox.py --target noble310
python3 -I tests/run_sandbox.py --target noble312
```

Both container runs disable network access and image pulls, drop capabilities
and use a read-only image with executable private scratch storage. All targets print their actual OS, Bash and Python versions. The Noble targets also check the requested Ubuntu/Python combination before running tests. The host target uses the host versions. The same focused command
syntax works with either target.

The [native terminal and POSIX verification guide](numerical-inventory/native-posix-verification.md)
describes a narrower offline selection with inert buffers and disposable
collections. It separates ext4 from Windows-mounted 9p evidence and records
the remaining permission and visual-acceptance limits. The full runner also
contains target/process and package fixtures; inspect its selection before use
under restricted execution requirements.

The [complete expansion validation report](compatibility-expansion-validation.md)
records its dated matrix, full-suite results, live versions, missing dependencies,
and the distinction between deterministic edits and live documentation evidence.

[Continuous integration](#continuous-integration) lists the hosted commands, retained reports and link-check policy.

The terminal tests launch isolated Bash sessions, feed real key sequences, and
inspect Readline buffers. A harmless shell function records whether the pending
command executes. Tests cover insertion, cancellation, scrolling, configuration,
UTF-8 cursor positions, search, and rejection of shell substitutions. Discovery
tests use isolated executables that record exact invocation arguments and
separate normal execution from help probes. They also exercise manual-only
lookup, parsing, source merging, timeout/output bounds, cache invalidation,
subcommand and global-option recognition, nested paths, and pending-argument
isolation. Docker fixtures record every call and flag any action dispatch.
These checks do not establish compatibility with every terminal emulator,
customized Readline configuration, command version, or help format.

### Auditing command help

1. Group independent families and record the exact command paths. For each, inventory options, aliases, operand forms and versions in the upstream and both Ubuntu manuals. If a distribution lacks a manual, identify the gap and use version-matched official documentation. Distinguish executable observations from source findings. [Example manual inventory](tar-manual-coverage.md#manual-inventory)
2. Reconcile each spelling and its command boundary. Keep one short statement of effect on the row. Put defaults, units, order, side effects, interactions and release restrictions in Details where they change what to type or expect. Preserve searchable terms and literal insertion. Record unsupported forms and blockers against the exact path. [Podman volume example](podman-run-manual-coverage.md#material-changes)
3. Run focused family, shared parser, edit and historical capture checks. Use a stub in real Bash/tmux to inspect each changed summary in Simple. Cycle through Detailed to Expanded for the full explanation. At 60×16, search for a manual term, scroll to a qualification, cancel with buffer and cursor intact, then verify exact midline insertion and absence of command execution. For discovery, record source/version, fixed probe arguments and any usage-only or fallback result.
4. Reconcile the numerical inventory and inspect changed facts before refreshing fingerprints. Run the strict gate on the integrated profiles. Once focused checks pass, run one full offline suite per target from the same combined inputs. Include all required untracked fixtures. Fix failures, repeat affected focused checks and verify the corrected snapshot. Record versions, passes, failures and skips. Keep hosted runs and local evidence distinct. [Sandbox setup](#isolated-local-debugging) · [Combined verification example](next-extended-discovery-verification.md)
5. Link family results and unresolved gaps from the [roadmap](../ROADMAP.md#recording-progress-and-finishing-the-audit). Record counts for original rows, additions, aliases and dispositions in the family audit.

## Favourites and shell integration

Verify favourites using [storage and menu tests](../tests/test_favourites.py) with
[native ZLE and Bash tests](../tests/test_zsh.py). Zsh tests select `ZSH_TEST_BINARY`
or find `zsh` or `zsh-static` on PATH. Use an absolute path to a trusted Zsh 5.9+
binary for isolated verification. Existing test images may need rebuilding or
an explicit fixture. Missing Zsh or tmux skips native checks and leaves Zsh
unverified. New sandbox images and Linux CI install both. Private tmux sessions
capture the actual editor buffer and character cursor, including cancellation
and insertion after resize. The test installer uses a temporary home.

Editor regression checks also compare
numbered scrollback, buffers, character offsets and execution markers with the
default and remapped shortcuts. They share a private favourites file across
three fresh shells. The [update tests](../tests/test_update.py) simulate a
Bash-only manifest without the shell field or Zsh and favourites files.

For list, search or reviewed-value changes, include [recent option checks](../tests/test_recent_options.py) with the menu,
[Git choices](../tests/test_git_choices.py) and packaged Git cases. Verify the
actual response bytes before checking the file in an isolated state directory.
Use synthetic operands. Inspect both files and passive diagnostics, including
after cancellation, a failed flush and a busy lock. Exercise list filters and
the later color advisory across a resize in both editors. Use the
[prepared runner](#prepared-offline-audits) with the shared selection before
one complete run per target.

For [request transport](runtime-architecture.md#1-one-alt-h-request), include
[pipe boundaries](../tests/test_context_diagnostics.py) and the real Bash
and Zsh launch and discovery checks in [test_zsh.py](../tests/test_zsh.py).
Use a synthetic marker, inspect the initial arguments and environment and
verify that the request descriptor is closed before probing. A successful
menu alone cannot establish this. Keep Zsh's `MULTIOS` disabled locally when
transferring the pipe to fd 3. Preserve the legacy direct-call checks.

Verify that each [list](usage.md#filter-either-list) stays within its own
snapshot. For ordering, preview repeated moves and compare unchanged bytes
before confirmation, after a discarded preview and after a failed write.
Change another command and the same command in separate sessions. Only the
latter invalidates placement. Include [storage privacy](usage.md#inspect-or-clear-saved-options)
checks with recording off, absent stores and synthetic corrupt data.
For [search](usage.md#narrow-a-search), compare the complete ordered
intersection, spelling-only scope and exact jumps before and after switching
scope. Include the disjoint FFmpeg `bp` and `bps` results, a multiword unit,
Escape after a resize, and both menu layouts.

## Context, diagnostics, and module freshness regressions

Diagnostic and recovery checks cover both report formats, selected and proposed overrides, and preview versus
restore. [Collection tests](../tests/test_collection.py) compare directory
contents before and after passive requests and exercise stale snapshots.
[Terminal tests](../tests/test_workflow_review_terminal.py) use a private Bash
binding to verify that a text explanation preserves the line and cursor.

[test_context_diagnostics.py](../tests/test_context_diagnostics.py) covers scoped
parent options, independent route expectations, literal midline edits, missing
values, child boundaries, metadata preservation, and fixed probe operands. Its
passive-mode checks reject subprocess starts and filesystem writes; CLI checks
also verify that bytecode and rejected input values are not emitted or persisted.
[test_module_freshness.py](../tests/test_module_freshness.py) covers installed
module-version changes under an unchanged interpreter, virtual-environment
configuration, interpreter flags and HOME identity, TTL, refresh, unverified
identity responses, cancellation, and mode-specific execution boundaries.
An instrumented interpreter records exact version/help operands and detects
pending-environment leakage or workload dispatch.

[test_expansion_terminal.py](../tests/test_expansion_terminal.py) adds actual Bash
adapter checks for Compose parent options and redacted errors. Rendered assertions
cover leaf-menu identity, cancellation, resize recovery, literal insertion,
cursor coordinates, alternate-screen restoration, and numbered scrollback.
The [passive troubleshooting guide](diagnostics.md) documents the corresponding
interfaces, report statuses, privacy boundaries, and timing limitations.
[test_recommendation_review.py](../tests/test_recommendation_review.py) protects
malformed-executable redaction before observation, attached parent values, exact
option-name precedence, root-global literal compatibility, invalid configuration
paths, shell-locale checks, and regular bounded cache reads. FIFO/symlink cases
use isolated POSIX fixtures; growing-file checks enforce the actual read limit.
Rendered review cases retain midline cursor positions on rejected attached
values and exercise Git leaf edits after empty or dash-leading global operands.

## Driver composition and workflow baseline regressions

[test_workflow_baseline.py](../tests/test_workflow_baseline.py) checks explicit
driver selection, per-route provenance, manual combined collections, duplicate
definitions, conflicting global arity, passive privacy, and no-process/no-write
boundaries. Its 31-route captured-help corpus has independent flags, arity,
optional-value, fixed-request, and literal-edit expectations. Git routes extend
evidence for existing built-ins; Compose, Kubernetes, and GitHub leaves extend
the supplied collection. The Unix utilities retain generic discovery.

[test_workflow_terminal.py](../tests/test_workflow_terminal.py) checks rendered
Bash/tmux cells, character cursors, cancellation, resize/reopen, alternate-screen
restoration, and numbered scrollback. Instrumented kubectl help verifies exact
operands, a warm cache, and separation from the child command after `--`.
The update suite separately preserves an edited supplied driver and an external
combined collection when incoming distribution metadata changes the same file.

```bash
python3 -m unittest discover -s tests -p 'test_workflow_baseline.py' -v
python3 -m unittest discover -s tests -p 'test_workflow_terminal.py' -v
```

The full `bash tests/run.sh` suite includes both modules. Captured versions and
normalization are recorded in the [workflow corpus](../tests/fixtures/help/README.md#workflow-and-unix-baseline-corpus).
Fixture checks do not establish live installed-version compatibility. Safe live
checks use the existing harness with explicit `--case` selections and
`--timeout 2`; no operational program workloads are required.

[test_workflow_review.py](../tests/test_workflow_review.py) protects static-only
nested explanations in all discovery modes, configured-operand and manual-alias
redaction, the effective pytest request, version-dependent Yarn reporting, and
aligned numeric ranges. It also checks the actual CLI and no-process/no-write
boundaries. [test_workflow_review_terminal.py](../tests/test_workflow_review_terminal.py)
invokes `--explain` from an isolated Bash callback using its actual pending
buffer/cursor. Rendered assertions precede buffer snapshots and cover private
report contents, unchanged cells and cursor, cancellation, resize/reopen,
literal insertion, alternate-screen restoration, and numbered scrollback.

## Rendered-screen regressions

For changes to terminal layout or navigation, include a visual review in phase planning. Identify the operation, geometry and state that must survive. Capture the same live interaction before and after the proposed change, show the frames to the maintainer, and record which result to keep, revise or defer before choosing the next development batch. Reuse these frames for the automated cell checks. The [resize review](terminal-resize-review.md) includes a four-frame baseline and six proposed cases.

[test_terminal_screen.py](../tests/test_terminal_screen.py) launches isolated
tmux servers and interactive Bash sessions with `TERM=tmux-256color`. It checks
rendered cells, cursor coordinates, alternate-screen state, and numbered
scrollback lines. Buffer snapshots are taken after screen comparisons because
a `bind -x` snapshot callback can itself redraw the command. The harmless
`rsync` fixture records unintended command execution.

```bash
python3 -m unittest discover -s tests -p 'test_terminal_screen.py' -v
```

The tests cover top and bottom placement, short and wrapped input, Escape and
Ctrl-C cancellation, repeated opening, insertion across the right margin,
resizing below the minimum size and back, and Ctrl-L recovery after shrinking
a wrapped command. The tests skip explicitly when Linux or tmux is unavailable;
CI installs tmux so this coverage runs in the Linux matrix.

The wrapped-command shrink/reopen regression is an ordinary passing test after
the adapter's resize recovery. The callback compares `stty size` before and after
the browser. A Readline macro dispatches the callback and a conditional redraw;
`clear-screen` runs after the shell callback returns, when Readline owns the
display. It is bound directly, so a custom Ctrl-L assignment does not alter
recovery. The internal sequences `\e[988~` and `\e[989~` are checked for conflicts
before binding and removed during unbinding. The configured public shortcut is
still replaced explicitly. No terminal-input injection, signal handler, or
native Readline extension is used.

Setup separately requires successful menu interaction, preserved history,
correct pending input, and no execution. Additional cases exercise Unicode,
midline selection, Ctrl-C, custom bindings, and reopening after a shrink.
An unchanged terminal retains its previous viewport; a resize redraw places
the command at the top. Ctrl-L remains a separately tested manual recovery.

An ordinary Bash resize control also reproduces duplicated rows. Terminal
traces are consistent with stale Readline display geometry, but the exact
upstream cause and behavior on other Bash/tmux versions remain unverified.
Sending SIGWINCH to Bash after the widget or invoking an external no-op command
did not resolve the issue in isolated diagnostic configurations. The adapter
now applies the Readline recovery described above. The
[display recovery instructions](usage.md#terminal-resizing-and-display-recovery)
describe automatic and manual recovery; other terminal environments remain
subject to their own validation.

## Repository configuration

For release verification, keep the reviewed Ubuntu TSV ledgers and both runtime
JSON Lines editions in the source manifest. Store raw image downloads, fixture
payloads, build copies and transcripts under the ignored output directories.
The Git and package exclusions also cover temporary `cli-help-provider-*` and
`cli-help-priority-*` directories created beneath maintained paths.
The [candidate handoff](../ROADMAP.md#local-v070-alpha-candidate) groups repository checks
before the freeze and uses the same packages for all three offline targets.

The repository supplies one root [.gitignore](../.gitignore) and one root [.gitattributes](../.gitattributes). There are no maintained nested overrides, submodules, hook scripts, or custom merge/diff driver configurations. Personal excludes, hooks and checkout-local Git settings can differ between contributors.

| Where the rule applies | Practical effect |
| --- | --- |
| Working-tree visibility | Reports under `tests/reports/` (including timing, numerical inventories and raw recordings), local tool homes, credentials, caches, `dist/`, `generated-help/`, locks, backups and unversioned launchers are ignored. Tracked files stay tracked. Example environment templates, versioned historical artifacts, maintained fixtures, public media and curated review decisions remain eligible for tracking. Use an ignored location for private output. |
| Checkout and diff | Text uses LF, including shell scripts, Python, JSON, Markdown, manual text and terminal capture metadata. Python and C use Git’s built-in function diff patterns. `VERSION`, the sandbox Containerfile and the measured CSV use LF. The reviewed CSV and terminal cell records remain visible in diffs. Images, gzip and xz fixtures, installers and native launchers are binary. Attribute rules preserve significant trailing whitespace in fixture text, TSV and benchmark patches. The curated numerical review JSON has `linguist-generated` unset so its changes remain visible in review. |
| Editing | [.editorconfig](../.editorconfig) preserves Markdown hard breaks, captured fixture padding, trailing TSV fields and unified-diff context lines. It disables text transformations for binary assets and the listed generated directories. Git attributes describe checkout handling, while a file’s current bytes depend on its working copy. |
| Sandbox snapshot | Tracked working-tree bytes and explicit regular files enter the snapshot. A new fixture can be eligible for tracking and still require `--include`. [Isolated debugging](#isolated-local-debugging) |
| Source release | The release builder has its own selection rules and hashes the captured bytes. The repository sets no `export-ignore` or `export-subst` attributes. Review the [source and archive boundaries](releases.md#build-from-source) when changing documentation or fixtures. |

To inspect representative paths without modifying the index:

```bash
git check-ignore -v --no-index tests/reports/timing/sample/events.jsonl
git check-attr text eol diff -- cli_help/main.py docs/assets/help-browser.png
git check-attr linguist-generated -- docs/numerical-inventory/review.json
python3 -B -m unittest discover -s tests -p test_repository_config.py -v
```

The [policy tests](../tests/test_repository_config.py) exercise nested paths and exceptions in a disposable repository. The [numerical handoff](numerical-inventory/step9-handoff.md) records the original source-policy and byte checks.

[Dependabot configuration](../.github/dependabot.yml) checks GitHub Actions and
the optional [media requirements](../tools/requirements-media.txt) weekly. Minor and patch updates are grouped. Major updates remain separate.
It does not add application runtime dependencies or publish updates. The
configuration follows GitHub's
[Dependabot options reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference).

The [bug-report form](../.github/ISSUE_TEMPLATE/bug_report.yml) requests a minimal
synthetic reproduction and environment details. The
optional driver/profile setup field records activation, discovery mode, and
route provenance without requesting private configuration contents. The
optional package field records artifact format, checksum/manifest agreement, and
lifecycle status without requesting private receipts or backup contents. The
[feature-request form](../.github/ISSUE_TEMPLATE/feature_request.yml) records the
intended interaction and optional command implementation/version details. The
[issue chooser](../.github/ISSUE_TEMPLATE/config.yml) links the documentation and
retains free-form reports. The [contribution guide](../.github/CONTRIBUTING.md)
summarizes local checks and generated-file locations. The
[pull-request template](../.github/pull_request_template.md) separates observed
verification from remaining limitations. Reports and contributions require
privacy review; diagnostic summaries require local-path redaction before sharing.

## Continuous integration

The [Linux tests and documentation workflow](../.github/workflows/ci.yml) runs on
pushes, pull requests, and manual dispatch. By default each Linux test job runs the
complete `bash tests/run.sh` suite, including Bash syntax, configuration validation,
and all Python tests with real Bash pseudoterminal interactions. The matrix covers
Python 3.10 and 3.12 on Ubuntu 24.04 and Python 3.14 on Ubuntu 26.04.
Each Linux job has 90 minutes for setup, the full suite and package verification.
The tests use the Python standard library, tmux for rendered
terminal state, Git for ignore-policy checks, and GCC for native release-package tests; media-generation dependencies and optional
live-program compatibility probes are not required.

### Manual three-shard pilot

In **Actions → Linux tests and documentation → Run workflow**, select a ref and
the Linux test layout. Pushes, pull requests and the default `full` layout use the
ordinary three Linux jobs. The documentation check runs independently in every mode.

1. Run `timed-control`. Each version runs normal full discovery and uploads its
   manifest and timing events alongside the usual evidence. Record the run ID.
2. After the control finishes, run `three-shard-pilot` on the same commit and
   enter the control run ID. This starts three runners per Python version. Leaving
   the ID blank checks shard coverage alone. Dispatches have separate concurrency
   groups so that an experiment can finish alongside normal CI.
3. Inspect **Verify Linux shard coverage**. It checks the three assignments and
   their recorded cases against full discovery on each target. It accounts for
   explicit fixture skips, validates test order and suite completion, and fails
   on missing artifacts, duplicate execution, or an unsuccessful Linux job.
   With a control, it also compares runner image versions, interpreter versions,
   discovered IDs, outcomes and skip reasons at the same commit.
4. Compare run creation to the last required job's finish, queue delays and the
   sum of job durations using the Actions run and job timestamps. Compare the
   slowest shard per version with its control. Runner availability, fixture
   setup and release checks affect the observed gain. Record hosted parity
   and measured savings before proposing a default workflow change.

The planner assigns whole modules longest-first using separate starting weights
for each Python version. These are sums of case seconds from the November 24
local Phase 4 full matrix, rounded to milliseconds. New modules use the target
median and appear in the manifest. A 45-second estimate reserves room on shard 1
for repository policy, inventory, diagnostics and release verification. All
shards use the usual shell, numerical and collection preflights. The suite logs,
manifests and JSON Lines timing events are retained per shard. [Shard planner and verifier](../tests/ci_shards.py) · [Module weights](../tests/ci-module-seconds.json) · [Timing and parity evidence](test-selection-plan.md#phase-4-pilot-evidence)

### Linux verification and evidence

A focused artifact-policy step first checks nested private-output exclusions,
maintained-file visibility, binary attributes, and text line-ending rules. Its
named log is retained even if a later step fails. Bytecode generation is disabled
for the Linux job. Candidate builds use a fresh runner-temporary parent directory
so repeated local smoke execution does not overwrite an existing candidate.

A separate inventory step runs
`python3 -B scripts/inventory_numerical_descriptions.py --check --summary` before
the runtime smoke checks. It rejects missing, stale, duplicate, conflicting and
orphaned review assignments. The retained JSON contains aggregate counts and
diagnostic totals; the complete inventory and raw-help excerpts stay local.
This checks review integrity rather than factual numerical accuracy. The
[inventory guide](numerical-inventory/README.md) defines enumeration limits;
the [numerical contract](numerical-value-contract.md) defines the validation APIs.

The early numerical coverage step and `tests/run.sh` also run
`python3 -B scripts/check_numerical_coverage.py --summary`. It uses the shared
contract and actual presentation helpers, rejects deficient maintained additions
and invalid deferrals, and reports exact unchanged migration debt. Strict
readiness is a separate mode, satisfied by the subsequent
[maintained debt resolution](numerical-inventory/debt-resolution.md). The
[coverage policy and contributor workflow](numerical-inventory/step7-enforcement.md)
defines eligibility, diagnostics, exceptions and external-help limits. The named
`tests/reports/ci/numerical-coverage.json` report is retained even on failure; no
additional report directory or Git configuration is needed.

The [integrated numerical verification account](numerical-inventory/step8-verification.md)
maps the current acceptance criteria to actual passive paths and records native
and migration limits. Its focused integration suite runs with
`python -X utf8 -B -m unittest discover -s tests -p test_numerical_integration.py -v`.
It crosses captured help, merge/cache, authoring, preview, save/reload, search and
literal insertion with process/network boundaries blocked. The account records
the bounded operand-count ownership correction and cache generation 12. Passing
this suite or the prospective gate does not establish full maintained numerical
completeness, native terminal behavior or installed-target compatibility.

Before the suite, a separate passive smoke check invokes `--doctor` and
`--explain` with fixed synthetic input and discovery disabled. It checks supplied
activation, Compose route provenance, private configured-operand/manual-alias
redaction, static-only profiles, pending-operand omission, and absence of an
application cache directory. Synthetic configurations are isolated in the
runner's temporary directory. Private-fixture reports are checked for sentinel
disclosure before retention.
After the suite, each ordinary Linux job builds a temporary candidate and
compares the packaged sources and executable modes with `HEAD`. It runs the
[package and installed-terminal regressions](release-candidate.md#final-source-and-package-checks)
and both installed ZLE checks against that build. In the manual shard pilot
only shard 1 performs these additional checks. Only seven named synthetic diagnostic reports,
the numerical-inventory summary and coverage report, policy/suite/package logs, aggregate checksum
results, and source manifest are uploaded. Package binaries, raw captures,
arbitrary local reports, tool homes,
and recovery backups are excluded. The workflow retains named evidence for 14 days, including on failed runs. It does not publish or tag releases.

A separate job uses [Lychee](https://github.com/lycheeverse/lychee-action) to check
Markdown links throughout the repository, including local files, images, heading
anchors, and external HTTP(S) URLs. [lychee.toml](../lychee.toml) excludes generated
reports and dependency directories. Requests to each Ubuntu package and
manual host run one at a time, one second apart, to limit HTTP 503 responses.
The initial check has 35 minutes within a
45-minute job. A diagnostic file identifies the run and attempt if the checker
is interrupted before a report is available. The final gate replaces that file
with the Lychee report once available.
Workflow and badge endpoints are checked alongside other external links.
CI waits at least 60 seconds and retries the full check once when every
failure is an HTTPS request covered by this table.

| Host | Eligible failures |
| --- | --- |
| `manpages.ubuntu.com`, `packages.ubuntu.com` | Timeout or HTTP 503 |
| `anongit.mindrot.org` | Timeout |
| `www.gnu.org` | Timeout or HTTP 429 |
| `github.com` | HTTP 503 on a source file page |

A cached error is eligible only when the same report records an eligible
timeout for the exact URL, including its query and fragment. Ubuntu links
must pass the second Lychee check. Initial GitHub 503s appear as warnings.
The final gate reads Lychee's exit code,
publishes the job summary and emits an error if verification fails.
If the same GitHub file URL returns 503 on both attempts, the final gate uses
the workflow's read-only token to query the GitHub Contents API at the linked
revision. Verification requires an HTTP 200 response from the exact endpoint
with the matching file path, canonical page URL and a blob SHA. Multiple
citations to the same file and revision share one successful API response.
For a line (`#L42`) or inclusive range (`#L42-L46`), the checker also validates
the size and Git blob SHA of the decoded UTF-8 source and checks the line bounds.
A line citation fails if the API omits the contents. The fallback supports
simple paths and single-segment revisions. Queries and other fragments require
a successful page check. Any remaining broken or unverified link, incomplete
retry report or unavailable API keeps the job failed.
Both Lychee attempt reports are retained. A successful fallback summary shows
the verified files and their blob SHAs. A failed check shows the available failure evidence.
Both attempts include the contribution guide and pull request template explicitly because the Markdown glob skips hidden directories.

On a clean checkout, use Lychee 0.24.2 with the CI inputs.

```bash
lychee --config lychee.toml --no-progress '**/*.md' .github/CONTRIBUTING.md .github/pull_request_template.md
```

For an offline check of a working tree containing generated benchmark snapshots,
pass Git’s list of maintained and newly added Markdown files directly. This
also covers the two hidden guides and avoids walking local snapshot symlinks.

```bash
git ls-files --cached --others --exclude-standard -z -- '*.md' |
  xargs -0 -r lychee --config lychee.toml --offline --no-progress
```
The workflow uses read-only repository permissions and pins actions to commit
IDs. The README badge reports this entire workflow; it is not a claim that a
GitHub-hosted run has already completed for the working tree. Forks should update
the badge URLs to their own repository name and publish the workflow before
expecting its linked page and badge to resolve.

Installation, updates, and removal are included in the same full suite. Their isolated-home
and real-terminal checks are described in the
[installation guide](installation.md#recovery-and-validation).
Conflict review checks are described in the [update review guide](update-review.md#validation).
Release-updater checks and its machine-readable installation completion record
are described in the [GitHub update guide](github-updates.md#maintainer-interface-and-validation).

## Extended tests and live compatibility reports

The default suite is offline and requires no third-party compatibility target
installation. It validates the full supplied driver collection and all three
compatibility tiers. GCC is required to compile and test the release launcher. Its hand-authored format corpus and expected results are in
[the help-format corpus](../tests/fixtures/help/README.md), including provenance and limits.
It exercises each parsed flag's insertion, required arguments, aliases, source
merging, and rejection of unsupported syntax. Executable fixtures record exact
probe arguments and create markers if an action route is dispatched.

Additional tests cover 2,000 deterministic generated cases: 1,200 malformed-help
mutations, 500 Unicode/midline buffer edits, and 300 driver-schema mutations.
Seeds and case indices appear in failing subtests. Other cases cover large
manuals, long overstrike runs, example sections, empty quoted arguments,
malformed and concurrently written caches, output boundaries, invalid UTF-8,
stderr help, signal exits, closed pipes, and surviving child-process attempts.
Manual-import tests cover malformed input, size limits, missing renderers,
fixed renderer arguments, repeated imports, route merging, explicit replacement,
custom filenames, import locking, and imported-profile selection in real Bash.

Bulk-scan tests cover inventory precedence, aliases, invalid filenames, filters,
limits, partial/manual-only results, missing and oversized manuals, timeouts,
interruption recovery, explicit replacement, partial writes, collection locks,
driver arity preservation, CLI exit policy, and target-execution marker checks.

Review tests cover missing-profile creation, draft cancellation, manual imports,
invalid flags and routes, command identity, global-option arity, stale-file
rejection, symlink escapes, backup preservation, partial saves, editor errors,
terminal-control escaping, and report evidence retention. A real Bash
pseudoterminal test edits JSON, filters the queue, previews and cancels the
browser, saves a corrected driver, and discards an unsaved option. Instrumented
target executables remain uninvoked throughout that workflow.
Guided-editing tests additionally cover retention and clearing of existing
values, multiline details, option/category movement and deletion, filtered
selection, invalid boolean and position inputs, duplicate flags and categories,
global-option conflicts, and cancellation at each option-editing stage. A second
review pseudoterminal workflow corrects options, categories, globals, and routes
without an editor, then previews and saves the result. The resulting profile
passes literal insertion checks while the instrumented target remains uninvoked.

The [third-party compatibility guide](compatibility.md) contains the complete
162-path matrix, driver activation, environment preparation, report interpretation,
and recorded validation limits. A default live run covers all three tiers
and loads the supplied drivers automatically.

```bash
python3 tests/live_compatibility.py --report tests/reports/live-programs.json
python3 tests/live_compatibility.py --tier essential --report tests/reports/essential.json
```

Reports distinguish passed, failed, skipped, and explicitly unsupported cases.
They record versions, selected executable paths, sources, warnings, platform,
Python version, and totals. Known `--case` selections retain sentinel assertions.
Every discovered flag receives an exact insertion check; selected argument counts
and excluded syntax are checked independently. Only fixed help, manual, and
version requests run. Missing targets and unsupported npm root help do not become
passes. `--require-all` makes both statuses fail the invocation.

The expanded offline corpus includes bounded captured excerpts alongside
hand-authored specimens. Regressions cover alias alignment, negation shorthand,
printed defaults, typed values, multiple required values, partially optional
placeholders, exact suffix-help routes, driver packaging, and report policy.
No compilation, package installation, cloud operation, backup, or media processing
is performed by the live harness.

The shell integration uses the documented
[Bash `bind -x` interface](https://tiswww.case.edu/php/chet/bash/bashref.html#Bash-Builtins)
in the maintainer-hosted GNU Bash reference manual.

## Argument syntax, terminal cells, and collection recovery

[test_argument_syntax.py](../tests/test_argument_syntax.py) uses independent
literal expectations for explicit forms, exact-name precedence, declared bundles,
payload protection, schema defaults/conflicts, negative values, and fixed 7-Zip
root help. The parser still excludes unsupported declarations rather than
truncating them. Generic profiles do not acquire inferred bundle arity.

[test_collection.py](../tests/test_collection.py) checks passive no-process/no-write
inspection, malformed and incomplete pairs, uncertain locks, stale review hashes,
backup manifests, symlinks/special files, inspection bounds, and guarded restoration.
Injected target/source/lock changes and parent symlink swaps exercise the checks
immediately before replacement. Interruption retains original data; repeated
successful restoration is a no-op. Real review forms preserve new metadata.

[test_syntax_terminal.py](../tests/test_syntax_terminal.py) runs the actual Bash
adapter in isolated Linux/tmux PTYs. It checks wide/combining text, right-margin
clipping, visible focus/selection, literal combining-character search, and 80 ms
fragmented navigation and unmapped Alt input with an explicit 250 ms curses
delay, resize/reopen, cancellation, character cursors, alternate
screens, and numbered scrollback. Attached-only and bundle edits use harmless
test functions. Buffer assertions supplement rendered cells, not replace them.
Existing terminal suites retain Vi, custom-binding and long-line coverage.
These checks do not establish ambiguous-width/emoji rendering, screen-reader
support, other terminals, or every Bash/Readline release.

Run `bash tests/run.sh` for the complete gate, including the rendered tests when
tmux is available. A skipped terminal suite is unverified evidence, not a pass.

The [October Linux-suite verification account](numerical-inventory/full-linux-verification.md)
records the WSL process boundaries, disposable-environment procedure and hosted
results for that revision.

For focused investigation:

```bash
python3 -B -m unittest discover -s tests -p 'test_argument_syntax.py' -v
python3 -B -m unittest discover -s tests -p 'test_collection.py' -v
python3 -B -m unittest discover -s tests -p 'test_syntax_terminal.py' -v
python3 tests/live_compatibility.py --case '7z x' --case '7zz x' --case ssh --timeout 2 --require-all --report tests/reports/syntax-live.json
```

The live harness uses reviewed root `-h` output for the static-only 7-Zip paths,
and fixed OpenSSH manual/version requests. It never extracts archives or connects
to a host. Captured fixtures, installed-version documentation, rendered terminal
evidence, and hosted CI are separate verification layers.

Keep private captures, recovery backups, caches, and reports under ignored
locations. Maintained syntax captures remain source fixtures; public assets stay
trackable. Ignore regressions cover owned `.cli-help-write-*.tmp` staging files.
The workflow lists the diagnostic, numerical, suite and package reports retained as artifacts.
Git attributes, editor whitespace rules, and Dependabot remain suitable without
new dependencies. Validate changed workflow YAML/action expressions and execute
the passive smoke locally where tooling exists; local validation is not hosted CI.

[test_syntax_collection_review.py](../tests/test_syntax_collection_review.py)
protects collection layout types, schema-first backup pairing, canonical manifest
paths, typed scan-state evidence, passive enumeration during symlink swaps, and
reason-coded bundle value errors. Malformed recovery choices retain every original
byte and reject without writes or tracebacks. The rendered syntax suite checks
that a bundle error retains the pending line, cursor and scrollback, then permits
reopening after the incomplete input is corrected.

## Verification recipes

These walkthroughs reproduce editor behavior with synthetic input in isolated shells. For recorded revisions and test selections, see [milestone checks](milestone-checks.md).

### Reviewing runtime costs

For a change to the [request or menu path](runtime-architecture.md), select the affected rows below and an unchanged control. For a proposal, identify expected extra work and label it unmeasured. For documentation alone, check examples and links. No production instrumentation, background sampling or routine full benchmark is needed.

| Changed path | Compare on the same inputs | Watch for |
| --- | --- | --- |
| Shell request or startup | Alt-H to complete frame, cancellation and accepted edit to restored buffer. Compare Bash and Zsh, short and long synthetic lines, feature off and on. | Added imports, interpreter or shell processes, bytes copied, waits, unclosed descriptors, missing response validation. |
| Profile or discovery | Small static menu, FFmpeg, fixed cache miss, hit, stale and mismatched identity as applicable. | Collection loads, identity checks, subprocess requests, parsed bytes and cache reads/writes. Preserve required probes and fallbacks. |
| Filtering or presentation | [P4 replay](menu-cost-measurements.md#repeat-p4), first and repeat key, apply, miss, Backspace, clear, exact jump, category movement and resize. Include 60×16 and 100×24. | Rows examined, new alias evaluations, extra wrapping and redraws, stale results. Check 10 seconds of idle CPU and redraws with scrolling off if the event loop changes. |
| Saved data or learning | [Storage fixtures](menu-cost-measurements.md#favourites-file-size). Compare absent, small, 1,000 and near-limit favourites. Cap recents at 1,000. Check list open, filter, no-op, confirmed edit, cancellation, failed lock and unavailable state. | Whole-file reads, decoded and retained memory, lock time, serializations, logical bytes written, syncs and replacements. Include [helper exit after reply flush](menu-cost-measurements.md#return-to-the-editor-with-recents). |

1. Pin the baseline and candidate source, profiles, fixtures, settings, interpreter, shell, terminal and filesystem. Use disposable homes with synthetic data. Compare the same workload on both versions. Isolate scaling tests that change the data size. Verify result order, frames, editor state, nonexecution and privacy before interpreting speed.
2. Start with operation counts and a focused replay. For a suspected slowdown or performance claim follow the [paired measurement plan](menu-cost-measurements.md#measurement-plan). Warm each version, alternate 40 measured pairs per primary case on a quiet host and repeat ambiguous comparisons. Use a fresh helper per open. Separate first use from repeat use and warm files from cold-start work.
3. Time complete actions with a monotonic clock. Outside the timers, measure process CPU, resident memory (`VmRSS`) and peak resident memory (`VmHWM`) at open, after interaction, after clearing and before exit. Include simultaneous process-tree proportional memory if processes change. Keep Python allocation traces separate. Repeat open, clear and cancel to detect retained state or growing descriptor counts.
4. Record **every observed increase** with absolute and relative deltas, including small changes and shifted costs. Report counts for a zero baseline. The existing review triggers are a control or interaction p95 increase above `max(5 ms, 10% of baseline)` or RSS or high-water increase above `max(2 MiB, 5% of baseline)`. The 30% FFmpeg median target applies to opening optimizations. These thresholds do not justify correctness regressions or unexpected private reads, writes, probes or unbounded growth.
5. On a repeatable increase, isolate the stage, remove duplicate work and rerun the affected comparison. If a cost remains, state its benefit, limits and decision owner. Keep unresolved findings on the [roadmap](../ROADMAP.md#conditional-decisions) and link evidence from the [handoff](development-recommendations.md#handoff-template). Keep raw synthetic samples locally under `tests/reports/`. Exclude shell text, search terms from real users and private file contents.

Use one row per affected action and metric. For latency, record median and nearest-rank p95 (38th of 40) separately. Mark missing measurements as unmeasured.

| Revision pair, fixture and sample count | Action and metric | Baseline | Candidate | Change in units and % | Explanation, decision and follow-up |
| --- | --- | --- | --- | --- | --- |
| Example scaling check, `ddd822c`, Bash, 40 pairs | F median | 20 entries, 3.71 ms | 13,500 entries, 22.80 ms | +19.09 ms, about +515% | Same revision and visible options. Reread cost grows with file size. Compare equal sizes on the next storage change. |

### Manual Bash walkthrough

Use a UTF-8 terminal with Bash 4.4+, Python 3.10+ with curses and `stty`. From the repository root, start a disposable session for bundled profiles. The clean environment keeps existing bindings and custom profile settings out of this check.

```bash
review_home=$(mktemp -d) &&
env -i HOME="$review_home" PATH="$PATH" TERM="$TERM" LC_ALL=C.UTF-8 INPUTRC=/dev/null \
  CLI_HELP_DISCOVERY=off bash --noprofile --rcfile ./bash/interactive-help.bash -i
```

Type the pending inputs below **without pressing Enter at the Bash prompt**. Use Alt-H or Escape followed by h. Enter inside the menu accepts a row or applies a search. At the prompt, use Ctrl-E then Ctrl-U to discard the whole line before the next case.

| Case | Manual steps | Expected result |
| --- | --- | --- |
| Follow a prerequisite | Open `git worktree list -z`, press `r`, then Escape. | The filter clears and `--porcelain` is selected. The original line and cursor return on cancellation. |
| Follow an opposing setting | Open `git log --mailmap --no-use-mailmap HEAD` with the cursor after `--mailmap`. Press `r`, then Escape. | Details warns about the later spelling. The jump highlights it and cancellation preserves the original edit. |
| Skip empty categories | Open `ffmpeg `, apply `audio` and refine with `bps`. Press `n` twice, then Shift+N. | Categories 2, 12, 14 and 12 appear in sequence. Both phrases remain applied. |
| Choose a value | Open `git log --pretty`, press `v`, Down, Enter. Repeat with End in the chooser. | The first edit ends with `--pretty=oneline `. The second ends with `--pretty=tformat:`, ready for more input. |
| Choose a color mode | On `git log --color HEAD -- "résumé 界"` place the cursor after `--color`. Press Alt-H, `v`, Down, Enter. | The preview shows `--color=auto`. The cursor lands before `HEAD`. Repeat with `q` twice to restore the original line and cursor. |
| Review a batch | Type `git log  HEAD -- "résumé 界"` and open help between the two spaces. In Options press `x`, Down, `x`, Shift+X, then Enter. | Review shows `--oneline --graph`. The line reads `git log --oneline --graph HEAD -- "résumé 界"` with the cursor before `HEAD`. Repeat and press Ctrl-C in review to check restoration. |
| Exact flag | Type `rsync --force`, open help, inspect the highlight, accept it once inside the menu. | The pending option stays `--force`. No command runs. |
| Midline value | Type `rsync --bwlimit "quoted path"`. Move immediately after the final `t` in `--bwlimit`. Open help and accept the highlighted row. | The line stays unchanged and the cursor moves past one space. Repeat without the suffix to check that `=` is added at the end. |
| Cancel search | Type `rsync` followed by a space. Open help, note the category, type `/zz`, press Escape, then Escape again. | First Escape restores Transfer and `--archive`. Second Escape restores the pending edit. |
| Cancel a replacement filter | Open `rsync --force`, type `/`, press Ctrl-U, type `zz` and press Escape. | The filter and highlight return to `--force`. Down selects `--no-force`. |
| Cancel after resize | With the preview enabled at 160×40, open `rsync --bwlimit`, press Shift+D twice and `]` five times. Press `/`, Ctrl-U and type `zz`. Shrink through 80 and 79 columns to 60×16, then press Escape. | Expanded Details shows “fractions are supported” for `--bwlimit=RATE`. Space advances the explanation. Enter inserts the missing `=`. |
| Explain a match | Open help after `rsync `, type `/--force`, press Enter, then ↓. | The divider changes from `Matches details` to `Matches flag`. The selected `--force` is underlined. |
| Review shortcuts | At 60×16 open help on `rsync --bwlimit`, press `?`, PageDown, Enter and Escape. | The guide shows reading and selection keys on page two. Enter leaves the guide open. Escape restores the same filtered menu. |
| Check search keys | Open help on `rsync --force`, type `/`, Ctrl-U and `?q`. Press F1 and Escape, then Escape again. | The first Escape returns to the literal search `?q`. The second restores `--force`. |
| Retrace a narrow page | At 60×16 with the preview enabled, open `rsync --bwlimit`, press →, Shift+D twice, Space, ← and →. | The path ends in Details. The flag, visible line range and passage match the page reached with Space. Press `?` and page to Current location for the full titles. |
| Search by meaning | Open help after `rsync `, type `/KiB/s`, press Enter, then Shift+D twice. | `Matches unit` stays visible for the bandwidth option at each level. Escape closes without insertion. |
| Resize while reading | Open a long FFmpeg explanation in Expanded, page down, note a phrase, shrink and grow the terminal. | The phrase stays visible where space permits. The selection, cursor and pending line survive cancellation. |

Repeat with `export CLI_HELP_NARROW_MENU=1` in the disposable shell. Use Right to enter Options and Details when needed and Left to return. Test 60×16, 79×24, 80×24 and a wide 100×24 control. Check a below-minimum resize, recovery, remapped keys and monochrome output for UI work. Use `unset CLI_HELP_NARROW_MENU` to return to the default. Exit the disposable shell from an empty prompt.

Use [rendered-screen regressions](#rendered-screen-regressions) for repeatable evidence. Capture wrapped rows, selection, cursor, history and restoration. Use fixture stubs and execution markers for nonexecution assertions. Keep generated captures in ignored reports and publish only reviewed media.

### Manual Zsh and favourites walkthrough

Use a temporary home for private saves. From the checkout on Linux with Zsh 5.9+ installed, start an interactive session. Run the source command inside that session.

```bash
review_home=$(mktemp -d) &&
env -i HOME="$review_home" PATH="$PATH" TERM="$TERM" LC_ALL=C.UTF-8 CLI_HELP_DISCOVERY=off zsh -f -i
```

```zsh
bindkey -e
source "$PWD/zsh/interactive-help.zsh"
```

Type `rsync --ar` without submitting it. Open Alt-H, press `f` and cancel. Confirm the original input and cursor. Open again, press `F` and Enter to jump to `--archive`, then Enter inside the menu to apply the choice. Discard the pending line. Exit from an empty prompt. To verify cross-shell behaviour, use the Bash command above with the same `review_home`, omitting the assignment that creates a new directory. Remove the saved item with `f` in the list and verify the empty list in Zsh with the same home. Keep these test directories separate from real user data.

For ordering, save `--verbose` and `--archive` in this order in a fresh test
home. In **F**, navigate to `--archive`, press **T**, then **Esc** and
confirm the old order. Repeat with Enter, cancel the menu and reopen in the
other shell. Confirm `--archive` appears first. Search the list for `tree`,
apply it and press **s**. Check the summary match. Jump back to the menu,
apply `--ar`, press **&**, type `tree` and resize before applying. Verify
the same row and the unchanged editor on cancellation. Use the [privacy
controls](usage.md#inspect-or-clear-saved-options) only inside the disposable
environment.

### Focused host checks

Follow the [sandbox requirements](#isolated-local-debugging). Commands assume a prepared Linux host with Bubblewrap, GCC, Git and tmux. For shell work, also supply [Zsh in the test environment](#favourites-and-shell-integration). The runner copies tracked working-tree files. Add one `--include PATH` before the command separator for each required untracked input.

Example selection with standard preflight. Check the names at the current revision.

```bash
python3 -I tests/run_sandbox.py -- bash tests/run.sh --selected \
  test_core test_menu_levels test_parser_association test_discovery_cloud_tools \
  test_documentation_links test_terminal_screen test_bash_pty \
  test_context_diagnostics test_presentation_descriptions
```

For a smaller iteration, use the same command prefix through `--selected` followed by the relevant module names. Add tests for the new behavior. The groups below supplement the review selection.

| Work | Relevant modules |
| --- | --- |
| Selection, reading, layout and visible matches | `test_menu_levels test_numerical_presentation test_terminal_screen test_terminal_sanitization` |
| Parser scope and descriptions | `test_parser_association test_discovery_cloud_tools test_display_regression_terminal test_documentation_preservation test_program_corpus` |
| Argument forms and buffer edits | `test_argument_syntax test_invocation_expansion test_bash_pty test_syntax_terminal` |
| Favourites, recent options, privacy and shell transport | `test_favourites test_recent_options test_context_diagnostics test_bash_pty test_zsh test_installation test_update test_release_snapshot test_release_terminal` |
| Diagnostics, collections and edits | `test_context_diagnostics test_collection test_review_workflows test_numerical_authoring` |
| Selector and workflow changes | `test_impacted_suite test_timed_unittest test_ci_shards test_documentation_links` |

For an eligible local change, inspect the proposed selection before running it. Use the same base, target and included fixtures in both commands. A clean checkout compared to HEAD has no change to classify.

```bash
python3 -I tests/run_sandbox.py --target host --suite impacted --base HEAD --explain
python3 -I tests/run_sandbox.py --target host --suite impacted --base HEAD
```

### Batch and release verification

**Documentation.** Check navigation, anchors, examples and whitespace. With Lychee on PATH, run the [offline check](#continuous-integration). Check untracked files separately for whitespace until tracked.

```bash
git diff --check
git ls-files --cached --others --exclude-standard -z -- '*.md' |
  xargs -0 -r lychee --config lychee.toml --offline --no-progress
```

**Runtime or provider inputs.** Reconcile source facts and review fingerprints before refreshing them. Run both profile collections and the strict numerical check. Resolve stale reviews against the underlying evidence.

```bash
python3 -B cli_help/main.py --check
CLI_HELP_DRIVERS="$PWD/config/drivers.example" python3 -B cli_help/main.py --check
python3 -B scripts/check_numerical_coverage.py --mode strict --summary
```

Follow the [audit procedure](../ROADMAP.md#how-to-audit-a-batch) for program changes and [candidate checks](release-candidate.md#final-source-and-package-checks) before a release.
