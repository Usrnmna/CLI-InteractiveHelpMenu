# Development recommendations after v0.6.0-alpha

**S1–S3, U1–U3, P1, V1–V3 and L1–L4 (Linux Zsh scope) are implemented and unreleased.** Alt-H prefers exact spellings, Escape restores the pre-search state and recognized AWS examples stay separate from option descriptions. Filtered menus explain matches, the keyboard guide shows active bindings and the [opt-in narrow layout](#u3-narrow-terminal-navigation) shows the navigation path. [P1](#p1-menu-opening-and-search-latency) reduces opening and unit-search latency. The [coordinated Git milestone](#coordinated-git-milestone) adds relationship hints, layout choices and an ordered review. [L1 and L3](#diagnostics-and-collection-management) share readable inspection and backup previews. [L2 and L4](#favourites-and-linux-zsh) add per-user favourites and Linux Zsh integration.

This guide records proposals and reproducible findings from the December 16, 2026 local review. The [roadmap](../ROADMAP.md) tracks active work, decisions and outstanding dependencies. The [usage guide](usage.md) describes the checkout controls. A proposed feature, key or version here carries no implementation or release approval.

## Choose a task

| Suggested delivery | Work in recommended order | Evidence for a decision |
| --- | --- | --- |
| 0.6.1-alpha | [S1 · Exact selection](#s1-initial-option-selection), [S2 · Cancel search](#s2-search-cancellation), [S3 · AWS descriptions](#s3-aws-description-boundaries) | Exact edits and restored navigation in both layouts, clean descriptions with unchanged argument requirements |
| 0.6.2-alpha | [U1 · Match visibility](#u1-show-why-an-option-matched), [U2 · Shortcut guide](#u2-keyboard-reference), [U3 · Narrow navigation](#u3-narrow-terminal-navigation) | Readable cells, remapped keys and a recorded layout decision |
| 0.6.3-alpha | [P1 · Opening and search latency](#p1-menu-opening-and-search-latency) | Matched timings, memory and behavior justify adoption |
| 0.7.0-alpha | [V1 · Option relationships](#v1-option-relationships), [V2 · Argument choices](#v2-argument-value-browser) and [V3 · Multiple options](#v3-multiple-option-selection) | One [coordinated milestone](#coordinated-git-milestone) with independent acceptance checks and one final verification batch |
| 0.7.1-alpha | Subsequent fixes and refinements if needed | Reproduce the affected workflows and verify the correction |
| 0.8.0-alpha or later | [L1 · Readable diagnostics and L3 · Collection management](#diagnostics-and-collection-management) | Shared source and recovery checks with one full matrix |
| 0.8.0-alpha or later | [L2 · Favourites and L4 · Linux Zsh](#favourites-and-linux-zsh) | Shared browser tests, native shell verification and one full matrix |
| Alongside feature work | [Code and test maintenance](#code-and-test-maintenance), [release follow-ups](#release-follow-ups) | Measured savings, verified artifacts and documented dispositions |

Apply [versioning rules](versioning.md#assigning-the-next-number) in actual shipping order. Independent fixes can ship separately. Skip deferred steps without reserving numbers. Documentation, CI and test maintenance alone do not advance `VERSION`.

### Maintainer and agent workflow

1. Read [AGENTS.md](../AGENTS.md), the relevant roadmap phase and the task below. Inspect `git status --short --branch`, `git rev-parse HEAD` and `cat VERSION`. Preserve unrelated changes. Check the current behavior before relying on the baseline.
2. Identify the requested outcome, affected files and tests. A review request permits investigation. Implement only the authorized scope. Obtain explicit approval before changing architecture, ownership, supported grammar or deployment targets. Record a maintainer decision only when explicitly given.
3. Reproduce the example on the unchanged inputs. Record the profile or fixture, terminal size, keys, selection, buffer and cursor. When behavior differs from the historical finding, investigate the difference before editing.
4. Keep acceptance checks separate for each task. Combine overlapping verification for coordinated milestones. Use the [verification recipes](#verification-recipes) and the [handoff template](#handoff-template). Record completed batches and unresolved findings in the roadmap. Keep supporting evidence in the corresponding audit.
5. Leave commits, pushes, tags and publication to the maintainer unless separately authorized. A passing focused check establishes only the cases it exercised.

**For manual review**, start with the [Bash walkthrough](#manual-bash-walkthrough), then compare the observed result with the task's acceptance criteria.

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

## Baseline evidence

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
3. [Core tests](../tests/test_core.py) exercise the four examples, same-category collisions, a custom profile, no matches and quoted suffixes. [Terminal checks](../tests/test_menu_levels.py) cover resizing, cancellation and insertion with the cursor immediately after `--bwlimit=`.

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

**Implemented in the development checkout.** Treat V1, V2 and V3 as one suggested `0.7.0-alpha` delivery. Reserve a patch release for subsequent fixes only if needed. The existing version and published packages are unchanged. [User controls](usage.md#git-option-controls) · [Evidence and results](audit-history.md#coordinated-git-milestone)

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

Use [runtime data flow](runtime-architecture.md) to locate the code responsible for a change. The following file sizes describe the review snapshot and help locate substantial components. They are not targets for splitting files.

| Component | Focus when touching this code |
| --- | --- |
| [discovery.py](../cli_help/discovery.py) · 1,747 lines | Keep source recognition, association, merging and caching distinguishable. Follow existing provider-specific readers when a format has its own grammar. Verify generic fallbacks against neighboring tools. |
| [ui.py](../cli_help/ui.py) · 1,178 lines | Keep selection and search state in the browser. Share navigation decisions where both layouts behave alike. Check compact and split rendering separately. |
| [value_semantics.py](../cli_help/value_semantics.py) · 966 lines | Retain one source of numerical validation and formatting. Exercise display, search, import and review paths when a rule changes. |

Prefer small changes alongside the relevant feature. Preserve unrelated behavior and existing public interfaces. Review any proposed change to module ownership or architecture separately.

### Shorten the development test cycle

The recorded v0.6.0-alpha offline runs took roughly 47–52 minutes per target. In the separate [Python 3.14 timing estimates](../tests/ci-module-seconds.json), discovery-tier, essential and syntax terminal modules together account for about 1,496 of 2,502 module seconds. These estimates identify where to investigate. They do not predict savings.

1. Time the specific edit loop with `CLI_HELP_TEST_TIMING=1`. Separate fixture setup, repeated helper launches, screen polling and actual test execution. Examine the [shared discovery checks](../tests/test_essential_terminal.py), [tier routes](../tests/test_discovery_tier_terminal.py) and [syntax screens](../tests/test_syntax_terminal.py).
2. Extend the [impacted-test mapping](../tests/test-impact.json) beyond iproute2 and yq one family at a time. Include fixtures, profiles, shared consumers, numerical checks and insertion tests. Test a changed shared file, a deleted input and an unmapped path. Retain full discovery when scope is uncertain.
3. Compare the selector's explanation and chosen IDs with the ordinary suite. Measure focused time and report missed cases. Remove repeated setup only when isolation, complete rendered cells, probe counts and failure diagnostics remain intact.
4. Consider [result reuse](test-selection-plan.md#5-reuse-green-results-only-after-selection-works) only if focused runs remain costly. Invalidate on source, modes, tests, fixtures, binaries, target or environment changes and failed or interrupted runs. Preserve the full offline release matrix.
5. Keep [hosted sharding](development.md#manual-three-shard-pilot) experimental. A new comparison needs a maintainer request, matching runner images and interpreter revisions, identical IDs, outcomes and skips, and wall time, queue time and runner-minute evidence.

## Release follow-ups

Recheck live state before acting. These items came from the [release follow-up record](../ROADMAP.md#remaining-work). Neither item requires changing the working program.

- **v0.5.0-alpha.** The recorded public assets matched the superseded build. Compare all eleven downloads and the release body with the [corrected first build](release-candidate.md#files-for-the-existing-github-prerelease) for `9274a1a`. If the mismatch remains, the maintainer can replace the nine differing assets and apply the prepared body while retaining the tag and prerelease setting. Verify every download afterward or record an explicit deferral.
- **v0.6.0-alpha and documentation CI.** The roadmap records verified downloads for `7b2b9c5` and a failed tag documentation job. Inspect the hosted run containing the [authenticated fallback](../scripts/retry_documentation_links.py). Distinguish an ordinary green link check from a run that exercised the fallback. Confirm exact revisions and cited line ranges. Keep unresolved targets failing. Record the run, commit, outcome and any remaining gap without exposing tokens.

## Verification recipes

### Manual Bash walkthrough

Use a UTF-8 terminal with Bash 4.4+, Python 3.10+ with curses and `stty`. From the repository root, start a disposable session for bundled profiles. The clean environment keeps existing bindings and custom profile settings out of this check.

```bash
env -i HOME="$HOME" PATH="$PATH" TERM="$TERM" LC_ALL=C.UTF-8 INPUTRC=/dev/null \
  CLI_HELP_DISCOVERY=off bash --noprofile --rcfile ./bash/interactive-help.bash -i
```

Type the pending inputs below **without pressing Enter at the Bash prompt**. Use Alt-H or Escape followed by h. Enter inside the menu accepts a row or applies a search. At the prompt, use Ctrl-E then Ctrl-U to discard the whole line before the next case.

| Case | Manual steps | Expected result |
| --- | --- | --- |
| Follow a prerequisite | Open `git worktree list -z`, press `r`, then Escape. | The filter clears and `--porcelain` is selected. The original line and cursor return on cancellation. |
| Choose a value | Open `git log --pretty`, press `v`, Down, Enter. Repeat with End in the chooser. | The first edit ends with `--pretty=oneline `. The second ends with `--pretty=tformat:`, ready for more input. |
| Review a batch | Type `git log  HEAD -- "résumé 界"` and open help between the two spaces. In Options press `x`, Down, `x`, Shift+X, then Enter. | Review shows `--oneline --graph`. The line reads `git log --oneline --graph HEAD -- "résumé 界"` with the cursor before `HEAD`. Repeat and press Ctrl-C in review to check restoration. |
| Exact flag | Type `rsync --force`, open help, inspect the highlight, accept it once inside the menu. | The pending option stays `--force`. No command runs. |
| Midline value | Type `rsync --bwlimit "quoted path"`. Move the cursor immediately after the final `t` in `--bwlimit`. Open help and accept the intended row. | The line reads `rsync --bwlimit= "quoted path"` with the cursor after `=`. |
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

### Focused host checks

Follow the [sandbox requirements](development.md#isolated-local-debugging). Commands assume a prepared Linux host with Bubblewrap, GCC, Git and tmux. The runner copies tracked working-tree files. Add one `--include PATH` before the command separator for each required untracked input.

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
