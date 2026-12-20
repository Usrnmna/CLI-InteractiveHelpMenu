# Local test selection and timing evidence

Use the [sandbox runner](development.md#isolated-local-debugging) to inspect or execute [impacted tests](#4-add-explicit-selection-for-local-audits) for iproute2, yq and [fzf](#fzf-selection). Use full discovery for uncertain scope. Final audits still require the [ordinary offline suite](../ROADMAP.md#how-to-audit-a-batch).

[Result reuse](#5-reuse-green-results-only-after-selection-works) remains a proposal. Reopen it only if timing shows a material cost after selection. See [conditional decisions](../ROADMAP.md#conditional-decisions) for local and hosted criteria.

## Measurement history

The first four phases established the [focused workflow](#1-shorten-the-edit-loop-with-the-current-runner), [paired timing baseline](#paired-baseline-results), [verified reductions in repeated work](#full-offline-verification) and [selector evidence](#phase-4-pilot-evidence). See [completed development](completed-development.md) for the broader history.

## Baseline

| Local target | Focused yq checks | Full suite | Full result |
| --- | ---: | ---: | --- |
| Ubuntu 26.04.1, Python 3.14.4 | 26.8 s | 17m 59s | 1,524 passed, one platform skip |
| Ubuntu 24.04.5, Python 3.10.20 | 34.6 s | 20m 58s | 1,524 passed, one platform skip |
| Ubuntu 24.04.5, Python 3.12.3 | 27.4 s | 18m 26s | 1,524 passed, one platform skip |

The 21 focused checks covered the yq audit. These unittest times came from concurrent local runs and exclude sandbox startup, package extraction and suite preflight. The first full runs caught a test in `test_system_dependency_followup.py` that assumed the 4.54.1 help capture covered every current yq spelling. Searching for test filenames containing `yq` would have missed it. The final focused set includes that test. [Yq verification](yq-eval-manual-coverage.md#compatibility-results) · [Historical capture check](../tests/test_system_dependency_followup.py)

A spot check on Ubuntu 26.04.1 with Python 3.14.4 timed the FFmpeg Bash/tmux walk at 33.5 s, its simulated route inventory at 12.5 s, and the strict numerical gate at 5.7 s. The six existing iproute2 checks below passed in 4.0 s of unittest time across two invocations. These single samples identify candidates and give the pilot a starting point. Use the timed full suite to rank the complete set.

## 1. Shorten the edit loop with the current runner

Run a focused check on `host` during an edit. When the batch is ready for rendered verification, run the same family checks on `host`, `noble310` and `noble312` before the required full runs. Run the strict numerical gate after a reviewed change to profile facts or fingerprints. During development, continue to include each required untracked test, fixture and audit file with a separate `--include`. [Sandbox instructions](development.md#isolated-local-debugging) · [Batch verification](../ROADMAP.md#how-to-audit-a-batch)

This command exercises the existing iproute2 editor regressions and its four route-inventory tests. Set `target` to a prepared sandbox. For the complete family checks, include the inventory, executable fixtures and four rendered menus listed in the [completed iproute2 verification](iproute2-systemd-openssl-verification.md).

```bash
target=host
python3 -I tests/run_sandbox.py --target "$target" -- bash -ec '
    PYTHONPATH=tests python3 -m unittest -v \
      test_expansion_systems.SystemsExpansionTests.test_ip_keywords_are_literal_arguments_and_values_are_not_keywords \
      test_expansion_terminal.ExpansionScreenTests.test_ip_route_prefix_modifiers_at_minimum_size
    python3 -m unittest discover -s tests -p test_regression_inventory.py -v \
      -k "*.test_path_*_ip_address" -k "*.test_path_*_ip_link" \
      -k "*.test_path_*_ip_route" -k "*.test_path_*_ss"
'
```

## 2. Time the actual full suite

Set `CLI_HELP_TEST_TIMING=1` when invoking the local sandbox runner or
`bash tests/run.sh`. The runner prints the location of a new
`events.jsonl` under ignored `tests/reports/timing/`. Redirect the command's
output to an ignored log to retain the normal verbose transcript.
[Suite entry point](../tests/run.sh) · [Timing runner](../tests/timed_unittest.py) · [Sandbox runner](../tests/run_sandbox.py)

Each event carries a monotonic timestamp. The sandbox records snapshot
creation, backend launch and archive extraction. The interval from
`extraction-end` to `suite-start` covers the fixture wrapper and the suite
launch. Standalone suite runs start at `suite-start`. The shell records
syntax, numerical review, both collection checks and the unittest phase.
Unittest records discovery, ordered IDs, case durations and outcomes. A
fixture callback outside a case has its own outcome record. The remaining
unittest time includes class and module fixtures, reporting and runner
overhead. The interval from the applicable start event to `first-failure`
gives time to the first reported failure. For failed subtests, this reflects
when that interpreter reports the failure to the result object.

A full sandbox report has a `sandbox-end` exit code and a `suite-end` exit
code. Missing end events identify interrupted runs or phases that could
not report. A preflight failure has a `suite-end` event naming the failed
phase and no discovery events. Reports use the sandbox's stdout stream
to return records while leaving unittest's verbose stderr stream in place.
When stdout goes to a terminal, timed sandbox stdout is relayed through a
pipe and forwarded by line.

### Reproduce the paired offline baseline

Use the prepared `noble310` and `noble312` images and the package loaders
used by the preceding audits. Keep the checkout, fixture bytes and image
tags fixed between waves. The timing runner and its tests are now tracked. Include the local package inputs and environment loaders needed to reproduce this historical comparison.
[Ubuntu package and loaders](ffmpeg-manual-coverage.md#reproducing-the-sandbox-checks) · [Pinned yq executables](yq-eval-manual-coverage.md#reproduction) · [Sandbox setup](development.md#isolated-local-debugging)

```bash
mkdir -p tests/reports/timing
logs=$(mktemp -d tests/reports/timing/reproduce-XXXXXXXX)
run_timing_target() {
    local target=$1 mode=$2 name path
    local -a opts=() packages
    for path in tests/reports/ffmpeg-revisit/suite-env.sh \
        tests/reports/fzf-revisit/env.sh \
        tests/reports/yq-revisit/yq-{4.44.3,4.54.3}; do
        opts+=(--include "$path")
    done
    if [[ $target == host ]]; then
        packages=(0.67.0-1.deb 10.3.0-2ubuntu1.deb openssh-resolute-server.deb)
    else
        packages=(0.44.1-1ubuntu0.3.deb 9.0.0-1.deb openssh-noble-debs.tar openssh-revisit-rsync.tar)
        opts+=(--include tests/reports/ffmpeg-revisit/noble-runtime.tar.gz)
    fi
    for name in "${packages[@]}"; do
        opts+=(--include "tests/reports/fzf-revisit/$name")
    done
    CLI_HELP_TEST_TIMING=$mode python3 -I -c '
import subprocess, sys, time
with open(sys.argv[1], "wb") as log:
    start = time.monotonic()
    status = subprocess.run(sys.argv[2:], stdout=log, stderr=subprocess.STDOUT).returncode
    print(f"{time.monotonic() - start:.3f} seconds, exit {status}")
sys.exit(status)
' "$logs/$target-$mode.log" python3 -I tests/run_sandbox.py --target "$target" "${opts[@]}" -- \
        bash tests/reports/ffmpeg-revisit/suite-env.sh \
        env YQ_TEST_BINDIR=tests/reports/yq-revisit bash tests/run.sh
}

result=0
for mode in 0 1; do
    pids=()
    for target in host noble310 noble312; do
        run_timing_target "$target" "$mode" > "$logs/$target-$mode.wall" &
        pids+=("$!")
    done
    for pid in "${pids[@]}"; do wait "$pid" || result=1; done
done
printf 'Matrix exit %s. Logs in %s\n' "$result" "$logs"
```

For the controlled cases, run the following on each target. These tests
create disposable suites that cover normal and timed output, an ordinary
skip, fixture skips and errors, failing and skipped subtests, and a
preflight that exits 37 before importing tests. They also check empty-suite
exit behavior and report directory creation failure.
[Controlled cases](../tests/test_timed_unittest.py)

```bash
python3 -I tests/run_sandbox.py --target "${target:-host}" \
    --include tests/timed_unittest.py --include tests/test_timed_unittest.py -- \
    python3 -m unittest discover -s tests -p test_timed_unittest.py -v
```

### Paired baseline results

Timing is complete on all three offline targets. The 2026-11-23 baseline
used two waves of three concurrent targets. Source and package fixture
SHA-256 digests and file modes matched across waves.

| Target | Ubuntu | Python | Normal wall | Timed wall | Timed minus normal | Pass / fail / skip in each mode | Exit in each mode |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `host` | 26.04.1 | 3.14.4 | 1082.630 s | 1082.960 s | +0.330 s | 1529 / 0 / 1 | 0 |
| `noble310` | 24.04.5 | 3.10.20 | 1281.590 s | 1279.566 s | −2.024 s | 1529 / 0 / 1 | 0 |
| `noble312` | 24.04.5 | 3.12.3 | 1119.544 s | 1118.817 s | −0.727 s | 1529 / 0 / 1 | 0 |

All 1,530 timed discovery IDs matched the normal console test list in
order. The timed console and JSONL records also matched every normal
outcome. The sole skip was the Windows-specific probe limitation, with
the same reason in both modes. The full runs had zero fixture-level skips
or errors. The wall-time deltas include ordinary run-to-run variation.
Their magnitude was below 0.2% on each target.

| Timed target | Snapshot | Backend startup | Extraction | Packaged fixtures and suite launch | Preflight | Discovery | Inside cases | Unittest outside cases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `host` | 0.101 s | 0.025 s | 0.057 s | 0.083 s | 6.47 s | 0.63 s | 1061.11 s | 13.70 s |
| `noble310` | 0.199 s | 0.145 s | 0.177 s | 2.292 s | 10.13 s | 0.81 s | 1244.39 s | 20.60 s |
| `noble312` | 0.198 s | 0.159 s | 0.177 s | 2.277 s | 6.75 s | 0.70 s | 1093.07 s | 14.74 s |

The stage table omits the short intervals between checkpoints, including
the sandbox's version checks and launcher cleanup. The full wall times
include these intervals. The three longest modules correspond to the
three longest classes on each target.

| Target | Longest module/class totals | Slowest individual case |
| --- | --- | --- |
| `host` | `SyntaxScreenTests` 122.77 s, `PodmanRunMenuTests` 113.78 s, `ExpansionScreenTests` 95.41 s | rsync all-row summaries and Details, 51.73 s |
| `noble310` | `SyntaxScreenTests` 175.02 s, `PodmanRunMenuTests` 115.26 s, `ExpansionScreenTests` 97.62 s | numerical integration across opted-in profiles, 82.88 s |
| `noble312` | `SyntaxScreenTests` 143.73 s, `PodmanRunMenuTests` 111.27 s, `ExpansionScreenTests` 93.32 s | numerical integration across opted-in profiles, 58.37 s |

The five controlled regressions passed on each target. Separate disposable
probes preserved exit 143 after interrupting a test and identified the
unfinished case. Both modes also preserved exit 1 when the timing stream
was directed to `/dev/full`. The first matrix stopped at the numerical gate
with exit 1 in both modes. The gate flagged the protected source digest
for `tests/run.sh`, which was refreshed after reviewing the timing diff.
The strict numerical gate then passed all 3,123 required contracts.
[Reviewed source digest](numerical-inventory/review.json)

The six logs, exact invocations, input manifests, comparison, and initial
preflight failure logs are local to
`tests/reports/timing/baseline-2026-11-23/`. The timed log for each target
records the location of its associated raw `events.jsonl`.

## 3. Make the complete checks cheaper

### Fixed-size filter checks

The [essential](../tests/test_essential_terminal.py) and [discovery tier](../tests/test_discovery_tier_terminal.py)
routes share the 60×16 search, cancellation and insertion sequence. During
filter application the window size and expected selection are known.
`TmuxShell.verify_option` draws the expected split view and checks the
applied filter, selected row and any detail panel and counter in the same
tmux capture. The 8-second deadline still rejects partial or stale frames.
Keep stable captures for resize, alternate screen, history and cursor
transitions. The independent fixture, discovery, row walks, editor buffer
and nonexecution assertions still apply to each route.

For a timing comparison, repeat `test_next_clang`,
`test_complete_docker_compose_down` and the rejected `test_npm` route on
the same targets with the same fixtures. Measure the two small edits
separately from the full case. Compare the ordered selected rows, detail
pages, counters, probes and resulting buffers. Include
[`FixedFrameTests`](../tests/test_terminal_screen.py) to force stale,
partial and timed-out captures. [Measurements](audit-history.md#search-navigation-and-git-guidance)

### Coverage retained by the four candidates

| Check | Work removed | Evidence required from the optimized check |
| --- | --- | --- |
| Simulated route inventory | Construct the default key map once per profile. Repeat the narrow draw once for each encountered combination of wrapped Details and a shifted option window. | Every row still renders at 60×16, 100×24 and 160×32 with the selected row visible. Compare the restored 60×16 frame cell for cell and page through every wrapped Details line for the representative layouts. Exercise search, literal insertion, cursor, modal controls and profile immutability. [Inventory](../tests/test_regression_inventory.py) |
| All-profile insertion | Resolve the identical mid-token line and cursor once per profile. | Each of 4,603 option insertions still checks the literal, Unicode suffix, resulting cursor and original line and cursor. The independent inventory uses different whitespace and a different partial token. Dedicated editing cases exercise missing, attached and positional values and the child-command boundary. [Insertion](../tests/test_functional_matrix.py) · [Argument boundaries](../tests/test_invocation_expansion.py) |
| Numerical diagnostics | Evaluate the inventory already built in the diagnostic class fixture. | All 13 diagnostic cases retain the same inputs and offline tripwires. Public CLI calls, independent census and mutation tests each build a fresh inventory. [Diagnostic tests](../tests/test_numerical_diagnostics.py) · [Coverage gate](../scripts/check_numerical_coverage.py) |
| Fixed-size tmux walks | Read visible pane cells in one tmux call per poll and retry an incomplete redraw after 5 ms. | Require a matching selected label, summary, complete wrapped Details in order and exact progress in one frame. The retained syntax walks use a 220-column pane. Git keeps its original full capture after the 240-column trial regressed on Python 3.10. Stable-frame polling still checks cursor, alternate screen and history during open, resize, cancellation and editing. [Git walks](../tests/test_git_stash_worktree_menus.py) · [Syntax walks](../tests/test_syntax_terminal.py) · [Capture and partial-frame controls](../tests/test_terminal_screen.py) |

### Measurements and reproduction

The pre-change checkout was `6574ffa`. The Phase 2 manifest matched every original test, runtime and packaged input by mode and SHA-256. Only this plan had changed. Each focused wave started the three prepared targets together using the Phase 2 package commands. Three successive fresh Python processes per target ran the following groups in order. Each measurement spans unittest setup through cleanup, including class fixtures. It excludes interpreter startup, snapshot creation and package extraction. The full and shard comparisons below use external wall time including setup.

Use the Phase 2 command for the chosen target, keep its fixture wrapper and `YQ_TEST_BINDIR`, and replace the final `bash tests/run.sh` with the following command for an individual focused check. The local evidence driver also counted calls to the private shell's tmux method and retained the route inventory records and bundled row counts.

```bash
env PYTHONPATH=tests python3 -m unittest -v "$case"
```

| Group | Value of `case` |
| --- | --- |
| Inventory · large | `test_regression_inventory.InventoryRegressionTests.test_path_164_ffmpeg` |
| Inventory · small | `test_regression_inventory.InventoryRegressionTests.test_path_020_bun_run` |
| Insertion | `test_functional_matrix.InsertionContractTests.test_every_bundled_option_inserts_exactly_midline` |
| Numerical diagnostics | `test_numerical_diagnostics.NumericalDiagnosticTests` |
| tmux · FFmpeg | `test_syntax_terminal.SyntaxScreenTests.test_ffmpeg_all_rows_and_complete_details` |
| tmux · Git | `test_git_stash_worktree_menus.GitMenuTests.test_log_rows_and_details` |

The FFmpeg route inventories covered 1,759 bundled rows plus 4 and 10 captured rows. The bun run inventories covered 8 bundled rows plus 8 and 103 captured rows. Coverage comparisons use the full per-source records. Before/after CLI output was byte-identical in strict and prospective modes. Each clean report had 70 diagnostics and exit 0. Changing one review fingerprint in a disposable copy produced 71 diagnostics, including the expected `review_stale`, and exit 1. Evaluating the already-built inventory returned the same complete JSON in all four comparisons. The sole refreshed review pin covers the source digest of the checker whose evaluation body was extracted. [Review database](numerical-inventory/review.json)

### Focused results and decisions

Times are seconds in chronological sample order. Spread is maximum minus minimum. Each group exercises one candidate. The fixed-pane candidate includes both the pane-only read and the shorter retry interval, so its measurements cover those two changes together.

| Check | Target | Before samples (s) | After samples (s) | Median before → after (s) | Spread before / after (s) | Saved (s) |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Inventory · FFmpeg | `host` | 12.321, 12.433, 11.972 | 10.657, 10.215, 10.659 | 12.321 → 10.657 | 0.461 / 0.444 | 1.664 |
| Inventory · FFmpeg | `noble310` | 22.709, 22.377, 22.585 | 19.713, 19.397, 19.282 | 22.585 → 19.397 | 0.333 / 0.431 | 3.188 |
| Inventory · FFmpeg | `noble312` | 12.657, 12.340, 12.381 | 10.798, 10.604, 10.893 | 12.381 → 10.798 | 0.317 / 0.289 | 1.584 |
| Inventory · bun run | `host` | 0.547, 0.567, 0.540 | 0.478, 0.447, 0.462 | 0.547 → 0.462 | 0.027 / 0.031 | 0.086 |
| Inventory · bun run | `noble310` | 1.043, 1.097, 1.048 | 0.901, 0.903, 0.896 | 1.048 → 0.901 | 0.053 / 0.006 | 0.147 |
| Inventory · bun run | `noble312` | 0.557, 0.556, 0.573 | 0.479, 0.453, 0.456 | 0.557 → 0.456 | 0.017 / 0.026 | 0.102 |
| Insertion · all rows | `host` | 0.954, 0.938, 0.970 | 0.119, 0.115, 0.117 | 0.954 → 0.117 | 0.032 / 0.004 | 0.837 |
| Insertion · all rows | `noble310` | 1.449, 1.509, 1.425 | 0.217, 0.214, 0.212 | 1.449 → 0.214 | 0.084 / 0.005 | 1.235 |
| Insertion · all rows | `noble312` | 0.977, 0.944, 0.940 | 0.123, 0.120, 0.127 | 0.944 → 0.123 | 0.037 / 0.007 | 0.822 |
| Numerical diagnostics | `host` | 9.291, 8.954, 9.114 | 5.820, 5.742, 5.821 | 9.114 → 5.820 | 0.337 / 0.078 | 3.294 |
| Numerical diagnostics | `noble310` | 14.472, 14.527, 14.221 | 9.204, 9.311, 9.159 | 14.472 → 9.204 | 0.306 / 0.151 | 5.269 |
| Numerical diagnostics | `noble312` | 9.857, 9.606, 9.616 | 6.184, 6.126, 6.128 | 9.616 → 6.128 | 0.251 / 0.059 | 3.488 |
| tmux · FFmpeg | `host` | 34.969, 31.743, 28.079 | 24.818, 24.590, 25.175 | 31.743 → 24.818 | 6.890 / 0.585 | 6.925 |
| tmux · FFmpeg | `noble310` | 70.764, 68.207, 69.228 | 30.230, 30.744, 30.216 | 69.228 → 30.230 | 2.557 / 0.528 | 38.998 |
| tmux · FFmpeg | `noble312` | 48.937, 49.242, 49.242 | 23.537, 23.496, 24.128 | 49.242 → 23.537 | 0.305 / 0.632 | 25.704 |
| tmux · Git log | `host` | 3.747, 3.734, 3.732 | 3.166, 3.163, 3.084 | 3.734 → 3.163 | 0.015 / 0.082 | 0.570 |
| tmux · Git log | `noble310` | 3.528, 3.719, 3.563 | 4.406, 4.512, 4.372 | 3.563 → 4.406 | 0.191 / 0.140 | -0.843 |
| tmux · Git log | `noble312` | 3.322, 3.391, 3.332 | 3.145, 2.976, 2.929 | 3.332 → 2.976 | 0.069 / 0.216 | 0.356 |

Retain the simulated inventory, insertion and numerical changes on all three targets. Retain pane-only polling for the syntax-family walks. Median total tmux invocations for FFmpeg fell from 6,146 to 5,037 on `host`, 8,414 to 5,957 on `noble310` and 7,290 to 5,174 on `noble312`. These totals include navigation, session setup and teardown. The fixed-pane loop may take more pane samples while waiting for a redraw.

Defer changing Git's capture path. Git log used fewer calls (777 → 544, 785 → 724 and 775 → 558 respectively), but on Python 3.10 the median grew by 0.843 s, outside the observed ranges. The Git column above measures the trial, which was removed before full verification. The separate timeout control rejects six kinds of incomplete frames, accepts the corrected retry and terminates when the deadline expires.

### Full offline verification

All three timed runs used the Phase 2 commands and packaged fixtures with the same three-target concurrency. The 659 inputs common to all three snapshots matched by SHA-256 and mode. Per-target input manifests also matched the original fixture bytes. The runs include the retained changes and the restored Git walker.

| Target | Ubuntu / Python | Phase 2 timed wall | Phase 3 timed wall | Observed reduction | Pass / fail / skip | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `host` | 26.04.1 / 3.14.4 | 1082.960 s | 1073.079 s | 9.881 s | 1530 / 0 / 1 | 0 |
| `noble310` | 24.04.5 / 3.10.20 | 1279.566 s | 1218.491 s | 61.075 s | 1530 / 0 / 1 | 0 |
| `noble312` | 24.04.5 / 3.12.3 | 1118.817 s | 1084.046 s | 34.771 s | 1530 / 0 / 1 | 0 |

Ordered discovery IDs matched execution and verbose console results. Removing only the new passing `test_terminal_screen.FixedFrameTests.test_partial_row_retries_and_times_out` yielded all 1,530 Phase 2 IDs in their original order with identical outcomes. The Windows probe test still skipped with reason “POSIX hosts complete the probe normally”. There were no fixture-level skips or errors. The focused checks also visited all four representative narrow layouts on each target. The 76 profiles still exercised 4,603 bundled insertion rows.

For context, individual test durations within the full waves were as follows (Phase 2 → Phase 3, seconds). The single full-wave difference includes machine variation. In particular, the historical host FFmpeg walk was already close to the new time. Numerical class setup is outside individual case timings and is measured in the focused table.

| Target | Simulated FFmpeg | Simulated bun run | All-profile insertion | FFmpeg terminal | Git log terminal (original) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `host` | 12.26 → 10.17 | 0.56 → 0.45 | 0.94 → 0.11 | 24.50 → 24.24 | 3.71 → 3.79 |
| `noble310` | 22.85 → 19.81 | 1.07 → 0.92 | 1.43 → 0.18 | 69.98 → 29.14 | 3.59 → 3.53 |
| `noble312` | 12.38 → 10.51 | 0.56 → 0.45 | 0.96 → 0.12 | 48.57 → 23.24 | 3.40 → 3.43 |

The ignored local evidence directory is `tests/reports/timing/phase3/`. The exact benchmark commands are in `before-*.command` and `after-*.command`. The fixture wrapper runs `bench.py` three times with the same case order and tmux instrumentation. Set `CLI_HELP_TEST_TIMING=1` when replaying recorded commands. Each corresponding log points to its raw JSONL file. The per-sample counters, per-source inventories and aggregate results are in the logs and `focus.json`. The full invocations, manifests and ordered comparison are in `full-*.command`, `full-inputs-*.json` and `full-parity.json`. The original Phase 2 evidence remains under `baseline-2026-11-23/`.

### Two-shard host pilot

Keep two-way module sharding as a measured local option for this prepared host. The standard three-target full run remains the audit gate. The single pilot establishes the observed wall time and outcome parity for this machine. Reliability across repeated runs, other targets and higher shard counts remains unmeasured.

The pilot used the 91 module totals from the retained `host` full run. Assigning the next longest module to the lighter shard kept class and module fixtures together and predicted 527.084 s and 527.085 s of in-case time. Both shards ran full discovery and retained discovery order within their assigned modules. Each sandbox had its own scratch filesystem, temporary home, packaged fixtures and private tmux sockets. Each ran shell syntax, numerical coverage and both collection checks before unittest.

| Ubuntu 26.04.1 / Python 3.14.4 | Wall (s) | IDs | Pass / fail / skip | Exit |
| --- | ---: | ---: | ---: | ---: |
| Unsharded control | 1045.234 | 1531 | 1530 / 0 / 1 | 0 |
| Shard 1 | 527.026 | 550 | 549 / 0 / 1 | 0 |
| Shard 2 | 536.472 | 981 | 981 / 0 / 0 | 0 |
| Parallel pair, first launch to last exit | 536.473 | 1531 | 1530 / 0 / 1 | 0 |

The pair finished 508.761 s sooner (48.7%). Both sides started together on disjoint four-core sets in the same NUMA node. The control used CPUs 8–11 and both shards shared CPUs 12–15. Separate last-level caches and equal physical-core budgets limited contention, although all processes shared memory and host load. The timings include snapshot creation, startup, extraction, fixture setup, repeated preflight and cleanup. Archive extraction took 0.058 s in each instance. Preflight took 6.265 s for the control and 6.410 / 6.409 s for the shards.

The shard ID sets were disjoint, their union equalled full discovery, and every ID retained its original outcome and skip reason. Each shard matched the control order restricted to its IDs. All three transcripts agreed with the timing events, with zero fixture-level outcomes. The control also matched the unsharded host run from the full matrix.

For a local replay, use the retained `balance.py` on the timed `full-host.log`, then `wave.py solo shard0 shard1`. The exact sandbox invocations are recorded in `solo-host.command`, `shard0-host.command` and `shard1-host.command`. All include the same pilot files with `--include`. The temporary shard entry point changes only the final unittest invocation in a snapshot-local copy of the preflight script. `shards.json` records module membership and `pilot-parity.json` records the combined comparison. Preserve the earlier results when replaying.

## 4. Add explicit selection for local audits

The local sandbox runner accepts `--suite impacted --base REF --explain` to inspect a plan and `--suite impacted --base REF` to run it. Both modes discover tests inside the extracted target snapshot. The explicit impact map groups shared checks, command-specific checks, required files and inventory routes. The inventory binds the command identity to its generated unittest method so a changed sort index cannot redirect selection. IDs keep full discovery order. [Commands](development.md#isolated-local-debugging) · [Impact map](../tests/test-impact.json) · [Plan resolution](../tests/impacted_suite.py) · [Route inventory](../tests/test_regression_inventory.py)

| Input changed | Required selection |
| --- | --- |
| `profiles/ip-address.json`, `ip-link.json`, `ip-route.json` or `ss.json` | Shared collection and numerical preflight, four route cases, the iproute2 family inventory and menu checks, plus the applicable shared insertion and syntax checks. Resolve the family-specific checks from the completed iproute2 audit. |
| `config/drivers.example/ip.json`, `ss.json` or a mapped iproute2 help capture | Include the same family, route resolution, fixed discovery arguments, and keyword and positional boundaries. Include the packaged fixture checks when changes affect evidenced client behavior. |
| The fzf profile, example driver, manual inventory or a mapped help capture | Include the fzf route, packaged executable, inventory, discovery, numerical, terminal, editing and shared contract checks. |
| A yq profile, capture or route | Include `test_yq_manual_inventory`, the yq menu and editing cases, and `SystemDependencyFollowupTests.test_installed_leaf_help_provenance_and_curated_flags`. Include pinned-client tests when syntax or executable behavior changes. |
| Markdown | Check links, heading fragments and inbound links to renamed targets. If a file supplies test data, run the consuming test. For example, the system dependency test reads option tables from the Podman audit. If a release package includes the Markdown, its archive verification belongs in the affected set as well. |
| Review database, shared fixture manifests or archive inputs | Always run the owning repository-wide gate. Map additional consumers explicitly. For a named group that reads shared data, include those inputs even when its command-specific profile is the only file edited. |
| Parser, profile schema, common presentation, shell binding, sandbox setup, or an unmapped source or test | Run full verification for all affected targets. For a change with unknown reach, use the complete matrix. |

The comparison hashes the archived bytes and compares Git blob IDs and executable bits against the resolved base tree. A move contributes a deleted path and an added path. A staged edit followed by a working-tree edit contributes the bytes that entered the archive. The report identifies that archive by a digest of its ordered filenames, modes and contents. Untracked, nonignored files outside the archive appear as unresolved. Supply required files with one `--include` per file. Ignored reports stay outside the archive unless explicitly included.

Shared and unmapped inputs, deletions, empty selections, discovery errors, and missing or ambiguous mappings request the full suite. Missing fixtures and unresolved inputs make explain exit nonzero. Execution still attempts the default full preflight and discovery on that target, and returns nonzero for incomplete required evidence. A failing preflight stops before unittest. A missing explicitly requested include prevents creation of the snapshot. Full discovery retains unittest's normal skip reasons and class-fixture outcomes. The sandbox runs a single target per invocation.

| Workload | Additional offline fixture or check |
| --- | --- |
| iproute2 | The host uses its installed `ip` and `ss`. On Noble, include `tests/reports/iproute2-revisit/noble-client.tgz` containing the matching clients and libraries. The selector also runs the packaged read-only probe in the private network namespace. [Probe coverage](iproute2-manual-coverage.md) |
| fzf | Include the [target client](#fzf-selection). Explain checks its executable bit and digest without running it. |
| yq | Include both `tests/reports/yq-revisit/yq-4.44.3` and `tests/reports/yq-revisit/yq-4.54.3`. The selector sets `YQ_TEST_BINDIR` in the sandbox. The packaged tests verify the release digests. [Pinned fixtures](yq-eval-manual-coverage.md#reproduction) |
| Markdown | Provide Lychee on the sandbox PATH or include an executable at `tests/reports/lychee`. Lychee initializes its TLS client even offline. The host uses system public roots. For an image without them, include a PEM public CA bundle at `tests/reports/lychee-ca.pem`. The extra gate checks the maintained Markdown tree and both hidden GitHub guides in offline mode, including inbound links and local heading fragments. Full unittest discovery includes Markdown consumers and source-archive verification. |
| Final audit matrix | Use the ordinary full-suite command with the prepared [package fixture environment](#reproduce-the-paired-offline-baseline) on each target. |

### fzf selection

Use a prepared Ubuntu amd64 package from the [fzf audit](fzf-manual-inventory.md).
The host expects 0.67.0-1. Both Noble targets expect 0.44.1-1ubuntu0.3.
Stage the extracted executable under the ignored report directory. This
example assumes a reviewed base tree and only mapped fzf changes.

```bash
target=host
case "$target" in
    host) package=0.67.0-1 ;;
    noble310|noble312) package=0.44.1-1ubuntu0.3 ;;
esac
dir=tests/reports/fzf-revisit
client="$dir/fzf-${package%%-*}"
stage=$(mktemp -d "$dir/extract-XXXXXXXX")
dpkg-deb -x "$dir/$package.deb" "$stage" &&
    install -m 755 "$stage/usr/bin/fzf" "$client"
args=(--target "$target" --suite impacted --base HEAD --include "$client")
python3 -I tests/run_sandbox.py "${args[@]}" --explain
python3 -I tests/run_sandbox.py "${args[@]}"
```

The [selector](../tests/impacted_suite.py) checks the extracted executable's
SHA-256 against the target pin. A fixture wrapper that already exports
`FZF_TEST_BINARY` **inside** the sandbox takes precedence over the staged path.
The report shows the expected version, digest, path and validation result.
A missing, mismatched or non-executable client requires full discovery and
leaves a nonzero coverage result even if the fallback passes. Check that
all eight [packaged tests](../tests/test_fzf_packaged.py) actually ran.
A profile fingerprint update that also edits the shared review database
requires the full matrix. Keep the normal numerical gate enabled.

#### T1 pilot results

Before the mapping, a simulated `profiles/fzf.json` change requested all 2,199 tests. Manual review identified 91 cases. The first baseline also included a separate Git color probe. The table uses a repeat with just those 91 IDs on the same snapshots as the [final matrix](audit-history.md#final-v4-p2-and-t1-offline-runs). The prepared sandbox wrapper supplied a profile-only change list to the selector to isolate the mapping while retaining identical integrated sources and fixture loaders for the full comparison.

| Target | Manual 91 (s) | Explain (s) | Selected 91 (s) | Full 2,207 (s) | Selected time saved vs full |
| --- | ---: | ---: | ---: | ---: | ---: |
| `host` | 100.97 | 1.49 | 98.71 | 2,917.75 | 96.6% |
| `noble310` | 169.09 | 4.56 | 169.24 | 3,244.20 | 94.8% |
| `noble312` | 125.87 | 4.35 | 126.61 | 2,943.35 | 95.7% |

Each timing includes snapshot, launch and fixture setup. Explain is a separate invocation. Manual and automatic execution differed by at most 2.3 seconds in these single samples. Selection saves the work of maintaining a hand-built list during edits. Both paths ran the same 91 IDs in full-suite order with no skips. The improvement over full execution applies only to mapped changes.

Separately, the public host command compared a disposable Git base containing an extra newline in the fzf profile against the reviewed working bytes. The plan and execution agreed on 91 cases, all passing in 95.85 seconds including setup. A shared UI change requested all 2,207 tests. Missing and wrong-target binaries requested full discovery and returned nonzero from explain. [Regression tests](../tests/test_impacted_suite.py) also check execute permissions, changed bytes, deletions, unknown paths and untracked inputs.

### Phase 4 pilot evidence

Disposable Git trees supplied independent base versions for a profile, capture, new input, deletion, rename, audit table, presentation module, setup script and numerical review database. Selection used the actual extracted files in each comparison. A working-tree whitespace edit to the iproute2 profile also exercised the retained numerical preflight, which rejected its changed source fingerprint. The passing profile comparison used the reviewed bytes as the current version.

* The iproute2 profile, mapped capture and explicitly included new capture selected 82 IDs. These included four route inventory cases, the family terminal walk, four discovery terminal routes, shared insertion, syntax and numerical checks. The FFmpeg all-row walk was absent. Omitting the new capture reported its unresolved path.
* A shared presentation edit selected the FFmpeg walk. The shared review database, Podman audit table, unknown setup input, deletion and rename also requested full discovery. The audit plan included its cross-family consumer, archive verification and the offline link gate. Missing pinned yq binaries named both paths and required full verification.
* The historical replay restored the common capture assertion in a private copy and used the pre-expansion yq profile as its base. The report selected 86 IDs, including `SystemDependencyFollowupTests.test_installed_leaf_help_provenance_and_curated_flags`. That test failed because the 4.54.1 capture omitted `--tojson`, matching the single failed subtest in the original 1,525-test host run. The working profile and capture were preserved. [Historical comparison](yq-eval-manual-coverage.md#compatibility-results)
* Before enabling execution, scoped IDs were compared in order with the retained 1,871-test host transcript. Each full-fallback report for a complete source snapshot matched that transcript in full. Controlled regressions exercise a shifted route index, overlapping groups, class setup, skip reasons and nonzero exits. [Selector regressions](../tests/test_impacted_suite.py)

On 2026-11-24 the fresh ordinary host comparison on the iproute2 snapshot passed. The fresh ordinary run on the historical yq snapshot reproduced exactly one failing test, the same shared assertion selected in the report. Setup-time skips in these minimal sandboxes remained visible. The shared presentation comparison used the same snapshot digest as the 82-ID iproute2 run. Full fallback actually ran and passed the FFmpeg all-row walk. It requested all 1,876 then-discovered IDs. Unittest started 1,864 and skipped two optional package classes at setup (12 methods across fd and fzf). The remaining started IDs exactly matched discovery order, and the run returned 0 with all 11 skip reasons accounted for. These minimal-sandbox skips are separate from the fully fixtured final matrix below.

| Executed selection | Target | Reported / started IDs | Pass / fail / skip | End-to-end time |
| --- | --- | ---: | ---: | ---: |
| iproute2 | `host` | 82 / 82 | 82 / 0 / 0 | 107.6 s |
| iproute2 | `noble310` | 82 / 82 | 82 / 0 / 0 | 177.7 s |
| iproute2 | `noble312` | 82 / 82 | 82 / 0 / 0 | 131.7 s |
| yq | `host` | 86 / 86 | 86 / 0 / 0 | 91.2 s |
| yq historical replay | `host` | 86 / 86 | 85 / 1 / 0 | 91.2 s |
| iproute2 and yq | `host` | 103 / 103 | 103 / 0 / 0 | 121.7 s |

Explain and execute reported the same snapshot digest and ordered IDs for each pair. In each scoped run the ordered IDs matched the actual timing stream's test starts and finishes, without duplicates. The combined host run used the final matrix's 989 source files and seven host fixture/loader files. Its 65 shared IDs ran once. Compared with the fully fixtured host suite at 2526.5 s, the combined edit loop saved 2404.8 s (95.2%) in this sample. Wall times include sandbox startup and workload-specific fixture setup. The runs shared the machine with other verification work.

The six selector regressions cover the archive/index distinction, incomplete plans, shifted route IDs, shared IDs, public CA availability and actual execution. A fixture-controlled run preserved a unittest skip reason, class setup once per run, a failure exit of 1 and a preflight exit of 37. A separate inbound-link control ran the full fixture suite and returned 2 for a broken heading, 0 after repair, and 1 for an unresolved file despite passing unittest. Lychee initially failed to initialize in the isolated filesystem. Using public roots inside each sandbox restored offline link checking on all three targets. An initial matrix wave was interrupted before completion and replaced with the corrected inputs.

| Final full suite | Ubuntu | Python | Pass / fail / skip | Wall time | Exit |
| --- | --- | --- | ---: | ---: | ---: |
| `host` | 26.04.1 | 3.14.4 | 1,876 / 0 / 1 | 2526.5 s | 0 |
| `noble310` | 24.04.5 | 3.10.20 | 1,876 / 0 / 1 | 2799.2 s | 0 |
| `noble312` | 24.04.5 | 3.12.3 | 1,876 / 0 / 1 | 2530.0 s | 0 |

The complete matrix used the same source paths, contents and modes on all three targets, plus the matching package fixtures. All final discovery IDs matched the ordered start and end events. The Windows-only probe accounted for the sole skip per target. The protected source pin for `tests/run.sh` changed only after reviewing its optional unittest argv branch. The default numerical and collection gates ran in both modes. Logs, input manifests, ordered-ID comparisons and wall times are retained locally under `tests/reports/timing/phase4-20261124/`.

A change to the shared numerical review database still requests the full suite, including when it accompanies a pilot profile edit. The pilot establishes measured local coverage for the declared families. Additional commands, persistent reuse, and CI selection require separate evidence.

## 5. Reuse green results only after selection works

Start with explicit focused and full commands. Add persistent reuse later if measurements show that affected groups still take enough time to justify it. Pilot one group with bounded inputs, such as a family’s all-row walk on a pinned Noble image. Record a digest of input paths, contents and modes, discovered test IDs, selector version, test invocation, target image ID, runtime versions, relevant environment and fixture hashes. For host reuse, require an equivalent identity for the installed tools and libraries the group exercises. Otherwise execute the host group. Write completed group results atomically. A failed or incomplete attempt or a missing required fixture forces execution. Treat expected platform skips as skips and report their reasons. A cache hit reports the source run and date as reused evidence.

Validate content, path, test, binary, target and environment changes independently. Interrupt a run and check that it creates no new reusable result. A previously completed group may remain eligible only if its current identity still matches and no later attempt invalidated it. Keep reuse opt-in. Compare executed, reused, skipped and failed counts with their full-run counterparts. Retain one-command full runs for final audit verification under the current roadmap, broad changes, releases, and explicit user requests. Evaluate CI changes after the local pilot has measured savings and matched the full suite. [Full audit gate](../ROADMAP.md#how-to-audit-a-batch) · [CI matrix](../.github/workflows/ci.yml)
