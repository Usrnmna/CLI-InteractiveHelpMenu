# Development recommendations

[Roadmap](../ROADMAP.md) · [Completed development](completed-development.md) · [Engineering guide](development.md) · [Verification records](audit-history.md)

## Choose a task

**Review the [R5 publication checklist](../ROADMAP.md#local-v070-alpha-candidate).** The [selected build](release-candidate.md#v070-alpha-local-candidate) includes the runtime at `3127347` and the Ubuntu documentation retry fix at `0fa143f`. Use the R5 artifacts and exact-package results together. R4 remains the comparison baseline. Match the intended commit and first-build hashes to the local handoff before publication. Keep further engineering changes separate from the frozen candidate.

For the next engineering review, use the [terminal measurements](audit-history.md#search-navigation-and-git-guidance) to isolate the remaining cost of full discovery walks.

1. Use the latest matching [offline reports](development.md#prepared-offline-audits). Group case seconds for `test_discovery_tier_terminal` and `test_essential_terminal` separately from syntax tests. Compare the same IDs, outcomes and skip reasons. The two fixed-size filter waits were already addressed.
2. Repeat the long Clang route, short Docker Compose route and rejected npm control. Separate helper startup, row walks, redraw polling, detail scrolling and cleanup. Check the observed variation on Python 3.10 before attributing wall time to a specific wait.
3. Only change a wait if a complete frame can be identified reliably and the gain exceeds repeat variation. Retain every route, probe, page, counter, editor and timeout check. Preserve stable captures across resize, history, cursor and alternate-screen transitions. Follow the [terminal test procedure](test-selection-plan.md#fixed-size-filter-checks).

Keep [matching reuse](menu-cost-measurements.md#p5-filtered-rows-within-a-frame) confined to one draw. Repeat the sparse and ordinary controls after changing search or layout. Extend [advisory Git links](git-log-manual-inventory.md#mailmap-order) only with a reviewed, unambiguous pair and agreement across packaged clients. Revisit [provider findings](../ROADMAP.md#unresolved-provider-findings) only with matching evidence.

Current development excludes human trials, polls, surveys, background tests and substitute feedback collection. Keep [learning deferred](#h1b-popularity-and-combinations). The [synthetic comparison](recent-option-usability.md#would-frequency-help) found a cost in switching routinely to frequency order in all five sequences.

## Current boundaries

- [Favourites](usage.md#personal-favourites) are shared by Bash and Zsh. They append in save order until a confirmed manual move. [Recents](usage.md#recent-options) are off by default. When enabled they keep up to 20 distinct spellings per command and 1,000 overall, newest first. Both files store readable identities locally. [Privacy status](usage.md#inspect-or-clear-saved-options) skips both. Inspection and removal explicitly select one store. Disabling recency retains its file.
- The helper can observe a validated single-option reply after a successful flush. It cannot confirm shell application or execution. Existing recents discard repetitions. They cannot supply historical frequencies or establish that switches were used together.
- [Shell integration](runtime-architecture.md) passes a bounded UTF-8 request through fd 3 on the configured shortcut. Retain legacy direct callers until a separate compatibility review. Reject mixed requests and never retry through the environment. The editor owns the pending line and cursor. Bash and split view remain the defaults. Linux Zsh is available with `--shell zsh`. At 60–79 columns, `CLI_HELP_NARROW_MENU=1` enables separate screens. Preserve cancellation, explicit review, literal insertion, existing argument protections and separate confirmation at the shell prompt. Keep pending input out of discovery probes.

## Runtime cost limits

Use the [current data flow](runtime-architecture.md) and [measured storage and search costs](menu-cost-measurements.md#storage-and-search-costs) when scoping a change. Use the [checkout comparison](menu-cost-measurements.md#search-and-private-list-comparison) to separate existing costs from new work.

- **At opening**, keep optional imports and state behind their activation checks. Preserve the existing favourite status snapshot and lazy recent-list read. Avoid a second copy of profile text, a startup scan for suggestions or a new persistent index.
- **While browsing**, use the current profile, list snapshot and selected row. Filtering, paging, resizing and help should add no private file access, discovery probes, cache writes or subprocesses. Preserve idle frame reuse and the existing scroll and resize behavior. Reuse prepared text. Recheck the editable phrase against the fixed phrase’s matches because a longer unit alias can introduce new results. Avoid a global count. Preview favourite moves in memory and compare the command snapshot under lock before a single confirmed write.
- **On acceptance**, measure through the return of the editable prompt. Both shells wait for helper exit. [Updating 1,000 recents](menu-cost-measurements.md#return-to-the-editor-with-recents) added about 17 ms for a changed entry. Avoid a second synchronous store update for suggestions. Keep cancellation free of automatic writes. Never trade validation, privacy or atomic replacement for speed.

For a measured increase, follow the [resource review procedure](development.md#reviewing-runtime-costs) and record the decision in the [handoff](#handoff-template).

## H1b Popularity and combinations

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

Budget both the encoded state passed between invocations and its decoded working set. Limit entries and total bytes. Update only the affected command, decay only when due and compute suggestions only when requested. Do not rescore on redraw.

### H1b.4 Encrypted persistent preferences

**Deferred, independent opt-in.** Decide retention, migration, dependencies and headless behavior before introducing a new file. Use a maintained [authenticated encryption library](https://doc.libsodium.org/secret-key_cryptography/secretbox) with library-managed key generation and correct nonce handling. Authenticate the format version and identity mapping. Keep key material separate in an OS credential service such as [Secret Service](https://specifications.freedesktop.org/secret-service/latest/), never in the state directory, source, arguments or environment.

If credentials are unavailable or locked, or authentication fails, skip persistence, preserve the encrypted file and keep ordinary editing available. Never downgrade to plaintext. Specify key loss, rotation, recovery, erasure and explicit migration. Keep optional dependencies out of the disabled and session paths. Test locked or missing credentials, damaged data, interrupted writes, concurrent updates, upgrades and erasure. Check that no plaintext copies or key material appear in temporary files, backups or logs.

Measure credential access, decryption, validation, encryption and replacement separately, including locked and unavailable services. Bound waits and avoid repeated service calls per key. Keep the security requirements if this proves expensive and defer persistence.

### H1b.6 Learned combinations

**Deferred separately.** Do not infer co-use from adjacent selections or learn from ordinary history. A future decision would need a distinct opt-in for explicitly confirmed, reviewed multi-switch edits, an exception to the single-option boundary, bounded sparse per-command relationships, expiry, erasure and an explanation for every suggestion. Never use popularity as proof of compatibility.

For any future learning experiment, bound the number of retained pairs per command and overall. FFmpeg alone has 1,759 rows and 1,546,161 distinct unordered pairs. At one byte per score, a dense pair table costs about 1.47 MiB before identities or metadata, versus 1,759 bytes for single scores. This calculation excludes runtime object overhead.

### H1c Command-line recall

**Indefinitely deferred.** Full lines can contain secrets. Leave native history to the shell. Reopening this proposal would require a specific gap in native history and a separate decision on session-only scope, exposure, exclusions, erasure, explicit replacement and cancellation. Do not import, index or duplicate history, send recalled text to probes or implement automatic buffer replacement. Any future review should use synthetic lines only. Require a preview, restore the buffer and cursor on cancellation, reject multiline and control characters and verify no execution in either shell.

## Maintainer and agent workflow

1. Read the applicable local `AGENTS.md` instructions and the [roadmap](../ROADMAP.md). Inspect the checkout, current revision and `VERSION`. Distinguish review from implementation and preserve unrelated work. Obtain approval for architecture, ownership, deployment, grammar and collection changes before implementation or costly verification.
2. Identify the exact behavior, evidence and decision owner. Record a decision as approved only when explicitly given. Reproduce the case on unchanged inputs and resolve any discrepancy with the historical result. Use the [engineering guide](development.md) for repository procedures and the [audit policy](../ROADMAP.md#how-to-audit-a-batch) for verification. Match the [recorded offline results](audit-history.md#search-navigation-and-git-guidance) to the exact source and fixture snapshot before using them as evidence.
3. Keep pending text out of diagnostics and discovery. Use [fixed probes](discovery-and-safety.md) and treat failures and timeouts as missing evidence. Respect [argument syntax](argument-syntax.md), quotes, attached values, required operands, `--` and child-command boundaries. Never execute the pending command. On rejection or cancellation preserve the editor buffer and character cursor.
4. Use [open findings](../ROADMAP.md#unresolved-provider-findings) for provider changes and [release decisions](../ROADMAP.md#release-follow-ups) for packaging. Leave commits, tags, pushes and publication to the maintainer unless separately authorized.

For local reproduction, use the [Bash walkthrough](development.md#manual-bash-walkthrough), [Zsh walkthrough](development.md#manual-zsh-and-favourites-walkthrough) or [focused checks](development.md#focused-host-checks). Compare observed behavior against the selected task's acceptance criteria.

### Agent assignment

```text
Read AGENTS.md, ROADMAP.md and the relevant section of docs/development-recommendations.md.
Scope the work to [review only / implement the specified change].
The desired outcome is [behavior]. Preserve [constraints and unrelated changes].
Reproduce [case] at the current revision. Check the relevant source and tests.
Run [focused checks]. Review affected runtime costs and report the evidence using the handoff template.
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
Resource changes by action, baseline and candidate, increases, decision and follow-up
Evidence links, remaining decision or reopening condition
```
