# Milestone checks and reproductions

[Completed development](completed-development.md) · [Audit results](audit-history.md) · [Current recommendations](development-recommendations.md) · [Engineering guide](development.md)

These procedures preserve the original regressions, test selections and measurement criteria behind the recorded outcomes. Use the revision and fixtures identified by the corresponding audit for historical comparisons. Counts, test names and controls can change. For current development use [focused host checks](development.md#focused-host-checks) and the [current audit procedure](../ROADMAP.md#how-to-audit-a-batch).

- [Initial baseline](#baseline-evidence), [selection](#s1-initial-option-selection), [cancellation](#s2-search-cancellation) and [AWS excerpts](#s3-aws-description-boundaries)
- [Opening and search](#p1-menu-opening-and-search-latency), [Git edits](#coordinated-git-milestone), [diagnostics](#diagnostics-and-collection-management) and [both shells](#favourites-and-linux-zsh)
- [Edit safeguards](#edit-safeguards), [exact jump](#u4-jump-to-an-exact-search-result), [startup](#p2-measure-startup-before-changing-the-renderer) and [release checks](#shell-replies-and-snapshot-integrity)
- [Focused module sets](#group-verification-by-changed-inputs)

## Baseline evidence

This section describes the original December 16 review. See [U7 results](audit-history.md#final-u7-offline-runs) for the later integrated results.

The clean checkout at `c1dd558` reported `0.6.0-alpha`. Its runtime, Bash adapter, native launcher, profiles and configuration matched `7b2b9c5`, five commits earlier. Only older tags were present locally. Check the release manifest and commit when comparing packaged bytes.

| Observation | Scope and limitations |
| --- | --- |
| 76 profiles, 6,391 option records, 96 keyword records | Bundled inventory. The numerical check reported 4,426 of 4,426 required records complete, 93 warnings and 11 informational diagnostics. Review warnings separately. |
| 2,189 selectable names out of 2,385 | At least one applicable invocation across six Ubuntu 26.04 amd64 images. The remaining 196 have guidance. See the [Ubuntu audit](ubuntu-coverage-audit.md). |
| 169 focused tests passed in 222.458 seconds | Local Ubuntu 26.04.1, Python 3.14.4, Bash 5.3.9. The [focused command](development.md#focused-host-checks) includes terminal and parser checks. |
| 2,085 passed and one expected Windows-only skip per target | Earlier v0.6.0-alpha offline package runs on host, noble310 and noble312. The [candidate record](release-candidate.md#v060-alpha-local-candidate) identifies the local handoff. The review did not repeat that matrix or verify live GitHub state. |

## S1 Initial option selection

[Browser initialization](../cli_help/ui.py) now chooses a highlight across the existing filtered rows. Previously the first match in profile order won, even when it matched only a reference in [searchable text](../cli_help/presentation.py). See [verification results](audit-history.md#s1-initial-option-selection).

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

In bundled rsync, typing `/zz` from Transfer and pressing Escape previously left Comparison selected. The split view changed from `--archive` to `--checksum`. Both layouts now return to Transfer. See [controls](usage.md#browser-controls) and [verification results](audit-history.md#s2-search-cancellation).

[The browser loop](../cli_help/ui.py) keeps the original browser and summary scroll state before switching focus. A shallow copy handles search edits. The profile and prepared text are shared read-only. If navigation fields become mutable, keep edits isolated from the saved values.

- Enter keeps the edited state. The next search starts from the latest applied filter and navigation. Ctrl-U clears the filter and Ctrl-C closes the menu.
- Escape restores the query, category, option, focus, compact screen and detail level together. Reapplying the query with `set_query` would reset the selected row and scroll position.
- On redraw, the saved offset, phrase, end-of-text marker and previous dimensions allow Details to reflow at the current size. The next Space uses the new page capacity.

**Regression checks.** Run the [menu interaction](../tests/test_menu_levels.py) and [terminal screen](../tests/test_terminal_screen.py) tests. Compare cells before and after cancellation. Include a filtered opening, a second search after applying the first, no matches and a nonzero selection. Cross 79/80 columns in both directions. Check the next arrow, Space and Enter, and use a second Escape to verify the pending line and cursor.

## S3 AWS description boundaries

The [normalized AWS capture](../tests/fixtures/help/captured.json) combines syntax, descriptions and examples under `Options:`. The generic reader treated eight example lines as additional declarations for `aws s3 cp`. The [AWS reader](../cli_help/discovery_cloud.py) now keeps the final example block as unassigned source documentation. This also separates examples in the shortened `aws s3 sync` and `aws ec2 describe-instances` captures. [Recognition limits](discovery-and-safety.md#aws-help-excerpts) · [Verification results](audit-history.md#s3-aws-description-boundaries)

**Recheck a capture**

1. Use [parse_command_help and build_profile](../cli_help/discovery.py) with the command words and the unchanged captured text. Check the declaration lines, summary, full detail and the source and starting line of the detached block. For `aws s3 cp`, expect three synopsis entries, three typed declarations and three merged options. The examples start at line 14.
2. Inspect `view.details`, `view.expanded` and `view.searchable`. Each of `--include` and `--exclude` requires one pattern. `--recursive` takes none. Preserve the syntax and wrapped explanations. Confirm that the example patterns, shell continuations and output labels stay out of the option text and search results.
3. Follow the [focused host setup](development.md#focused-host-checks) with `test_parser_association test_display_regression_terminal test_discovery_cloud_tools test_program_corpus`. The [rendered check](../tests/test_display_regression_terminal.py) uses a private Bash session and reads every Expanded page at 60×16. Compare the [complete manual inventories](../tests/test_discovery_cloud_tools.py) and check the quoted operand and cursor after cancellation.

For an unfamiliar layout, retain the original capture and identify the last genuine declaration and the first example before changing the rule. Add a neighboring control for valid option prose. Avoid global deduplication or changes to unrelated readers.

## P1 Menu opening and search latency

The [serial formatter](../cli_help/presentation.py) reuses the cleaned summary within each row and skips substitutions when required markers are absent. All rows remain searchable from the first keystroke. The [paired measurements](menu-cost-measurements.md#p1-opening-and-unit-search) cover the deferred-formatting pilot, chosen implementation, comparison thresholds and reproduction steps.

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

1. **Host reproduction.** Exercise each capability independently. Use [Git action tests](../tests/test_git_choices.py) for resolver, input and exact replacement checks. Use disposable [worktree](../tests/test_git_stash_worktree_packaged.py) and [log](../tests/test_git_commit_log_packaged.py) repositories for Git behavior. Keep each feature independently reproducible.
2. **Recorded selection.** Run the following checks on each prepared offline target (`host`, `noble310`, `noble312`). These are the arguments to the [isolated runner](development.md#focused-host-checks) after its command separator. Include any untracked sources in the snapshot. If a check uncovers a problem, repeat the affected cases after correction.

```bash
bash tests/run.sh --selected test_git_choices test_git_commit_log_packaged \
  test_git_stash_worktree_packaged test_git_stash_worktree_menus \
  test_git_log_manual_inventory test_core test_argument_syntax test_menu_levels \
  test_bash_pty test_terminal_screen test_functional_matrix test_numerical_inventory \
  test_terminal_sanitization
```

## Diagnostics and collection management

L1 and L3 share source selection, redaction and the passive CLI. [Verification record](audit-history.md#diagnostics-and-collection-management)

### Shared verification

To repeat the recorded checks, use the following selection per prepared offline target with the [isolated runner](development.md#focused-host-checks). These arguments follow its command separator.

```bash
bash tests/run.sh --selected test_context_diagnostics test_recommendation_review \
  test_workflow_review test_workflow_review_terminal test_module_freshness \
  test_collection test_syntax_collection_review test_review test_review_workflows \
  test_argument_syntax test_numerical_authoring test_terminal_sanitization
```

## Favourites and Linux Zsh

L2 and the approved Linux Zsh portion of L4 use the same browser, resolution and insertion logic. Bash remains the installation default. [Verification record](audit-history.md#favourites-and-linux-zsh)

### Combined shell verification

For the recorded shell checks, prepare `host`, `noble310` and `noble312` with Zsh, tmux and the documented offline fixtures. Include new sources in each [isolated snapshot](development.md#focused-host-checks). Pass the following arguments after the command separator.

```bash
bash tests/run.sh --selected test_favourites test_zsh test_menu_levels \
  test_git_choices test_installation test_update test_release_snapshot \
  test_repository_config test_context_diagnostics test_numerical_inventory
```

A missing shell or skipped native test leaves that shell unverified.

## Edit safeguards

The original reproductions used the bundled profiles, the [menu loop](../cli_help/ui.py) and an [80×24 simulated screen](../tests/test_numerical_presentation.py). The first and third problems were also reproduced at `5efbcf6` in private 100×24 Bash and Zsh sessions with discovery off. **Use inert fixtures for terminal replays. Never submit these lines at a prompt.**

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

Shared actions use neutral wording, including the [Git layout chooser](../cli_help/git_choices.py). Shell-specific instructions remain explicit for Bash builtins, Readline and ZLE. Follow the [manual walkthroughs](development.md#manual-bash-walkthrough) for a terminal check.

### Combined edit verification

The [verification record](audit-history.md#edit-safeguards-and-shell-integration) covers 318 focused tests per target across the initial selection and the two additional fixture modules. Use the [focused runner](development.md#focused-host-checks) with a trusted Zsh binary available inside the sandbox. Keep the rendering tests for the changed quoting guidance. On a prepared host with Zsh installed, run the following from the repository root.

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

## Exact lookup and startup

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

[Jump to an exact result](usage.md#jump-to-an-exact-result) uses `e` by default. An older mapping wins. An applied filter reuses S1’s literal and trailing-equals comparison. The hint appears only for a distinct destination. Search text, ranking, counts and Git marks stay intact. The action only moves the highlight.

The [replay](audit-history.md#exact-search-and-saved-option-feedback) reached all 6,487 rows. Retain coverage for case, keywords, aliases, absent targets, cancellation, narrow Details and both shells.

### P2 Measure startup before changing the renderer

Interactive static menus validate [settings](../cli_help/discovery_settings.py) immediately. [The entry point](../cli_help/main.py) loads discovery on a miss, an identity guard or a direct discovery request. [Startup regressions](../tests/test_discovery.py) cover malformed files, invalid settings and disabled discovery. The [paired comparison](menu-cost-measurements.md#p2-discovery-imports) isolates this change. No presentation or result cache was added.

A December 17 diagnostic on Ubuntu 26.04.1 and Python 3.14.4 measured process CPU in 15 fresh interpreters after one warm-up. Median imports of `main` and `ui` took **82.30 ms**, loading the 76 profiles took **69.30 ms**, and constructing browsers for Git worktree remove, rsync and FFmpeg took **0.14, 17.80 and 132.22 ms** respectively. In separate simulated 80×24 draws, repeating an applied FFmpeg `bps` filter took **0.745 ms** median and **0.761 ms** p95. These component timings exclude actual shell startup, terminal I/O and discovery. They do not establish end-to-end savings.

To repeat, launch `python3 -B` with `cli_help` first on the import path. Bracket imports, `load_profiles(Path("profiles"))` and each `Browser(profile)` in the order above with `time.process_time_ns()`. For redraw, call `set_query("bps")` once and time `draw` with the same browser, keys and [CellScreen](../tests/test_numerical_presentation.py) for 40 draws after two warm-ups. Use nearest-rank p95.

1. Trace fresh helpers for a small, medium and large menu in both shells. Separate interpreter startup, imports, JSON reading, validation, presentation and first complete frame. Measure discovery hits and misses independently with permitted fixed probes.
2. Investigate import cost for small menus first. If a measurable dependency is unused on the path, trial delaying that import. Keep full configuration checks, malformed-file failures, source precedence and diagnostic output stable. For FFmpeg, trace formatting and repeated searches separately. The redraw sample alone gives little reason to add a match cache.
3. Apply the [P1 comparison protocol](#p1-menu-opening-and-search-latency) with 40 paired launches, controls, p95, memory and exact frame parity. Set a proposed small-menu goal of at least 15 ms median first-frame improvement with improved p95. Retain the existing large-menu target for large-menu claims. Reject changes that shift cost to the first query, value chooser or favourite, or bypass identity checks. Persistent indexing, partial validation and workers remain deferred.

## Shell replies and snapshot integrity

### S4 Validate Bash edit replies

The pre-S4 review loaded 76 profiles with 7 default drivers and again with 55 example drivers. The 6,487 rows comprise 6,391 flags and 96 keywords. Strict numerical coverage passed 4,426 required records with 93 warnings and 11 informational diagnostics. The December 19 review separately passed 42 focused host cases covering Bash cancellation, Zsh reply validation, Git controls, favourites and impacted selection. The S4 replay below exposed a gap outside those cases.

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

The widget checks the producer's exit and requires two complete NUL-terminated fields with no trailing bytes. It validates the entire single-line reply and a bounded decimal character offset before assigning either Readline variable. The [helper protocol](runtime-architecture.md) stays unchanged.

Run [the Readline tests](../tests/test_bash_pty.py) in Emacs and Vi insertion modes and [the installed widget tests](../tests/test_release_terminal.py). Check empty or multiline text, trailing bytes, oversized or nondecimal offsets, interrupts and a valid multibyte edit before a quoted suffix. Compare cancellation, resize recovery and valid edits in both shells. Bash 4.4 remains an untested minimum for this change.

### R2 Verify the release source

**Observed locally.** Comparing the first build's `BUILD-INFO.json` against Git blobs at `0db6250` matched 1,244 of 1,246 SHA-256 values. The differences were `ROADMAP.md` and `docs/development-recommendations.md`. Comparing the frozen copies with that commit isolated the H1 proposal added after the freeze. At `a671753`, 28 manifest entries differ and `cli_help/discovery_settings.py` is an additional runtime input. Neither revision matches the first build. This check establishes local source differences only.

[Compare a local Git tree with the first build](release-candidate.md#compare-the-release-source-with-git). The checker reports missing and extra paths, content changes and permissions independently for the manifest and archives where applicable. Both archives also have four mode differences caused by the builder's filename rules. [Regression tests](../tests/test_release_source.py) include an exact match, staged changes, a new module, changed Markdown, mode drift and invalid inputs.

See the [candidate handoff](../ROADMAP.md#local-v070-alpha-candidate) for the unresolved source decision.

### T2 Make offline runs reproducible

The [prepared offline workflow](development.md#prepared-offline-audits) checks the archived files and fixture modes before a long run, records target identities and summarizes ordered test results, skips, elapsed time and exits. Use `--summary` after an interruption and `--compare` to assess a completed full run against fresh inputs. Restart incomplete or invalidated targets. Review changes to external host packages separately. No per-test reuse or hosted sharding is enabled.

[Audit regressions](../tests/test_offline_audit.py) cover unresolved inputs, changed fixtures, changed shared files, incomplete streams and failed tests. Compare the summaries with the ordinary transcripts using the [combined verification record](audit-history.md#s4-t2-and-r2-verification).

## Group verification by changed inputs

The following selections explain the recorded results in [audit history](audit-history.md). The [prepared sandboxes](development.md#prepared-offline-audits) included native Zsh.

| Batch | Focused modules for `bash tests/run.sh --selected` | Exit evidence |
| --- | --- | --- |
| A · S4, T2 and R2 | `test_bash_pty test_zsh test_terminal_screen test_timed_unittest test_impacted_suite test_release_snapshot test_release_terminal test_release_source test_offline_audit` | Invalid replies leave both editors unchanged. Interrupted runs cannot appear complete. Report first-build drift before publication. |
| B · U6, V5, H1a and U7 | `test_favourites test_recent_options test_git_choices test_git_commit_log_packaged test_menu_levels test_bash_pty test_zsh test_core test_discovery.StartupTests test_expansion_development` | Preserve edit boundaries, keyboard help, saved data and search order. Check privacy and failure cases separately. Repeat the [list comparison](recent-option-usability.md#repeating-the-comparison) for U7. |
| P4 · Applied filters | `test_menu_levels test_numerical_presentation test_presentation_descriptions test_core test_ffmpeg_manual_inventory test_bash_pty test_zsh test_favourites test_recent_options` | Verify all-row parity, alias work, navigation, cancellation and literal insertion. Run the [paired filter procedure](menu-cost-measurements.md#repeat-p4) in both shells. |

For the unit matcher alone, run `test_menu_levels.MenuLevelTests test_numerical_presentation test_presentation_descriptions test_core.BrowserTests`.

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
