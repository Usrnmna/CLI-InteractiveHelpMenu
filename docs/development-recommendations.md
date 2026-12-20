# Development recommendations

[Roadmap](../ROADMAP.md) · [Completed development](completed-development.md) · [Engineering guide](development.md) · [Verification records](audit-history.md)

## Choose a task

**Decide whether to let users put their most useful favourites first.** Manual ordering can shorten the route to a frequently reused option without tracking usage. The [existing comparison](recent-option-usability.md#would-frequency-help) found that always switching to frequency order cost more actions in all five synthetic sequences. In the stable sequence, choosing the frequency view selectively saved six actions and an existing favourite saved nine. These observations cannot establish typical usage or preferences.

| Work | Recommendation | Decision required before implementation |
| --- | --- | --- |
| [H1b.1 · Manual ordering](#h1b1-manual-favourite-ordering) | First choice for improving recall | Accept ordering and filtered-list semantics and select conflict-free controls. |
| [H1b.2 · Privacy controls](#h1b2-privacy-controls-and-data-boundaries) | High priority | Decide which local status, inspection and erasure operations to expose. |
| [S5 · Shell request transport](#s5-shell-request-transport) | High priority | Approve the architecture, compatibility policy and input bounds before changing either adapter. |
| [H1b.3–H1b.6 · Optional personalization](#h1b-popularity-and-combinations) | Defer learning. Consider reviewed relationships when there is a specific need. | Separate decisions for session state, persistence, profile changes and combinations. |
| [Release handoff](../ROADMAP.md#local-v070-alpha-candidate) | Resolve before publishing | Select the intended source and permissions or qualify a fresh candidate. |

These are proposals. No new shortcut, storage format, privacy command, dependency, version or transport is approved by this plan. Current development excludes human trials, polls, surveys, background tests and substitute feedback collection.

## Current boundaries

- [Favourites](usage.md#personal-favourites) are explicit, stored in save order and shared by Bash and Zsh. [Recents](usage.md#recent-options) are off by default. When enabled they keep up to 20 distinct spellings per command and 1,000 overall, newest first. Both files currently store readable identities locally. Disabling recency retains its file.
- The helper can observe a validated single-option reply after a successful flush. It cannot confirm shell application or execution. Existing recents discard repetitions. They cannot supply historical frequencies or establish that switches were used together.
- [Shell integration](runtime-architecture.md) starts a helper on the configured shortcut. The editor owns the pending line and cursor. Bash and split view remain the defaults. Linux Zsh is available with `--shell zsh`. At 60–79 columns, `CLI_HELP_NARROW_MENU=1` enables separate screens. Preserve cancellation, explicit review, literal insertion, existing argument protections and separate confirmation at the shell prompt. Keep pending input out of discovery probes.

## H1b Popularity and combinations

### H1b.1 Manual favourite ordering

**Goal.** Make a preferred spelling reachable at the top of **F**, even after other options are saved. Leave **R**, ordinary search, command profiles and existing favourite membership unchanged.

1. In the [list panel](../cli_help/ui.py), offer configurable move up, move down, first and last actions for favourites only. Candidate keys are `K`, `J`, `T` and `B` respectively. Check the [binding rules](usage.md#configurable-keybindings) and existing configurations first. Respect older remaps, advertise only usable bindings and keep printable keys literal while typing.
2. Keep Home and End for navigation. Require an unfiltered list for reordering. Explain how to clear an applied filter before moving an entry. Follow the selected spelling across movement, paging and resize. Permit stale rows to move or be removed, never to insert. Empty lists, one entry and moves beyond an endpoint must leave the file unchanged.
3. In the [store](../cli_help/favourites.py), reuse the ordered records and existing private, locked, atomic update path. Address the exact command path and spelling. Reread under lock, preserve other commands and concurrent changes, and refresh rather than resurrect a deleted entry or move the wrong neighbor. On contention or write failure keep the last valid data and report the failure without editing the shell.
4. Preserve initial save order until an explicit move. New favourites append. A committed move survives menu cancellation like an explicit save. Retain the current file format with no migration, counters or timestamps.

**Acceptance.** Verify movement, endpoints, no-op writes, a stale row, filter recovery, conflicting remaps, 60/79/80-column transitions and interleaved sessions. Reopen in the other shell, confirm the saved order and compare the pending line and character cursor on jump, acceptance and cancellation. Start with [favourites](../tests/test_favourites.py), [recent options](../tests/test_recent_options.py), [menu](../tests/test_menu_levels.py) and [shell](../tests/test_zsh.py) regressions.

### H1b.2 Privacy controls and data boundaries

**Goal.** Make current local storage understandable and independently controllable, including when recording is disabled. Retain manual favourites without enabling learning. Do not introduce a preference database as part of these controls.

- **Status.** Propose a passive `--privacy-status` operation showing effective settings, scope, retention and protection. Distinguish disabled recording from erased data. Default output should omit identities, paths, values and secrets. Avoid automatic private-file reads, discovery, cache creation and credential prompts. Report unknown availability if it was not checked.
- **Inspection and deletion.** Preserve [existing recent clearing commands](usage.md#recent-options). Require explicit local requests for identity-level inspection or removal. Support one identity, one exact command path or all records in the selected store. Specify unambiguous handling for spellings beginning with a dash. Never delete favourites when clearing recents or later weights. Define what happens on disable, downgrade, update and uninstall. Disclose retained files and backup limits.
- **Existing plaintext.** Document the exposure of favourites and recents. Decide separately whether to offer encryption or migration of these files. Protect the last readable copy on failure and never silently enroll an existing user. Encrypting future weights alone would leave these stores readable.
- **Verification.** Check disabled and enabled states, corrupted or foreign files, links, wrong modes, concurrent changes, busy locks, failed writes and deletion without creating absent state. Use synthetic markers to check both output streams, diagnostics, reports and child environments. Inspect [argument handling](../cli_help/main.py), [diagnostics](../tests/test_context_diagnostics.py), [storage](../tests/test_recent_options.py) and [installation](../tests/test_installation.py).

### Recommended security defaults

| Boundary | Proposed rule |
| --- | --- |
| Activation | Learning off by default, independent of recents and favourites. No shell history access, global key listeners, command monitoring, clipboard capture, background service, telemetry or network transfer of preferences. |
| Eligible input | Only an explicitly accepted, validated, successfully emitted single option from a trusted bundled profile. Pass an allowlisted command ID and option ID to scoring. Keep aliases and trailing `=` distinct. Exclude custom and discovered data, previews, marked batches, navigation, search, cancellation, failures and manual shell input. |
| Data minimization | No lines, operands, argument values, paths from user input, keystrokes, timestamps, event sequences or command output. Never backfill from recents or history. Keep private state out of diagnostics, exports, fixtures and release artifacts. |
| Integrity | Retain owner checks, private directories (0700), regular files (0600), link rejection, bounded parsing, locking and atomic replacement. Reject invalid state without silently resetting it. Storage failure must preserve an otherwise valid edit. |
| Confidentiality | A vector summarizes usage. Weights and IDs can disclose interests through the public profiles. Treat them as sensitive. File permissions and encryption cannot guarantee protection against compromised code, a privileged attacker or a process with access to the same unlocked credentials. |
| Control | Make any enabled mode visible. Support explicit inspection, independent erasure and disabling. Never auto-apply suggestions, reorder the pending command or let preference scores override reviewed syntax. |

### H1b.3 Session-only weighted preferences

**Deferred.** Reopen only for a concrete need that manual ordering and recency cannot meet. Session mode would be the preferred opt-in learning mode. Each invocation currently starts a fresh Python process. Decide who owns state across invocations before implementation. A bounded, non-exported shell variable is a candidate requiring explicit architecture approval. Specify reset on shell exit, subshell behavior and limits. Avoid a daemon or disk-backed fallback. Process memory can still be exposed through dumps or swap.

Use a per-command vector of stable, versioned bundled identities. Keep one bounded score per eligible identity and only the limited counter needed for decay. Do not retain individual selections, exact totals or a sequence of earlier vectors. Never use mutable row positions or recycle a removed ID for another spelling. Proposed starting values are unsigned scores from 0 to 255, a saturating increment of 4, and decay to three quarters rounded down every 32 eligible selections per command. Discard zero scores. These parameters are unvalidated. Inactivity alone would not expire data. Define tie-breaking, caps, ageing order and profile upgrades before adoption. Keep ordinary recall newest-first and recommendations advisory. Use fixed synthetic selections to check saturation, decay, ties, resets, aliases, deletion and failed emission. Verify that no preference data reaches the filesystem or child environments.

### H1b.4 Encrypted persistent preferences

**Deferred, independent opt-in.** Decide retention, migration, dependencies and headless behavior before introducing a new file. Use a maintained [authenticated encryption library](https://doc.libsodium.org/secret-key_cryptography/secretbox) with library-managed key generation and correct nonce handling. Authenticate the format version and identity mapping. Keep key material separate in an OS credential service such as [Secret Service](https://specifications.freedesktop.org/secret-service/latest/), never in the state directory, source, arguments or environment.

If credentials are unavailable or locked, or authentication fails, skip persistence, preserve the encrypted file and keep ordinary editing available. Never downgrade to plaintext. Specify key loss, rotation, recovery, erasure and explicit migration. Keep optional dependencies out of the disabled and session paths. Test locked or missing credentials, damaged data, interrupted writes, concurrent updates, upgrades and erasure. Check that no plaintext copies or key material appear in temporary files, backups or logs.

### H1b.5 Reviewed option relationships

**Preferred over learned combinations.** Start only with a named command and authoritative source for a prerequisite, conflict or useful companion. Reuse [reviewed Git controls](usage.md#git-option-controls) where applicable. Explain each relationship, check aliases, order and argument boundaries, and require explicit review before insertion. Changes to profile grammar or ownership require approval. No usage data is needed.

### H1b.6 Learned combinations

**Deferred separately.** Do not infer co-use from adjacent selections or learn from ordinary history. A future decision would need a distinct opt-in for explicitly confirmed, reviewed multi-switch edits, an exception to the single-option boundary, bounded sparse per-command relationships, expiry, erasure and an explanation for every suggestion. Never use popularity as proof of compatibility.

### H1c Command-line recall

**Indefinitely deferred.** Full lines can contain secrets. Leave native history to the shell. Reopening this proposal would require a specific gap in native history and a separate decision on session-only scope, exposure, exclusions, erasure, explicit replacement and cancellation. Do not import, index or duplicate history, send recalled text to probes or implement automatic buffer replacement. Any future review should use synthetic lines only. Require a preview, restore the buffer and cursor on cancellation, reject multiline and control characters and verify no execution in either shell.

## S5 Shell request transport

**Decision before implementation.** The [Bash](../bash/interactive-help.bash) and [Zsh](../zsh/interactive-help.zsh) widgets currently pass the pending line and character cursor in `CLI_HELP_LINE` and `CLI_HELP_POINT`. On Linux the [initial environment](https://man7.org/linux/man-pages/man5/proc_pid_environ.5.html) may be readable subject to process access controls. Removing a variable after launch does not reliably remove it from that initial view. The objective is to reduce exposure during an explicit request. The shell and helper still need the line to perform the edit.

1. **Select a transport.** Prefer a dedicated one-shot pipe with a specified descriptor. Decide the request format, byte limit, encoding, decimal character-offset bounds, framing and EOF rules. Keep terminal I/O on the controlling terminal and preserve the existing two-field reply and adapter validation. Avoid shell arguments, exported buffers, temporary files and evaluation of input.
2. **Define compatibility.** Inventory both widgets, the [entry point](../cli_help/main.py), native launcher, installed copies and passive `--explain` callers. Decide explicitly which legacy invocations remain supported and for how long. Reject mixed or ambiguous input. A failed pipe must never silently retry through the environment.
3. **Contain the request.** Remove inherited request variables at launch. Close unused ends, consume and close the request before running any probe and limit [descriptor inheritance](https://docs.python.org/3/library/subprocess.html#subprocess.Popen). Use fixed permitted probe arguments and sanitized environments. Ensure interrupts, multiline input, truncation, early exit and invalid lengths cannot cause blocking, partial edits or input disclosure.
4. **Verify the boundary.** Use synthetic markers in isolated [Bash](../tests/test_bash_pty.py) and [Zsh](../tests/test_zsh.py) sessions. Check the helper's initial arguments and environment, child descriptors, probe requests, output and diagnostics. Compare status, response bytes, quoted suffixes, multibyte cursors, scrollback, cancellation and no execution. Include [terminal](../tests/test_terminal_screen.py), [discovery](../tests/test_discovery.py), [passive](../tests/test_context_diagnostics.py) and [installed adapter](../tests/test_release_terminal.py) checks. Keep compatibility claims limited to exercised versions.

## Maintainer and agent workflow

1. Read [AGENTS.md](../AGENTS.md) and the [roadmap](../ROADMAP.md). Inspect the checkout, current revision and `VERSION`. Distinguish review from implementation and preserve unrelated work. Obtain approval for architecture, ownership, deployment, grammar and collection changes before implementation or costly verification.
2. Identify the exact behavior, evidence and decision owner. Record a decision as approved only when explicitly given. Reproduce the case on unchanged inputs and resolve any discrepancy with the historical result. Use the [engineering guide](development.md) for repository procedures and the [audit policy](../ROADMAP.md#how-to-audit-a-batch) for verification. The [U7 results](audit-history.md#final-u7-offline-runs) are the latest recorded full local comparison, not a qualification of later inputs.
3. Keep pending text out of diagnostics and discovery. Use [fixed probes](discovery-and-safety.md) and treat failures and timeouts as missing evidence. Respect [argument syntax](argument-syntax.md), quotes, attached values, required operands, `--` and child-command boundaries. Never execute the pending command. On rejection or cancellation preserve the editor buffer and character cursor.
4. Use [open findings](../ROADMAP.md#unresolved-provider-findings) for provider changes and [release decisions](../ROADMAP.md#release-follow-ups) for packaging. Leave commits, tags, pushes and publication to the maintainer unless separately authorized.

For local reproduction, use the [Bash walkthrough](development.md#manual-bash-walkthrough), [Zsh walkthrough](development.md#manual-zsh-and-favourites-walkthrough) or [focused checks](development.md#focused-host-checks). Compare observed behavior against the selected task's acceptance criteria.

### Agent assignment

```text
Read AGENTS.md, ROADMAP.md and task [ID] in docs/development-recommendations.md.
Scope the work to [review only / implement the specified change].
The desired outcome is [behavior]. Preserve [constraints and unrelated changes].
Reproduce [case] at the current revision. Check the relevant source and tests.
Run [focused checks] and report the evidence using the handoff template.
Identify any decision still needed. Leave unrelated tasks and release actions untouched.
```

## Handoff template

Record the applicable fields in the roadmap or linked audit. Keep local transcripts under `tests/reports/`.

```text
Task ID, requested outcome and explicit decisions
Revision, working-tree changes, target and inputs
Reproduction, expected result and observed result
Files changed and preserved behavior
Verification scope, outcomes, skips and limitations
Evidence links, remaining decision or reopening condition
```
