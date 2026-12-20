# Development and audit history

[Completed development](completed-development.md) · [Reproduction procedures](milestone-checks.md) · [Open roadmap](../ROADMAP.md)

These records describe specific revisions, fixtures and environments. The newest local audits appear first. Earlier results establish the scope checked at the time.

## Ubuntu documentation retry

The [first R4 documentation job](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/50686070121/job/156402345600) at `070907d` stopped after eight Ubuntu manual pages and one package file list returned HTTP 503. The original rule allowed timeouts on those hosts but excluded their 503 responses. The [revised rule](development.md#continuous-integration) at `0fa143f` permits one retry and requires those links to recover. A local replay passed 4,112 references, including fresh HTTP 200 responses for all nine URLs. All 37 documentation and policy tests passed on each supported target. The local replay does not establish a hosted result.

## R4 candidate preparation

The public v0.6.0-alpha tag pointed to `7b2b9c5`. All eleven local v0.6 files matched GitHub's asset digests. The 26-file change from `733fba6` through `3127347` matched the development patch byte for byte. R4 keeps those runtime, shell, profile and benchmark inputs. The [P5 and traversal measurements](menu-cost-measurements.md#p5-filtered-rows-within-a-frame) therefore apply without a new timing experiment.

The initial focused suite passed 133 tests on each target. Repository policy checks then exposed raw casts, Zsh state and temporary recorder and test directories under maintained paths. Git and the builder now exclude them. The CI change invalidated one reviewed workflow fingerprint. Reconciliation found the same 10,086 identities and no other source changes in the inventory. After updating that fingerprint, 50 focused host tests passed. Strict numerical coverage remained 4,426 of 4,426 with 93 warnings and 11 informational diagnostics. Both collections validated 76 profiles with 7 and 55 drivers respectively.

The online documentation check found four unavailable Ubuntu archive listings and two retired binary URLs. The audit references now link to the package pages and the specific OpenSSL source revision. All ten replacement links passed with one request at a time per Ubuntu host.

The [gallery replay](assets/README.md#capture-evidence) used synthetic commands. The redraw control still reproduces a stale suffix in plain Bash. [Ctrl-L recovery](terminal-resize-results.md#f-recovery) restored the visible line and preserved the editor state. See the [R4 handoff](release-candidate.md#earlier-v070-alpha-builds) for the frozen build identity, exact-package results and publication limits.

## Search navigation and Git guidance

The changes at `3127347` started at `733fba6`, after the [R3 package](release-candidate.md#earlier-v070-alpha-builds).
The unchanged host passed 115 focused checks. Regressions reproduced
clipped query endings, missing category jumps and missing mailmap links.
The [browser](../tests/test_menu_levels.py), [list](../tests/test_recent_options.py)
and [editor tests](../tests/test_zsh.py) cover 60, 79, 80 and 100 columns,
wide and combining text, resize, remaps, literal entry, Escape and both
directions of sparse navigation. [Git tests](../tests/test_git_choices.py)
exercise markers, quotes, ambiguous arguments, opposing aliases and
explicit insertion. [Packaged Git](git-log-manual-inventory.md#mailmap-order)
agreed on four individual switches and all 16 ordered pairs.

The 189-case focused run exposed two old test assumptions. A long query
now has a leading omission mark and the modal guide can span three pages.
The guide test now loads a real configuration that assigns `n` to paging.
All 68 menu and configuration rechecks passed on each target. One
Python 3.10 test also failed on tmux startup in a reused home. An overlapping
session reproduced a socket collision. Each test shell now has its own
socket and a regression test checks that closing the first leaves the
second usable. The original timing of the startup failure is uncertain.

All 10,086 inventory identities and candidate hints were unchanged.
Only the two [runtime source fingerprints](numerical-inventory/review.json)
changed. Strict coverage passed all 4,426 required records with 93 warnings
and 11 informational diagnostics. No Ubuntu inventory input changed.
Five PNGs and all 26 animation frames matched fresh README captures
byte for byte. [Redraw measurements](menu-cost-measurements.md#p5-filtered-rows-within-a-frame)
separate the changed paths from ordinary filtering.

### Discovery terminal timing

The discovery and essential terminal modules accounted for 45–46% of
each R3 suite. The [fixed-size check](test-selection-plan.md#fixed-size-filter-checks)
removes two waits for screen stability after applying a filter at 60×16.
It checks the applied query, selected row and visible detail page and
counter together. The timeout, every route, full row walks, fixed probes,
buffer checks and stable resize and shell captures remain in place.

Two instrumented runs per variant and target compared the same successful
Docker Compose down and Clang routes and a rejected npm route. The table
shows mean seconds before → after. Row, detail page, counter and buffer
digests matched. Fixture assertions and non-tmux launch counts agreed.

| Target | Compose small edits | Clang small edits | Full Clang case | Rejected npm case |
| --- | ---: | ---: | ---: | ---: |
| `host` | 2.541 → 2.082 | 4.070 → 3.591 | 29.252 → 28.794 | 1.522 → 1.516 |
| `noble310` | 2.617 → 2.058 | 4.740 → 4.268 | 43.618 → 44.385 | 1.527 → 1.555 |
| `noble312` | 2.496 → 2.049 | 4.021 → 3.556 | 28.015 → 27.511 | 1.490 → 1.498 |

The two small edits saved 0.45–0.56 seconds together. Longer walks varied
enough to offset that saving in the Python 3.10 Clang case. A separate
host check replayed expected selections against all 219 fixed routes.
The complete terminal suite remains the verification for real screens.

### Development verification

The corrected 103-case run passed without skips on each target, including
the two-shell socket and original private-pipe checks. Elapsed times with
setup were 84.37 s on the host, 111.87 s on Noble Python 3.10 and 87.98 s
on Noble Python 3.12. The final Git test checks preservation of a real
marked option during names-only category jumps. It passed with the
corresponding FFmpeg traversal test on the host.

The development audit at `3127347` used ordinary temporary packages. It retained all 2,259 previous IDs with unchanged outcomes and added 14 passing cases. Across three targets, 6,814 passed and five skipped. Each target ran 2,273 cases. The local `tests/reports/u12/HANDOFF.md` records the environments, skip reasons and timings. [R3](release-candidate.md#earlier-v070-alpha-builds) and [R4](release-candidate.md#earlier-v070-alpha-builds) have separate exact-package records.

## Editor and package verification

The E4 regression reproduced four incorrect edits on the unchanged widget.
A successful two-field reply with one or two surplus line feeds replaced
the pending buffer in both Zsh emacs and installed vi insertion mode.
The [ZLE tests](../tests/test_zsh.py) now require the original cursor and
buffer on rejection. A [private success marker](runtime-architecture.md#1-one-alt-h-request)
preserves all response bytes without another helper or a transport change.

S6 tests copied synthetic lists and their temporary files into maintained
directories. [Git policy](../tests/test_repository_config.py) and
[actual builds](../tests/test_release_snapshot.py) check private exclusions
and public controls independently of the source comparator. R3 aligns the
four executable paths identified by the [original comparison](release-candidate.md#compare-the-release-source-with-git).

A trial build passed [package preflight](development.md#exact-package-inputs)
on all three targets. Host checks rejected the original stale build, a
missing or substituted historical installer, an incorrect executable bit,
a damaged installer, a rechecksummed mixed installer and an incomplete
build before installation. The 301 focused cases passed without skips on
each target. Elapsed times including setup were 334 s on the host, 355 s
on Noble with Python 3.10 and 345 s on Noble with Python 3.12. Strict review
covered all 4,426 required numerical records after the Zsh fingerprint update.

These focused checks preceded the final documentation and duplicate
manifest test. For final build identity, ordered suite outcomes, timing,
skips and installed upgrade evidence, consult the [R3 local handoff](release-candidate.md#earlier-v070-alpha-builds).
The report lives outside packaged source to keep the verified artifacts reproducible.

## Search, ordering and privacy

U8–U10, H1b.1, H1b.2 and S5 changed the checkout based on `ddd822c`. They postdate the original R1 build of v0.7.0-alpha. [Controls](usage.md#narrow-a-search) · [Pipe and storage boundaries](runtime-architecture.md#1-one-alt-h-request) · [Timing comparison](menu-cost-measurements.md#search-and-private-list-comparison)

- [Search tests](../tests/test_menu_levels.py) compared the ordered intersection on FFmpeg. The `audio` phrase kept 207 candidates and adding `bps` left six. The 18 `bp` and nine `bps` matches across the full profile were disjoint. Editing, backspacing, switching scope and restoring a previous filter preserved the appropriate jump positions. [List tests](../tests/test_recent_options.py) checked spelling-only stale matches, live units, selection, removal and no storage reads during filtering.
- [Placement tests](../tests/test_favourites.py) covered endpoint and unchanged moves, one write per confirmed change, dismissal, conflict refresh, interleaved writes to other commands, stale removal and failed writes. [Privacy checks](../tests/test_recent_options.py) used isolated stores, redacted markers, disabled recency, exact spelling selectors, malformed inputs, absent data and lock contention.
- [Pipe tests](../tests/test_context_diagnostics.py) exercised the 65,536-byte limit, malformed UTF-8, character offsets, EOF, timeout, mixed inputs and descriptor closure. [Terminal tests](../tests/test_zsh.py) checked the helper's initial Linux process arguments and environment, an actual discovery child, preserved quoted suffixes, Bash-to-Zsh ordering and 60/79/80-column changes. An initial Zsh run exposed `MULTIOS` combining the input redirects. Disabling it inside the widget restored the dedicated descriptor. The corrected shell tests passed. A locally compiled [native launcher](../native/cli_help.c) also passed a synthetic pipe to `--explain` and returned the redacted privacy report.

The first sandbox preflight passed. The focused suite's numerical check then stopped on five stale source fingerprints before unittest execution. Review found the same 10,086 inventory identities and empty candidate hints in the three changed Python modules and two adapters. After [reconciliation](numerical-inventory/review.json), strict coverage passed 4,426 required records with 93 warnings and 11 informational diagnostics. Both collections validated 76 profiles, with 7 or 55 drivers. No Ubuntu inventory inputs changed.

The corrected focused runs passed the same **298 tests per target** without skips. Elapsed times including preflight were 280.27 seconds on host, 300.26 on Noble Python 3.10 and 283.19 on Noble Python 3.12. The [prepared runner](development.md#prepared-offline-audits) used `test_favourites`, `test_recent_options`, `test_git_choices`, `test_git_commit_log_packaged`, `test_menu_levels`, `test_bash_pty`, `test_zsh`, `test_core`, `test_discovery`, `test_context_diagnostics`, `test_argument_syntax`, `test_installation`, `test_release_terminal` and `test_expansion_development`. Local evidence stays under `tests/reports/u10/`. These are scripted tests with synthetic inputs. They do not measure reader preferences.

### Final search and privacy runs

On December 20, 2026 UTC the three unsharded suites ran in parallel. Each
target included the new [comparison data](menu-cost-comparison.csv) in the
working-tree snapshot. All used Linux Zsh 5.9. Times include preflight.

| Target | Snapshot prefix | Passed | Skipped | Failed | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Ubuntu 26.04.1, Bash 5.3.9, Python 3.14.4 | `b2a96e360acd` | 2,250 | 3 | 0 | 2,953.11 |
| Ubuntu 24.04.5, Bash 5.2.21, Python 3.10.20 | `b797994bee32` | 2,252 | 1 | 0 | 3,289.66 |
| Ubuntu 24.04.5, Bash 5.2.21, Python 3.12.3 | `b797994bee32` | 2,252 | 1 | 0 | 2,980.34 |

All 2,253 IDs ran once per target in matching order. The 14 additions passed
on all three. The [2,239 preceding cases](#final-u7-offline-runs) retained their
relative order, outcomes and exact skip reasons. All targets skipped the
Windows-only probe. The host also lacked a matching rsync 3.5.2 help capture
and had a different APT edition from the recorded package. The event streams
matched the verbose logs and summaries. Suite and runner exits were zero.
Fresh `--compare` checks matched the source, fixture identities, environments
and applicable container images before these results were added.

Separate synthetic Bash and Zsh writer checks exercised 65,535, 65,536,
65,537 and 131,072 bytes with a multibyte prefix and an early reader exit
at every size. Only the first two sizes were accepted by the helper. The
[paired measurements](menu-cost-measurements.md#search-and-private-list-comparison)
kept the completed short cases when the long-line controller initially
blocked on its own terminal echo. Draining echo during the untimed buffer
check allowed all long-line pairs to run. The [keyboard guide capture](assets/README.md#capture-evidence)
was reproduced twice. No release was built for publication or qualified by
these checkout results.

## U7 list guidance

The [H1a routes](recent-option-usability.md#repeating-the-comparison) ran against `2aa6566` and the development checkout in disposable homes. All 180 selections per version returned identical spellings in the same number of actions, with the same store reads and no writes before emission. Each version covered 36 selections at five screen configurations. In private Bash and Zsh sessions all 12 rsync edits through search, recent options and favourites preserved the quoted suffix and expected cursor. Neither shell executed the command.

All 197 [focused tests](milestone-checks.md#group-verification-by-changed-inputs) passed without skips on each of the three offline targets. [Regression tests](../tests/test_recent_options.py) cover empty and missing rows, stale removal, optional and remapped bindings, Git marks, storage failures and the distinction between saving and removing. The [terminal test](../tests/test_zsh.py) types a literal question mark in a list filter, opens F1, resizes across 79, 60 and 80 columns, recovers the match and checks the Git edit and both stores. Strict numerical coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. The only [fingerprint change](numerical-inventory/review.json) was `cli_help/ui.py`, with unchanged empty candidate hints.

U7 closed on the recorded engineering evidence. First-time reader testing was excluded from scope. The checks establish available actions and resulting edits. Human comprehension was not assessed.

### Final U7 offline runs

On December 19, 2026, the [prepared audit runner](development.md#prepared-offline-audits) ran the three unsharded suites in parallel. Snapshot prefixes identify the source and target fixtures before the results were added. Times include preflight.

| Target | Snapshot prefix | Passed | Skipped | Failed | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Ubuntu 26.04.1, Python 3.14.4 | `88988b6a9516` | 2,236 | 3 | 0 | 2,946.74 |
| Ubuntu 24.04.5, Python 3.10.20 | `6ac4a868bc16` | 2,238 | 1 | 0 | 3,277.31 |
| Ubuntu 24.04.5, Python 3.12.3 | `6ac4a868bc16` | 2,238 | 1 | 0 | 2,969.60 |

All 2,239 test IDs ran once in the same order per target. The four additions passed everywhere. All [2,235 earlier cases](#final-p4-offline-runs) retained their relative order, outcomes and skip reasons. Each target skipped the Windows-only probe. The host also lacked an rsync 3.5.2 help capture and had a different installed APT edition.

All suites and sandboxes exited successfully. Each summary matched the recorded events and an independent transcript parse. Fresh preflight checks matched all three snapshots. Local logs are under `tests/reports/u7/`, with timing evidence under `tests/reports/timing/`. These runs cover the development checkout.

## H1a usability review

The [route comparison](recent-option-usability.md) used the development checkout at `36fee4d` and disposable homes. The [browser loop](../tests/test_functional_matrix.py) returned the expected spelling on all 180 scripted selections across five screen configurations. Separate checks covered list visibility, help, empty and stale entries, scope of removal, saving after a jump, disabled recency and restoring a previous filter. The [frequency calculation](recent-option-usability.md#would-frequency-help) used synthetic letters only.

In private tmux sessions, Bash and Zsh each returned `rsync --checksum 'quoted path'` through search, recents and favourites at 100×24 and 60×16. All 12 edits placed the cursor just before the opening quote at character offset 17. Neither execution marker appeared. Removing the recent row then cancelling preserved the favourite and the original pending edit.

All 69 focused host tests passed without skips. The selection was `test_recent_options`, `test_favourites`, `test_menu_levels` and [the shared Bash and Zsh resize case](../tests/test_zsh.py). All 24 documentation link tests also passed. The review changed documentation only. The [P4 matrix](#final-p4-offline-runs) remains the runtime baseline. No participant study or live usage sampling took place.

## P4 verification

The [applied-filter comparison](menu-cost-measurements.md#p4-applying-unit-filters) used `63c8f64` as the runtime baseline. On the unchanged browser, [the new regression](../tests/test_menu_levels.py) detected extra prose alias work on all three unit searches. The regression sets a complete query in one step. The benchmark types it character by character, so it can have more rows cached before Enter.

The initial [focused selection](milestone-checks.md#group-verification-by-changed-inputs) passed 205 tests on each target. The category sweep then exposed work deferred to later navigation. After adding the unit text checks, all 96 tests in the second selection passed on each target. These selections overlap. The second also covers a reproduced lookup error for long s and dotted or dotless I. The Unicode pattern already recognized those unit words, but lowercasing them could produce a missing dictionary key.

- A comparison of [all bundled spellings](milestone-checks.md#u4-jump-to-an-exact-search-result) matched all 6,487 literal queries, 328 additional queries with a trailing `=` removed and 380 unit, prefix and missing-query cases. Each literal jump reached the intended row. The opening resolver, first applied match, exact destination and filtered positions agreed across snapshots.
- All 6,487 per-row prose alias sets and 876 additional word, phrase, symbol and boundary examples agreed. The [model](../tools/menu_benchmark/parity.py) and [screen](../tools/menu_benchmark/prose/screens.py) captures were byte-identical to the [P3 baseline](#p3-verification), covering 6,501 rows, 640 filter transitions and 24,605 screen records.
- With the cursor at character 10 of `ffmpeg -ma "output file.mkv"`, both Bash and Zsh applied `bps` after clearing the initial query. Cancellation restored the line and cursor. Accepting the match produced `ffmpeg -b:v "output file.mkv"` at character 12 without execution. Both snapshots agreed.
- Both configurations validated 76 profiles with 7 default and 55 example drivers. Strict numerical coverage passed 4,426 required records with 93 warnings and 11 informational diagnostics. Only the two modified runtime files needed [new fingerprints](numerical-inventory/review.json). Neither changed the numerical candidate hints.

### Final P4 offline runs

On December 19, 2026, the [prepared audit runner](development.md#prepared-offline-audits) ran one unsharded suite per target in parallel. Snapshot prefixes identify the checkout and target fixtures before the results were added. Wall times include preflight.

| Target | Snapshot prefix | Passed | Skipped | Failed | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Ubuntu 26.04.1, Python 3.14.4 | `69fb0e36476c` | 2,232 | 3 | 0 | 2,940.31 |
| Ubuntu 24.04.5, Python 3.10.20 | `10b409dc55ac` | 2,234 | 1 | 0 | 3,269.23 |
| Ubuntu 24.04.5, Python 3.12.3 | `10b409dc55ac` | 2,234 | 1 | 0 | 2,963.29 |

All three targets ran the same 2,235 test IDs in order. The three new regressions passed everywhere. The [2,232 earlier cases](#final-u6-v5-and-h1a-offline-runs) retained their relative order, outcomes and skip reasons on each target. All targets skipped the Windows probe. The host also lacked a matching rsync 3.5.2 capture and had a different APT edition.

Each suite and sandbox exited successfully. Each summary matched its event stream and independently parsed transcript. Fresh preflights matched all three runs. Local transcripts and comparisons are under `tests/reports/p4/` and run summaries are under `tests/reports/timing/`. These results cover the development checkout. The [release handoff](../ROADMAP.md#local-v070-alpha-candidate) remains separate.

## P3 verification

The [FFmpeg paragraph experiment](menu-cost-measurements.md#p3-ffmpeg-paragraph-cleanup) compared two copies of `63c8f64` with a single change to `cli_help/presentation.py` in the trial. The [reproduction steps](menu-cost-measurements.md#repeat-p3) list the seven focused modules. All 174 tests passed without skips on each copy under host Python 3.14.4. Coverage included the FFmpeg manual inventory, numerical semantics, conflicting sources, terminal rendering, tmux navigation and Bash editing.

- The [model comparison](../tools/menu_benchmark/parity.py) matched byte for byte on 6,501 rows and 640 filter transitions. The 6,487 bundled rows spanned 76 menus. The other 14 covered custom overrides, discovered help and previews before and after an edit. The capture includes the full search string, notices, formatter evidence, Expanded Details at 60×16, category, selection and ordered matches.
- The [screen comparison](../tools/menu_benchmark/prose/screens.py) matched 24,449 pages and 156 search frames, including cell attributes, for FFmpeg and Git worktree removal at 80×24 and 60×16 across Simple, Detailed and Expanded.
- A separate 34 by 34 cross-product of summaries and details matched on all 1,156 synthetic rows and 12 query transitions. Cases included wrapped lines, fenced code, examples, exposed headings, terminal periods, conflicting evidence, Unicode and decimal rates.
- In both Bash and Zsh, searching for `-map` inside the menu at character 10 of `ffmpeg -ma "output file.mkv"` preserved the original line and cursor on cancellation. Accepting the result returned `ffmpeg -map "output file.mkv"` at character 12 on both copies. The execution markers remained absent.

The [startup controller](../tools/menu_benchmark/terminal.py) initially referenced the old favourites class. Smoke checks covered the shared list on `63c8f64`, the previous panel on `82263ec` and the default controller mode. A Bash smoke run also sampled a roughly 3 MiB shell while the Python helper was open. The corrected controller verifies the executable before recording the helper's memory in either shell. The [component profiler](../tools/menu_benchmark/phase1/components.py) now reports distinct cleanup inputs, the call sites inside `description_blocks` and the cost of formatting numerical values.

The trial missed the 30% opening goal. No runtime, profile or installation change entered an integrated batch, so the three-target matrix was not repeated. The [previous full runs](#final-u6-v5-and-h1a-offline-runs) supplied the baseline for P4.

## U6 V5 and H1a verification

The checkout based on `82263ec` combines [filterable favourites](usage.md#filter-either-list), [later Git color advice](usage.md#git-option-controls) and [opt-in recent options](usage.md#recent-options). It leaves the existing candidate and release version unchanged.

All 190 [focused cases](milestone-checks.md#group-verification-by-changed-inputs) passed without skips on each target. The prepared clients included Git 2.53.0 and 2.43.0. The [terminal and pipe probes](../tests/test_git_commit_log_packaged.py) confirmed that the final switch takes precedence, including a reset followed by auto and always followed by never. Both collections validated 76 profiles with 7 default and 55 example drivers.

Before implementation, [list](../tests/test_favourites.py) and [color](../tests/test_git_choices.py) regressions reproduced nine failing subcases. Filtering the 27-entry list now reaches item 13 with four keys instead of thirteen Down presses. The list tests cover 60×16 split and guided screens, 79 and 80 columns, remapped search, stale removal, concurrent changes and Escape restoration.

The [shell round trip](../tests/test_zsh.py) saves a favourite in Bash, filters it before a resize, reviews the later `--no-color` and emits `--color=auto`. A second session uses Zsh and the narrow preview to revisit both lists. Both sessions preserve the quoted Unicode operand and character cursor. Neither executes the command. Only the exact `git log` and `--color` identity appears in each file. The installed Zsh check retains both files through update and removal.

[State regressions](../tests/test_recent_options.py) cover opt-out, overrides, discovery, marked batches, failed emission, limits, interleaved sessions, file errors and explicit clearing. [Paired opening measurements](menu-cost-measurements.md#h1a-opt-in-startup-check) ran separately with 1,000 synthetic entries. Strict numerical coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. The four refreshed [source fingerprints](numerical-inventory/review.json) changed no numerical option hints.

### Final U6, V5 and H1a offline runs

On December 19, 2026, the [prepared audit runner](development.md#prepared-offline-audits)
ran one unsharded suite per target in parallel. The snapshot prefixes cover
the source and target fixtures, including modes. Times include preflight.
The suite and sandbox both returned zero on all targets.

| Target | Snapshot prefix | Passed | Skipped | Failed | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Ubuntu 26.04.1, Python 3.14.4 | `9bce447ef263` | 2,229 | 3 | 0 | 2,939.80 |
| Ubuntu 24.04.5, Python 3.10.20 | `9653b2598d3f` | 2,231 | 1 | 0 | 3,261.70 |
| Ubuntu 24.04.5, Python 3.12.3 | `9653b2598d3f` | 2,231 | 1 | 0 | 2,961.55 |

All 2,232 IDs appeared once in the same order on all targets. The 11 new
tests passed everywhere. All [2,221 earlier cases](#final-s4-t2-and-r2-offline-runs)
retained their relative order, outcomes and skip reasons. All targets skipped
the Windows-specific probe. The host also lacked a matching rsync 3.5.2
capture and had a different installed APT edition.

Each summary matched the independently parsed transcript. A fresh preflight
matched each completed run before recording these results. Local transcripts
are under `tests/reports/uvh/` and the corresponding summaries and streams
are under `tests/reports/timing/`. These checks cover the development checkout.
Hosted CI and the [candidate handoff](../ROADMAP.md#local-v070-alpha-candidate)
remain separate.

## S4 T2 and R2 verification

The development checkout based on `316daaf` combines [Bash reply validation](runtime-architecture.md), [prepared offline audits](development.md#prepared-offline-audits) and [release source comparison](release-candidate.md#compare-the-release-source-with-git). The v0.7.0-alpha first build is unchanged.

The new [Readline tests](../tests/test_bash_pty.py) reproduced 18 subtest failures before the fix. Each keymap now preserves the midline cursor and quoted Unicode suffix in all 14 cancellation or rejection cases and accepts a complete, successful edit. The [installed Bash test](../tests/test_release_terminal.py) also rejects truncation, a cursor past the end and a failed producer. The targets used Bash 5.3.9 and 5.2.21 with static Zsh 5.9. Bash 4.4 was unavailable.

All 113 [focused tests](milestone-checks.md#group-verification-by-changed-inputs) passed on each target. A separate failure replay exposed a missing class-level skip in the summary count. After correction, all 20 audit, timing and selection cases passed on each target, including the additional regression. A disposable interrupted suite retained exit 143 and the unfinished ID. Incomplete events and focused runs cannot qualify as full verification. [Release tests](../tests/test_release_source.py) used disposable Git trees. The local comparison returned exit 1 for both `0db6250` and `a671753` with the [documented differences](release-candidate.md#compare-the-release-source-with-git).

Both collections validated 76 profiles with 7 default and 55 example drivers. Strict numerical coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. Only the Bash source fingerprint changed in the [review](numerical-inventory/review.json). No numerical option hints changed.

### Final S4, T2 and R2 offline runs

On December 19, each target ran the ordinary unsharded suite once using the [prepared audit runner](development.md#prepared-offline-audits). Snapshot prefixes cover source and target-specific fixture bytes and modes. Elapsed time includes preflight. Both the suite and sandbox returned zero on each target.

| Target | Snapshot prefix | Passed | Skipped | Failed | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Ubuntu 26.04.1, Python 3.14.4 | `fa77b792a3e4` | 2,218 | 3 | 0 | 2,926.36 |
| Ubuntu 24.04.5, Python 3.10.20 | `13ba342f7f70` | 2,220 | 1 | 0 | 3,248.27 |
| Ubuntu 24.04.5, Python 3.12.3 | `13ba342f7f70` | 2,220 | 1 | 0 | 2,947.74 |

Each summary matched its independently parsed console transcript. All 2,221 IDs appeared once in the same order across targets. All 14 new cases passed. The 2,207 [previous cases](#final-v4-p2-and-t1-offline-runs) retained their order, outcomes and skip reasons. Linux skipped the Windows probe. The host also lacked a matching rsync 3.5.2 capture and had a different installed APT edition.

Each completed stream matched a fresh `--compare` preflight before the results were recorded. The results apply to those tested snapshots. Local transcripts are under `tests/reports/srt/` and the streams and summaries are under `tests/reports/timing/`. These runs cover the development checkout. Hosted CI and publication remain separate.

## Git color choices, startup and fzf selection

The [V4, P2 and T1 milestone](milestone-checks.md#group-verification-by-changed-inputs) starts from `0db6250`. It leaves the v0.7.0-alpha packages unchanged. The [Git probes](../tests/test_git_commit_log_packaged.py) use a private one-commit repository with the pager and decoration disabled. Default decoration adds a terminal-only reference name that would confound byte comparisons. On Git 2.43.0 and 2.53.0 the bare flag and `always` colored both streams, `auto` colored only the terminal and `never` colored neither. Later color switches took precedence in every case.

The [startup comparison](menu-cost-measurements.md#p2-discovery-imports) runs separately from the test workloads. The [fzf pilot](test-selection-plan.md#fzf-selection) checks a bounded profile change. Shared runtime and verification changes still require the ordinary full matrix.

### Final V4, P2 and T1 offline runs

The [focused set](milestone-checks.md#group-verification-by-changed-inputs) passed all 138 tests on each target. Separately, all 14 shell cases passed with dynamically linked Zsh 5.9 on the host. Bash Readline and Zsh ZLE both inserted the four reviewed spellings before quoted Unicode operands and restored the original line and cursor on cancellation. The tests checked that the pending command never ran.

The December 18–19 local verification used the prepared offline packages, static Zsh 5.9 and one unsharded run per target. Each target used identical snapshot bytes and modes for the manual fzf selection, selector explanation, opt-in execution and full run. Snapshot digest prefixes include the target-specific fixtures. The results below were recorded after the runs.

| Target | Snapshot prefix | Passed | Skipped | Failed | Wall seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Ubuntu 26.04.1, Python 3.14.4 | `06747849dbbd` | 2,204 | 3 | 0 | 2,917.75 |
| Ubuntu 24.04.5, Python 3.10.20 | `121ba105a9eb` | 2,206 | 1 | 0 | 3,244.20 |
| Ubuntu 24.04.5, Python 3.12.3 | `121ba105a9eb` | 2,206 | 1 | 0 | 2,943.35 |

All 2,207 IDs appeared once in the same order on all targets. All eight new cases passed. The 2,199 earlier IDs retained their order, outcomes and skip reasons from the local v0.7.0-alpha run. All three targets skipped the Windows-specific probe. The host also lacked a matching rsync 3.5.2 capture and had a different installed APT edition. All 91 [fzf cases](test-selection-plan.md#fzf-selection) matched the full transcripts, including all eight packaged tests.

Both collections validated 76 profiles with 7 default and 55 example drivers. Strict numerical coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. The [review](numerical-inventory/review.json) updates five source fingerprints and includes the extracted settings module. No numerical option hints changed. Local evidence is under `tests/reports/vpt/`. Hosted CI and publication are separate.

## Exact search and saved option feedback

The v0.7.0-alpha milestone starts from `e8a7756`. It includes [U4, U5 and R1](milestone-checks.md#group-verification-by-changed-inputs). The [literal search replay](milestone-checks.md#u4-jump-to-an-exact-search-result) loaded 76 profiles as data. In 1,593 of 6,487 cases the first highlighted spelling differed from the requested one, across 73 command paths. The explicit jump crossed categories in 498 cases. All 6,487 ended on the requested row. First-match ranking stayed unchanged.

In private Bash and Zsh terminals, applying `/--force` from `rsync ` highlighted `--delete-missing-args`. Pressing `e` or Down took one key in this example. Both paths inserted the same spelling with the cursor after the separator before a quoted Unicode operand. Escape after a jump preserved the line and cursor. No target executed. A first test cleanup deleted the existing separator. Moving left over the separator before deleting the inserted flag restored the original fixture for the second path.

Two simultaneous 60×16 sessions saved and removed `--archive` in turn. The second request preserved the first result each time. All 13 shell cases also passed with dynamically linked Zsh 5.9 on the host. The [cost comparison](menu-cost-measurements.md#saved-option-feedback) covers first display and saving. The [updated demonstration](assets/README.md) checks both keyboard pages, exact navigation and saved-state feedback.

The two reviewed runtime fingerprints changed for navigation and persistence. Neither changed numerical hints, value descriptions or formatting rules. Strict coverage passed 4,426 of 4,426 required records with 93 warnings, 11 informational diagnostics and no errors. Both driver configurations validated all 76 profiles.

### Focused verification

The [shared selection](milestone-checks.md#group-verification-by-changed-inputs) ran the same 237 IDs in order on all three targets with static Zsh 5.9. Each passed 236 and skipped the Windows-only probe. Host, Noble Python 3.10 and Noble Python 3.12 took 315.231, 323.180 and 312.611 seconds respectively. The [candidate record](release-candidate.md#earlier-v070-alpha-builds) identifies the separate local handoff for the full offline matrix and installed packages.

## Edit safeguards and shell integration

The [E1–E3 milestone](milestone-checks.md#edit-safeguards) starts from `49be24c`. Before the changes, private Bash and Zsh sessions reproduced both the delimiter replacement and the stranded Git count. The pending lines were inspected without submitting them. The [shell regressions](../tests/test_zsh.py) use inert commands and execution markers, check the unchanged character cursor and numbered scrollback on refusal, and retain the ordinary prefix completion as a control.

A model survey used the supplied driver collection, all 76 bundled profiles and an inert identity callback. For each shell mode it placed the cursor at all three positions on `--` before a tab and a quoted Unicode word, yielding 228 refusals before lookup. For every other row, it used the bare name followed by whitespace and a quoted value. All 3,567 required separate forms preserved the line on same-row acceptance and refused a different row. The other 2,918 rows claimed no separate value. These checks exercise declared syntax only. The two literal 7-Zip delimiters are covered by the marker checks.

A separate entry-point check supplied the selected Git row directly. Both interactive modes returned status 1, empty stdout and a reason without the operand for each refusal. All 11 [shell and lifecycle tests](../tests/test_zsh.py) also passed on the host using dynamically linked Ubuntu Zsh 5.9 with modules from a private extraction. The offline matrix uses the same `zsh-static` 5.9 binary as [L2 and L4](#favourites-and-linux-zsh).

The first focused pass exposed four cases on each target. The FFmpeg check now distinguishes an unfinished `-c:` from a qualified name. The `ip route` test completes `tos` from `t` and separately verifies protection of the exact keyword `to`. Two resize tests previously expected `=` to separate `--bwlimit` from an existing quoted value. They now check preservation. Discovery fixtures use an empty insertion point before `--` so they continue to exercise the fixed requests.

The [numerical review](numerical-inventory/review.json) retained all 4,426 required records, 93 warnings and 11 informational messages. The 21 edited profile rows changed only quoting guidance. Candidate hints remained unchanged. Both configurations validated 76 profiles with seven or 55 drivers.

The corrected [initial selection](milestone-checks.md#combined-edit-verification) passed the same 299 unique tests in the same order with no skips on all three targets. Host, Noble Python 3.10 and Noble Python 3.12 reported 309.388, 327.933 and 309.532 seconds respectively. This selection included the affected profile inventories and terminal rendering checks. Ignored local evidence is under `tests/reports/e123-JbPNGhx6/`, with the final focused logs in `render/`.

The first full run found two tests that used `--` before a quoted value as an editable placeholder. All 115 subcase errors per target came from those fixtures. [PlatformIO](../tests/test_operations_manual_inventories.py) now checks refusal in eight combinations of executable, route and global selector, then inserts at an empty position. The [workflow corpus](../tests/test_workflow_baseline.py) checks refusal separately and exercises 107 literal insertions with the cursor inside `--part`. The runtime and fixture manifests stayed fixed. A retry started with only the first test corrected was stopped and excluded from the results.

The additional 19 tests across both modules passed on all three targets with identical ordered IDs and no skips (`workflow/`). Together the two [focused groups](milestone-checks.md#combined-edit-verification) covered 318 distinct cases per target.

### Final E1–E3 offline runs

On December 18, 2026, the corrected checkout completed one unsharded `bash tests/run.sh` per target. The targets ran concurrently with the same Linux Zsh 5.9 fixture. The longest final run took 53 minutes 49 seconds. Times exclude setup, focused runs and the earlier attempts.

| Target | Ubuntu | Python | Bash | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 26.04.1 | 3.14.4 | 5.3.9 | 2,187 | 0 | 3 | 2,878.942 | 0 |
| noble310 | 24.04.5 | 3.10.20 | 5.2.21 | 2,189 | 0 | 1 | 3,228.781 | 0 |
| noble312 | 24.04.5 | 3.12.3 | 5.2.21 | 2,189 | 0 | 1 | 2,897.423 | 0 |

All three logs in `verified/` contained the same 2,190 unique test IDs in order. All 14 additions passed. The [previous 2,176 cases](#final-l2-and-l4-offline-runs) retained their order and skip reasons. All targets skipped the Windows-only probe. The host also skipped two comparisons because rsync 3.5.2 and its APT edition lacked matching captures. No Bash or Zsh integration case was skipped.

The 1,257 checkout files matched by path, mode and content before and after the final runs (combined SHA-256 prefix `04851506abea`). The three fixture manifests, listed files and Zsh binary also matched. Only documentation of the results and next steps followed verification. These runs cover local development inputs. Hosted CI and candidate packages remain separate.

## Favourites and Linux Zsh

The [combined L2 and L4 milestone](milestone-checks.md#favourites-and-linux-zsh) starts from `1d52d20`. [Favourites tests](../tests/test_favourites.py) checked explicit persistence, changed ordering, missing flags, remaps, search, review previews and storage failures. [Shell tests](../tests/test_zsh.py) used private tmux servers to verify the Readline and ZLE buffers after selecting `rsync --archive` before a quoted operand. The Zsh checks also covered Emacs and Vi insertion bindings, Ctrl-C, resize through 59×15, numbered history, invalid responses and startup registration in temporary homes.

The offline targets used the same Ubuntu `zsh-static` 5.9-8ubuntu3 executable (SHA-256 prefix `6121c685c48c`) via `ZSH_TEST_BINARY`. The seven shell tests also passed on the host with the standard dynamically linked Zsh package of that version. Its modules were loaded from a temporary package extraction. Neither run qualified third-party shell frameworks or other platforms.

The [focused suite](milestone-checks.md#combined-shell-verification) passed all 181 tests with the same ordered IDs and no skips on each target. Host, Noble Python 3.10 and Noble Python 3.12 reported 154.006, 165.629 and 156.367 seconds respectively. The initial lifecycle check exercised an unchanged update. The final suite also replaces the widget and checks the startup file and saved data byte for byte. Ignored evidence is under `tests/reports/l24-BkqH78kb/`.

The [numerical review](numerical-inventory/review.json) covers the ZLE adapter and favourites module alongside the changed runtime, inventory script and CI configuration. Strict validation retained 4,426 of 4,426 required records, 93 warnings and 11 informational messages. Both configurations passed with 76 profiles and either seven or 55 drivers.

### Final L2 and L4 offline runs

One unsharded `bash tests/run.sh` per target covered both features. The three targets ran concurrently. The longest reported test time was 53 minutes 26 seconds, excluding setup and focused checks. This avoided three full target runs compared with separate matrices.

| Target | Ubuntu | Python | Bash | Zsh | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 26.04.1 | 3.14.4 | 5.3.9 | 5.9 | 2,173 | 0 | 3 | 2,866.195 | 0 |
| noble310 | 24.04.5 | 3.10.20 | 5.2.21 | 5.9 | 2,175 | 0 | 1 | 3,206.300 | 0 |
| noble312 | 24.04.5 | 3.12.3 | 5.2.21 | 5.9 | 2,175 | 0 | 1 | 2,877.493 | 0 |

The ordered lists matched across targets with 2,176 unique IDs each. All nine new favourites cases and seven shell and lifecycle cases passed on every target. The [previous 2,160 tests](#final-l1-and-l3-offline-runs) retained their order and skip reasons. Linux skipped the Windows-only probe. The host also skipped help comparisons for unmatched rsync 3.5.2 and APT editions.

The 1,257 checkout files matched by path, mode and content before and after testing (combined SHA-256 prefix `e77f2c681073`). The Zsh executable and the host and Noble fixture manifests, modes and hashes also matched. Only the results and roadmap closure followed verification. Hosted CI and published packages are outside this local run.

## Diagnostics and collection management

The [L1 and L3 milestone](milestone-checks.md#diagnostics-and-collection-management) uses `0ab07b0` as its baseline. Eleven synthetic doctor and explain cases produced byte-identical default and explicit JSON compared with the previous default. Text mode preserved their exit statuses. The [diagnostic tests](../tests/test_context_diagnostics.py) cover errors, optional tools, redaction and control characters. [Cache checks](../tests/test_module_freshness.py) cover expiry and unverified identity. A [private Bash binding](../tests/test_workflow_review_terminal.py) preserved terminal cells, a quoted Unicode suffix, cursor and history without executing the pending line.

[Disposable collections](../tests/test_collection.py) compared proposed overrides with selected sources and exercised stale reviews, missing directories, locked collections, preview refusal and changes between preview and restore. Explicit restoration preserved the selected bytes. The [numerical review](numerical-inventory/review.json) refreshed source fingerprints for `collection.py`, `diagnostics.py` and `main.py`. Strict validation retained 4,426 of 4,426 required records, 93 warnings and 11 informational messages. Configuration checks passed with 76 profiles, seven default drivers and 55 with examples.

The [shared focused selection](milestone-checks.md#shared-verification) passed all 173 unique tests in the same order without skips on every target. Test times were 33.940 seconds on the host, 39.466 on Noble Python 3.10 and 34.803 on Noble Python 3.12. Local logs are under `tests/reports/l1-CznlABzV/`.

### Final L1 and L3 offline runs

One full matrix ran concurrently on the three prepared targets. Each ran the ordinary unsharded `bash tests/run.sh` once. The longest test time was 53 minutes 4 seconds, excluding setup and focused checks. Sharing the matrix saved three full target runs.

| Target | Ubuntu | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 26.04.1 | 3.14.4 | 2,157 | 0 | 3 | 2,849.093 | 0 |
| noble310 | 24.04.5 | 3.10.20 | 2,159 | 0 | 1 | 3,184.368 | 0 |
| noble312 | 24.04.5 | 3.12.3 | 2,159 | 0 | 1 | 2,858.293 | 0 |

All targets discovered the same 2,160 unique test IDs in order. All 14 additions passed. The [previous milestone](#coordinated-git-milestone) retained all 2,146 of its tests in the same order with unchanged skip reasons. The Windows-only probe was skipped on Linux. The host also lacked matching captured help for rsync 3.5.2 and the installed APT edition.

Before and after the matrix, the 1,253 checkout files matched by path, mode and content (combined SHA-256 prefix `d6de8be209f1`). The fixture manifests and their file hashes and modes matched (host `f08addd63144`, both Noble targets `585b29b53ef0`). Only this results record and the roadmap closure followed the matrix. No release or new platform qualification was performed.

## Coordinated Git milestone

The [V1–V3 batch](milestone-checks.md#coordinated-git-milestone) is based on `a733b29`. The two bundled command paths share the existing [context and edit boundary](runtime-architecture.md#1-one-alt-h-request). No edits to declarations, argument grammar, Bash response fields, Ubuntu inventories or discovery inputs were needed. Custom replacements and inspection previews retain ordinary navigation.

| Capability | Evidence and limits |
| --- | --- |
| V1 · Relationships | The [worktree manual](https://git-scm.com/docs/git-worktree) and [package audit](git-stash-worktree-option-audit.md) cover the output modes. [Fixture tests](../tests/test_git_stash_worktree_packaged.py) checked the prerequisite in either order and after a reset. The [log manual](https://git-scm.com/docs/git-log/2.53.0) covers revision walking. Both clients rejected reverse order with graph or reflog walks and graph with no walk. A subsequent `--do-walk` restored traversal. |
| V2 · Layouts | The [pretty formats reference](https://git-scm.com/docs/pretty-formats/2.43.0) and [log inventory](git-log-manual-inventory.md) inform the literal choices. [Disposable log fixtures](../tests/test_git_commit_log_packaged.py) compared bare with medium, checked each named layout and verified the final newline difference between `format:%s` and `tformat:%s`. The menu supplies only the prefix for a custom format. |
| V3 · Ordered marks | The same packaged tests cover both graph and reverse batches with each mailmap alias. On the host, enumeration of all 255 nonempty subsets rejected 112 conflicting or duplicate-alias sets. Git 2.53.0 returned the fixture subject for each of the 143 accepted subsets in sorted order. All 6,588 permitted permutations preserved mark order, fit within two 59-cell preview lines, and produced the expected edit and cursor before a quoted Unicode suffix. This enumeration tested the edit and wrapping functions, with separate interactive coverage. |

The [resolver and menu tests](../tests/test_git_choices.py) check switch boundaries, preview scope, remaps, selection order, rejection and cancellation. [Bash PTYs](../tests/test_bash_pty.py) captured exact Readline state and checked execution markers. [Rendered tmux cells](../tests/test_git_stash_worktree_menus.py) verified linked rows, resizing below the minimum, unmarking and the return from a layout to the original filter. The [worktree recording](menu-demo-storyboards.md#3-git--list-worktrees-for-a-script) exposed a repeated prerequisite sentence. After removal, 15 affected checks passed on each target and a second capture reproduced all seven PNGs byte for byte.

The [numerical source review](numerical-inventory/review.json) added `git_choices.py` and reconciled the fingerprints for the loader, entry point, UI and inventory script. The strict check retained 4,426 complete records out of 4,426 required, 93 warnings and 11 informational messages. Both collections passed with 76 profiles, seven default drivers and 55 with the examples.

The [shared focused selection](milestone-checks.md#consolidated-verification) discovered the same 242 unique IDs in order on each target. Each passed 241 with only the Windows probe skipped. Host, Noble Python 3.10 and Noble Python 3.12 took 354.538, 367.217 and 351.391 test seconds respectively. These runs used the initial relationship rendering. The 15 targeted reruns above used the corrected rendering.

### Final V1–V3 offline runs

The [consolidated strategy](milestone-checks.md#consolidated-verification) used one ordinary unsharded `bash tests/run.sh` per target. The three offline runs proceeded concurrently. The longest reported test time was 52 minutes 48 seconds. Full verification required three target runs, saving six compared with separate matrices for each feature. Setup, focused checks and the targeted rendering reruns are separate from the times below.

| Target | Ubuntu | Python | Git | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 26.04.1 | 3.14.4 | 2.53.0 | 2,143 | 0 | 3 | 2,831.731 | 0 |
| noble310 | 24.04.5 | 3.10.20 | 2.43.0 | 2,145 | 0 | 1 | 3,167.780 | 0 |
| noble312 | 24.04.5 | 3.12.3 | 2.43.0 | 2,145 | 0 | 1 | 2,845.065 | 0 |

Each target discovered the same 2,146 unique tests in order. Removing the 20 new passing cases reproduced the [2,126 P1 test IDs](#final-p1-offline-runs) in order on each target. Skip reasons were unchanged. Linux skipped the Windows probe. The host also lacked a matching rsync 3.5.2 capture and had a different APT edition from its fixture.

The SHA-256 prefix for the 1,253 checkout paths, modes and file digests was `4bf9d4f184b4`. The binary diff prefix was `bcd6ec93f6e0`. The runner also included the new module `cli_help/git_choices.py` (`2e78f3bf9f3b`) and `tests/test_git_choices.py` (`2b7aaa3e5ec4`). These identities and the [fixture manifests](#final-s2-offline-runs), modes and contents matched before and after the runs. Local logs and the snapshot record are under `tests/reports/v123-31KfTdbx/`. Only the results here and the roadmap closure followed verification. This was a development checkout run. No release packages were built or published.

## P1 menu opening and search latency

The [performance record](menu-cost-measurements.md#p1-opening-and-unit-search) compares the checkout at `9d450b2` with a single runtime change in `cli_help/presentation.py` (SHA-256 prefix `bfe6cd9fe54c` → `c68f962e83ab`). The [new regressions](../tests/test_presentation_descriptions.py) cover release markers, retained URL operands, citation filtering, unit alias reuse, duplicate cleanup and fresh text on reopening. An additional 12,000 generated summary/detail pairs produced identical concise descriptions, terminal prose and combined blocks.

The [model replay](../tools/menu_benchmark/parity.py) matched byte for byte across 6,487 bundled options and keywords, 14 custom, discovered and preview rows and 640 query transitions. The preview ran before and after a definition edit. Another 1,520 searches compared category order, option order and initial selection across all 76 profiles. The [screen replay](../tools/menu_benchmark/prose/screens.py) matched all 24,449 pages and 156 filtered states for FFmpeg and Git worktree remove at 80×24 and 60×16, across all three levels. Model and screen SHA-256 prefixes were `081af0b33104` and `efe9454cb383`.

The [discovery replay](../tools/menu_benchmark/phase1/components.py) matched 84 recorded cases per revision. Ordinary misses and expired entries requested help and a manual, with zero probes on fresh hits. Guarded yq always checked identity once and requested help only for a miss or expiry. A mismatch was rejected. A separate timed-out identity probe failed before reading the fresh cache. The browser changes leave these requests and fallback rules intact.

Each local target passed 246 of 247 focused checks with one Windows-only skip. The ten modules covered core, presentation, menu levels, Details columns, terminal rendering and sanitization, the functional matrix, real Bash and discovery. Both profile collections validated. Strict numerical coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. Only the presentation source fingerprint changed. The local snapshots, timings, comparison files and sandbox logs are under `tests/reports/p1-XKWieunz/`.

### Final P1 offline runs

All three [offline targets](test-selection-plan.md#reproduce-the-paired-offline-baseline) ran the ordinary unsharded suite on the same working tree. The binary diff SHA-256 prefix `da2c8e87c509` and [fixture checksums](#final-s2-offline-runs) matched before and after the runs. Only this result and its roadmap entry were added afterward.

| Target | Ubuntu | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 26.04.1 | 3.14.4 | 2,123 | 0 | 3 | 2,818.410 | 0 |
| noble310 | 24.04.5 | 3.10.20 | 2,125 | 0 | 1 | 3,146.846 | 0 |
| noble312 | 24.04.5 | 3.12.3 | 2,125 | 0 | 1 | 2,829.023 | 0 |

All targets discovered 2,126 unique tests in the same order. Excluding the three new presentation regressions reproduced the 2,123 U3 test IDs in order. Skip reasons matched U3. All targets skipped the Windows-only probe. The host also lacked matching captures for rsync 3.5.2 and its installed APT edition.

## U3 narrow terminal navigation

**Maintainer decision.** Keep split view as the default. At 60–79 columns, only `CLI_HELP_NARROW_MENU=1` enables the [three screens](usage.md#narrow-menu-preview). The [comparison and resize replay](terminal-resize-review.md#u3-narrow-navigation-comparison) record the current frames, key counts and the existing Bash redraw limitation.

The starting checkout was `128b457`. A simulated cell sweep exercised the first and last choices in all 302 categories across 76 bundled profiles at 60×16 and 79×24. The path and counter fit in all 3,612 frames across Categories, Options and Details. All 1,204 Details round trips through 80×24 and 120×30 restored the original cells. The [menu regressions](../tests/test_menu_levels.py) also cover wide and combining characters, clipped titles, a long flag, zero matches, setting overrides and retracing a paged explanation after editing across the width boundary.

Live Bash 5.3.9 and tmux 3.6a-2ubuntu0.3 sessions on Ubuntu 26.04.1 repeated cases A–F. Of 41 paired frames for A–E, 21 had identical text. Differences in the other 20 were confined to the narrow header, divider and flag rows. Eight additional rsync sessions compared both settings at four sizes, checking the cursor, quoted suffix and nonexecution after insertion. The [five recorded scenarios](menu-demo-storyboards.md) passed. Four rsync stills and one animation changed. The other 26 scenario stills matched byte for byte.

Each target ran 206 focused checks across core, menu levels, numerical presentation, terminal rendering and sanitization, the functional matrix, Bash PTY and Details columns. Each passed 205 with one Windows-only skip. Strict numerical coverage passed 4,426 of 4,426 required records with 93 warnings and 11 informational diagnostics. Only the UI source fingerprint changed. Local captures, cell records and test logs are under `tests/reports/u3-Q1kuZvNV/`.

### Final U3 offline runs

All three [offline suites](test-selection-plan.md#reproduce-the-paired-offline-baseline) ran unsharded with the same working tree and ten new comparison images. The UI SHA-256 prefix was `b363a1f4c6b3`. The working-tree diff, image hashes and [fixture manifests](#final-s2-offline-runs) matched before and after the runs. Both collection validations passed on each target. The logs and exit codes are in `tests/reports/u3-Q1kuZvNV/full/`. This summary and the roadmap result were added afterward.

| Target | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 3.14.4 | 2,120 | 0 | 3 | 2,842.702 | 0 |
| noble310 | 3.10.20 | 2,122 | 0 | 1 | 3,185.902 | 0 |
| noble312 | 3.12.3 | 2,122 | 0 | 1 | 2,860.358 | 0 |

All targets discovered the same 2,123 unique tests. Removing the four new narrow navigation checks reproduced all 2,119 U2 IDs in order. Skip reasons matched U2. Linux skipped the Windows-only probe. The host also lacked matching captures for rsync 3.5.2 and the installed APT edition.

## U2 keyboard reference

The [keyboard reference](usage.md#keyboard-reference) uses the active settings from [load_keys](../cli_help/ui.py). The default guide spans two pages at 60×16 and fits on one at 100×24. The [menu regressions](../tests/test_menu_levels.py) exercise remapped controls, older configurations, long alias lists, preview wording, summary motion, narrow Details, search editing and cancellation.

A cell-recording comparison ran four sequences per layout across all 76 bundled profiles at 60×16. In each pair, one run opened the guide, paged, pressed Enter and closed it. The other continued without opening the guide. All 608 pairs matched in subsequent cells, style spans and selection outcome, including 456 selections and 152 cancellations.

Eight additional monochrome Bash/tmux sessions used 60×16, 79×24, 80×24 and 100×24 with the narrow preview off and on. The custom bindings included `?` for search, `!` and F6 for help, `p` and `n` for paging and `a` for selection. Each session shrank to 59×15, recovered at 60×16 and returned to the opening size. Neither `a` nor Enter accepted an option from the guide. F6 and Escape restored the literal search `!chat`. Cancelling the search restored the opening filter. Closing the browser preserved every wrapped prompt row, the cursor and 80 history markers without executing the command.

The [updated demo](assets/README.md#capture-evidence) checks that closing the guide restores the original rsync menu. Strict numerical coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. Only the UI source fingerprint changed relative to U1. Local evidence is under `tests/reports/u2-VpNG4sS2/`.

### Final U2 offline runs

The three unsharded [offline suites](test-selection-plan.md#reproduce-the-paired-offline-baseline) used the same working tree, including the unreleased U1 changes. SHA-256 prefixes were `f1456f6ad827` for `cli_help/ui.py` and `201e34337776` for `config/keys.example.json`. The working-tree diff and [fixture manifests](#final-s2-offline-runs) matched before and after verification. The logs and exit codes are in `tests/reports/u2-VpNG4sS2/full/`. This summary and the roadmap result were added afterward.

| Target | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 3.14.4 | 2,116 | 0 | 3 | 2,833.332 | 0 |
| noble310 | 3.10.20 | 2,118 | 0 | 1 | 3,180.295 | 0 |
| noble312 | 3.12.3 | 2,118 | 0 | 1 | 2,853.141 | 0 |

All targets discovered the same 2,119 unique tests. Removing the eight new keyboard reference checks reproduced all 2,111 U1 IDs in order. Skip reasons matched U1. Linux skipped the Windows-only probe. The host also lacked matching captures for rsync 3.5.2 and the installed APT edition.

## U1 search match explanations

At `15a7e07`, a filtered row could appear because of a hidden reference or unit alias with no indication of the reason. [U1](usage.md#why-an-option-matched) identifies the selected match in the divider. Searching for `--archive copy` also checks a phrase spanning the flag and summary. The search string still joins the two fields with a space.

Before and after U1, 20 queries against each of the 76 bundled profiles produced identical ordered flags per category and identical opening selections. The 1,520 comparisons included literal spellings, mixed case, unit aliases, source references, Unicode and missing terms. Both serialized results had SHA-256 `6ff33b89eca906d043e1b623c2cdff5f13f10de4575c260a36b24556ce3babc6`.

Eight focused [menu](../tests/test_menu_levels.py) and [sanitization](../tests/test_terminal_sanitization.py) regressions passed on all three targets. Cell checks covered case folding, combining marks, wide characters, hidden evidence, clipping and summary motion. A monochrome Bash/tmux session checked the underline on `--ar` through 79, 60 and 80 columns. After changing the filter to `KiB/s`, accepting from narrow Details inserted only `--bwlimit=` before the quoted Unicode operand. The cursor stayed after `=` and the command remained pending.

Eight additional Bash/tmux sessions used a custom profile at 60×16, 79×24, 80×24 and 100×24 with the narrow preview off and on. Searching for `STRASSE` underlined both instances of `Straße`. A wide glyph and a combining accent left the following match aligned. Hidden evidence and cross-field phrases produced a reason with no spurious underline. Cancellation preserved the wrapped prompt, cursor and 80 history markers in every session.

The [Bash insertion check](../tests/test_bash_pty.py) now waits for `Filter: checksum` because curses can write the underlined portion of `--checksum` separately. It verifies the full pending line, cursor and nonexecution after the second Enter.

Strict numerical coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. Only two runtime source fingerprints changed in the review. The [refreshed captures](assets/README.md#capture-evidence) show the match reasons during search and after applying a filter. Local evidence is under `tests/reports/u1-rYWMu4RB/`.

### Final U1 offline runs

All three unsharded [offline suites](test-selection-plan.md#reproduce-the-paired-offline-baseline) ran against the same working tree based on `15a7e07`. The SHA-256 prefixes were `ac0d74a25854` for `ui.py` and `bfe6cd9fe54c` for `presentation.py`. The working-tree diff and [fixture manifests](#final-s2-offline-runs) matched before and after the runs. Logs and runner exit codes are in `tests/reports/u1-rYWMu4RB/full/`. This summary and the roadmap result were added after verification.

| Target | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 3.14.4 | 2,108 | 0 | 3 | 2,830.437 | 0 |
| noble310 | 3.10.20 | 2,110 | 0 | 1 | 3,157.340 | 0 |
| noble312 | 3.12.3 | 2,110 | 0 | 1 | 2,841.908 | 0 |

Each run discovered the same 2,111 unique test IDs. Removing the eight new U1 checks reproduced all 2,103 S3 IDs in order. Skip reasons matched S3. Linux skipped the Windows-only probe, and the host lacked matching captures for rsync 3.5.2 and the installed APT edition.

## S3 AWS description boundaries

At `45eb852`, the [normalized captures](../tests/fixtures/help/captured.json) retained selected lines under `Options:` without the original example heading. For `aws s3 cp`, the generic reader interpreted 14 lines as declarations. Merging repeated flags placed output labels in all three descriptions, including `--include`, and shell continuations in `--exclude` and `--recursive`. Full manuals already used section boundaries.

The [AWS excerpt reader](discovery-and-safety.md#aws-help-excerpts) retains the examples with their source and starting line. The original fixture files and general merge rules are unchanged. The six affected rows changed only in their detail text. The normalized profiles kept all 11 options in order with the same summaries and argument metadata.

| Command | First detached line | Changed option details | Complete cloud capture | Complete Resolute capture |
| --- | ---: | --- | ---: | ---: |
| `aws s3 cp` | 14 | `--include`, `--exclude`, `--recursive` | 52 | 57 |
| `aws s3 sync` | 12 | `--delete`, `--exclude` | 53 | 58 |
| `aws ec2 describe-instances` | 14 | `--filters` | 26 | 28 |

The last two columns count selectable options. All six profiles from the [complete manuals](../tests/test_discovery_cloud_tools.py) matched their pre-change profiles in full. In the shortened copy capture, three bracketed syntax lines and three typed declarations merge into three options. Both pattern flags require one argument. The recursive switch takes none.

Private Bash/tmux sessions opened each copy option from all three sources at 60×16 and 100×24. The 18 cases covered 26 Expanded pages before and 24 after the change. Every page from the complete manuals matched its baseline. The shortened copy menu retained the option syntax and argument guidance through the last page without output labels or continuation fragments. Cancellation preserved the quoted Unicode suffix and cursor. Discovery was disabled for these fixture checks.

All three local targets passed 117 focused tests, including [association and cache checks](../tests/test_parser_association.py), [terminal cells](../tests/test_display_regression_terminal.py) and complete inventories. The numerical review updated six option fingerprints and two runtime source fingerprints. Strict coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics. The local evidence is under `tests/reports/s3-eneua0xj/`.

### Final S3 offline runs

A comparison against `45eb852` covered all 59 entries in `captured.json`. Only the three AWS excerpts changed. Parsed documents and any generated profiles for the other 56 entries matched. The [Ubuntu inventory replay](ubuntu-coverage-audit.md#reproducing-coverage-checks) passed for 2,454 Resolute and 2,014 Noble reference names.

Three unsharded [offline suites](test-selection-plan.md#reproduce-the-paired-offline-baseline) ran on unchanged inputs. The SHA-256 prefixes were `da2933041cf6` for `discovery.py` and `ea64a095983a` for `discovery_cloud.py`. The [S2 fixture manifests](#final-s2-offline-runs) matched the local files before and after the runs. Logs are in `tests/reports/s3-eneua0xj/full/`. This summary and the roadmap result were added after verification.

| Target | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 3.14.4 | 2,100 | 0 | 3 | 2,815.189 | 0 |
| noble310 | 3.10.20 | 2,102 | 0 | 1 | 3,148.149 | 0 |
| noble312 | 3.12.3 | 2,102 | 0 | 1 | 2,831.544 | 0 |

Each target ran the same 2,103 unique test IDs. Removing the six new passing AWS tests reproduced the previous 2,097 IDs in order. Linux skipped the Windows-only probe. The host also skipped two comparisons because the installed rsync 3.5.2 and APT editions lacked matching captures. All skip reasons matched S2.

## S2 search cancellation

At `34e268a`, a private Bash/tmux session opened bundled rsync with the cursor between two spaces before a quoted operand. After `/zz` and Escape, Comparison replaced Transfer. The split view highlighted `--checksum` in place of `--archive`. This occurred at 60×16, 79×24, 80×24 and 100×24 with the narrow preview disabled and enabled. Summary motion was disabled for cell comparisons.

With [S2](milestone-checks.md#s2-search-cancellation), the opening and search frames matched the baseline in all eight cases. The first Escape restored every opening cell. The second restored the pending command and character cursor without executing the command. The local captures are in `tests/reports/s2-c6tnVkP6/`.

Five focused [menu](../tests/test_menu_levels.py) and [terminal](../tests/test_terminal_screen.py) regressions passed on each of the three local targets. They cover the S1 highlight, a remapped search key, clearing and replacing an applied filter, no results, category focus after growing from 79 to 80 columns, the final page and Ctrl-C. In Expanded, cancelling after shrinking through 80 and 79 columns to 60×16 matched an uninterrupted resize from 160×40. The same bandwidth phrase remained visible, Space paged forward and Enter inserted `=` before a quoted Unicode operand.

Only the protected [UI source](../cli_help/ui.py) fingerprint changed in the numerical review. Strict coverage passed all 4,426 required records with 93 warnings and 11 informational diagnostics.

An additional cell-recording check compared six navigation sequences in both layout settings for all 76 bundled profiles. Each sequence ran with and without an intervening cancelled search. All 912 pairs matched in final cells and returned option, including 336 pairs with no insertion. A separate monochrome Bash/tmux check in both settings cancelled a search at 59×15, recovered the opening cells at 100×24 and closed at 60×16. All five wrapped prompt rows, the cursor and 80 history markers were intact.

### Final S2 offline runs

Three unsharded [offline suites](test-selection-plan.md#reproduce-the-paired-offline-baseline) ran on the same working-tree inputs based on `34e268a`. The UI source SHA-256 was `0e62f3b07ede362bd36d7ecfbb9e35e665cdd72ea273c9314a17a993aff981ed`. The local fixture manifests under `tests/reports/ubuntu-phase3-70d2d29/` matched before and after the runs. Their SHA-256 prefixes were `f08addd63144` for host and `585b29b53ef0` for both Noble targets. Local logs are under `tests/reports/s2-c6tnVkP6/full/`. The result summary and roadmap entry were added after verification.

| Target | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 3.14.4 | 2,094 | 0 | 3 | 2,808.280 | 0 |
| noble310 | 3.10.20 | 2,096 | 0 | 1 | 3,140.800 | 0 |
| noble312 | 3.12.3 | 2,096 | 0 | 1 | 2,821.607 | 0 |

All three logs contained the same 2,097 unique test IDs in the same order. Removing the five new passing cases reproduced the 2,092 S1 IDs in order. [Skip reasons](#final-s1-offline-runs) were unchanged. The Windows probe skipped on Linux. The host also lacked a release-matched rsync 3.5.2 capture and had a different APT edition from its fixture.

## S1 initial option selection

The change based on `9a12029` affects the opening highlight in [Browser](../cli_help/ui.py). The [selection survey](milestone-checks.md#reproduce-the-selection-survey) found 0 differences across 2,746 literal and 321 equals-form names after the change, down from 537 and 71 respectively. The numerical inventory identified a single stale source fingerprint for `cli_help/ui.py`. Review confirmed the selector reads existing filtered rows without changing numerical facts, formatting or search. Only that fingerprint changed.

Before and after the change, private Bash/tmux sessions displayed all four [S1 examples](milestone-checks.md#s1-initial-option-selection) at 80×24, 79×24, 60×16 and 100×24 with the narrow preview disabled and enabled. All 32 updated frames showed the intended option. Cancellation preserved the line, quoted Unicode suffix and cursor. The new terminal regression also accepts `--bwlimit=` after reopening at minimum size and checks that the pending command never ran.

Focused checks ran on Ubuntu 26.04.1 with Python 3.14.4 and Ubuntu 24.04.5 with Python 3.10.20 and 3.12.3. Each target passed 113 tests with one Windows-only skip. The selection covered core edits, menu rendering, the new terminal regression, numerical presentation and the functional matrix.

A separate selector check reused one browser per bundled profile and compared every nonempty name prefix with an independent lookup in profile order. Across 76 profiles it matched 6,487 literal names, 328 omitted equals signs and 34,749 other prefixes. This check bypassed executable identity and command resolution. A custom 60×16 Bash menu in both layouts opened on the exact match at row 19 of 19 and allowed navigation to the preceding row and back.

The first full offline runs each found one outdated expectation in [the builtin terminal test](../tests/test_terminal_screen.py). For `builtin cd -P`, the test expected the earlier description match `-L` to be inserted. The revised check confirms that `-P` is highlighted and accepted directly, cancellation preserves the quoted suffix and moving up explicitly selects `-L`. No runtime changes followed the first runs. All 55 core, terminal-screen and menu-level tests passed on each target after the test correction.

### Final S1 offline runs

The corrected snapshot passed three unsharded [offline suites](test-selection-plan.md#reproduce-the-paired-offline-baseline). All three logs contained the same 2,092 unique test IDs in the same order, including dynamically named command tests. The reviewed UI source SHA-256 was `1b67c1f903815de078d6f714c4904da804b34df8e82369213e875f89611c504a`. The local logs are under `tests/reports/s1-final-wt1GJPfD/`. The verification record was added after the runs.

| Target | Python | Passed | Failures or errors | Skipped | Test seconds | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 3.14.4 | 2,089 | 0 | 3 | 2,803.741 | 0 |
| noble310 | 3.10.20 | 2,091 | 0 | 1 | 3,133.695 | 0 |
| noble312 | 3.12.3 | 2,091 | 0 | 1 | 2,811.193 | 0 |

All targets skipped the Windows-only probe. Two additional host comparisons required matching package versions. Separate checks investigated both without changing the fixtures.

- The installed rsync 3.5.2 has no matching saved help capture. The fixed client and daemon help produced 157 and 16 declaration lines. Excluding the generic `--no-OPTION` template, the [manual inventory](rsync-manual-coverage.md) matched their spellings and operand requirements. The selector and insertion checks passed for the resulting 152 client and 16 daemon canonical names.
- The installed APT 3.2.2 differs from the 3.2.1 capture. The five APT tools differed only in their first version line. The other three package help replies and all 61 Bash builtin replies matched the host fixtures.

Both driver configurations validated all 76 profiles. The strict numerical gate passed all 4,426 required records. These results cover local S1 development. No release number was assigned.

## Hosted sharding comparison at v0.5.0-alpha

**Keep the unsharded CI default.** All nine shard jobs succeeded. The required comparison job failed because the hosted runner images differed. The recorded test IDs, outcomes and skip reasons agreed. This single pair does not establish the time savings on matching images.

Both manual dispatches used the existing `v0.5.0-alpha` tag at `9274a1a1bf1fe83ea8428a3c651dd113f09e6d98`, attempt 1. The pilot named control run `45957954772` and both runs reported the full tagged SHA. The previous control on `main` used `70d2d29`. The branch moved before a matching pilot was available. [Tagged control](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/45957954772) · [Tagged pilot](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/45963081968) · [Comparison diagnostic](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/45963081968/job/140392596245) · [Earlier control](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/45926252463)

| Hosted Python | Control image | Shard 1 / 2 / 3 images | IDs assigned to shards 1 / 2 / 3 | Control and pilot union |
| --- | --- | --- | --- | --- |
| 3.10.22 | `20261116.133.1` | All `20261122.23.1` | 508 / 510 / 1,048 | 2,026 pass, 40 skip |
| 3.12.16 | `20261122.23.1` | `20261116.133.1` / `20261122.23.1` / `20261122.23.1` | 886 / 537 / 643 | 2,026 pass, 40 skip |
| 3.14.10 | `20261116.88.1` | `20261116.202.1` / `20261116.202.1` / `20261122.9.1` | 459 / 1,059 / 548 | 2,026 pass, 40 skip |

The independent transcript comparison checked all 2,066 unique IDs per target against every shard manifest and its completion events. There were zero missing, extra or duplicated IDs and zero differences in outcomes or skip reasons. The 40 skipped IDs per target include 19 individual skips and 21 covered by explicit fixture skips. Their reasons account for 12 Git version or capture checks, nine FFmpeg/ffprobe, eight fzf, six yq, four fdfind and one Windows-only probe. All three control Linux jobs, all nine pilot Linux jobs and both documentation jobs passed. Only the pilot image comparison failed. These hosted fixtures differ from the [local exact-package matrix](release-candidate.md#corrected-build-and-exact-package-verification).

| Measured interval | Control | Pilot | Pilot minus control | Change |
| --- | ---: | ---: | ---: | ---: |
| Run creation to first job start | 3 s | 3 s | 0 s | 0% |
| Maximum run creation to any Linux job start | 4 s | 4 s | 0 s | 0% |
| Summed job queue time, each job’s creation to start | 7 s | 28 s | +21 s | +300.0% |
| Run creation to last required job finish | 43m 09s | 18m 11s | −24m 58s | −57.9% |
| Slowest Python 3.10 Linux job | 43m 05s | 16m 45s (shard 2) | −26m 20s | −61.1% |
| Slowest Python 3.12 Linux job | 41m 03s | 15m 53s (shard 2) | −25m 10s | −61.3% |
| Slowest Python 3.14 Linux job | 41m 35s | 17m 49s (shard 2) | −23m 46s | −57.2% |
| Slowest Linux job across targets | 43m 05s | 17m 49s | −25m 16s | −58.6% |
| Total measured runner-minutes | 126.02 | 138.50 | +12.48 | +9.9% |

The wall-time difference came from concurrent execution. All Linux jobs in each run started within three to four seconds of run creation. Python 3.10 finished the control. In the pilot, Python 3.14 shards 2 and 3 finished together. The verifier started three seconds later and ran for 16 seconds. Runner-minutes sum actual job start-to-finish intervals for the three control Linux jobs and documentation, or the nine pilot Linux jobs, documentation and verifier. They include setup and artifact handling. The skipped control verifier consumed no runner interval. Billing data was outside the measurement.

Local copies of both attempts’ timing events, manifests, test artifacts, job timestamps, verifier output and per-target comparisons are retained in `tests/reports/v050-9274a1a/handoff/`. A future comparison would need matching hosted image identities across each target’s control and three shards, plus a separately authorized dispatch. Preserve the image check and ordinary CI defaults.

## Narrow menu navigation preview

The post-`9274a1a` working tree adds an opt-in three-screen browser below 80 columns. A Bash/tmux session opened rsync at 60×16, selected Network and `--bwlimit=RATE`, and read through the final suffix explanation using Space. The same key returned to the opening page. Live resizing at 79, 80, 160 and 60 columns exercised both layouts. Escape restored the original line and cursor. A second invocation inserted `--archive` before a quoted operand from Details. The command execution guard remained untouched. [Preview controls](usage.md#narrow-menu-preview) · [Interaction tests](../tests/test_menu_levels.py)

The focused host run passed 87 renderer, navigation, editing, sanitization and terminal checks. The private tmux captures under `tests/reports/narrow-menu-preview/` include plain cells, color attributes and PNGs for the three narrow screens and the 100×24 split view. The package matrix for `9274a1a` uses the renderer from that commit.

The level control now displays `Shift+D change view` in both layouts. The Bash/tmux regression cycled levels on the narrow Options and Details screens while keeping rsync’s second Network option selected under the `--` filter. The arrows traversed screens independently. Crossing the 80-column boundary retained the selection and reading level. The final menu run passed 15 checks, including the default-on, unlisted scrolling toggle and remapped level labels. [Menu regressions](../tests/test_menu_levels.py)

### Scrolling option summaries

A keyboard-only prototype compared a static row with a single horizontal pass over the selected summary. At 60×16, rsync’s `--bwlimit=RATE` first moved at 2.01 seconds and finished revealing “KiB/s)” at 3.01 seconds. Only the summary cells changed. Reselecting the option restored its opening text and restarted the pause. The first motion after reselection was observed at 2.00 seconds. The short `--compress` summary and the full `--bwlimit=RATE` summary at 100×24 stayed still throughout the two-second observation periods. The trace and animation are in `tests/reports/narrow-menu-preview/`.

At 60 columns, 35 of the 38 Network summaries exceed the prototype’s 32-cell description column. At four cells per second after a fixed two-second dwell, the calculated median time to the end of those 35 summaries is 4.75 seconds. The longest takes 7.00 seconds. Opening Details gives immediate access to the complete summary.

The development browser now offers the same two-second pause and single pass in split and narrow Options views. Scrolling starts enabled. The focused checks cover the unlisted keyboard toggle, the environment override for static rows, fitting summaries, Unicode cell boundaries, returning to an option, and Bash cancellation. Existing custom key assignments take precedence. [Browser controls](usage.md#scrolling-option-summaries) · [Integration checks](../tests/test_menu_levels.py)

## Ubuntu default and optional commands

The Ubuntu batch added edition-aware package-manager and Bash help, a bundled reference for installed commands with missing help, and a root result for every shipped name, kernel companion and ranked optional row. The family audit records source versions, the six image results and the verification matrix. [Ubuntu coverage audit](ubuntu-coverage-audit.md) The corrected combined snapshot passed 2,021 tests with one Windows-only skip on each of the three offline targets. [Verification matrix](ubuntu-coverage-audit.md#combined-offline-matrix-2026-11-26)

## Phase 1 Details layout and terminal evidence

Phase 1 reviewed 347 invocations across 346 previously guidance-only names. The review added 2,199 selectable declarations across 150 names and retained guidance for 197 invocations. The final focused host runs passed 109 provider, argument, discovery and integration tests and 53 renderer and terminal tests. A separate 60×16 Bash/tmux check exercised `xzgrep --reg` with a quoted trailing operand. Escape restored the pending line and cursor, and selecting `--regexp=` preserved the operand. [Provider results and exceptions](ubuntu-coverage-audit.md#phase-1-provider-review)

The pre-edit baseline at `5783021` used the real Bash binding, the bundled rsync profile and an isolated tmux pane. With `CLI_HELP_DISCOVERY=off`, type `rsync --archive --compress --human-readable --itemize-changes --partial --` and press Alt-H, Ctrl-U, Right six times, Down, then D twice. This selects Network, option 2 of 38, `--bwlimit=RATE` in Expanded. Scroll with `]` through the final line. The harness checked that cancellation restored the exact line and cursor and that the guarded rsync function never executed. [Bundled rsync profile](../profiles/rsync.json) · [Terminal harness](../tests/test_terminal_screen.py)

| Capture | Color mode | Accepted-suffix columns | Visible rows at opening / total Details rows |
| --- | --- | ---: | ---: |
| Baseline 60×16 | Monochrome | 1 | 7 / 53 |
| Baseline 80×24 | Monochrome | 1 | 11 / 50 |
| Revised 80×24 | Color and monochrome | 1 | 11 / 50 |
| Revised 160×40 | Color and monochrome | 3 | 19 / 26 |

At 80×24 the one-byte offset form and its two-line explanation appear together on the second page. At 160×40 the first column ends with `NKB · kB/s`, the second begins with `NM or NMiB · MiB/s`, and the third ends with the offset form. Its explanation reaches “granularity” on an indented line below that value. The columns start at cells 0, 54 and 108. Every color frame matched its monochrome counterpart cell for cell. The captured attributes showed underlined literals, normal explanation text, an accent on option names and reverse video on the selection. Both modes used `COLORFGBG=15;0` with `NO_COLOR=1` for monochrome.

Raw JSON frames and the capture driver are retained locally under `tests/reports/phase1-details/`. The files include the input, dimensions, key sequence, scroll ranges, plain cells and styled cells. For Phase 2 use the same rsync state, the three-entry bundled `git worktree remove ` menu in Simple at opening (first option `-f`, final option `-h`), and FFmpeg’s Codec parameters category in Simple (from opening, Right 13 times). Capture FFmpeg at entry 1 (`-alpha_mode`), after PageDown and at End (entry 92, `-trellis`). The stable two-size rsync captures can be reused. [Column and style regressions](../tests/test_detail_columns.py)

## Phase 2 terminal audit

The host audit at `e631cfb` used the real Bash binding, bundled profiles, discovery disabled and a private tmux server. Five routine passes supplied the first five visual reviews. Two additional sizes supplied visual evidence. Each capture used monochrome with `NO_COLOR=1` and `COLORFGBG=15;0`. At 80×24 and 160×40 the archived Phase 1 color and monochrome rsync frames matched the new cells, input and scroll counters on every page. The archived styled frames supplied the color review. [Phase 1 inputs and style observations](#phase-1-details-layout-and-terminal-evidence)

| Size | Pass and review | rsync suffix columns (zero-based starts) | rsync visible at opening / total lines | FFmpeg Simple after PageDown (of 92) | FFmpeg Expanded final option, total lines |
| --- | --- | --- | --- | --- | ---: |
| 60×16 | Routine + visual, passed | 1 (0) | 7 / 53 | 5, `-bf` | 25 |
| 80×24 | Routine + visual, passed | 1 (0) | 11 / 50 | 9, `-bug` | 21 |
| 100×24 | Routine + visual, passed | 2 (0, 51) | 11 / 40 | 9, `-bug` | 19 |
| 120×30 | Routine + visual, passed | 2 (0, 61) | 14 / 30 | 13, `-color_primaries` | 18 |
| 160×40 | Routine + visual, passed | 3 (0, 54, 108) | 19 / 26 | 18, `-cutoff` | 16 |
| 80×40 | Visual, passed | 1 (0) | 19 / 50 | 17, `-compression_level` | 21 |
| 200×50 | Visual, passed | 3 (0, 67, 134) | 24 / 25 | 23, `-dia_size` | 16 |

**Captured states.** Git opened in Simple on the pending line `git worktree remove ` and moved to End. Its single option list showed `-f`, `--force`, and `-h` on rows 5, 7 and 9 (one-based) at every size. FFmpeg opened on `ffmpeg ` in Simple. Right 13 times reached Codec parameters, entry 1 (`-alpha_mode`). PageDown selected the entry in the table. End selected entry 92 (`-trellis`). Two presses of D opened Expanded for that selection. Scrolling reached its last explanation line at every size. Both Git and FFmpeg showed one option list beside the category pane. The rsync frames use the expanded Network option and the exact input and keys in the Phase 1 recipe. Each scroll advances by at most one viewport.

**Rendered-cell observations.** At 60×16 the short Git summaries could truncate in the options pane while the selected full summary remained readable below. At 200×50 the Git options still ended on row 9 and the footer occupied rows 49–50. All FFmpeg selections remained visible above both footer lines. At 100×24 the first rsync suffix column ended at gigabytes in binary units (`NG or NGiB`) and the second began with decimal `NGB`. At 160×40 the first column ended with `NKB` and the next began with `NM or NMiB`. At 200×50 three columns fit with distinct gutters. The one-byte offset explanation wrapped beneath its value in the last column through “granularity”. At fixed width, the 80×24 and 80×40 frames contained identical text on all 50 rsync Details lines.

**Automated assertions.** The harness checked the active selection, scroll bounds and recovery of the pending line and cursor. Cell checks reconstructed every rsync Details line from overlapping pages, verified the order and units of all 13 accepted forms down each column and then across, and checked the final offset explanation in the same column. They also verified the Git option order, both footer lines, FFmpeg opening and final positions, and full final Details reachability. Escape restored all 21 fixed-size pending inputs. The guarded Git, rsync and FFmpeg functions never ran.

**Live resize.** With `--bwlimit=RATE` selected, the live session shrank from 160×40 at lines 8–26/26 to 60×16 at lines 8–14/53. The suffix list went from three columns to one. Scrolling back to the beginning and through the final line reproduced all 53 lines of the separately opened narrow menu. Escape restored the entire pending line, including the trailing quoted operand `"pending file"`, with the cursor at byte 74 immediately after the final `--`.

The local evidence directory `tests/reports/phase2-details/` contains the capture driver, a cell reader and 87 frames across 21 fixed-size menu sessions and one resize. The filenames identify dimensions and command. Each JSON file includes input, cursor, color mode, per-frame action, rendered cells, selection and scroll range. The durable results above and the Phase 1 recipe allow reproduction without the ignored reports. Five renderer tests and four provider-boundary tests passed on the host. The provider follow-up added zero declarations. [Provider dispositions and reopening conditions](ubuntu-coverage-audit.md#phase-2-follow-up-on-retained-guidance) · [Terminal harness](../tests/test_terminal_screen.py)

## Phase 3 combined verification

The starting checkout at `70d2d29a0b01562767abe044e9ebdc60f3e5a2e7` had a clean index and working tree. The report-only selector compared the integrated checkout with the pre-review base `5783021`. It found 85 shared or unmapped source paths, zero missing inputs and 2,066 discovered test IDs. The final matrix ran the full suite once per target.

Each target passed 93 focused tests across the Details columns, menu levels, argument syntax, five Ubuntu provider and fixed-source modules, CI shard tooling and documentation retries. The installed Bash and package help matched the edition-specific captures on each target. The Phase 2 binding, runtime, profiles, configuration and capture harness still matched `e631cfb`. The saved frames passed the seven-size cell checks again. The five routine passes, seven visual reviews and live resize retain their original attribution. [Terminal evidence](#phase-2-terminal-audit)

The two-edition replay validated 2,454 Resolute and 2,014 Noble reference names. Across six images, 2,189 of 2,385 shipped names exposed a selectable root on at least one applicable invocation and 196 retained guidance. All eight kernel paths had selectable menus. Of 205 optional comparison rows, the 100 ranked packages accounted for 119 command rows. The three rank bands supplied 28, 28 and 63 selectable rows on Resolute and 28, 28 and 61 on Noble. The two Noble exceptions were `magick` and `starship`. An additional reconciliation matched each of the 347 reviewed invocations to its image paths, provider evidence and shipped outcome, including revision-specific guidance rows. The 150 selectable and 197 guidance outcomes require no declaration changes. The Phase 2 reopening conditions still apply. [Ubuntu inventories and provider findings](ubuntu-coverage-audit.md#phase-2-follow-up-on-retained-guidance)

Both collections validated 76 profiles, with seven default drivers and 55 drivers with examples enabled. The numerical census reconciled all 10,081 reviews across 463 inputs with zero diagnostics. The strict gate passed all 4,426 required contracts with 93 warnings, 11 informational diagnostics, zero errors and zero debt. The SHA-256 of the reviewed fingerprint file was `765e50e5e1cf9741ae3f88c28a73c3454e6086a4833aab70f8bc26f54e82af69`. [Numerical review](numerical-inventory/README.md)

The source freeze captured all 1,128 tracked paths using working-tree bytes and modes. Only the roadmap progress row and this audit entry differed from the starting commit. There were no required untracked source files. The sandbox source identity was `26c23ab7f638ecbf0f2ecd030957e1a74c8ccbf49dc164966601ec1cef3576cd`. The common tar SHA-256 was `ca9348610703fe4cf67ef104cccb731a91441e534bc8ebd14db371c1fd3e9f9b`. Its per-file SHA-256 and mode manifest hashed to `93633bf1be832877a0f4973483c8fe6798394ee2f110059d1434c0170545bf85`. Each isolated backend received a copy of this archive with its separately verified fixtures appended. The full command was `bash tests/run.sh` through the documented package loader with both pinned yq binaries available. [Offline setup](test-selection-plan.md#reproduce-the-paired-offline-baseline)

| Fixture input | Host | Both Noble targets |
| --- | --- | --- |
| Package and loader manifest SHA-256 | `f08addd63144ff211587db461169f9f26302e5a969aea6865ec70ff879e19984` (7 files) | `585b29b53ef075b24e12ddad0d32b612f0182e32824f4f300be2800b1babee8c` (9 files) |
| Bash / Git | 5.3.9 / 2.53.0 | 5.2.21 / 2.43.0 |
| APT / dpkg help edition | 3.2.1 / 1.23.7 | 2.8.4 / 1.22.6 |
| FFmpeg / rsync | 8.0.1-3ubuntu2 / 3.4.1 | 6.1.1-3ubuntu5 / 3.2.7 |
| OpenSSH | 10.2p1 Ubuntu-2ubuntu3.8 | 9.6p1 Ubuntu-3ubuntu13.20 |
| fzf / fd | 0.67.0 / 10.3.0 | 0.44.1 / 9.0.0 |
| yq | 4.44.3 and 4.54.3 | 4.44.3 and 4.54.3 |

The host used Bubblewrap with the host's read-only system binaries. The local Noble image IDs were `e05a15a36a33d8f54d98343dab179577ac0bab42b9c0c6c80e3afa6074870a9c` for Python 3.10 and `4d001d43e59e5ce93b41e31e90983d6bd1035b6d0a1c9c0694e8ac17e2d5e0b6` for Python 3.12. The local evidence directory `tests/reports/ubuntu-phase3-70d2d29/` retains the frozen archive and documentation patch, path and fixture manifests, selector report, inventory and strict results, and per-target commands, logs and exit statuses.

| Target | Ubuntu | Python | Focused passes | Full passes | Failures / errors | Skips | Exit | Unittest time |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| host | 26.04.1 | 3.14.4 | 93 | 2,065 | 0 / 0 | 1 | 0 | 2,525.551 s |
| noble310 | 24.04.5 | 3.10.20 | 93 | 2,065 | 0 / 0 | 1 | 0 | 2,812.714 s |
| noble312 | 24.04.5 | 3.12.3 | 93 | 2,065 | 0 / 0 | 1 | 0 | 2,541.678 s |

Each unsharded transcript matched all 2,066 discovered IDs in order, including the five CI shard-tool tests. The only skip on each target was `test_functional_matrix.EdgeCaseTests.test_probe_reports_the_windows_limitation`, with reason “POSIX hosts complete the probe normally”. There were zero fixture-level skips. Each target ran the full suite once. The matrix closed on the first frozen snapshot. Subsequent edits recorded progress and the final results in the roadmap and audits.

### Ubuntu coverage handoff acceptance

On 2026-11-26, the maintainer accepted the reviewed Ubuntu coverage handoff recorded in `21ea4d9` and clarified in `aff740d`. This closes the batch on the Phase 3 snapshot verified above. The review confirmed that only handoff documentation differed from the frozen source and that all three targets’ fixtures matched their manifests. The [provider reopening conditions](../ROADMAP.md#unresolved-provider-findings) still apply.

### v0.5.0-alpha release selection

The maintainer selected the accepted Ubuntu coverage batch for v0.5.0-alpha. Earlier targets in the 0.4 series improved opening and reading the menu. This release extends the commands for which the installed menu can offer an option, keyword or usage reference. The gallery records the versioned source checkout. Reproducibility builds and exact-package verification remain open. [Checkout gallery](assets/README.md#capture-evidence) · [Candidate roadmap](../ROADMAP.md#remaining-work)

## CI inventory and documentation follow-up

Actions run `45799373693` stopped on inventory reconciliation before the Linux test suites. All three Linux jobs reported seven missing and 50 stale source reviews. The 50 changes comprise 44 edition-specific reference shards, five runtime modules and the reference builder. The seven new fixed inputs comprise four help texts, one argument-boundary table, one multi-command help capture and one rendered manual. All 57 are file-level census identities. The existing source-census disposition covers their roles. The corrected inventory assigned all 10,081 identities with zero diagnostics on the host (Python 3.14) and the prepared Noble Python 3.10 and 3.12 targets.

The documentation job reported 3,076 successes and three timeouts among 3,079 link occurrences. The failures concerned the Ubuntu apt and hp-align manuals and the GNU Bash builtin index. Lychee 0.24.2 reports timeouts separately from errors. The bounded retry now counts both and permits a timeout on those two manual hosts. Every link from the failed report subsequently returned HTTP 200 in a fresh three-link Lychee run. The documentation retry and numerical inventory modules passed 31 host tests. The hosted run tested the original revision. [Retry controller](../scripts/retry_documentation_links.py) · [Verification workflow](development.md#continuous-integration)

## Bash integration, distribution and compatibility

| Period | Change and verification |
| --- | --- |
| October 17, 2026 | The initial browser combined Bash bindings, declarative drivers, documentation discovery and collection review. Per-user installation, removal, conflict review and verified release downloads followed. [Changelog](../CHANGELOG.md) |
| October 23 | On Ubuntu 24.04 WSL2, the pre-fix suite recorded 423 passes, two expected failures and one skip. Conflicting help/manual arity could permit editing inside an unfinished argument. A wrapped line could duplicate the prompt after shrinking the terminal. The follow-up reconciled explicit arity, restored Readline's display and added ten routes. Its suite recorded 437 passes and one Windows-only skip. [Original findings](functional-review-2026-10-23.md) · [Fixes and live checks](review-fixes-2026-10-23.md) |
| Compatibility expansion | The dependency follow-up exercised all 30 previously skipped paths. Across 129 paths it recorded 128 live passes and one usage-only npm root. Its 304 documentation requests matched the route allowlists. The 30-second live harness limit differed from the interactive default. [Dependency follow-up and versions](compatibility-expansion-validation.md) |
| October release | Context handling, diagnostics, guarded package building and update recovery formed part of the published v0.1.2-alpha prerelease. Its release notes identify the tested platform, artifacts and installation limits. [v0.1.2-alpha release notes](release-notes-v0.1.2-alpha.md) |

## Value guidance and terminal presentation

The October work inventoried numerical descriptions, specified units and accepted forms, and carried their provenance through parsing, caching, editing, search and display. The maintained-contract follow-up closed 360 incomplete records, reaching 504 of 504 required contracts at that point. External documentation and heuristic diagnostics had separate evidence and limitations. [Numerical implementation history](numerical-inventory/README.md) · [Debt resolution](numerical-inventory/debt-resolution.md) · [Native terminal and POSIX checks](numerical-inventory/native-posix-verification.md)

The October 26 regression review exercised 942 bundled rows at three sizes. Of 358 named test cases, 182 paths had bundled or fixture documentation and 176 had routing evidence alone. The WSL suite had 1,316 passes and two skips. A separate Windows run passed 402 portable model tests. Parser repairs retained aliases and complete operands, while presentation checks covered exact opening-line deduplication, readable rows and terminal control characters. [Regression review](regression-review.md) · [Machine-readable outcomes](regression-coverage.json)

## Bundled menu progress

During November 21–24 the original **942 rows in 76 profiles** were checked against the applicable manuals. The reconciled menus contained **6,487 selectable rows**. The counts below include separate menu rows for aliases and repeat a spelling when it belongs to multiple command paths. Family reports distinguish selectable rows from unique effects, manual spellings and release-specific behavior.

| Command family | Profiles | Original rows | Reconciled rows | Evidence |
| --- | ---: | ---: | ---: | --- |
| `rsync` | 1 | 29 | 216 | [First pass](rsync-option-audit.md) · [Inventory](rsync-manual-coverage.md#manual-inventory) |
| GNU `tar` | 1 | 12 | 157 | [First pass](tar-option-audit.md) · [Inventory](tar-manual-coverage.md#manual-inventory) |
| GNU `grep` | 1 | 14 | 48 | [First pass](grep-option-audit.md) · [Inventory](grep-manual-coverage.md#manual-inventory) |
| GNU and uutils `ls` | 1 | 19 | 60 | [First pass](ls-option-audit.md) · [Inventory](ls-manual-coverage.md#manual-inventory) |
| OpenSSH — `ssh`, `scp`, `sftp` | 3 | 51 | 96 | [First pass](openssh-option-audit.md) · [Inventory](openssh-manual-coverage.md#manual-inventory) |
| Git — stash and worktree | 11 | 85 | 433 | [First pass](git-stash-worktree-option-audit.md) · [Inventory](git-stash-worktree-manual-coverage.md#menu-inventory) |
| Git — commit and log | 2 | 19 | 332 | [First pass](git-commit-log-option-audit.md) · [Inventory](git-commit-log-manual-coverage.md#manual-inventory) |
| `7z x`, `7zz x` | 2 | 8 | 114 | [First pass](7zip-extraction-option-audit.md) · [Inventory](7zip-extraction-manual-inventory.md#selectable-inventory) · [Verification](7zip-extraction-manual-coverage.md#verification) |
| `fd`, `fdfind` | 2 | 38 | 196 | [First pass](fd-option-audit.md) · [Inventory](fd-manual-inventory.md#option-and-spelling-inventory) · [Verification](fd-manual-coverage.md#compatibility-results) |
| `fzf` | 1 | 17 | 209 | [First pass](fzf-option-audit.md) · [Inventory](fzf-manual-inventory.md#option-effects-and-spellings) · [Verification](fzf-manual-coverage.md#compatibility-results) |
| `ffmpeg` | 1 | 16 | 1,759 | [First pass](ffmpeg-option-audit.md) · [Inventory](ffmpeg-manual-inventory.md#selectable-inventory) · [Verification](ffmpeg-manual-coverage.md#compatibility-results) |
| `yq eval` | 1 | 15 | 69 | [First pass](yq-eval-option-audit.md) · [Inventory](yq-eval-manual-inventory.md#effects-and-spellings) · [Verification](yq-eval-manual-coverage.md#compatibility-results) |
| iproute2 — `ip address`, `ip link`, `ip route`, `ss` | 4 | 36 | 175 | [First pass](iproute2-option-audit.md) · [Inventory](iproute2-manual-coverage.md) · [Verification](iproute2-systemd-openssl-verification.md#compatibility-results) |
| systemd — `systemctl`, `journalctl` | 4 | 50 | 216 | [First pass](systemd-option-audit.md) · [Inventory](systemd-manual-coverage.md) · [Verification](iproute2-systemd-openssl-verification.md#compatibility-results) |
| OpenSSL — `s_client`, `x509`, `dgst` | 3 | 33 | 370 | [First pass](openssl-option-audit.md) · [Inventory](openssl-manual-coverage.md) · [Verification](iproute2-systemd-openssl-verification.md#compatibility-results) |
| `uv` | 5 | 56 | 454 | [First pass](uv-option-audit.md) · [Inventory](uv-manual-coverage.md) · [Verification](devtools-batch-verification.md#compatibility-results) |
| Ruff — `ruff check`, `ruff format` | 2 | 30 | 92 | [First pass](ruff-option-audit.md) · [Inventory](ruff-manual-coverage.md) · [Verification](devtools-batch-verification.md#compatibility-results) |
| `pytest` | 1 | 18 | 121 | [First pass](pytest-option-audit.md) · [Inventory](pytest-manual-coverage.md) · [Verification](devtools-batch-verification.md#compatibility-results) |
| Go — `go build`, `go test`, `go run`, `go mod tidy` | 4 | 44 | 171 | [First pass](go-option-audit.md) · [Inventory](go-manual-coverage.md) · [Verification](devtools-batch-verification.md#compatibility-results) |
| .NET — `dotnet build`, `publish`, `restore`, `run`, `test` | 5 | 76 | 242 | [First pass](dotnet-option-audit.md) · [Inventory](dotnet-manual-coverage.md) · [Verification](devtools-batch-verification.md#compatibility-results) |
| `bun run` | 1 | 8 | 121 | [First pass](bun-run-option-audit.md) · [Inventory](bun-run-manual-coverage.md) · [Verification](devtools-batch-verification.md#compatibility-results) |
| Podman — `run`, `build`, `exec`, `logs` | 4 | 44 | 339 | [First pass](podman-option-audit.md) · [Run](podman-run-manual-coverage.md) · [Build, exec and logs](podman-build-exec-logs-manual-coverage.md) |
| PostgreSQL — `psql` | 1 | 21 | 70 | [Inventory](psql-manual-coverage.md) · [Verification](remaining-bundled-verification.md#compatibility-results) |
| Ansible — `ansible-playbook` | 1 | 21 | 61 | [Inventory](ansible-playbook-manual-coverage.md) · [Verification](remaining-bundled-verification.md#compatibility-results) |
| Azure CLI — `az` | 3 | 35 | 50 | [Inventory](azure-cli-manual-coverage.md) · [Verification](remaining-bundled-verification.md#compatibility-results) |
| Google Cloud CLI — `gcloud` | 3 | 34 | 91 | [Inventory](gcloud-manual-coverage.md) · [Verification](remaining-bundled-verification.md#compatibility-results) |
| Espressif — `esptool`, `esptool.py` | 3 | 30 | 77 | [Inventory](esptool-manual-coverage.md) · [Verification](remaining-bundled-verification.md#compatibility-results) |
| PlatformIO — `pio`, `platformio` | 4 | 68 | 98 | [Inventory](platformio-manual-coverage.md) · [Verification](remaining-bundled-verification.md#compatibility-results) |
| Arduino — `arduino-cli compile` | 1 | 15 | 50 | [Inventory](arduino-cli-manual-coverage.md) · [Verification](remaining-bundled-verification.md#compatibility-results) |

The iproute2, systemd and OpenSSL revisit closed 642 additional rows. The next six development-tool families added 969, and the last seven families added 273. In that last batch the tests walked all 497 rows on 16 command paths. Each of the three Ubuntu/Python targets recorded 1,581 passes, zero failures and one Windows-only skip. The strict numerical gate covered 4,426 required records. [System-tool batch](iproute2-systemd-openssl-verification.md) · [Development-tool batch](devtools-batch-verification.md) · [Final bundled verification](remaining-bundled-verification.md)

## Discovered command help

The November discovery audits covered **162 paths across 73 executable names**. Source versions describe the documentation replayed. The host and Noble labels describe the systems that drew the menus. A path can appear here and in the bundled inventory because each route exercises a different source of help. [Maintained matrix](../tests/fixtures/help/matrix.json) · [Fixture provenance](../tests/fixtures/help/README.md)

| Tier | Paths | Observed disposition and checks |
| --- | ---: | --- |
| [Essential](essential-discovery-audit.md) | 46 | 45 selectable menus and one usage-only npm root. Historical captures yielded 597 rows, compared with 3,541 on the complete Resolute or vendor inputs. A shared-reader regression in the historical AWS S3 description failed the initial suites. After repair each target recorded 1,708 passes and one skip. [Essential results](essential-discovery-verification.md) |
| [Next](next-discovery-audit.md) | 65 | All 65 routes supplied selectable declarations, totaling 3,399 rows. GCC retained its bounded fixed-help output when the manual exceeded the byte limit. [Developer tools](discovery-next-tools.md) · [Cloud and embedded tools](discovery-cloud-tools.md) |
| [Extended](extended-discovery-audit.md) | 51 | The primary editions yielded 3,711 rows. Of these paths, 47 had their own selectable help, two iproute2 paths gave usage-only diagnostics and two 7-Zip extraction paths reopened root help. Those root replays added 52 row visits. [System tools](discovery-extended-tools.md) · [Media and utilities](discovery-media-utilities.md) |

The combined Next and Extended walks exercised 7,162 row visits per target, including both root replays. The frozen-source suites recorded 1,870 passes and one Windows-only skip per target. The checks examined fixed requests, shell cells, cancellation, exact insertion and the absence of pending-command execution. The underlying inventories preserve source editions, alternate captures and empty results. [Combined verification](next-extended-discovery-verification.md)

## Test selection, menu redesign and release verification

### Test duration and repository workflow

Phases 1–4 completed the focused edit loop, paired timing baseline, duplicate-work reductions and local test selection. The iproute2 and yq pilots verified selection reports, ordered execution, full fallback and detection of a historical yq failure. Full offline checks ran on all three targets. The two-shard timing applies to one host pilot. [Three-target verification](test-selection-plan.md#full-offline-verification) · [Selection pilots](test-selection-plan.md#phase-4-pilot-evidence) · [Host sharding](test-selection-plan.md#two-shard-host-pilot)

The local refresh aligned the README, controls and gallery with the unpacked runtime. Git, the package builder and the link checker account for generated fixture workspaces, and both hosted link-check attempts include the contributor and pull-request guides. [Refresh workflow](local-build-refresh.md) · [Repository configuration](development.md#repository-configuration)

### Menu review and v0.4.0-alpha selection

Stage 1 reused shared value formatting within each menu open. Warm FFmpeg first-frame medians improved by 31.0–31.5% with matching rows. The earlier performance-only v0.4.0-alpha candidate passed 1,879 tests per target with one Windows-only skip, and an independent build reproduced its packages. [Architecture baseline](runtime-architecture.md#local-performance-baseline) · [Stage 1 evaluation](ffmpeg-menu-performance-plan.md#stage-1-evaluation) · [Candidate identity](release-candidate.md#identity-and-evidence-boundaries)

The menu edit review approved implementation of the revised mockups and verification at both terminal sizes. Six real Bash captures show Simple, Detailed and Expanded at 80×24 and 60×16, including the option count at each level. The redesign passed 1,887 tests per target with one Windows-only skip. All 15 package tests used fresh temporary builds after the earlier candidate failed the changed source-inventory comparison. [Approved review and captures](superpowers/plans/2026-11-24-menu-detail-levels.md#review-record) · [Redesign verification](superpowers/plans/2026-11-24-menu-detail-levels-verification.md#regression-results)

The combined v0.4.0-alpha candidate retained that version number because the performance-only build was unpublished. It included shared value formatting, all three menu levels, compact category labels, shared unit notes and unit search. The serial prose-reuse prototype, idle redraw suppression and serial profile-validation changes were outside the frozen candidate. The November 25 capture's 160 runtime, configuration, profile and version fingerprints matched the release-scope checkout at `bc78f9f` and the capture-build manifest. All six public media files matched their recorded hashes. [Version assignment](versioning.md#assigning-the-next-number) · [Release contents](releases.md#version-040---alpha) · [Controls](usage.md#browser-controls) · [Capture provenance](assets/README.md#november-25-historical-capture)

### Follow-up performance decisions

The investigation compared the three-level browser with the saved pre-redesign renderer. It used real Bash terminal frames and controlled discovery fixtures. [Measurement methods](menu-cost-measurements.md#reproducing-the-measurements)

| Area | Result and decision |
| --- | --- |
| Serial prose reuse | Unfiltered FFmpeg opening fell from 546 to 519 ms at 80×24 and from 555 to 530 ms at 60×16. The small Git control changed little. The 4.4–5.4% gain fell below the 30% target, so adoption was deferred. [Experiment](serial-prose-reuse-experiment.md) |
| Idle redraws | Retained. Idle draws fell from 66 to zero per 10 seconds across both tested sizes and menus. Geometry polling, resize recovery and input remained responsive. [Terminal evidence](menu-cost-measurements.md#idle-redraw-experiment) |
| Serial profile validation | Retained. Bundled loader CPU fell from 118.36 to 74.04 ms at the median. The small menu opened faster with and without overrides, and full-set validation and diagnostics matched. [Loader evidence](menu-cost-measurements.md#serial-profile-validation-experiment) |
| Guarded discovery | Deferred. An ordinary valid cache hit made no probes. The guarded yq hit made one required identity probe and took 11 ms. [Discovery evidence](menu-cost-measurements.md#guarded-discovery) |
| Parallel processing | Kept serial execution. Four processes reduced the median FFmpeg opening time from 498 to 323 ms in the pool comparison while peak PSS increased from 42 to 90 MiB. Threads slowed opening. [CPU, memory and compatibility results](menu-cost-measurements.md#worker-pools-and-cpu-limits) |

### Local release verification

Both 0.4 candidates checked 1,003 packaged inputs against their frozen Git sources and reproduced all 11 release files byte for byte. The archives, launcher, embedded installer payload and checksums passed verification. Each candidate was tested with one full offline suite per target. [Build records and digests](release-candidate.md)

| Candidate | Frozen source and results |
| --- | --- |
| Combined v0.4.0-alpha | `cc30ade99d1ddf2f593b409f66bd05dc0029f44c`. Each target recorded 1,888 passes, zero failures and one Windows-only skip. Historical upgrade, update and removal passed on all three targets. The installed Bash adapter matched the six reference frames and preserved the filter, selection, pending command and terminal state at both sizes. The verified local files remain under `dist/candidate-v0.4.0-alpha-combined/`. [Combined verification](release-candidate.md#combined-candidate-verification) |
| v0.4.1-alpha | `cced50757a53612860d34bbcd77b0f2e0d99d0f0`. Idle redraw suppression and faster serial profile validation were included together in the local patch candidate. Each target recorded 1,890 passes and one Windows-only skip. Installed-menu and historical-upgrade checks passed on all three targets. [Patch verification](release-candidate.md#v041-alpha-local-candidate) · [Combined performance verification](menu-cost-measurements.md#combined-offline-verification) |

Publication was skipped for both candidates. If publication resumes with authorization, confirm hosted Linux and documentation checks on the verified commit, create the matching annotated tag, publish the prerelease from a draft and compare the downloads byte for byte with the tested files. [CI scope](development.md#continuous-integration) · [Publication procedure](releases.md#release-provenance-and-publication)

## Published v0.6.0-alpha and documentation CI

- The published v0.6.0-alpha prerelease tag resolves to `7b2b9c5`, which matches all 1,228 packaged source hashes in `dist/candidate-v0.6.0-alpha/BUILD-INFO.json`. The release body matches the prepared notes, and all eleven public downloads are byte-identical to the first build. The roadmap is itself packaged, so later roadmap edits belong to a later source snapshot. [Published prerelease](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/releases/tag/v0.6.0-alpha) · [Local verification record](release-candidate.md#v060-alpha-local-candidate)
- At `7b2b9c5` all three Linux test jobs passed (Python 3.10, 3.12 and 3.14). The tag workflow finished with a failure because the documentation job stopped before its retry. Lychee reported 27 GitHub HTTP 503s, 90 timeouts and 20 cached errors for URLs also listed as timeouts. The separate `main` workflow passed all three Linux jobs and documentation links at the same commit. [Tag workflow](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/46092894464) · [Main workflow](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/46092727284)
  - The revised retry rule accepts the tagged report. The Podman and OpenSSH guides cite verified upstream files at the original revisions. A local recheck of the 99 distinct affected URLs passed 91 after the bounded retry. Eight Ubuntu Noble manual pages still timed out locally. On `afcd4ee`, the hosted retry ran and recorded zero timeouts. Across 3,314 link occurrences, 39 initial GitHub HTTP 503s fell to nine after retry. The anonymous Contents API returned HTTP 403 rate-limit errors for all six plain file links. Three line references required successful page checks. A subsequent authenticated API check confirmed all nine targets, including the cited lines. The hosted documentation job exited with status 2. [Documentation job](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/46098927992/job/140836677232)
  - CI now supplies its read-only token to the Contents API after repeated GitHub source-page 503s. A local replay of the two hosted reports verified all nine remaining URLs at their linked revisions, including three line references across eight distinct files. The replay used live public API responses. See the [hosted follow-up](../ROADMAP.md#earlier-releases-and-ci).
  - The retry tests capture simulated GitHub Actions annotations. All 22 retry tests passed locally with zero annotations in the test output. A separate invocation of the documentation checker with a failing report emitted a warning and an error, wrote a failed job summary and exited with status 1.

## Earlier validation and documentation refresh

Earlier functional validation used Ubuntu 24.04 under WSL with Bash 5.2.21 and
Python 3.12.3. The suite covered real Bash pseudoterminal interactions,
discovery, drivers, manual import, bulk scans, review forms, installation,
updates, conflict review, native release packaging, and verified release updates.
Deterministic mutation and merge cases were included. Bash syntax, static profiles,
keybindings, and the supplied third-party driver collection were also validated.

The [expanded compatibility matrix](compatibility.md#recorded-validation) records
the dated live results and remaining limits. Docker CLI and Compose help were
checked using extracted Ubuntu packages. The tests required no running Docker
daemon. A real Bash test also verified AWS suffix-help routing, cancellation,
and insertion with instrumented executables that record any action dispatch.
The [Ubuntu and Python test results](compatibility.md#ubuntu-and-python-test-results)
record the local and hosted full-suite outcomes for each matrix entry.

The configuration and documentation refresh on 2026-10-23 ran the complete
Linux suite through `tests/functional_review.py --suite documentation-refresh`.
Of 438 tests, 437 passed and one Windows-only probe test was skipped. All eight
preflights passed, and release-input fingerprints remained stable throughout
the run. The environment used Python 3.12.3, Bash 5.2.21, tmux 3.4, and GCC 13.3.0.
The runtime and fixtures matched that suite. Separate media, link and package checks
covered the final documentation and capture-tool inputs.

The same refresh checked 55 Bash examples for syntax, parsed three JSON examples,
exercised manual import and configuration in a temporary home, and verified
24 ignore-rule cases. All 19 maintained Markdown documents and six Mermaid
diagrams rendered locally. All four terminal assets were regenerated. Unchanged
views retain identical bytes. This local verification does not establish a
GitHub-hosted run or a fresh live third-party compatibility result. Local reports
are retained under `tests/reports/documentation-refresh-2026-10-23/` and media
provenance under `tests/reports/readme-media/`. Neither is a source-package input.

Live rendering also succeeded for an installed `git-commit` page and the local
roff fixture in both plain and gzip-compressed form.

A bounded live scan inventoried 1,040 `/usr/bin` executable names and selected
seven executables, `cp`, `ffmpeg`, `gcc`, `git`, `npm`, `pip`, and `sed`. Five profile/driver
pairs were generated. GCC exceeded the source limit and npm supplied no usable
option declarations. Four generated profiles were marked for review, including
wrapped-prose false positives. This establishes report classification and
loadable output for those installed manuals. Coverage was limited to the selected programs.
A separate bounded scan generated Git root, `add`, and `am` profiles. All eight
generated profiles across both scans loaded and passed literal insertion checks
without invoking target commands or additional help discovery.

A read-only smoke check also opened the existing live report containing 1,040
records, listed its six unresolved entries, and validated all five generated
profile/driver drafts without modifying the collection.

## Reading the evidence

For an option question, start with the family inventory. For a discovery question, start with the tier and follow the source edition to its manifest. The tests consume several Markdown inventories directly. Raw captures, machine-readable review decisions and rendered terminal checks retain their distinct roles. [Audit procedure](development.md#auditing-command-help) · [Maintained fixtures](../tests/fixtures/) · [Numerical review decisions](numerical-inventory/review.json)

The detailed first-pass narratives and October per-path tables preceding this condensation are available in local Git history at `1f26c69202cbd2231e51889d273a55e6a24c0479`. For example, `git show 1f26c692:docs/rsync-option-audit.md` reads the original option-by-option account. Generated logs under `tests/reports/` are local evidence and can be absent in a fresh checkout.
