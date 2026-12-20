# Development recommendations

[Roadmap](../ROADMAP.md) · [Completed development](completed-development.md) · [Engineering guide](development.md) · [Verification records](audit-history.md)

## Choose a task

**Start with [U11](#u11-keep-the-edited-end-of-a-filter-visible).** Keep the edited end of a long query visible in all three search prompts. The [completed work](completed-development.md#after-the-candidate) now includes strict Zsh replies, private file exclusions, a fresh [local candidate](release-candidate.md#v070-alpha-local-candidate) and [exact-package audits](development.md#exact-package-inputs). Follow the [release checklist](../ROADMAP.md#local-v070-alpha-candidate) before publishing.

| Priority | Task | Outcome |
| --- | --- | --- |
| Browser usability | [U11 · Visible input](#u11-keep-the-edited-end-of-a-filter-visible) and [U12 · Matching categories](#u12-move-between-matching-categories) | See each newly typed character and reach sparse matches directly. |
| Reviewed guidance | [H1b.5 · Git log](#h1b5-reviewed-option-relationships) | Explain one pair of opposing effects with their aliases. |
| Measure first | [T4 · Terminal test time](#t4-profile-the-shared-terminal-checks) and [P5 · Repeated matching](#p5-measure-repeated-matching-within-one-frame) | Reduce time spent waiting for terminal tests and repeating searches within a redraw. |

These are recommendations. New shortcuts and further implementation remain open. Current development excludes human trials, polls, surveys, background tests and substitute feedback collection. Revisit [provider findings](../ROADMAP.md#unresolved-provider-findings) only with matching evidence. Keep [learning deferred](#h1b-popularity-and-combinations). The [synthetic comparison](recent-option-usability.md#would-frequency-help) found a cost in switching routinely to frequency order in all five sequences.

## Browser improvements

### U11 Keep the edited end of a filter visible

At 60×16, editing a second phrase of 55 `x` characters followed by `Z` after `audio` showed a trailing ellipsis and hid the `Z`. The same happened in all-fields searches in Favourites and Recent options. A 100×24 control showed the last character. These are [simulated screen](../tests/test_numerical_presentation.py) results.

1. In [Browser.filter_label and OptionListPanel.draw](../cli_help/ui.py), keep the scope, editing cue and end of the active phrase visible. Clip the fixed phrase first and indicate omitted text on the left of the active phrase. Share the cell-width calculation. Preserve the complete query for matching.
2. Check typing, Backspace, clear, apply, Escape and resize at 60, 79, 80 and 100 columns in both layouts. Include wide and combining characters, two phrases, both list scopes and a no-match case. Preserve the selected spelling, match reasons, result order and row capacity. Cover [menu cells](../tests/test_menu_levels.py), [list panels](../tests/test_recent_options.py) and both real editors. No new key or file access is needed.

### U12 Move between matching categories

On the bundled FFmpeg menu, `audio` refined by `bps` yielded six matches in categories 2, 12 and 14 of 42. In split view, moving from category 2 to 12 takes ten Right presses. A dedicated next-match action could reach it in one.

1. Propose remappable `n` and `N` for the next and previous nonempty category after applying a filter. Keep existing arrows, Tab and exact jump unchanged. Respect existing custom bindings. Printable keys stay literal while typing. Limit the actions to the main Options view and expose them in contextual help.
2. Scan on demand in profile order with [Browser.options](../cli_help/ui.py). Stop at the first matching category, select its first match and reset the reading position. At either end retain the selection and explain that no further category matches. Keep both phrases, scope and Git marks. Do not insert, wrap, count all matches or build a global index.
3. Verify forward and reverse traversal, adjacent matches, zero and one matching category, exact jump, remaps, cancellation and resizing. Replay `bps` alone (categories 2, 12, 14, 24 and 26), then add a sparse miss. Measure the worst no-destination scan as well as a nearby hit. Preserve the [default split layout](usage.md#narrow-menu-preview) and guided navigation.

## Optimization opportunities

### T4 Profile the shared terminal checks

Two modules share [DiscoveryScreenChecks.exercise](../tests/test_essential_terminal.py). Together they account for about 45–46% of the last full runs. The [discovery tier](../tests/test_discovery_tier_terminal.py) and essential cases use independent fixtures. [Syntax checks](../tests/test_syntax_terminal.py) add considerable time but have different coverage.

| Target | Full run (s) | Discovery tier and essential (s) | All three modules (s) | All three as % of full run |
| --- | ---: | ---: | ---: | ---: |
| `host` | 2,953.11 | 1,360.00 | 1,775.87 | 60.1% |
| `noble310` | 3,289.66 | 1,482.22 | 1,931.94 | 58.7% |
| `noble312` | 2,980.34 | 1,347.72 | 1,762.16 | 59.1% |

To reproduce, use each [full audit](audit-history.md#final-search-and-privacy-runs) summary under `tests/reports/timing/`. Sum `cases[].seconds` by the module prefix of `test` for `test_discovery_tier_terminal`, `test_essential_terminal` and `test_syntax_terminal`. Divide by top-level `seconds` including preflight. This identifies where time was spent. The removable portion is unknown.

1. Instrument a representative successful walk and a rejected route locally. Separate setup, fixed discovery, helper launches, tmux calls, redraw polling, the two small edits and cleanup. Include a long route such as `test_next_clang` and a short control.
2. If waits dominate, try narrower completion predicates only for fixed-size transitions with a known complete frame. [Previous work](test-selection-plan.md#3-make-the-complete-checks-cheaper) already reduced polling for row walks. Retain stable captures for geometry, history, cursor and alternate-screen transitions. Never shorten a timeout just to improve timings.
3. Repeat matched focused runs on all targets. Require savings beyond run variation with identical case IDs, frames, probes, buffer checks, outcomes and skip reasons. Test stale and partial frames and timeouts with [terminal controls](../tests/test_terminal_screen.py). Keep the full unsharded suite, independent cases and failure reporting. Close the experiment without changing the harness if the benefit is unclear.

### P5 Measure repeated matching within one frame

In a warm [simulated draw](../tests/test_menu_levels.py) of FFmpeg category 2 with `audio` fixed and `bps` applied, [Browser.matching](../cli_help/ui.py) examined the same 10 category rows for `audio` and the same five candidates for `bps` three times each at 100×24 split and twice at 60×16 guided. The [paired measurements](menu-cost-measurements.md#search-and-private-list-comparison) already show fast interaction. Repetition alone is insufficient reason to add a cache.

1. Count matching calls and rows examined separately from timing. Compare a large selected category, a sparse two-phrase match, a miss, a unit alias and names only. Include selection movement and resize.
2. First try passing the current filtered rows or their length to the visible category counter and action bar during that draw. Discard references after drawing. Preserve the current lazy alias work and fresh evaluation when the query changes. The 18 `bp` matches and nine `bps` matches are disjoint.
3. Use the [paired replay](menu-cost-measurements.md#repeat-p4) and [cost limits](#runtime-cost-limits). Keep a change only for repeatable end-to-end benefit with identical rendered cells, order, exact jump and cancellation. Avoid cross-frame caches, a second search index and additional private reads. Leave the current implementation in place if timings overlap.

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

### H1b.5 Reviewed option relationships

**Start with the bundled `git log` mailmap controls.** The [reviewed inventory](git-log-manual-inventory.md#selectable-inventory) groups `--mailmap` with `--use-mailmap` and `--no-mailmap` with `--no-use-mailmap`. [GitChoices](../cli_help/git_choices.py) checks duplicates and conflicts for marked switches. Its relationship method returns no hint for these four rows. The [existing controls](usage.md#git-option-controls) already support a related-row jump.

1. Confirm the opposing effects and both spelling orders against the [listed primary references](git-log-manual-inventory.md#sources-and-scope) and [packaged clients](../tests/test_git_commit_log_packaged.py) on synthetic commits. Use an order-specific hint only if supported versions agree. Otherwise describe the counterpart without predicting precedence.
2. Show a short advisory for the selected row. Resolve `r` to a real counterpart. Preserve literal insertion, existing mark eligibility, duplicate checks and explicit review. No automatic replacement, new profile grammar, extra probes during browsing or usage data.
3. Exercise all spellings, repeats, both sides of the cursor, quoted operands, unknown arguments, `--`, filtered jumps, Escape and custom or discovered profiles in [Git tests](../tests/test_git_choices.py) and both shells. Suppress context-specific claims for ambiguous boundaries. Keep lookups local to the selected command and row.

### H1b.6 Learned combinations

**Deferred separately.** Do not infer co-use from adjacent selections or learn from ordinary history. A future decision would need a distinct opt-in for explicitly confirmed, reviewed multi-switch edits, an exception to the single-option boundary, bounded sparse per-command relationships, expiry, erasure and an explanation for every suggestion. Never use popularity as proof of compatibility.

For any future learning experiment, bound the number of retained pairs per command and overall. FFmpeg alone has 1,759 rows and 1,546,161 distinct unordered pairs. At one byte per score, a dense pair table costs about 1.47 MiB before identities or metadata, versus 1,759 bytes for single scores. This calculation excludes runtime object overhead.

### H1c Command-line recall

**Indefinitely deferred.** Full lines can contain secrets. Leave native history to the shell. Reopening this proposal would require a specific gap in native history and a separate decision on session-only scope, exposure, exclusions, erasure, explicit replacement and cancellation. Do not import, index or duplicate history, send recalled text to probes or implement automatic buffer replacement. Any future review should use synthetic lines only. Require a preview, restore the buffer and cursor on cancellation, reject multiline and control characters and verify no execution in either shell.

## Maintainer and agent workflow

1. Read [AGENTS.md](../AGENTS.md) and the [roadmap](../ROADMAP.md). Inspect the checkout, current revision and `VERSION`. Distinguish review from implementation and preserve unrelated work. Obtain approval for architecture, ownership, deployment, grammar and collection changes before implementation or costly verification.
2. Identify the exact behavior, evidence and decision owner. Record a decision as approved only when explicitly given. Reproduce the case on unchanged inputs and resolve any discrepancy with the historical result. Use the [engineering guide](development.md) for repository procedures and the [audit policy](../ROADMAP.md#how-to-audit-a-batch) for verification. Match the [recorded offline results](audit-history.md#editor-and-package-verification) to the exact source and fixture snapshot before using them as evidence.
3. Keep pending text out of diagnostics and discovery. Use [fixed probes](discovery-and-safety.md) and treat failures and timeouts as missing evidence. Respect [argument syntax](argument-syntax.md), quotes, attached values, required operands, `--` and child-command boundaries. Never execute the pending command. On rejection or cancellation preserve the editor buffer and character cursor.
4. Use [open findings](../ROADMAP.md#unresolved-provider-findings) for provider changes and [release decisions](../ROADMAP.md#release-follow-ups) for packaging. Leave commits, tags, pushes and publication to the maintainer unless separately authorized.

For local reproduction, use the [Bash walkthrough](development.md#manual-bash-walkthrough), [Zsh walkthrough](development.md#manual-zsh-and-favourites-walkthrough) or [focused checks](development.md#focused-host-checks). Compare observed behavior against the selected task's acceptance criteria.

### Agent assignment

```text
Read AGENTS.md, ROADMAP.md and task [ID] in docs/development-recommendations.md.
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
