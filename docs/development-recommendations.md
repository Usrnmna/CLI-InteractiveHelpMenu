# Development recommendations for v0.7.0-alpha and beyond

**[P4](#p4-applying-a-unit-filter) speeds up applying unit filters in the development checkout.** [Filter saved options](#u6-filter-saved-options), review [opt-in recent options](#h1a-recent-options) and check [Git color overrides](#v5-explain-git-color-overrides). These changes postdate the v0.7.0-alpha candidate. [U6, V5 and H1a verification](audit-history.md#u6-v5-and-h1a-verification)

## Choose a task

The [H1a review](recent-option-usability.md) found a three-key path back to the newest choice and several places where the interface leaves the next action unclear. Improve those prompts before considering new data collection. The existing [release handoff](../ROADMAP.md#local-v070-alpha-candidate) remains open.

| Order | Work | User outcome or decision |
| --- | --- | --- |
| Before publishing | [R2 · Release source check](#r2-verify-the-release-source) | Reconcile the source and permissions of the first build. |
| Next interaction change | [U7 · Clarify recent options and favourites](#u7-clarify-recent-options-and-favourites) | Help users find, keep and remove options using existing controls. |
| Evidence before collection | [H1b · Popularity and combinations](#h1b-popularity-and-combinations) | Test whether a frequency view saves work beyond recents, favourites and search. |
| Separate later decision | [H1c · Command-line recall](#h1c-command-line-recall) | Evaluate native shell history first. |

Use the [coordinated verification plan](#group-verification-by-changed-inputs) to combine compatible work. [Provider gaps](#command-coverage), [other shells](#later-improvements) and [older releases](#release-follow-ups) retain their existing conditions.

### Current checkout

The [P4 matrix](audit-history.md#final-p4-offline-runs) is the local reference for the next batch. Each full suite ran 2,235 tests with zero failures. The three new cases passed everywhere. All [2,232 earlier cases](audit-history.md#final-u6-v5-and-h1a-offline-runs) retained their outcomes and skip reasons. The host skipped three checks and each Noble interpreter skipped one.

The [P4 verification](audit-history.md#p4-verification) covers unit filters, exact jumps and editor behavior. The [P3 comparison](audit-history.md#p3-verification) covers the benchmark tooling and an isolated formatter trial.

The pre-S4 review loaded 76 profiles with 7 default drivers and again with 55 example drivers. The 6,487 rows comprise 6,391 flags and 96 keywords. Strict numerical coverage passed 4,426 required records with 93 warnings and 11 informational diagnostics. The December 19 review separately passed 42 focused host cases covering Bash cancellation, Zsh reply validation, Git controls, favourites and impacted selection. The S4 replay below exposed a gap outside those cases.

The development checkout adds [Git color choices](#v4-extend-reviewed-values-to-git-log-color), [deferred discovery imports](#p2-measure-startup-before-changing-the-renderer) and [focused fzf selection](#t1-expand-focused-test-selection). The small Git menu opened 35–36 ms sooner. The 91 fzf cases matched full-run outcomes and took 99–169 seconds. These changes postdate the [local v0.7.0-alpha candidate](release-candidate.md#v070-alpha-local-candidate) below. The version string alone cannot identify the tested build.

| Included in the local candidate | Outcome |
| --- | --- |
| [S1](#s1-initial-option-selection), [S2](#s2-search-cancellation), [S3](#s3-aws-description-boundaries) | Exact opening selection, restored search state and cleaner AWS descriptions |
| [U1](#u1-show-why-an-option-matched), [U2](#u2-keyboard-reference), [U3](#u3-narrow-terminal-navigation), [P1](#p1-menu-opening-and-search-latency) | Match explanations, keyboard guide, opt-in narrow navigation and lower opening latency |
| [V1–V3](#coordinated-git-milestone) | Reviewed Git relationships, layouts and ordered marks |
| [L1 and L3](#diagnostics-and-collection-management), [L2 and L4](#favourites-and-linux-zsh) | Readable reports, collection previews, per-user favourites and Linux Zsh support |
| [E1 and E2](#edit-safeguards), [E3](#e3-shell-integration-checks) | Protected delimiters and required values, shared wording and cross-shell checks |
| [U4](#u4-jump-to-an-exact-search-result), [U5](#u5-make-saved-options-visible), [R1](#r1-qualify-the-combined-release) | Exact jumps, saved-state feedback and combined package checks |

Keep Bash as the install default. Retain split view by default at 60–79 columns and `CLI_HELP_NARROW_MENU=1` for the optional narrow screens. The [original baseline](#baseline-evidence) and completed task sections below retain the earlier reproduction steps.

### Maintainer and agent workflow

1. Read [AGENTS.md](../AGENTS.md), the relevant roadmap phase and the task below. Inspect `git status --short --branch`, `git rev-parse HEAD` and `cat VERSION`. Preserve unrelated changes. Check the current behavior before relying on the baseline.
2. Identify the requested outcome, affected files and tests. A review request permits investigation. Implement only the authorized scope. Obtain explicit approval before changing architecture, ownership, supported grammar or deployment targets. Record a maintainer decision only when explicitly given.
3. Reproduce the example on the unchanged inputs. Record the profile or fixture, terminal size, keys, selection, buffer and cursor. When behavior differs from the historical finding, investigate the difference before editing.
4. Keep acceptance checks separate for each task. Combine overlapping verification for coordinated milestones. Use the [verification recipes](#verification-recipes) and the [handoff template](#handoff-template). Record completed batches and unresolved findings in the roadmap. Keep supporting evidence in the corresponding audit.
5. Leave commits, pushes, tags and publication to the maintainer unless separately authorized. A passing focused check establishes only the cases it exercised.

**For manual review**, start with the [Bash walkthrough](#manual-bash-walkthrough) or the [Zsh and favourites walkthrough](#manual-zsh-and-favourites-walkthrough), then compare the observed result with the task's acceptance criteria.

**For an AI agent**, copy the following assignment and replace the bracketed fields. Choose review only when the desired behavior still needs a decision.

```text
Read AGENTS.md, ROADMAP.md and task [ID] in docs/development-recommendations.md.
Scope the work to [review only / implement the specified change].
The desired outcome is [behavior]. Preserve [constraints and unrelated changes].
Reproduce [case] at the current revision. Check the relevant source and tests.
Run [focused checks] and report the evidence using the handoff template.
Identify any decision still needed. Leave unrelated tasks and release actions untouched.
```

**Shared constraints.** Keep pending text and operands out of discovery requests. Use fixed, permitted help, manual and version probes. Treat failed or timed-out probes as missing evidence. Respect quotes, attached values, required operands, `--` and child-command boundaries. Preserve the original line and character cursor on cancellation or failure. Never execute the pending command from the browser. See [execution boundaries](discovery-and-safety.md) and [argument syntax](argument-syntax.md).

## Coordinated shell and verification milestone

### S4 Validate Bash edit replies

**Observed at `a671753`.** The [Bash widget](../bash/interactive-help.bash) checks the number of fields read by `mapfile` and the cursor's digits. An unterminated final field can still count as a field. Process substitution also separates the producer's exit status from the reader's. The [Zsh widget](../zsh/interactive-help.zsh) checks termination, status and bounds. Its [bad-response regression](../tests/test_zsh.py) passed during this review.

To reproduce, use [BashSession](../tests/test_bash_pty.py) in a disposable home. Set `CLI_HELP_PYTHON` to a private executable script with a `#!/bin/sh` header and one body below. Type `rsync --ar`, check point 10, trigger Alt-H and read the buffer without submitting it. Use a fresh session per body.

| Helper body | Observed on Bash 5.3.9 | Required result |
| --- | --- | --- |
| `printf '1\0x\0'` | `x`, point 1 | Same valid edit |
| `printf '1\0x'` | `x`, point 1 | Original line, point 10 |
| `printf '99\0x\0'` | `x`, point 1 | Original line, point 10 |
| `printf '1\0x\0'; exit 1` | `x`, point 1 | Original line, point 10 |
| `printf '1\0x\0extra\0'` or no output | Original line, point 10 | Unchanged |

No pending command executed. These cases used controlled helpers. They do not establish that the ordinary Python helper emits malformed output.

**Implemented.** The widget checks the producer's exit and requires two complete NUL-terminated fields with no trailing bytes. It validates the entire single-line reply and a bounded decimal character offset before assigning either Readline variable. The [helper protocol](runtime-architecture.md) stays unchanged.

Run [the Readline tests](../tests/test_bash_pty.py) in Emacs and Vi insertion modes and [the installed widget tests](../tests/test_release_terminal.py). Check empty or multiline text, trailing bytes, oversized or nondecimal offsets, interrupts and a valid multibyte edit before a quoted suffix. Compare cancellation, resize recovery and valid edits in both shells. Bash 4.4 remains an untested minimum for this change.

### R2 Verify the release source

**Observed locally.** Comparing the first build's `BUILD-INFO.json` against Git blobs at `0db6250` matched 1,244 of 1,246 SHA-256 values. The differences were `ROADMAP.md` and this document. Comparing the frozen copies with that commit isolated the H1 proposal added after the freeze. At `a671753`, 28 manifest entries differ and `cli_help/discovery_settings.py` is an additional runtime input. Neither revision matches the first build. This check establishes local source differences only.

**Implemented.** [Compare a local Git tree with the first build](release-candidate.md#compare-the-release-source-with-git). The checker reports missing and extra paths, content changes and permissions independently for the manifest and archives where applicable. Both archives also have four mode differences caused by the builder's filename rules. [Regression tests](../tests/test_release_source.py) include an exact match, staged changes, a new module, changed Markdown, mode drift and invalid inputs.

**Open decision.** Review `tests/reports/v070/HANDOFF.md`. Reconcile the intended source and mode policy while preserving later work. If package inputs change, follow [versioning](versioning.md) and [exact-package verification](#batch-and-release-verification) for the selected snapshot. Keep results outside frozen sources. Hosted verification, tagging and publishing remain separate.

### T2 Make offline runs reproducible

**Implemented.** The [prepared offline workflow](development.md#prepared-offline-audits) checks the archived files and fixture modes before a long run, records target identities and summarizes ordered test results, skips, elapsed time and exits. Use `--summary` after an interruption and `--compare` to assess a completed full run against fresh inputs. Restart incomplete or invalidated targets. Review changes to external host packages separately. No per-test reuse or hosted sharding is enabled.

[Audit regressions](../tests/test_offline_audit.py) cover unresolved inputs, changed fixtures, changed shared files, incomplete streams and failed tests. Compare the summaries with the ordinary transcripts using the [combined verification record](audit-history.md#s4-t2-and-r2-verification).

## Coordinated option review milestone

### U6 Filter saved options

**Implemented.** In [either list](usage.md#filter-either-list), the configured search action filters literal spellings, including stale ones. Selection follows the exact identity when visible. Save order, favourite file format and main search order stay unchanged. Removal refreshes from the locked update.

For a manual check, open **F**, apply a filter, select a match and begin a second search. Press Escape to restore the prior filter and item. Press Escape again to restore the underlying menu. Check no matches, stale removal, remapped keys and F1 during typing. The [long-list regression](../tests/test_favourites.py) uses 27 entries. From the first row, `/13` and Enter find item 13 in four keystrokes versus thirteen Down presses. The final review jump is common to both paths.

### U7 Clarify recent options and favourites

**Recommended next, unimplemented.** The [screen review](recent-option-usability.md#what-the-screen-reveals) found missing guidance in [the shared list panel and keyboard guide](../cli_help/ui.py). Keep the current two-step review, bindings, independent stores, list order and opt-in boundary.

1. Give an empty recent list a short explanation of how an entry gets there. When a filter misses, explain that it matches spellings and point to main search for descriptions and units. Suppress jump and remove hints without a row. Keep removal on stale rows.
2. Make the existing **?** and **F1** help visible where they work. Explain that **f** inside a list removes the entry from that list. On a live recent row, describe Enter to review and **f** on an unsaved option to keep it. Use configured labels, give recovery actions priority at 60 columns and keep printable keys literal during filtering.
3. Repeat the [scripted routes](recent-option-usability.md#repeating-the-comparison). Cover remaps, 60/79/80-column transitions, both layouts, disabled recording, inaccessible stores, stale rows, active filters, Git marks and cancel. Require the same returned spellings, no extra actions on successful paths and no new reads or writes. Use the [shared shell selection](#group-verification-by-changed-inputs) and one integrated matrix for a retained runtime change.
4. Compare the current and proposed prompts with first-time readers using disposable state. Alternate which version appears first. Ask readers to repeat an edit, keep a recent option as a favourite, remove only the recent copy and find a flag by unit. Give no shortcut hints. Record task success, wrong-list removals, help requests and actions to recovery in aggregate. Check that readers can distinguish saving from editing before advancing.

### H1 Option and command-line history

The accepted scope covers option recency alone. Frequency, suggestions and command-line recall remain separate proposals. Explicit favourites stay independent.

#### H1a Recent options

**Implemented, off by default.** [Recording and clearing](usage.md#recent-options) use a separate private state file shared by Bash and Zsh. A successful response flush for a single bundled choice moves its exact command and option identity to the front. This establishes emission only. The [entry point](../cli_help/main.py) excludes custom and discovered profiles, previews, failed emissions and marked batches. A Git value choice stores only its row spelling.

- Keep 20 distinct spellings per command, 1,000 overall and a 1 MiB file limit. Retain the file on disable, update and uninstall. Explicit deletion works while disabled.
- Use [disposable state tests](../tests/test_recent_options.py) to check private modes, deduplication, scope, concurrent changes, clearing, faults and the absence of operands, filters and values. Automatic access must remain disabled unless explicitly enabled.
- In [real Bash and Zsh](../tests/test_zsh.py), review a saved and a recent option across a resize. Verify current definitions, the quoted suffix, character cursor, cancellation and no execution. Compare the [paired startup check](menu-cost-measurements.md#h1a-opt-in-startup-check) separately from loaded test runs.

The [scripted evaluation](recent-option-usability.md#picking-a-route) supports keeping H1a optional. Repeating the latest choice needs no advance save. A curated favourite can remain easy to reach after unrelated edits or eviction. Search remains important when only the meaning is known. [Verification and limits](audit-history.md#h1a-usability-review)

#### H1b Popularity and combinations

**Defer additional collection.** A [synthetic frequency sort](recent-option-usability.md#would-frequency-help) put more targets first in some sequences. Switching on every visit took more actions than recency alone in all five sequences. The H1a file contains distinct identities, so it cannot recover earlier frequencies or co-occurrence.

1. **Test a mock view first.** Use synthetic identities only. Keep newest-first on open and offer a temporary frequency view inside recall. Break ties by recency. Compare the same tasks with a short curated list, normal navigation, main search and list filtering. Include repeated choices separated by unrelated work, changing tasks, rare flags, ties and eviction. Include the costs of switching, misses, returning to recency and saving favourites. Check whether users can explain why a suggestion appeared.
2. **Decide whether it earns a place.** A proposed threshold is at least one fewer median action per successful return than the best existing route in two distinct repeat-use scenarios, with no increase in failed tasks or wrong edits when the task changes. Check with readers as well as scripted routes. If the gain depends on knowing the ranking in advance, keep the present lists.
3. **Seek a separate decision before recording counts.** Specify an independent opt-in, eligible edits, caps, ageing, disclosure, per-command and global erasure, removal of a single identity and behavior on disable or downgrade. Prefer counting only successful single bundled emissions by exact command and spelling. Retain all [H1a exclusions](usage.md#recent-options). Never backfill from shell history or reinterpret old recency as usage counts. Test concurrent updates, resets, aliases, failures and privacy before a runtime trial. Leave main search, favourites and the pending command unchanged.
4. **Keep combinations separate.** Adjacency across edits does not establish joint use. Any later, separately approved experiment should start with explicitly confirmed, reviewed multi-switch edits only. Count spellings, expire data, explain suggestions and check prerequisites, aliases and conflicts with existing syntax rules. Never infer validity from popularity, auto-apply a suggestion or reorder a line.

#### H1c Command-line recall

Evaluate native Bash and Zsh history navigation first. Full lines can include secrets even when a command looks harmless. A separate decision must cover the source, session scope, exclusions, preview exposure, retention and erasure. Prefer an explicit shell-owned, session-only experiment with synthetic lines and no second persistent history file. Do not import history files or pass recalled commands to probes.

Require a preview and explicit replacement of the pending buffer, followed by ordinary shell editing. Cancel must restore the original line and character cursor. Test multiline and control-character rejection, quoted Unicode, a populated buffer and an execution sentinel in both shells. If safe review and exclusion cannot be demonstrated, retain native recall and defer integration.

### V5 Explain Git color overrides

**Implemented.** In `git log --color --no-color HEAD`, place the cursor just after `--color`. [Details and the chooser](usage.md#git-option-controls) identify the later `--no-color`. With a different related row, **r** follows it for review. The advisory does not change the literal preview, remove a switch or rely on recent options.

Verify the last recognized color mode, earlier switches, repeated resets, flag-like operands, unknown words and the `--` boundary. Keep [resolver and screen tests](../tests/test_git_choices.py) separate from the [terminal and pipe probes](../tests/test_git_commit_log_packaged.py). Exercise direct insertion and the chooser in both shells.

## P3 Profile FFmpeg text preparation

**Experiment complete. Defer the runtime change.** The [trial](menu-cost-measurements.md#p3-ffmpeg-paragraph-cleanup) reused cleaned sentences only when joining them reproduced the input exactly. It cut 1,637 of 6,160 cleanup calls and reduced median constructor CPU by 16.3%. Median time from Alt-H to the complete menu fell 6.4–7.5% in Bash and Zsh, below the 30% target. The [earlier exact-string cache](serial-prose-reuse-experiment.md) also fell short. Keep the complete search text and final cleanup in the runtime.

**When to revisit.** At roughly 315 ms per opening, the 30% goal requires about 95 ms of end-to-end savings. The entire final cleanup took about 29 ms of instrumented CPU. Reopen this approach only with evidence of a larger opportunity or a separately agreed performance goal. Use the [reproduction procedure](menu-cost-measurements.md#repeat-p3) and [verification record](audit-history.md#p3-verification) for comparisons.

1. Use the [component profiler](../tools/menu_benchmark/phase1/components.py) to count distinct inputs to [concise_description](../cli_help/presentation.py) per stage. Compare the cleanup call sites inside `description_blocks` with [value formatting](../cli_help/value_semantics.py). Measure uninstrumented [Browser construction](../cli_help/ui.py) separately.
2. Trial one local change at a time, starting with avoiding redundant cleanup of already normalized paragraphs. Compare concise text, full Details, searchable evidence, warnings and ordered matches on every row. Include wrapped examples, code blocks, conflicting evidence and decimal units. Discard variants that change results or shift work to the first query.
3. Use the [paired terminal harness](menu-cost-measurements.md#repeat-p3) for 40 alternating pairs in each shell on a quiet host. Retain the [P1 decision rule](#p1-menu-opening-and-search-latency) of 30% median improvement for a large-menu claim, improved p95, and existing control and memory limits. Record a deferral if the benefit falls short. Keep selective loading, persistent indexes and extra workers out of this experiment.

## P4 Applying a unit filter

**Implemented, unreleased.** The [P3 search diagnostic](menu-cost-measurements.md#applying-a-unit-filter) found that applying `bps` spent about 54 ms checking for an exact jump. The [browser](../cli_help/ui.py) now skips categories with neither spelling during this check. A category containing a candidate still supplies the full filtered row position. Opening retains the prefix and prose fallbacks. In 40 alternating pairs per case, applying `bps`, `ms` and `B/s` took 2.8–4.0 ms at the median in both shells, down from 27–58 ms.

The [unit matcher](../cli_help/menu_units.py) skips impossible pattern matches to limit the cost of visiting a new category after applying a filter. Word checks account for Unicode case equivalents. The original patterns still determine which expressions count as units. [Measurements and reproduction](menu-cost-measurements.md#p4-applying-unit-filters) · [Verification](audit-history.md#p4-verification)

**Repeat for future search changes**

1. Start with a fresh unfiltered FFmpeg browser. Measure the final keystroke, Enter and an unchanged redraw separately. Count rows whose prose aliases are prepared during [exact-destination lookup](../cli_help/ui.py). Include `bps`, `ms`, `B/s`, an exact flag, a trailing-equals form and a miss.
2. Confirm that an applied unit search with no literal spelling or trailing-equals form prepares no new prose aliases during the exact-jump lookup. Test a literal that follows an earlier alias in the filtered list. Preserve case, category order, the filtered index, existing jump precedence and the opening prefix and prose fallbacks. Leave the normal matching and visible category counts intact.
3. Compare [exact jumps](#u4-jump-to-an-exact-search-result), [search cancellation](#s2-search-cancellation), all-row evidence, both layouts and both editors. Require a repeatable median and p95 reduction for applying unit filters. Time subsequent category changes, misses and repeated searches to catch displaced work. Use 40 alternating pairs and the [existing control and memory limits](#p1-menu-opening-and-search-latency). Keep any runtime change subject to integrated verification.

## Edit safeguards

**Implemented, unreleased.** The original reproductions used the bundled profiles, the [menu loop](../cli_help/ui.py) and an [80×24 simulated screen](../tests/test_numerical_presentation.py). The first and third problems were also reproduced at `5efbcf6` in private 100×24 Bash and Zsh sessions with discovery off. **Use inert fixtures for terminal replays. Never submit these lines at a prompt.**

| Pending text and character cursor | Action after Alt-H | Before E1–E3 | Required result now |
| --- | --- | --- | --- |
| `rsync -- --delete` at 8 | Previously Enter | `rsync --archive --delete` at 16 | No menu or edit, cursor 8 |
| `git log -- --graph` at 10 | Previously Enter | `git log --oneline --graph` | No menu or edit, cursor 10 |
| `git log -n 10 HEAD` at 10 | `/`, Ctrl-U, type `--oneline`, Enter twice | `git log --oneline 10 HEAD` at 18 | No edit, cursor 10 |
| `rsync --ar "private dir" dest` at 10 | Enter | `rsync --archive "private dir" dest` | Same completion, cursor 16 |

### E1 Preserve an active delimiter

[Context resolution](../cli_help/core.py#L248) rejects a decoded `--` with any following token before discovery or a menu action. [Core tests](../tests/test_core.py) cover every cursor position, quoting, escaping, tabs and an empty quoted word. The earlier `end_of_options` rule still applies after the delimiter. A trailing prefix remains editable, including the [7-Zip stop switch](argument-syntax.md#7-zip-extraction-switches). When a preceding option consumes `--` as a value, subsequent options remain available where the grammar allows.

For a passive replay, run the following in each mode. Expect `rejected` and `active_delimiter` with exit 1, advice to move before the marker and no suffix in the report. Repeat with `CLI_HELP_LINE='git log -n 10 HEAD'` and `CLI_HELP_POINT=10` for E2. Expect `ready` and `option_value_protected` with exit 0. Omit `--format text` to check JSON.

```bash
for shell in bash zsh; do
  CLI_HELP_DISCOVERY=off CLI_HELP_LINE='rsync -- --delete' CLI_HELP_POINT=8 \
    python3 -B cli_help/main.py --explain --shell "$shell" --format text
done
```

### E2 Keep required values with their option

[Declared forms](../cli_help/arguments.py), profile metadata and inherited route options determine how many separate words a bare spelling requires. When at least one follows, [final insertion](../cli_help/core.py#L506) refuses a different spelling, count or reviewed Git edit with `option_value_protected`. Direct selection and a [favourite jump](../tests/test_favourites.py) share that check. The [passive report](diagnostics.md#explain-a-command-context) permits browsing because an ordinary same-name selection can keep the original token. Values stay out of reports, menu proposals and discovery arguments.

Regression checks include `git commit -m "a b" HEAD`, `ffmpeg -map 0:v out.mkv`, negative maps, incomplete pairs, route-only declarations and quoted Unicode. Treat `ip route to` as an exact value-taking keyword even though it prefixes `tos`. Preserve completion of `ffmpeg -c:` to `-c:v`. See [argument syntax](argument-syntax.md#protecting-existing-words) for the boundary between complete names and prefixes.

### E3 Shell integration checks

[Shell tests](../tests/test_zsh.py) inspect the Readline and ZLE buffers, cursor, numbered scrollback and execution markers in disposable homes. Replay the table at the default binding, then after resizing and remapping. Save in Bash, resolve and remove in Zsh, then reopen in a fresh Bash session. Verify default, overridden and restored bindings and compare the Zsh builtin rejection with an explicit external path. [Upgrade tests](../tests/test_update.py) simulate an older Bash-only manifest and compare startup bytes.

Shared actions use neutral wording, including the [Git layout chooser](../cli_help/git_choices.py). Shell-specific instructions remain explicit for Bash builtins, Readline and ZLE. Follow the [manual walkthroughs](#manual-bash-walkthrough) for a terminal check.

### Combined edit verification

The [verification record](audit-history.md#edit-safeguards-and-shell-integration) covers 318 focused tests per target across the initial selection and the two additional fixture modules. Use the [focused runner](#focused-host-checks) with a trusted Zsh binary available inside the sandbox. Keep the rendering tests for the changed quoting guidance. On a prepared host with Zsh installed, run the following from the repository root.

```bash
python3 -I tests/run_sandbox.py -- bash tests/run.sh --selected \
  test_core test_argument_syntax test_context_diagnostics test_git_choices test_bash_pty \
  test_zsh test_invocation_expansion test_favourites test_menu_levels test_update \
  test_installation test_program_corpus test_expansion_development test_expansion_systems \
  test_psql_manual_inventory test_7zip_manual_inventory test_fd_manual_inventory \
  test_dotnet_manual_inventory test_iproute2_manual_coverage \
  test_syntax_terminal.SyntaxScreenTests.test_extraction_all_rows_and_complete_details \
  test_syntax_terminal.SyntaxScreenTests.test_fd_all_rows_and_complete_details \
  test_syntax_terminal.SyntaxScreenTests.test_iproute2_manual_menus \
  test_syntax_terminal.SyntaxScreenTests.test_dotnet_manual_menus \
  test_syntax_terminal.SyntaxScreenTests.test_psql_and_playbook_manual_menus \
  test_ubuntu_provider_roots test_operations_manual_inventories test_workflow_baseline
```

Verify identical ordered cases and account for skipped native checks. Validate both driver sets, strict numerical coverage and offline links. Freeze the integrated inputs once for [one full run per target](../ROADMAP.md#how-to-audit-a-batch). Keep package qualification separate until release inputs exist.

### R1 Qualify the combined release

**Selected scope.** The [0.7 plan transition](versioning.md#version-numbering-and-planned-releases) combines reviewed edits, personal choices and a second interactive shell with U4 and U5. The [release notes](release-notes-v0.7.0-alpha.md) cover the favourite round trip, Zsh setup, cancellation and removal. The [gallery](assets/README.md) distinguishes the current captures from earlier scenarios.

1. Before rebuilding, check the first-run commands, version, changelog and packaged paths. Include the Zsh adapter, favourites module, tests and candidate notes. Exclude personal files, shell history and generated reports.
2. Run the [combined checks](#group-verification-by-changed-inputs), then freeze once. Follow the [package procedure](release-candidate.md#final-source-and-package-checks). Compare two builds and supply the first set plus the historical installer to each full run. Also verify installed prefixes, startup bytes, custom files, favourites and the adjacent upgrade.
3. Record exact outcomes outside packaged paths in `tests/reports/v070/HANDOFF.md`. Before tagging, check the planned commit against the first build manifest. Keep [older release and CI follow-ups](#release-follow-ups) separate.

### U4 Jump to an exact search result

Opening Alt-H and typing a filter are deliberately different. [S1](#s1-initial-option-selection) gives precedence to an exact pending token. The applied `/` filter keeps the current category if possible and the first match in profile order. For example, [searching for `--force` in rsync](usage.md#why-an-option-matched) first selects a reference in another option’s details.

In a read-only survey starting in category zero, **1,593 of 6,487 literal searches** selected a different spelling across 73 command paths. In 498 cases the exact row was in another category. This includes keywords, short flags, trailing equals signs and identity-guarded profiles loaded as data. These counts describe the first highlight. They cannot establish how often users choose an unintended option. Reproduce from the repository root.

```bash
PYTHONPATH=cli_help python3 -B - <<'PY'
from pathlib import Path
from core import load_profiles
from ui import Browser

total = different = elsewhere = 0
paths = set()
for profile in load_profiles(Path("profiles")):
    browser = Browser(profile)
    for index, group in enumerate(profile["categories"]):
        for row in group["options"]:
            browser.category = 0
            browser.set_query(row["flag"])
            assert row in browser.options(index)
            total += 1
            if browser.options()[0]["flag"] != row["flag"]:
                different += 1
                elsewhere += browser.category != index
                paths.add(tuple(profile["command"]))
            browser.jump_exact()
            assert browser.current_option() is row
print(total, different, elsewhere, len(paths))
PY
```

**Implemented.** [Jump to an exact result](usage.md#jump-to-an-exact-result) uses `e` by default. An older mapping wins. An applied filter reuses S1’s literal and trailing-equals comparison. The hint appears only for a distinct destination. Search text, ranking, counts and Git marks stay intact. The action only moves the highlight.

The [replay](audit-history.md#exact-search-and-saved-option-feedback) reached all 6,487 rows. Retain coverage for case, keywords, aliases, absent targets, cancellation, narrow Details and both shells.

### U5 Make saved options visible

**Implemented.** The old footer lost the list hint at 60 and 80 columns. The action row now shows the highlighted option’s saved state, the next save or removal and the list shortcut where it fits. It shares space with Git and exact-search controls. The keyboard guide retains the full bindings.

The interactive menu reads the current command’s identities once on open. The list refreshes them. A locked, explicit save or removal preserves concurrent edits and skips redundant writes. Invalid storage requires a successful refresh before editing. Opening creates no file. Previews and passive reports skip private data. Identity and location are unchanged. [Usage](usage.md#personal-favourites) · [Cost comparison](menu-cost-measurements.md#saved-option-feedback)

## Feature and performance work

### V4 Extend reviewed values to Git log color

**Implemented.** On the bundled [Git log color row](git-log-manual-inventory.md#selectable-inventory), press `v` to preview the bare spelling, `auto`, `always` or `never`. Direct Enter keeps `--color=`. [V2](#v2-argument-value-browser) keeps its existing layout forms. Repeat these checks when changing the chooser.

- Verify the bare form and the candidate values `auto`, `always` and `never` against both packaged versions with a disposable repository. Capture redirected and terminal output separately, including the effect of an earlier or later override. Keep only verified literal choices.
- Generalize the current `--pretty`-specific checks and labels only where needed. Validate against the exact active bundled row. Preserve direct insertion, custom profile behaviour, restrictions on marked edits and cancellation.
- Exercise [packaged Git](../tests/test_git_commit_log_packaged.py), [choice validation](../tests/test_git_choices.py) and both shell editor tests. Compare preview, inserted bytes and cursor before quoted operands. Defer arbitrary values, additional providers and schema changes.

### P2 Measure startup before changing the renderer

**Implemented.** Interactive static menus validate [settings](../cli_help/discovery_settings.py) immediately. [The entry point](../cli_help/main.py) loads discovery on a miss, an identity guard or a direct discovery request. [Startup regressions](../tests/test_discovery.py) cover malformed files, invalid settings and disabled discovery. The [paired comparison](menu-cost-measurements.md#p2-discovery-imports) isolates this change. No presentation or result cache was added.

A December 17 diagnostic on Ubuntu 26.04.1 and Python 3.14.4 measured process CPU in 15 fresh interpreters after one warm-up. Median imports of `main` and `ui` took **82.30 ms**, loading the 76 profiles took **69.30 ms**, and constructing browsers for Git worktree remove, rsync and FFmpeg took **0.14, 17.80 and 132.22 ms** respectively. In separate simulated 80×24 draws, repeating an applied FFmpeg `bps` filter took **0.745 ms** median and **0.761 ms** p95. These component timings exclude actual shell startup, terminal I/O and discovery. They do not establish end-to-end savings.

To repeat, launch `python3 -B` with `cli_help` first on the import path. Bracket imports, `load_profiles(Path("profiles"))` and each `Browser(profile)` in the order above with `time.process_time_ns()`. For redraw, call `set_query("bps")` once and time `draw` with the same browser, keys and [CellScreen](../tests/test_numerical_presentation.py) for 40 draws after two warm-ups. Use nearest-rank p95.

1. Trace fresh helpers for a small, medium and large menu in both shells. Separate interpreter startup, imports, JSON reading, validation, presentation and first complete frame. Measure discovery hits and misses independently with permitted fixed probes.
2. Investigate import cost for small menus first. If a measurable dependency is unused on the path, trial delaying that import. Keep full configuration checks, malformed-file failures, source precedence and diagnostic output stable. For FFmpeg, trace formatting and repeated searches separately. The redraw sample alone gives little reason to add a match cache.
3. Apply the [P1 comparison protocol](#p1-menu-opening-and-search-latency) with 40 paired launches, controls, p95, memory and exact frame parity. Set a proposed small-menu goal of at least 15 ms median first-frame improvement with improved p95. Retain the existing large-menu target for large-menu claims. Reject changes that shift cost to the first query, value chooser or favourite, or bypass identity checks. Persistent indexing, partial validation and workers remain deferred.

### T1 Expand focused test selection

**Verified on all three targets.** The 91 fzf cases matched full discovery order and outcomes, with no skips. The [impact map](../tests/test-impact.json) covers iproute2, yq and [fzf](test-selection-plan.md#fzf-selection). The fzf selection includes a [dedicated inventory](../tests/test_fzf_manual_inventory.py), [packaged client](../tests/test_fzf_packaged.py) and a [rendered all-row case](../tests/test_syntax_terminal.py). The packaged client must match the target by executable mode and SHA-256. Recheck this mapping when fixture releases or consumers change.

1. Record the current selector explanation and a timed manual selection first. Enumerate the exact profile, captures, package and editor consumers. Require a matching `FZF_TEST_BINARY` fixture for the target and verify that the packaged tests executed.
2. Add report-only mapping checks with `test_impacted_suite`. Compare IDs with the manually reviewed set. Test missing and mismatched fixtures, shared files, deleted paths, unknown paths and untracked sources. Keep full fallback when coverage is uncertain. A missing fixture still leaves a coverage gap even after fallback.
3. Pilot opt-in execution after the mapping passes. Measure elapsed developer time against the manual selection and ordinary full run. Require all expected cases and explicit skips, then compare the next full matrix on identical inputs. Keep [result reuse and hosted sharding](#shorten-the-development-test-cycle) conditional.

### Group verification by changed inputs

Run focused checks in [prepared sandboxes](development.md#prepared-offline-audits) with native Zsh available. Include any new tests in the corresponding selection. These commands exercise current coverage. Add the reproductions above before claiming a fix.

| Batch | Focused modules for `bash tests/run.sh --selected` | Exit evidence |
| --- | --- | --- |
| A · S4, T2 and R2 | `test_bash_pty test_zsh test_terminal_screen test_timed_unittest test_impacted_suite test_release_snapshot test_release_terminal test_release_source test_offline_audit` | Invalid replies leave both editors unchanged. Interrupted runs cannot appear complete. Report first-build drift before publication. |
| B · U6, V5, H1a and proposed U7 | `test_favourites test_recent_options test_git_choices test_git_commit_log_packaged test_menu_levels test_bash_pty test_zsh test_core test_discovery.StartupTests test_expansion_development` | Preserve edit boundaries, keyboard help, saved data and search order. Check privacy and failure cases separately. Repeat the [list comparison](recent-option-usability.md#repeating-the-comparison) for U7. |
| P4 · Applied filters | `test_menu_levels test_numerical_presentation test_presentation_descriptions test_core test_ffmpeg_manual_inventory test_bash_pty test_zsh test_favourites test_recent_options` | Verify all-row parity, alias work, navigation, cancellation and literal insertion. Run the [paired filter procedure](menu-cost-measurements.md#repeat-p4) in both shells. |

For the unit matcher alone, run `test_menu_levels.MenuLevelTests test_numerical_presentation test_presentation_descriptions test_core.BrowserTests`.

Keep timing comparisons separate from test load. Use the [P3 reproduction](menu-cost-measurements.md#repeat-p3) for formatter trials. Only a retained runtime change joins an integrated batch, with the [P1 controls](#p1-menu-opening-and-search-latency). H1b and H1c each require separate approval before collecting additional data.

Freeze each ready batch once. Use [one full unsharded matrix](../ROADMAP.md#how-to-audit-a-batch) on `host`, `noble310` and `noble312`. Compare IDs, outcomes and skip reasons against the most recent [integrated verification](audit-history.md#final-p4-offline-runs). For a release, attach the verified first build and historical upgrade fixture to that same run. The 91-case fzf selection cannot qualify shared shell or browser changes.

**Earlier batches**

| Batch | During iteration | Final evidence |
| --- | --- | --- |
| E1–E3 | [Combined edit verification](#combined-edit-verification) covers the resolver, menu, reports, both shells, migration and affected help screens | One full run per prepared target on the integrated checkout. The candidate uses its own package inputs |
| U4, U5 and R1 | Run the shared menu, key guide, Git, persistence and shell checks below. Compare first-frame and first-save costs before freezing | Run the full suite once per target with the verified first build and historical fixture. Preserve installed-prefix evidence and compare ordered IDs and skips with E1–E3 |
| V4, P2 and T1 | Check packaged Git first. Measure startup separately on a quiet host. Compare the fzf plan with the manual set before opt-in execution | One ordinary unsharded matrix on the integrated snapshot. Match fzf IDs and outcomes by target. Preserve native shell and packaged-client evidence |

For V4, P2 and T1, run the following focused set with the prepared target fixtures and Zsh. Then exercise [fzf selection](test-selection-plan.md#fzf-selection) on an isolated mapped change. Shared runtime changes in the integrated checkout must still request full discovery.

```bash
bash tests/run.sh --selected test_git_commit_log_packaged test_git_choices \
  test_bash_pty test_zsh test_impacted_suite test_discovery test_core
```

The focused U4/U5 selection runs in each [prepared sandbox](test-selection-plan.md#reproduce-the-paired-offline-baseline) with Zsh available and the target fixtures loaded.

```bash
bash tests/run.sh --selected test_favourites test_git_choices test_menu_levels \
  test_zsh test_core test_functional_matrix test_numerical_presentation \
  test_terminal_screen test_bash_pty
```

Check numerical coverage, both driver sets and offline links. Use [one unsharded matrix](../ROADMAP.md#how-to-audit-a-batch) for the frozen candidate. If shared runtime or packaging inputs change, qualify the corrected snapshot. Keep the v0.7.0-alpha package evidence separate from subsequent source checks.

## Baseline evidence

This section describes the original December 16 review. See [current checkout](#current-checkout) for the later integrated results.

The clean checkout at `c1dd558` reported `0.6.0-alpha`. Its runtime, Bash adapter, native launcher, profiles and configuration matched `7b2b9c5`, five commits earlier. Only older tags were present locally. Check the release manifest and commit when comparing packaged bytes.

| Observation | Scope and limitations |
| --- | --- |
| 76 profiles, 6,391 option records, 96 keyword records | Bundled inventory. The numerical check reported 4,426 of 4,426 required records complete, 93 warnings and 11 informational diagnostics. Review warnings separately. |
| 2,189 selectable names out of 2,385 | At least one applicable invocation across six Ubuntu 26.04 amd64 images. The remaining 196 have guidance. See the [Ubuntu audit](ubuntu-coverage-audit.md). |
| 169 focused tests passed in 222.458 seconds | Local Ubuntu 26.04.1, Python 3.14.4, Bash 5.3.9. The [focused command](#focused-host-checks) includes terminal and parser checks. |
| 2,085 passed and one expected Windows-only skip per target | Earlier v0.6.0-alpha offline package runs on host, noble310 and noble312. The [candidate record](release-candidate.md#v060-alpha-local-candidate) identifies the local handoff. The review did not repeat that matrix or verify live GitHub state. |

## S1 Initial option selection

**Implemented, unreleased.** [Browser initialization](../cli_help/ui.py) now chooses a highlight across the existing filtered rows. Previously the first match in profile order won, even when it matched only a reference in [searchable text](../cli_help/presentation.py). See [verification results](audit-history.md#s1-initial-option-selection).

| Pending input | Earlier Bash highlight | Verified S1 highlight |
| --- | --- | --- |
| `rsync --force` | `--delete-missing-args` | `--force` |
| `git commit --amend` | `--no-edit` | `--amend` |
| `rsync --bwlimit` | `--human-readable` | `--bwlimit=` |
| `rsync --ar` | `--archive` | `--archive` |

1. [find_context](../cli_help/core.py) supplies the pending token. The [opening priority](usage.md#which-option-opens-highlighted) applies across all categories and distinguishes `-v` from `-V`. No values are stripped or aliases inferred.
2. The selected position is relative to the filtered category. Empty queries open normal browsing. Explicit `/` edits retain the [existing search behavior](../tests/test_numerical_presentation.py), including units and cross-field matches.
3. [Core tests](../tests/test_core.py) exercise the four examples, same-category collisions, a custom profile, no matches and quoted suffixes. [Terminal checks](../tests/test_menu_levels.py) cover resizing and cancellation. E2 retains the same highlight but preserves an existing separate operand on acceptance.

### Reproduce the selection survey

The baseline found **608 different first spellings across 51 command paths**. Of 2,746 literal names, 537 differed. Of 321 names with a trailing equals sign omitted, 71 differed. Some differences were equivalent aliases. S1 produced **zero differences across the same 3,067 cases**. This measures spelling differences, not the frequency of mistaken user actions.

Run from the repository root. This read-only model check constructs a new browser per name and can take several minutes. It excludes identity-guarded profiles, short flags, custom providers and discovery. Inspect exceptions or missing matches before comparing totals. It prints tab-separated differences followed by totals.

```bash
PYTHONPATH=cli_help python3 -B - <<'PY'
from collections import Counter
from pathlib import Path
from command_paths import load_driver_registry
from core import find_context, load_profiles
from ui import Browser

profiles = load_profiles(Path("profiles"))
drivers = load_driver_registry()
checked, different = Counter(), Counter()
paths = set()
print("command\ttyped\tdeclared\thighlighted")
for profile in profiles:
    if profile.get("identity"):
        continue
    command = " ".join(profile["command"])
    seen = set()
    for category in profile["categories"]:
        for option in category["options"]:
            flag = option["flag"]
            name = flag.removesuffix("=")
            if not name.startswith("--") or len(name) <= 2 or name in seen:
                continue
            seen.add(name)
            line = command + " " + name
            context = find_context(line, len(line), profiles, driver_registry=drivers)
            assert context.profile is profile, line
            browser = Browser(profile, context.query)
            selected = browser.options()[browser.selected]["flag"]
            kind = "literal" if name == flag else "equals"
            checked[kind] += 1
            if selected.removesuffix("=") != name:
                different[kind] += 1
                paths.add(command)
                print(command, name, flag, selected, sep="\t")
print("Checked", dict(checked), "Different", dict(different), "Paths", len(paths))
PY
```

## S2 Search cancellation

**Implemented, unreleased.** In bundled rsync, typing `/zz` from Transfer and pressing Escape previously left Comparison selected. The split view changed from `--archive` to `--checksum`. Both layouts now return to Transfer. See [controls](usage.md#browser-controls) and [verification results](audit-history.md#s2-search-cancellation).

[The browser loop](../cli_help/ui.py) keeps the original browser and summary scroll state before switching focus. A shallow copy handles search edits. The profile and prepared text are shared read-only. If navigation fields become mutable, keep edits isolated from the saved values.

- Enter keeps the edited state. The next search starts from the latest applied filter and navigation. Ctrl-U clears the filter and Ctrl-C closes the menu.
- Escape restores the query, category, option, focus, compact screen and detail level together. Reapplying the query with `set_query` would reset the selected row and scroll position.
- On redraw, the saved offset, phrase, end-of-text marker and previous dimensions allow Details to reflow at the current size. The next Space uses the new page capacity.

**Regression checks.** Run the [menu interaction](../tests/test_menu_levels.py) and [terminal screen](../tests/test_terminal_screen.py) tests. Compare cells before and after cancellation. Include a filtered opening, a second search after applying the first, no matches and a nonzero selection. Cross 79/80 columns in both directions. Check the next arrow, Space and Enter, and use a second Escape to verify the pending line and cursor.

## S3 AWS description boundaries

**Implemented, unreleased.** The [normalized AWS capture](../tests/fixtures/help/captured.json) combines syntax, descriptions and examples under `Options:`. The generic reader treated eight example lines as additional declarations for `aws s3 cp`. The [AWS reader](../cli_help/discovery_cloud.py) now keeps the final example block as unassigned source documentation. This also separates examples in the shortened `aws s3 sync` and `aws ec2 describe-instances` captures. [Recognition limits](discovery-and-safety.md#aws-help-excerpts) · [Verification results](audit-history.md#s3-aws-description-boundaries)

**Recheck a capture**

1. Use [parse_command_help and build_profile](../cli_help/discovery.py) with the command words and the unchanged captured text. Check the declaration lines, summary, full detail and the source and starting line of the detached block. For `aws s3 cp`, expect three synopsis entries, three typed declarations and three merged options. The examples start at line 14.
2. Inspect `view.details`, `view.expanded` and `view.searchable`. Each of `--include` and `--exclude` requires one pattern. `--recursive` takes none. Preserve the syntax and wrapped explanations. Confirm that the example patterns, shell continuations and output labels stay out of the option text and search results.
3. Follow the [focused host setup](#focused-host-checks) with `test_parser_association test_display_regression_terminal test_discovery_cloud_tools test_program_corpus`. The [rendered check](../tests/test_display_regression_terminal.py) uses a private Bash session and reads every Expanded page at 60×16. Compare the [complete manual inventories](../tests/test_discovery_cloud_tools.py) and check the quoted operand and cursor after cancellation.

For an unfamiliar layout, retain the original capture and identify the last genuine declaration and the first example before changing the rule. Add a neighboring control for valid option prose. Avoid global deduplication or changes to unrelated readers.

## U1 Show why an option matched

**Implemented, unreleased.** The divider shows [why the selected option matched](usage.md#why-an-option-matched) without consuming an option row. Bold underlining distinguishes literal matches from the selection marker. See the [verification record](audit-history.md#u1-search-match-explanations).

1. Keep filtering and [unit recognition](../cli_help/presentation.py) consistent. The selected result reports one reason, preferring the spelling and argument over a unit, then prose and finally evidence. A phrase spanning adjacent fields has its own label.
2. Apply emphasis to the [rendered cells](../cli_help/ui.py) after clipping, wrapping or scrolling. Preserve the selection marker, reverse video and result count. Keep source references hidden.
3. Run the [menu tests](../tests/test_menu_levels.py) and [terminal sanitization checks](../tests/test_terminal_sanitization.py). Check `--ar`, `KiB/s`, mixed case, wide glyphs, combining marks, clipped summaries, scrolling and monochrome output in both layouts. Compare ordered matches and verify insertion before a quoted operand.

## U2 Keyboard reference

**Implemented, unreleased.** The [keyboard reference](usage.md#keyboard-reference) opens with `?` or F1. During search, F1 opens the guide and printable keys remain available for typing. See the [verification record](audit-history.md#u2-keyboard-reference).

1. Keep [load_keys](../cli_help/ui.py), the [example configuration](../config/keys.example.json) and [controls table](usage.md#browser-controls) synchronized. Check old configurations that assign `?`, Space, `m` or `D` elsewhere.
2. Check the navigation, filtering, reading and selection groups against the current pane or narrow screen. Include a preview, a search in progress and a custom acceptance key. Search editing uses fixed keys.
3. Run the [menu and terminal tests](../tests/test_menu_levels.py). Page through the guide at 60×16 and cross 79/80 columns with it open. Verify that closing restores the selection, filter, reading position and summary motion. Check that Enter in the guide leaves the pending command untouched.

## U3 Narrow terminal navigation

**Implemented, unreleased.** The [narrow preview](usage.md#narrow-menu-preview) shows the path, category and position during search, browsing and reading. The guide wraps long titles. The [79-column comparison](terminal-resize-review.md#u3-narrow-navigation-comparison) records the trade-off between visible choices, reading space and additional navigation. See the [U3 verification record](audit-history.md#u3-narrow-terminal-navigation).

1. Run the [menu tests](../tests/test_menu_levels.py) including `test_narrow_path_` cases. Check Categories → Options → Details and the reverse path, long titles, empty results and the selected flag beside the reading range.
2. Repeat the [resize cases](terminal-resize-review.md#phase-2--exercise-operations-already-in-progress) and [five scenarios](menu-demo-storyboards.md). Check the same filter, selection, reading phrase and pending edit in both directions across 79/80 columns.
3. **Maintainer decision.** Keep split view as the default. Only `CLI_HELP_NARROW_MENU=1` enables the preview at 60–79 columns. Unset and `0` keep split view. Existing installations and new shells follow the same rule. At 80 columns and above both settings use split view.

## P1 Menu opening and search latency

**Implemented, unreleased.** The [serial formatter](../cli_help/presentation.py) reuses the cleaned summary within each row and skips substitutions when required markers are absent. All rows remain searchable from the first keystroke. The [paired measurements](menu-cost-measurements.md#p1-opening-and-unit-search) cover the deferred-formatting pilot, chosen implementation, comparison thresholds and reproduction steps.

**Original observation.** The following pre-P1 medians cover seven warm CPU samples after one warm-up, with profiles already loaded and an 80×24 simulated screen.

| Profile | Rows | Browser construction | First draw | Distinct rows requested through `Browser.text` during draw |
| --- | ---: | ---: | ---: | ---: |
| Git worktree remove | 3 | 0.39 ms | 0.42 ms | 3 |
| rsync | 216 | 38.15 ms | 0.55 ms | 4 |
| FFmpeg | 1,759 | 317.12 ms | 0.78 ms | 6 |

Loading and validating the 76 profiles separately took about 63 ms. The constructor prepared every row. These component measurements exclude Bash startup and terminal I/O. Six visible requests do not establish that all other work can be eliminated. Filtering, category counts, shared value notes and searchable evidence can require additional rows.

**Repeat for future performance changes**

1. Profile [Browser construction](../cli_help/ui.py), [option_text and description_blocks](../cli_help/presentation.py), unit aliases and shared value formatting separately. Compare unfiltered opens with `ffmpeg -map` and `ffmpeg -rw_timeout`. Include rsync and the small Git control.
2. Reopen deferred formatting only with evidence that the first search and subsequent misses stay within tolerance. Obtain approval for any architectural change. Retain profile validation, custom override precedence, complete search and fresh text after editing or reopening a preview.
3. Measure matched baseline and candidate opens on a quiet host. Follow the [measurement plan](menu-cost-measurements.md#measurement-plan) with 40 measured launches per primary comparison after warm-up. Separate CPU instrumentation from real key-to-complete-frame timings and memory sampling.
4. Measure the first and repeated unit searches, scrolling, category changes, level changes, resizing, cancellation and insertion. Compare ordered results, exact text, cursor, memory and probe counts. Include custom profiles, discovery hits and misses, guarded identities, stale entries, mismatches and failed probes where relevant.
5. If a trace identifies repeated work during redraw, test reusing matches for the active query or wrapping for the current option, width and level. Invalidate on relevant changes. If identity checks dominate discovery, verify the actual requests before considering reuse. Retain required identity checks and fallback behavior.

**Decision rule.** Use the existing 30% large-menu median improvement target, improved p95, interaction and control p95 tolerance of the greater of 5 ms or 10%, and memory tolerance of the greater of 2 MiB or 5%. Reject a change that merely moves the delay to the first search or changes results. Record adoption or deferral with the measurements.

The earlier [serial prose cache](serial-prose-reuse-experiment.md) saved only 4.4–5.4% at the median. The [worker experiments](menu-cost-measurements.md#worker-pools-and-cpu-limits) incurred substantial memory costs. Keep persistent indexes, selective profile loading and extra processes deferred pending separate evidence and architecture approval.

## Coordinated Git milestone

**Included in the v0.7.0-alpha candidate.** [User controls](usage.md#git-option-controls) · [Evidence and results](audit-history.md#coordinated-git-milestone)

All three features use the same resolved profile, option boundaries, terminal loop and Bash edit path. [Git choices](../cli_help/git_choices.py) are limited to the reviewed bundled paths. No profile fields, grammar, discovery requests, persisted preferences or Bash protocol fields were added. Direct insertion remains available without marks. Custom replacements, discovery results and authoring previews do not inherit the Git actions.

### Consolidated verification

1. **During development**, exercise each capability on the host as it lands. Use [Git action tests](../tests/test_git_choices.py) for resolver, input and exact replacement checks. Use disposable [worktree](../tests/test_git_stash_worktree_packaged.py) and [log](../tests/test_git_commit_log_packaged.py) repositories for Git behavior. Keep each feature independently reproducible.
2. **After integration**, run the following selection once on each prepared offline target (`host`, `noble310`, `noble312`). These are the arguments to the [isolated runner](#focused-host-checks) after its command separator. Include any untracked sources in the snapshot. If a check uncovers a problem, repeat the affected cases after correction.

```bash
bash tests/run.sh --selected test_git_choices test_git_commit_log_packaged \
  test_git_stash_worktree_packaged test_git_stash_worktree_menus \
  test_git_log_manual_inventory test_core test_argument_syntax test_menu_levels \
  test_bash_pty test_terminal_screen test_functional_matrix test_numerical_inventory \
  test_terminal_sanitization
```

3. **Before the full runs**, check both collections, the strict numerical review, affected source inventories, links and changed captures. Verify the combined workflow in both layouts, including search, resize, cancellation, Unicode suffixes and nonexecution. Freeze source and fixtures together.
4. **At completion**, run one ordinary unsharded suite per target using the [batch procedure](../ROADMAP.md#how-to-audit-a-batch). Compare ordered IDs, outcomes, skip reasons, times and exit codes with the preceding milestone. Three target runs replace nine if each feature would otherwise receive its own matrix. No timing reduction is assumed for an individual suite.

## V1 Option relationships

**Implemented.** The [worktree list](git-stash-worktree-option-audit.md) menu reports the state of the `-z` prerequisite, including a later `--no-porcelain` reset. The [log menu](git-log-manual-inventory.md) links reflog walks, reverse order, graph output, walk overrides and related format options. Details qualifies the relationship from recognized options outside the replacement span. `r` clears the applied filter and highlights a related row. No automatic insertion or removal occurs.

**Acceptance.** Verify absent, present, repeated, reversed and reset cases, aliases, required operands that look like flags, options after `--` and uncertain suffixes. Follow and cancel a link before testing explicit insertion. Check the [seven captured worktree states](menu-demo-storyboards.md#3-git--list-worktrees-for-a-script).

## V2 Argument value browser

**Implemented.** On the bundled [Git log](../profiles/git-log.json) `--pretty` row, `v` offers bare, five named and two custom forms. The [value table](usage.md#git-option-controls) specifies the cursor for each. Enter on the ordinary row still inserts `--pretty=`. The chooser requires one optional [equals-style argument](argument-syntax.md#value-forms). Only literal reviewed spellings can cross the edit boundary. Complete free-form text in Bash.

**Acceptance.** Exercise all eight choices, direct insertion, remapping, cancellation from both levels and unsupported rows. Compare the preview and exact Readline edit before a quoted Unicode suffix. Verify that a required or differently attached argument cannot acquire these choices.

## V3 Multiple option selection

**Implemented for reviewed switches without operands.** In `git log`, `x` toggles a mark. Shift+X or Enter on Options opens review in selection order. A second Enter applies the displayed text as one replacement. Removing a mark updates the proposal. Esc returns to the menu with remaining marks intact. Ctrl-C cancels the entire edit.

**Acceptance.** Test zero, one and several marks, both mailmap aliases, existing flags on either side, conflicts, unsupported combinations, unmarking and re-marking, filters, category changes, remapped keys, resizing and cancellation. The [rendered-cell](../tests/test_git_stash_worktree_menus.py) and [Bash](../tests/test_bash_pty.py) checks cover the preview, exact buffer and cursor, and absence of execution. A rejected addition must leave prior marks intact.

**Deferred scope.** Keep operand-taking batches, arbitrary combinations, order-sensitive operations and other providers separate. For an extension, establish provider and revision evidence, define conflict and value completion rules and repeat the edit tests. Obtain explicit approval before changing architecture, profile schema, grammar or the response protocol. Include validation, authoring, import, review and collection round trips for any new fields.

## Diagnostics and collection management

**Implemented together, unreleased.** L1 and L3 share source selection, redaction and the passive CLI. [Verification record](audit-history.md#diagnostics-and-collection-management)

### L1 Readable diagnostics

1. Start with [doctor in text mode](diagnostics.md#readable-reports). Correct required runtime or configuration errors. Check the configured directories before investigating a particular command.
2. Use `--explain --format text` with a synthetic line and a character offset. Compare the selected command, profile, route, global options, discovery policy and cache evidence. Treat expired or unverified metadata as inconclusive. Active discovery requires a separate operation.
3. For changes to [report formatting](../cli_help/diagnostics.py), compare the default and explicit JSON against previous output. Check exit codes in both formats for invalid settings, missing tools, rejected input, stale and unverified caches. Preserve operand redaction and verify no probes, writes, bytecode, line edits or history changes.

### L3 Collection management

1. [Inspect the collection](collection-recovery.md#preview-collection-precedence). Check additions and replacements against shipped defaults. Resolve duplicates and inspect stale reviews. Compare selected sources before and after applying the proposed directories to a single explanation.
2. Use a disposable reviewed collection for [backup preview and restoration](collection-recovery.md#preview-a-backup). Confirm the paths to create or replace, decline by stopping and compare the tree with its original state. Verify a changed snapshot, lock or deletion requirement prevents the operation.
3. In the fixture only, explicitly restore a selected valid backup, compare exact bytes and inspect again. A fresh preview should show no remaining changes. Keep [planning and validation](../cli_help/collection.py) shared between preview and restore. Only restoration may stage or replace files.

### Shared verification

During development, rerun affected tests after corrections. After integration, use the following selection once per prepared offline target with the [isolated runner](#focused-host-checks). These arguments follow its command separator.

```bash
bash tests/run.sh --selected test_context_diagnostics test_recommendation_review \
  test_workflow_review test_workflow_review_terminal test_module_freshness \
  test_collection test_syntax_collection_review test_review test_review_workflows \
  test_argument_syntax test_numerical_authoring test_terminal_sanitization
```

Validate the default and example driver configurations, strict numerical inventory and offline documentation links. Freeze the integrated checkout and fixture manifests. Run one unsharded `bash tests/run.sh` on each of `host`, `noble310` and `noble312`. Compare ordered test IDs, skips and exit statuses with the preceding matrix. This requires three full runs and saves three compared with verifying each feature separately.

## Favourites and Linux Zsh

**Implemented together, unreleased.** L2 and the approved Linux Zsh portion of L4 use the same browser, resolution and insertion logic. Bash remains the installation default. [Verification record](audit-history.md#favourites-and-linux-zsh)

### L2 Personal favourites

1. In a disposable home, save `rsync --archive` with `f`, cancel and reopen with a different filter. Press `F`, then Enter. Check the highlighted spelling before applying it. Remove it with `f`. Repeat in both shells and at narrow widths. [User controls and storage](usage.md#personal-favourites)
2. Check that [storage](../cli_help/favourites.py) contains only the resolved command words and literal spelling. Change the profile order and then remove the spelling. A stale row must remain removable and must never insert a substitute.
3. Test separate homes, XDG paths, shared permissions, symlinks, malformed data, read-only directories, a busy lock and a failed replacement. Check that the last complete file survives and the browser remains usable. Preview and search must never write.

### L4 Linux Zsh

1. [Install in an isolated home](installation.md#linux-zsh). Verify that the selected startup file alone changes. Test repeated installation, updates, `--no-rc` and removal with original startup bytes restored. Check that favourites survive.
2. Test the [ZLE widget](../zsh/interactive-help.zsh) in Emacs and Vi insertion keymaps, including custom bindings and unbinding. Use `--explain --shell zsh` for the same external-command scope. Confirm Bash builtin rejection before any lookup.
3. Capture actual `BUFFER` and `CURSOR` before and after Alt-H. Test wide and combining characters, quoted suffixes, cancellation, resize below the minimum, malformed responses and absence of execution. Compare with the existing Readline checks.

### Combined shell verification

Run affected cases during development. For the shared focused phase, prepare `host`, `noble310` and `noble312` with Zsh, tmux and the documented offline fixtures. Include new sources in each [isolated snapshot](#focused-host-checks). Pass the following arguments after the command separator.

```bash
bash tests/run.sh --selected test_favourites test_zsh test_menu_levels \
  test_git_choices test_installation test_update test_release_snapshot \
  test_repository_config test_context_diagnostics test_numerical_inventory
```

Check that native Zsh tests ran on every target. Validate both driver collections, numerical evidence and local links. Freeze checkout and fixture hashes, then run one unsharded `bash tests/run.sh` per target concurrently. Compare existing IDs and skip reasons with the [L1 and L3 baseline](audit-history.md#final-l1-and-l3-offline-runs). Count three full runs for this milestone. A missing shell or skipped native test leaves that shell unverified.

## Later improvements

Fish, PowerShell and macOS remain separate proposals. Establish demand and obtain approval for each target before implementation. Document editor offsets, quoting, binding conflicts, terminal ownership, installation and removal. Repeat the native tests above on the actual target before extending support.

### Command coverage

Prioritize evidence gaps over raw command counts. Reopen [provider findings](../ROADMAP.md#unresolved-provider-findings) when matching revisions, fixtures or approved argument forms become available. Examples include `ptardiff -h`, LXD wrappers, required preceding operands, punctuation aliases, delegated arguments and optional Noble packages.

Identify the edition, image, executable path, provider and revision. Retain the source digest or fixed request and reply. Check spelling, arity and placement, then replay the [affected inventories](ubuntu-coverage-audit.md#reproducing-coverage-checks). Keep documented guidance when the evidence cannot justify an insertable declaration.

## Code and test maintenance

### Keep responsibilities clear

Use [runtime data flow](runtime-architecture.md) to locate the code responsible for a change. The following file sizes describe `a671753` and help locate substantial components. They are not targets for splitting files.

| Component | Focus when touching this code |
| --- | --- |
| [discovery.py](../cli_help/discovery.py) · 1,720 lines | Keep source recognition, association, merging and caching distinguishable. Follow existing provider-specific readers when a format has its own grammar. Verify generic fallbacks against neighboring tools. |
| [ui.py](../cli_help/ui.py) · 1,872 lines | Keep selection and search state in the browser. Share navigation decisions where both layouts behave alike. Check compact and split rendering separately. |
| [value_semantics.py](../cli_help/value_semantics.py) · 966 lines | Retain one source of numerical validation and formatting. Exercise display, search, import and review paths when a rule changes. |

Prefer small changes alongside the relevant feature. Preserve unrelated behavior and existing public interfaces. Review any proposed change to module ownership or architecture separately.

### Shorten the development test cycle

The [L2 and L4 baseline](audit-history.md#final-l2-and-l4-offline-runs) took roughly 48–53 test minutes per target. See [T1](#t1-expand-focused-test-selection) for the fzf pilot. In the separate [Python 3.14 timing estimates](../tests/ci-module-seconds.json), discovery-tier, essential and syntax terminal modules together account for about 1,496 of 2,502 module seconds. These estimates identify where to investigate. They do not predict savings.

1. Time the specific edit loop with `CLI_HELP_TEST_TIMING=1`. Separate fixture setup, repeated helper launches, screen polling and actual test execution. Examine the [shared discovery checks](../tests/test_essential_terminal.py), [tier routes](../tests/test_discovery_tier_terminal.py) and [syntax screens](../tests/test_syntax_terminal.py).
2. Extend the [impacted-test mapping](../tests/test-impact.json) beyond iproute2, yq and fzf one family at a time. Include fixtures, profiles, shared consumers, numerical checks and insertion tests. Test a changed shared file, a deleted input and an unmapped path. Retain full discovery when scope is uncertain.
3. Compare the selector's explanation and chosen IDs with the ordinary suite. Measure focused time and report missed cases. Remove repeated setup only when isolation, complete rendered cells, probe counts and failure diagnostics remain intact.
4. Consider [result reuse](test-selection-plan.md#5-reuse-green-results-only-after-selection-works) only if focused runs remain costly. Invalidate on source, modes, tests, fixtures, binaries, target or environment changes and failed or interrupted runs. Preserve the full offline release matrix.
5. Keep [hosted sharding](development.md#manual-three-shard-pilot) experimental. A new comparison needs a maintainer request, matching runner images and interpreter revisions, identical IDs, outcomes and skips, and wall time, queue time and runner-minute evidence.

## Release follow-ups

Recheck live state before acting. These items came from the [release follow-up record](../ROADMAP.md#remaining-work). These historical checks are independent of the [v0.7.0-alpha source comparison](#r2-verify-the-release-source).

- **v0.5.0-alpha.** The recorded public assets matched the superseded build. Compare all eleven downloads and the release body with the [corrected first build](release-candidate.md#files-for-the-existing-github-prerelease) for `9274a1a`. If the mismatch remains, the maintainer can replace the nine differing assets and apply the prepared body while retaining the tag and prerelease setting. Verify every download afterward or record an explicit deferral.
- **v0.6.0-alpha and documentation CI.** The roadmap records verified downloads for `7b2b9c5` and a failed tag documentation job. Inspect the hosted run containing the [authenticated fallback](../scripts/retry_documentation_links.py). Distinguish an ordinary green link check from a run that exercised the fallback. Confirm exact revisions and cited line ranges. Keep unresolved targets failing. Record the run, commit, outcome and any remaining gap without exposing tokens.

## Verification recipes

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

Use [rendered-screen regressions](development.md#rendered-screen-regressions) for repeatable evidence. Capture wrapped rows, selection, cursor, history and restoration. Use fixture stubs and execution markers for nonexecution assertions. Keep generated captures in ignored reports and publish only reviewed media.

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

### Focused host checks

Follow the [sandbox requirements](development.md#isolated-local-debugging). Commands assume a prepared Linux host with Bubblewrap, GCC, Git and tmux. For shell work, also supply [Zsh in the test environment](development.md#favourites-and-shell-integration). The runner copies tracked working-tree files. Add one `--include PATH` before the command separator for each required untracked input.

The review used the following selection with the standard preflight. Recheck test names at the current revision.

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
| Favourites, startup and ZLE | `test_favourites test_zsh test_installation test_update test_release_snapshot` |
| Diagnostics, collections and edits | `test_context_diagnostics test_collection test_review_workflows test_numerical_authoring` |
| Selector and workflow changes | `test_impacted_suite test_timed_unittest test_ci_shards test_documentation_links` |

For an eligible local change, inspect the proposed selection before running it. Use the same base, target and included fixtures in both commands. A clean checkout compared to HEAD has no change to classify.

```bash
python3 -I tests/run_sandbox.py --target host --suite impacted --base HEAD --explain
python3 -I tests/run_sandbox.py --target host --suite impacted --base HEAD
```

### Batch and release verification

**Documentation.** Check navigation, anchors, examples and whitespace. With Lychee on PATH, run the [offline check](development.md#continuous-integration). Check untracked files separately for whitespace until tracked.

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

**Accepted program changes.** Combine related checks on `host`, `noble310` and `noble312`. Replay both Ubuntu editions when their inputs change. Follow [the batch procedure](../ROADMAP.md#how-to-audit-a-batch) for frozen inputs, one ordinary unsharded offline suite per target and accounting for skipped cases.

**Release candidates.** Set the version and changelog in shipping order. Build twice, compare all outputs and use the first build with the historical upgrade fixture for [exact-package verification](release-candidate.md#final-source-and-package-checks). Check installed prefixes, screenshots, checksums and the source manifest. Report local, hosted and publication results separately.

## Handoff template

Use the applicable fields in the existing roadmap or audit entry. Keep temporary logs in `tests/reports/`. A reviewer should be able to repeat the check from the revision and fixture descriptions without access to an earlier conversation.

```text
Task ID and user-visible outcome
Requested scope and explicit decisions
Baseline commit, VERSION, working-tree changes and target
Command path, provider revision, fixture path and digest
Reproduction steps, terminal size and expected result
Observed behavior before and after
Files changed and behavior preserved
Checks run, exit status, passed, failed, skipped and reasons
Timing method, median, p95 and memory when relevant
Evidence locations and remaining uncertainty
Disposition and next action or reopening condition
```
