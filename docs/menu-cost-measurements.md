# Three-level menu performance measurements

**Current result.** [P5](#p5-filtered-rows-within-a-frame) reduces repeated matching on a redraw. [Search and privacy changes](#search-and-private-list-comparison) added 1.61–4.48 ms to median opening across the paired cases. No control exceeded the review thresholds. [P4](#p4-applying-unit-filters) speeds up applying unit filters by limiting the exact-jump lookup. [P3](#p3-ffmpeg-paragraph-cleanup) reduced median FFmpeg opening time by 6.4–7.5% in a trial. The runtime retains [P2](#p2-discovery-imports) deferred discovery imports and the P1 formatter. [P1 opening and unit search](#p1-opening-and-unit-search) reduced median FFmpeg opening time by 36.2–36.5% across two terminal sizes. The November comparisons below use earlier baselines.

On November 24, 2026, the matched warm FFmpeg opening measured 518 ms before the redesign and 548 ms with the three-level menu. Eager prose preparation accounted for most of the constructor CPU. Four processes improved opening latency in a separate controlled experiment but more than doubled peak proportional memory. The first follow-up tested serial prose reuse. [Experiment results](serial-prose-reuse-experiment.md) [Five decisions and acceptance checks](#decisions)

## P5 Filtered rows within a frame

**Decision.** Reuse the selected category's results for the visible count
and pass its focused option to the action bar. Repeat the search on the next
draw. This removes two scans in split view and one on the guided Options
screen. The most consistent improvements were for sparse navigation and
the `B/s` alias. Most ordinary Apply timings overlapped.

On the local Ubuntu 26.04 host, 20 alternating before/after pairs per case
and shell covered ten cases in Bash and Zsh at 100×24. Both snapshots
included the new prompts, navigation and Git links. The only runtime
difference was reuse in [ui.py](../cli_help/ui.py). Each of the 800
measured launches checked decoded frames, cancellation, buffer, cursor
and non-execution. A separate 20-pair sparse replay per shell reversed
the shell order. Warm-ups are excluded. Values are key-to-frame median
and nearest-rank p95 milliseconds, before → after.

| Action | Bash median | Bash p95 | Zsh median | Zsh p95 |
| --- | ---: | ---: | ---: | ---: |
| Apply `bps` | 2.831 → 2.844 | 2.975 → 3.028 | 2.920 → 2.821 | 3.095 → 3.222 |
| Apply `B/s` | 3.997 → 3.823 | 4.692 → 4.085 | 3.982 → 3.798 | 4.120 → 4.031 |
| `audio & bps`, category 2 → 12 | 3.420 → 3.398 | 3.596 → 3.664 | 3.431 → 3.437 | 3.702 → 3.697 |
| 12 → 14 | 5.788 → 5.525 | 5.999 → 5.645 | 5.728 → 5.571 | 6.064 → 5.947 |
| No later match from 14 | 5.541 → 5.247 | 5.972 → 5.819 | 5.513 → 5.217 | 5.949 → 5.639 |
| No later match, repeat | 5.509 → 5.166 | 6.008 → 5.644 | 5.615 → 5.348 | 6.455 → 5.789 |

The last-category notice arrived sooner in 36 of 40 Bash pairs and 35 of
40 Zsh pairs. Across the main replay, median navigation high-water memory
in KiB was 56,546 → 56,560 for Bash and 56,540 → 56,540 for Zsh. Median
user/system CPU ticks stayed at 29/3. The repeat moved median high-water
memory by −22 and +42 KiB respectively. These local observations do not
establish a general speedup or a memory saving.

Separate instrumentation counted row visits to `Browser.matching` in
one warm draw, including other visible categories. The large category
held 135 rows. The sparse case tested two phrases, so each pass over
the selected category examined ten rows and then five candidates.

| FFmpeg input | 100×24 split | 60×16 guided Options |
| --- | ---: | ---: |
| Category 18, `a` in all fields or names only, or a miss | 710 → 440 | 270 → 135 |
| Category 2, `audio` refined by `bps` | 195 → 165 | 30 → 15 |
| Category 2, `bps` | 164 → 144 | 20 → 10 |

Across all 42 categories, seven filters or scopes, first and last row
positions and seven layout states, 4,116 simulated frames matched for
cells, attributes, capacity and selection. The [regression test](../tests/test_menu_levels.py)
also changes `bp` to `bps` and resizes between draws. Their disjoint matches
rule out narrowing the new search from the prior results.

### Matching category scans

The following measurements isolate `Browser.move_match(1)` on a warm
FFmpeg browser. Each row reports 101 calls from the same starting state.
Counts come from a separate instrumented call. Rendering and terminal
input are excluded. Category numbers start at one.

| Filter and start | Result | Categories scanned | Row visits | Median / p95 ms |
| --- | --- | ---: | ---: | ---: |
| `bps` from 1 | 2 | 1 | 10 | 0.009 / 0.012 |
| `audio & bps` from 2 | 12 | 10 | 224 | 0.195 / 0.211 |
| `audio & bps` from 14 | Stay on 14 | 28 | 1,499 | 1.421 / 1.485 |
| `zzzz999` from 1 | Stay on 1 | 41 | 1,753 | 0.869 / 0.898 |

The last row scans every remaining category. Two phrases can cost more
per category. The action stops at the first hit and needs no global index.

### Repeat P5

Use the [P4 environment](#repeat-p4) with two copies of the same checkout
including matching-category navigation. In `before` restore the independent
calls to `browser.options(index)` for visible counts and
`browser.current_option()` in the action bar. In `after` retain the
within-frame reuse. Keep the other files identical. Run the current
[controller](../tools/menu_benchmark/terminal.py) from the checkout.

```bash
cases=(filter-bps filter-ms filter-bytes filter-literal filter-equals filter-miss filter-small
       filter-large filter-names filter-sparse)
python3 -B "$bench/terminal.py" 20 "${cases[@]}" > "$MENU_BENCH_DIR/bash.jsonl"
MENU_BENCH_ZSH="$zsh_bin" python3 -B "$bench/terminal.py" 20 "${cases[@]}" > "$MENU_BENCH_DIR/zsh.jsonl"
MENU_BENCH_ZSH="$zsh_bin" python3 -B "$bench/terminal.py" 20 filter-sparse > "$MENU_BENCH_DIR/zsh-repeat.jsonl"
python3 -B "$bench/terminal.py" 20 filter-sparse > "$MENU_BENCH_DIR/bash-repeat.jsonl"
```

Pair rows by shell, case and pair number. For `filter-sparse` compare
`ms.next`, `ms.second`, `ms.end` and `ms.back` separately. The original
trial called the first two fields `near` and `adjacent`. Check the 19th
sorted sample for p95. Separate timing from instrumentation and compare
the navigation memory checkpoints.

## Search and private list comparison

The measured checkout added bounded pipe input, explicit search scopes, one extra phrase, list filtering and confirmed favourite moves. The baseline below is `ddd822c`. These changes add no long-lived process, second text index, usage counters, or new store. The widgets use a shell builtin writer once per request. With a 12-digit character offset and both delimiters the maximum request is 65,550 bytes. There are no request bytes per key.

**Decision.** Keep the bounded request and one confirmed write. The benefit is less exposure of pending input and predictable favourite order. The largest p95 opening increase was 7.57 ms (+2.42%) for the Zsh FFmpeg `B/s` case. The largest p95 increase on applying a filter was 0.41 ms. Returning to the verified editor increased by at most 1.33 ms at p95. The largest p95 RSS increase was 2.37 MiB (+4.17%) after Zsh list interaction at 13,500 entries, which included a new confirmed write. The largest median high-water increase was 2.59 MiB (+4.61%) on opening at that size. Recheck the near-limit workload before adding any more startup state. These comparisons cover the whole change and cannot assign the difference to an individual function.

The [paired measurements in CSV](menu-cost-comparison.csv) give baseline and checkout medians, nearest-rank p95, absolute and percentage changes and units for all measured actions. Blank baseline cells mark new actions. Percentages are omitted for a zero baseline. `first` and `navigation` are helper samples after opening and after the sequence. Ticks are cumulative kernel CPU ticks. `F20`, `F1000` and `F13500` denote total favourite identities. The filter cases use the [P4 names](../tools/menu_benchmark/terminal.py). `off` is ordinary acceptance, `cancel` is dismissal, `recents` includes a changed recent entry and `long` preserves the long suffix. All 22,160 measured frames across 2,240 openings matched the expected screens. [Review thresholds](development.md#reviewing-runtime-costs)

Selected wall times in milliseconds, median / p95 on the same host.

| Action | Bash baseline | Bash checkout | Zsh baseline | Zsh checkout |
| --- | ---: | ---: | ---: | ---: |
| Open FFmpeg before `bps` | 313.49 / 320.01 | 317.53 / 325.06 | 307.82 / 314.01 | 311.08 / 317.67 |
| Apply `bps` | 2.77 / 3.29 | 2.79 / 2.98 | 2.75 / 2.90 | 2.79 / 3.01 |
| Cancel to editor | 23.17 / 25.06 | 23.24 / 25.70 | 18.29 / 19.96 | 18.76 / 21.22 |
| Accept to editor, recents off | 23.03 / 24.74 | 23.78 / 26.07 | 18.98 / 20.61 | 18.83 / 21.21 |
| Accept before long suffix | 23.50 / 25.20 | 23.81 / 25.39 | 19.16 / 20.33 | 19.59 / 20.93 |
| Accept and rewrite 1,000 recents | 39.78 / 43.72 | 39.81 / 43.00 | 35.98 / 40.33 | 36.97 / 40.69 |
| Open F at 13,500 entries | 22.65 / 24.09 | 22.72 / 23.39 | 22.91 / 24.24 | 22.98 / 24.61 |
| Preview last at 13,500 entries | — | 2.27 / 2.74 | — | 2.25 / 2.44 |
| Confirm at 20 entries | — | 11.71 / 12.32 | — | 11.69 / 12.02 |
| Confirm at 1,000 entries | — | 13.61 / 16.52 | — | 13.58 / 13.98 |
| Confirm at 13,500 entries | — | 37.65 / 39.08 | — | 37.76 / 39.69 |

In five separate `rsync --ar` openings per shell and revision, median combined proportional memory after opening rose from 42,423 to 43,186 KiB in Bash (+763 KiB, 1.80%) and from 43,178 to 44,118 KiB in Zsh (+940 KiB, 2.18%). The sampled process tree including the editor remained at three in Bash. Zsh had three processes during the request, up from two. The extra shell waits for the pipeline. These samples exclude transient peaks during launch. In a ten-second idle interval with summary motion disabled, no terminal output, RSS growth or high-water growth occurred. User CPU ticks changed from one to zero in Bash and zero to one in Zsh. System ticks stayed at zero. The shell returned to its starting descriptor count after every cancellation.

In 40 separate checkout-only trials, adding the final `s` of `bps` inside `audio` and drawing a simulated frame took 0.41 / 0.44 ms at 60×16 guided and 0.98 / 1.02 ms at 100×24 split. Both returned the same six rows. Matching `bps` in the first 20 FFmpeg rows took about 0.24 ms on first all-fields use and 0.03 ms on repeat, excluding drawing. On the 13,500-entry file padded with JSON whitespace to exactly 1 MiB, inspecting all identities took 16.28 / 17.37 ms and one spelling took 17.16 / 27.08 ms. Both validate the whole file. An unchanged move took 16.98 / 18.62 ms. A busy lock rejected the move in 0.030 / 0.033 ms. These storage timings exclude CLI startup and printing.

### Reproduce the comparison

Use the [P4 controller](#repeat-p4) with `ddd822c` for both trees. In the second tree replace `cli_help/main.py`, `cli_help/ui.py`, `cli_help/favourites.py`, `config/keys.example.json` and both widgets with the reviewed checkout versions. Keep the original profiles. Run all seven explicit filter cases. Each case checks decoded frames and the pending buffer in alternating revision order. Use the [storage fixtures](#favourites-file-size) separately with equal sizes on both versions.

- Use private Linux PTYs at 100×24, Ubuntu 26.04.1, Python 3.14.4, Bash 5.3.9 and the pinned Zsh 5.9. Use UTF-8, discovery off, private data and state directories and a command function that records any execution. Discard one warm-up pair. Use 40 alternating pairs, fresh helpers and a monotonic wall clock. Keep rendering and store resets outside the timed actions. Measure to the complete decoded frame. This includes the controller’s decoding cost and excludes physical display response.
- For editor return, open `git log --gra` and cancel or accept `--graph`. Repeat acceptance before a space and 4,096 synthetic operand characters, and separately with [1,000 recents](#return-to-the-editor-with-recents) in the changed-write case. A test binding verifies the expected buffer and cursor and emits a fixed marker after control returns to the shell. Check file contents, replacement and nonexecution after each trial.
- For lists, open `git log --color`, press **F**, type `/gra` and apply. Compare the two revisions at 20, 1,000 and 13,500 identities with 20 saved for Git log. On the updated checkout switch scope with **s**, clear, go Home, move the first item to the bottom with **B** and confirm with Enter. Time preview separately from the locked write, sync, replacement and redraw. Check the resulting order and cancel the shell edit. Use each revision's own expected guide and list hints.

## Storage and search costs

**Baseline.** The measurements below compare workloads on **one revision**, `ddd822c`, on December 19, 2026. They explain the choice to filter in memory, avoid a live global total and write only the final placement. Compare revisions at **equal** file sizes and queries using the [review procedure](development.md#reviewing-runtime-costs).

### Favourites file size

The [current store](../cli_help/favourites.py) validates the whole JSON file to return one command's spellings. The browser takes a membership snapshot on interactive opening with favourite bindings and refreshes it on **F**. Both reads can grow even when every displayed row stays identical. The [earlier comparison](#saved-option-feedback) used an empty list.

The table shows median / nearest-rank p95 milliseconds to the complete decoded frame. Memory is the median of each helper's highest sampled resident size (`VmRSS`) and high-water mark (`VmHWM`), in MiB. Each pair of rows has its own 20-entry control.

| Shell | Entries in file | Alt-H | F | RSS / HWM |
| --- | ---: | ---: | ---: | ---: |
| Bash | 20 | 182.00 / 188.65 | 3.79 / 4.69 | 50.65 / 50.65 |
| Bash | 1,000 | 190.43 / 196.08 | 5.10 / 6.26 | 50.66 / 50.66 |
| Zsh | 20 | 178.71 / 185.22 | 3.76 / 4.42 | 50.66 / 50.66 |
| Zsh | 1,000 | 186.00 / 193.26 | 5.05 / 6.15 | 50.65 / 50.65 |
| Bash | 20 | 182.24 / 185.42 | 3.71 / 3.92 | 50.65 / 50.65 |
| Bash | 13,500 | 210.06 / 216.47 | 22.80 / 24.56 | 55.39 / 56.65 |
| Zsh | 20 | 178.15 / 185.58 | 3.69 / 4.30 | 50.64 / 50.64 |
| Zsh | 13,500 | 205.82 / 212.67 | 22.91 / 26.83 | 55.39 / 56.76 |

At 1,000 entries, median opening increased by 7.3–8.4 ms. Near the 1 MiB limit it rose by about 28 ms, **F** by 19 ms and high-water memory by 6 MiB. Once the list opened, the largest p95 increase for any filter key, apply or return was 0.38 ms or less. The large file is a synthetic stress case exceeding the current bundled row count. No prevalence estimate follows from it.

**Repeat the comparison.** Use a quiet host and the same fixtures on each revision. The original host ran Ubuntu 26.04.1, Linux 7.0.0-43, Ryzen Threadripper 3970X, Python 3.14.4, Bash 5.3.9 and static Zsh 5.9 with C.UTF-8. Files were warm on local ext4. Use isolated homes and XDG directories, default bindings, discovery off and recents disabled.

1. In a private data directory, build `favourites.json` in [store order](../cli_help/favourites.py). Start with the first 20 flags of [Git log](../profiles/git-log.json) in category and row order with command `["git", "log"]`. Append `n - 20` entries for zero-based `i` with command `[f"fixture-{i//20:03d}"]` and flag `f"--item-{i%20:02d}"`. Serialize with `command` before `flag`, `indent=2`, UTF-8 and a final newline. Use modes 0700 and 0600 on directory and file. At 20, 1,000 and 13,500 entries the files were 1,642, 77,102 and 1,039,602 bytes.
2. Use [terminal.py](../tools/menu_benchmark/terminal.py) as a library with the [decoder dependencies](../tools/requirements-media.txt). Set `MENU_BENCH_DIR` to scratch space and put the checkout's `cli_help`, `tests`, `tools` and `tools/menu_benchmark` on the controller's import path. Generate populated [CellScreen](../tests/test_numerical_presentation.py) expectations with `Browser.load_favourites()` and `OptionListPanel` in the isolated data home. The stock startup case assumes an empty list. Pass these frames to `timed`. Start at `git log --color` at 100×24. Send Alt-H, **F**, `/`, `g`, `r`, `a`, Enter to apply, then `q` to return. Cancel with `q` and verify the unchanged buffer, cursor, file and execution marker.
3. Compare 20 against each larger size separately, one warm-up pair then 40 alternating pairs per shell and size comparison. Use a fresh helper each time. All 2,560 measured frames matched across 320 openings. Timings exclude physical display response.

### Storage work per operation

Direct wall time in ms, median / p95, on the same fixtures. Each operation had one warm-up and 40 samples. Read used `flags`. For favourites, save the already present twentieth flag or remove it. For recents, record the current first flag or move the second to the front. Restore the original command order outside the timer. No-op calls still lock and reread. Only changes sync and replace the file.

| Store | Entries | Read | No change | Changed write |
| --- | ---: | ---: | ---: | ---: |
| Favourites | 20 | 0.10 / 0.12 | 0.12 / 0.14 | 5.27 / 5.36 |
| Favourites | 1,000 | 1.35 / 1.47 | 1.38 / 1.51 | 7.08 / 8.25 |
| Favourites | 13,500 | 18.85 / 21.27 | 17.10 / 18.98 | 29.90 / 32.55 |
| Recents | 20 | 0.11 / 0.12 | 0.13 / 0.15 | 5.27 / 5.40 |
| Recents | 1,000 | 1.55 / 1.77 | 1.57 / 1.77 | 7.44 / 8.04 |

The changed favourite operation used 0.32, 1.95 and 27.11 ms median process CPU respectively in eight separate samples. These measurements exclude rendering and shell transport. Avoid attributing the entire startup delta to parsing. In eight additional instrumented Bash pairs at 1,000 entries, garbage collection took a median 6.69 ms during **F** and the larger delay shifted from opening to **F**. The cause of the original split remains uncertain.

Two isolated checks suggest limited follow-up. Python `tracemalloc` measured a temporary peak of 1.13 MiB reading the 20-entry file with `read(LIMIT + 1)`. A regular-file read using `read(min(size, LIMIT) + 1)` peaked at 0.13 MiB. These are Python allocations. Resident memory savings remain unverified. Compact JSON cut the large fixture to 634,461 bytes but saved only 0.70 ms median serialization time. Keep the current format and integrity checks. Revisit buffering only with process-level evidence and tests for changed, truncated and oversized files.

### Return to the editor with recents

The [helper](../cli_help/main.py) flushes the response before recording the spelling. Both [shell widgets](runtime-architecture.md) wait for exit. The [opening check](#h1a-opt-in-startup-check) therefore misses a cost on acceptance. At 1,000 entries, a rewrite added about **17 ms** to median return in both shells. Even an unchanged first entry added about 7 ms. Neither figure isolates disk time.

| Shell | Off | Already first | Move second to first |
| --- | ---: | ---: | ---: |
| Bash, Enter to editor (ms) | 22.58 / 24.31 | 29.33 / 32.53 | 39.49 / 42.70 |
| Zsh, Enter to editor (ms) | 18.60 / 21.44 | 25.25 / 29.63 | 35.52 / 38.64 |

Use the same terminal setup with no favourites file and the 1,000-entry fixture in `recent-options.json`. Restore it before each open. For the unchanged case swap the first two entries so `--graph` is first. Enable `CLI_HELP_RECENT_OPTIONS=1` only for the last two columns. Open `git log --gra` and accept `--graph`. Time from sending Enter until a test binding, triggered on leaving the alternate screen, confirms `git log --graph` plus a trailing space and cursor 16. This includes the binding round trip. Verify the exact file contents, replacement only in the last case and no execution. Reverse condition order each round. After one warm-up per condition, all 240 measured edits passed. Values are median / p95 of 40, with median opening differences below 0.2 ms per shell.

### Cost of narrowing results

FFmpeg has 1,759 rows across 42 categories. The distinct existing `OptionText.searchable` strings alone occupied 5.64 MiB by shallow `sys.getsizeof`. Reuse those strings. In [the P4 component replay](../tools/menu_benchmark/phase1/components.py), type through the final key at 100×24 and call `exact_destination()`. Then time `sum(len(browser.options(i)) for i in range(42))` twice. Count cached `prose_units` keys before and after the first total without evaluating the property.

| Query | Last key and simulated draw | Exact lookup | Extra first total | Repeat total | Rows with prose aliases cached, before → after total |
| --- | ---: | ---: | ---: | ---: | ---: |
| `bps` | 4.56 | 0.24 | 22.12 | 1.99 | 277 → 1,750 |
| `B/s` | 10.94 | 0.24 | 16.93 | 2.11 | 611 → 1,759 |
| `rate` | 0.69 | 0.26 | 2.15 | 1.98 | 0 → 0 |

These are median process CPU milliseconds over 12 fresh browsers per case after one warm-up. The extra scans model a proposed global count, which the current UI omits. The cost of first visiting other categories can still occur during navigation.

Two separate projections applied the [existing membership rule](../cli_help/ui.py) to already selected rows, preserving order. These exclude selection setup, rendering and input handling.

- For `audio`, 207 candidates remained. Testing `bps` on just those rows yielded the same six rows as intersecting both full result sets. Median CPU was 3.64 ms first and 0.24 ms repeated. Applying the same shortcut to the editable prefix would be incorrect. The 18 `bp` rows and nine `bps` rows had no overlap.
- For the first 20 FFmpeg rows in an in-memory recent list, `bps` had no spelling match and two unit matches. Spelling filtering took 0.005 ms. Resolving the list through the current location map and matching all fields took 0.24 ms first and 0.03 ms repeated. This says nothing about reading or writing a large store.

## P4 Applying unit filters

The [P3 diagnostic](#applying-a-unit-filter) isolated a delay after typing stopped. Applying a filter checked whether the action bar should offer an exact jump. That check requested every category's filtered positions, even when no flag had the required spelling. The [browser](../cli_help/ui.py) now checks literal spellings before asking for those positions. Opening a pending option still considers prefix and prose matches.

The first trial made Enter faster but left more work for navigation. A simulated pass through previously unseen FFmpeg categories included draws above 7 ms. The retained [unit matcher](../cli_help/menu_units.py) rejects text missing all required literals before invoking the corresponding pattern. It checks actual matches against the original text. The [verification record](audit-history.md#p4-verification) covers ordering, search evidence, aliases, terminal cells and editor behavior.

### Lookup and redraw cost

These are median process CPU times in milliseconds over 12 fresh browsers per snapshot after warm-up. The [component controller](../tools/menu_benchmark/phase1/components.py) types each character, times the first exact-destination lookup directly, then measures the applied draw and a second identical draw separately. It counts cached aliases without evaluating the properties. The 100×24 simulated screen excludes shell and PTY overhead.

| FFmpeg query | Rows indexed while typing | Extra rows indexed by lookup, before → P4 | Last key, before → P4 | Lookup, before → P4 | Unchanged redraw, before → P4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `bps` | 277 | 1,473 → 0 | 9.92 → 4.54 | 54.54 → 0.24 | 0.82 → 0.86 |
| `ms` | 118 | 787 → 0 | 3.89 → 2.08 | 23.74 → 0.26 | 0.87 → 0.87 |
| `B/s` | 611 | 1,148 → 0 | 25.06 → 10.78 | 40.56 → 0.25 | 1.89 → 1.87 |

### Paired filter measurements

The baseline was `63c8f64`. The other copy differed only in `cli_help/ui.py` and `cli_help/menu_units.py`. On Ubuntu 26.04.1 with Python 3.14.4, Bash 5.3.9 and static Zsh 5.9, each shell ran separately with no concurrent test suite. The [terminal controller](../tools/menu_benchmark/terminal.py) used warm files, a fresh helper with an empty filter per launch, disabled discovery, disposable homes and a 100×24 PTY. Each case discarded one warm-up pair and alternated revision order for 40 measured pairs. The timer starts at the key and stops when the decoded cells match the expected frame.

**Enter to applied frame, median / nearest-rank p95 in milliseconds**

| Menu and query | Bash baseline | Bash P4 | Zsh baseline | Zsh P4 |
| --- | ---: | ---: | ---: | ---: |
| FFmpeg `bps` | 58.00 / 60.19 | 2.85 / 3.29 | 57.89 / 59.13 | 2.81 / 3.00 |
| FFmpeg `ms` | 27.08 / 28.05 | 2.88 / 3.17 | 27.14 / 27.95 | 2.89 / 3.15 |
| FFmpeg `B/s` | 45.20 / 47.47 | 3.95 / 4.21 | 45.14 / 46.61 | 3.97 / 4.39 |
| FFmpeg `-map` | 2.49 / 2.72 | 2.50 / 2.72 | 2.51 / 2.68 | 2.48 / 2.71 |
| rsync `--exclude` for `--exclude=` | 2.63 / 2.86 | 2.50 / 2.57 | 2.64 / 2.87 | 2.51 / 2.68 |
| FFmpeg `zzzz999` miss | 3.26 / 3.90 | 2.52 / 2.62 | 3.29 / 3.77 | 2.53 / 2.81 |
| Git worktree remove `--force` | 2.27 / 2.39 | 2.28 / 2.41 | 2.29 / 2.35 | 2.26 / 2.35 |

All 15,360 expected frames matched across 1,120 measured launches. Median time to apply the three unit searches fell 89–95%, with lower p95 in every case. The final `s` in `bps` also improved from 12.52 to 6.98 ms in Bash and 12.46 to 7.00 ms in Zsh. Reapplying the same unit search took 2.54–3.71 ms at the median. The largest p95 increase was 2.75 ms on opening. Moving to the adjacent category and returning each added at most 0.74 ms at p95. The largest median RSS or high-water increase was 0.04 MiB. All stayed within the [comparison limits](#measurement-plan). These figures describe one warm Linux host and exclude physical display latency.

### Navigation after applying a filter

A simulated sweep covered all three unit queries at 100×24 and 60×16 in split view and at 60×16 in guided view. All 666 category moves per snapshot matched in cells and attributes across 12 measured pairs. One guided `bps` move to Demuxer options rose from 0.44 to 6.30 ms at the median. A trace recorded a 5.32 ms generation-one garbage collection during that draw when several browsers shared a process. A fresh browser did not show that pause.

A second PTY check used 40 fresh pairs per shell with `CLI_HELP_NARROW_MENU=1`. It opened FFmpeg at 100×24, shrank to 60×16, applied `bps`, returned to categories with `h`, stepped through them with `j`, grew and cancelled. All 7,840 frames matched. The Demuxer options move rose from 1.19 to 2.63 ms in Bash and from 1.19 to 2.62 ms in Zsh at the median. Across all category steps the largest p95 increase was 2.24 ms or less. Median Enter latency fell from about 60 ms to 1.53–1.54 ms. The extra work on first visiting a category stayed within the comparison limits.

### Repeat P4

Use the [decoder dependencies](../tools/requirements-media.txt) and a trusted Zsh on a quiet Linux host. Run the current controllers against both snapshots. Each explicit `filter-*` case starts a separate sequence. The standard startup sequence clears the search before Enter and cannot measure this interaction.

```bash
set -euo pipefail
zsh_bin=$(command -v zsh)
unset STAGE1_IDLE STAGE1_INSTRUMENT MENU_BENCH_ZSH
export MENU_BENCH_DIR="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 LC_ALL=C.UTF-8
export MENU_BENCH_STARTUP=1
bench="$PWD/tools/menu_benchmark"
for variant in before after; do
    tree="$MENU_BENCH_DIR/$variant"
    mkdir "$tree"
    git archive 63c8f64 VERSION bash zsh cli_help config profiles tests tools | tar -x -C "$tree"
done
cp cli_help/{ui,menu_units}.py "$MENU_BENCH_DIR/after/cli_help/"
for variant in before after; do
    (
        cd "$MENU_BENCH_DIR/$variant"
        for query in bps ms B/s -map zzzz999; do
            python3 -B "$bench/phase1/components.py" applied-filter ffmpeg "$query"
        done
        python3 -B "$bench/phase1/components.py" applied-filter rsync --exclude
        python3 -B "$bench/phase1/components.py" applied-filter git-worktree-remove --force
    ) > "$MENU_BENCH_DIR/components-$variant.jsonl"
done
cases=(filter-bps filter-ms filter-bytes filter-literal filter-equals filter-miss filter-small)
python3 -B "$bench/terminal.py" 40 "${cases[@]}" > "$MENU_BENCH_DIR/bash.jsonl"
MENU_BENCH_ZSH="$zsh_bin" python3 -B "$bench/terminal.py" 40 "${cases[@]}" > "$MENU_BENCH_DIR/zsh.jsonl"
```

Group `ms.apply` by shell, case and revision. Compare the median and 38th sorted sample of 40 for each group. Check `last_key`, category changes where available, adding `~` for a miss, Backspace, reapplying the filter and the memory checkpoints against the [control limits](#measurement-plan). Compare models and screens with the [P3 procedure](#repeat-p3) before interpreting timings.

## P3 FFmpeg paragraph cleanup

**Defer paragraph reuse.** The three FFmpeg openings in each shell saved 20–23 ms at the median and improved at p95. Reaching the [30% goal](#measurement-plan) on this host would require roughly 92–95 ms. Even eliminating the measured final cleanup entirely would be unlikely to save that much. The benchmark changes and the [parity results](audit-history.md#p3-verification) remain available for future experiments.

The [trial patch](../tools/menu_benchmark/prose/normalized-paragraphs.patch) was applied to a disposable copy of `63c8f64`. It reuses the first pass when the cleaned summary and detail each rejoin to their exact input string. A blank line separates the paragraphs, so the remaining work in that case is to remove sentences already present in the summary, ignoring trailing periods. The prefix rule still suppresses a summary repeated at the start of a detail. If cleanup changes the retained paragraphs, the formatter processes the joined result again. This fallback matters when wrapping exposes a heading or a repeated sentence. All rows still have complete search text before the first draw.

### Constructor measurements

With profiles preloaded, 12 alternating pairs of fresh [constructor sweeps](../tools/menu_benchmark/constructor.py) after warm-up measured lower process CPU medians on all 76 menus. FFmpeg went from **130.83 to 109.49 ms** (16.3%), rsync from 16.66 to 14.71 ms, fzf from 16.77 to 15.33 ms and Git worktree removal from 0.129 to 0.110 ms. Small differences on a single host can reflect noise.

Eight separate [instrumented replays](../tools/menu_benchmark/phase1/components.py) after warm-up counted exact inputs per stage and timed cleanup by caller and source line. The following CPU medians include instrumentation. Nested operations overlap.

| FFmpeg operation | Baseline calls | Trial calls | Baseline ms | Trial ms |
| --- | ---: | ---: | ---: | ---: |
| Clean summary | 1,759 | 1,759 | 7.70 | 7.58 |
| Clean raw detail | 1,759 | 1,759 | 25.99 | 26.07 |
| Clean joined paragraphs | 1,759 | 122 | 29.22 | 4.03 |
| All `concise_description` calls, including value lines | 6,160 | 4,523 | 68.33 | 43.05 |
| `description_blocks` | 1,759 | 1,759 | 69.18 | 41.68 |
| `value_text` including shared lookups | 1,759 | 1,759 | 43.27 | 43.38 |
| `format_value_semantics` inside that path | 231 | 231 | 21.88 | 22.01 |

Distinct cleanup inputs fell from 5,620 to 3,985. The trial avoided 1,637 final passes. Value formatting remained a separate cost. The first Simple draw took about 0.86 ms in both snapshots.

### Paired terminal measurements

On December 19, 2026, Ubuntu 26.04.1 ran Python 3.14.4, Bash 5.3.9 and static Zsh 5.9. Each shell ran separately after correctness checks and profiling. Each case used one discarded warm-up pair, 40 alternating measured pairs, a new helper per Alt-H, warm files, C.UTF-8 and no project bytecode. Static menus disabled discovery. Times run from Alt-H to equality with every expected text cell in a 100×24 PTY. Each cell gives median / nearest-rank p95 in milliseconds. These results exclude cold reads and physical display latency.

| Pending line | Bash baseline | Bash trial | Zsh baseline | Zsh trial |
| --- | ---: | ---: | ---: | ---: |
| `ffmpeg ` | 314.39 / 322.53 | 291.87 / 297.70 | 311.77 / 318.21 | 288.43 / 301.62 |
| `ffmpeg -map` | 313.98 / 323.20 | 293.82 / 299.23 | 307.91 / 314.97 | 286.86 / 293.88 |
| `ffmpeg -rw_timeout` | 315.39 / 320.83 | 293.88 / 301.67 | 311.42 / 320.65 | 288.62 / 295.21 |
| `git worktree remove ` | 179.76 / 186.29 | 179.89 / 188.16 | 175.86 / 181.88 | 174.68 / 178.78 |
| `git log --color` | 198.47 / 204.02 | 197.38 / 207.05 | 193.79 / 201.88 | 192.44 / 201.91 |
| `rsync --ar` | 198.24 / 203.66 | 195.63 / 201.10 | 194.21 / 201.30 | 192.36 / 197.65 |
| `fzf ` | 200.61 / 212.11 | 198.22 / 206.50 | 194.38 / 202.87 | 192.52 / 198.36 |
| Custom rsync | 179.49 / 182.94 | 179.06 / 183.85 | 175.50 / 179.90 | 175.46 / 181.76 |
| Fixed probe, cache hit | 213.14 / 218.02 | 213.01 / 220.75 | 208.99 / 216.39 | 209.21 / 218.99 |
| Fixed probe, cache miss | 256.77 / 261.87 | 255.93 / 262.09 | 253.11 / 257.93 | 252.43 / 257.29 |

The 1,600 measured launches matched all 37,600 expected frames. The controller checked opening selection, favourites, the Git chooser, all three FFmpeg levels, Expanded scrolling, row and category navigation, filter changes, a miss, a rapid formatter query, resizing to 60×16 and back, cancellation and the restored line and cursor. Execution markers stayed absent. Fixed probes occurred on misses and during cache warm-up.

The largest control p95 increase was 3.04 ms for Bash Git color. The largest interaction p95 increase was 0.91 ms for a repeated Zsh `bps` search. Both increases stayed below the larger of 5 ms or 10% of baseline p95. Across FFmpeg cases, median observed helper high-water memory fell from 54.69–54.75 to 54.54–54.57 MiB. The largest median RSS or high-water increase at any checkpoint was 0.02 MiB. The limit was the larger of 2 MiB or 5% of baseline memory.

### Applying a unit filter

The main script edits `bps` twice and clears the text before applying the search. A separate check measured Enter with the filter **still present**. Both shells used another 40 alternating pairs after warm-up. From an unfiltered 100×24 FFmpeg opening, the only subsequent inputs in the controller's `frames` sequence were `/`, `b`, `p`, `s` and Enter, followed by cancellation. Record each intermediate query with `searching=True` and the final `bps` frame with `searching=False`. All 960 measured frames matched. Times are median / p95 in milliseconds.

| Action | Bash baseline | Bash trial | Zsh baseline | Zsh trial |
| --- | ---: | ---: | ---: | ---: |
| Type the final `s` | 12.45 / 12.96 | 12.45 / 12.97 | 12.57 / 13.73 | 12.49 / 13.48 |
| Apply with Enter | 57.66 / 58.70 | 58.05 / 60.30 | 58.18 / 62.78 | 58.26 / 61.99 |

In 12 additional simulated replays per snapshot after warm-up, the first applied draw took 54.93 → 55.17 ms median CPU. Of that, 54.04 → 54.27 ms elapsed inside [`Browser._resolve_query`](../cli_help/ui.py) while the action bar checked for an exact destination. The number of rows with cached `prose_units` rose from 277 to 1,750 during this draw in both snapshots. There was no exact destination. A second draw took 0.95 ms with the lookup already cached. To repeat, use a new browser and 100×24 [cell screen](../tests/test_numerical_presentation.py) each time, replay the same queries, time the lookup and each applied draw with `time.process_time_ns()`, and count cached properties without accessing them. [P4 results](#p4-applying-unit-filters)

### Repeat P3

Use a Linux host with the [media decoder dependencies](../tools/requirements-media.txt), tmux, Bash and Zsh. Run the controllers from this checkout against two copies of the original runtime. Keep the patch out of the working tree's runtime. The comparison requires identical profiles and fixtures. The FFmpeg profile SHA-256 was `b03e892648cfea2ed17d7cdfb7328e7a98a0923ece91092240ff90676d2bb9a4`.

```bash
set -euo pipefail
zsh_bin=$(command -v zsh)
unset STAGE1_IDLE STAGE1_INSTRUMENT MENU_BENCH_ZSH
export MENU_BENCH_DIR="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 LC_ALL=C.UTF-8
bench="$PWD/tools/menu_benchmark"
for variant in before after; do
    tree="$MENU_BENCH_DIR/$variant"
    mkdir "$tree"
    git archive 63c8f64 VERSION bash zsh cli_help config profiles tests tools | tar -x -C "$tree"
done
patch -d "$MENU_BENCH_DIR/after" -p1 < "$bench/prose/normalized-paragraphs.patch"
for variant in before after; do
    tree="$MENU_BENCH_DIR/$variant"
    (cd "$tree/tests" && python3 -B -m unittest test_presentation_descriptions \
        test_numerical_presentation test_menu_levels test_value_semantics \
        test_ffmpeg_manual_inventory test_bash_pty test_display_regression_terminal)
    python3 -B "$bench/parity.py" "$tree" > "$MENU_BENCH_DIR/model-$variant.jsonl"
    python3 -B "$bench/prose/screens.py" "$tree" > "$MENU_BENCH_DIR/screens-$variant.jsonl"
done
for record in model screens; do
    cmp "$MENU_BENCH_DIR/$record-before.jsonl" "$MENU_BENCH_DIR/$record-after.jsonl"
done
for variant in before after; do
    (cd "$MENU_BENCH_DIR/$variant" && python3 -B "$bench/phase1/components.py" presentation) \
        > "$MENU_BENCH_DIR/cpu-$variant.jsonl"
done
python3 -B "$bench/constructor.py" > "$MENU_BENCH_DIR/sweeps.jsonl"
export MENU_BENCH_STARTUP=1
cases=(ffmpeg map timeout small color rsync fzf custom hit miss)
python3 -B "$bench/terminal.py" 40 "${cases[@]}" > "$MENU_BENCH_DIR/bash.jsonl"
MENU_BENCH_ZSH="$zsh_bin" python3 -B "$bench/terminal.py" 40 \
    "${cases[@]}" > "$MENU_BENCH_DIR/zsh.jsonl"
```

Group measured rows by shell, case and revision. Check that each pair has both revisions. For each action in `ms`, compare the median and the 38th sorted sample of 40. Compare median `VmRSS` and `VmHWM` at each checkpoint in KiB. The [controller](../tools/menu_benchmark/terminal.py) follows the active shell's child chain to the system Python executable. Bash's reply handling can leave an intermediate shell alive, so sampling the first child alone can drastically understate memory use.

## H1a opt-in startup check

On Ubuntu 26.04.1 with Python 3.14.4, each shell opened Alt-H on
`git log --color` at 100×24 with recording disabled and enabled. Each
condition used a private home, disabled discovery and one warm-up. The
enabled store contained 1,000 synthetic identities. The 40 measured pairs
alternated order. Timing ran from sending Alt-H to matching every expected
terminal cell, including the enabled shortcut. Each cancellation restored
the line and cursor without executing it.

| Shell | Disabled median / p95 (ms) | Enabled median / p95 (ms) |
| --- | ---: | ---: |
| Bash 5.3.9 | 182.2 / 187.0 | 182.4 / 188.3 |
| Static Zsh 5.9 | 177.3 / 182.3 | 176.9 / 181.4 |

Median differences were below 0.5 ms on this host. The initial menu does
not read the recent list. This check excludes opening **R** and writing a
successful edit. [Controls and retention](usage.md#recent-options)

## P2 Discovery imports

The [entry point](../cli_help/main.py) now validates [discovery settings](../cli_help/discovery_settings.py) before resolving a menu and loads the discovery implementation on demand. A guarded static match still requires identity verification. The [startup tests](../tests/test_discovery.py) exercise invalid policy, an unrelated malformed override, a missing profile and a guarded match.

**Decision.** Keep the delayed import. The median small Git menu opened 35.0 ms sooner in Bash and 36.4 ms sooner in Zsh. Both exceeded the 15 ms goal with lower p95. FFmpeg improved by about 9%, below the separate 30% large-menu threshold. Keep the current renderer and search behavior.

On Ubuntu 26.04.1 with Python 3.14.4, Bash 5.3.9 and static Zsh 5.9, each cell gives median / nearest-rank p95 in milliseconds. The baseline loads discovery at entry. Each comparison covers 40 alternating pairs after warm-up. All 32,160 measured text frames matched across 1,440 launches.

| Pending line | Bash baseline | Bash deferred | Zsh baseline | Zsh deferred |
| --- | ---: | ---: | ---: | ---: |
| `git worktree remove ` | 211.7 / 214.0 | 176.7 / 179.0 | 210.8 / 218.6 | 174.4 / 181.9 |
| `git log --color` | 230.7 / 237.3 | 195.3 / 200.6 | 229.2 / 234.0 | 193.1 / 204.4 |
| `rsync --ar` | 230.3 / 238.4 | 194.7 / 200.1 | 229.5 / 234.4 | 193.3 / 198.8 |
| `ffmpeg ` | 338.9 / 342.6 | 308.4 / 311.7 | 337.4 / 344.2 | 307.9 / 315.5 |
| `ffmpeg -map` | 339.3 / 344.0 | 308.9 / 313.5 | 337.3 / 349.2 | 307.2 / 318.2 |
| `ffmpeg -rw_timeout` | 340.6 / 349.6 | 311.8 / 317.7 | 338.2 / 344.0 | 309.8 / 317.7 |
| Custom rsync | 212.6 / 216.2 | 177.5 / 184.6 | 211.3 / 218.9 | 175.2 / 182.0 |
| Fixed probe, cache hit | 212.6 / 216.2 | 211.6 / 219.8 | 210.8 / 215.6 | 209.5 / 213.9 |
| Fixed probe, cache miss | 255.6 / 270.6 | 252.5 / 267.9 | 253.8 / 258.7 | 251.7 / 258.2 |

All measured control and interaction p95 increases stayed within the greater of 5 ms or 10%. Color chooser p95 changed from 2.77 to 2.86 ms in Bash and 2.80 to 3.02 ms in Zsh. The first favourites list on the small Git menu took 2.37 to 2.46 ms and 2.57 to 2.55 ms respectively at p95. FFmpeg's first `bps` search took 12.61 to 12.54 ms and 13.85 to 13.33 ms at p95. The repeated search stayed under 8 ms at p95. Median sampled peak memory fell from 51.8 to 49.8 MiB for the small Git menu and from 55.6 to about 54.3 MiB for FFmpeg in both shells. No workload exceeded the greater of 2 MiB or 5% growth.

Separate instrumentation used 15 fresh interpreters per variant after a warm-up. Median launch through the first script timestamp took 9.8 and 10.0 ms wall time. Imports of `main` and `ui` took 111.6 and 82.4 ms CPU. Loading all 76 profiles took 69.4 and 68.6 ms. A separate pass read and decoded all files before validating them, measuring 53.0 and 52.1 ms for JSON and 17.5 and 17.3 ms for validation. Browser construction took 0.15 and 0.15 ms for Git worktree removal, 17.8 and 17.5 ms for rsync, and 130.6 and 125.9 ms for FFmpeg. Repeating an applied FFmpeg `bps` draw took 0.804 and 0.809 ms median at 80×24. These are separate component measurements. Use the [CPU procedure](milestone-checks.md#p2-measure-startup-before-changing-the-renderer) and bracket the separate `read_json` and `validate_profile` loops with the same process clock.

### Repeat the startup comparison

Prepare two clean copies of the integrated checkout under `$MENU_BENCH_DIR/before` and `$MENU_BENCH_DIR/after`. Retain the same Git value controls in both. Restore `cli_help/main.py` and `cli_help/discovery.py` from `0db6250` in the before copy. Exclude project bytecode from both copies. Use a quiet Linux host, the [media dependencies](../tools/requirements-media.txt) for the decoder and a trusted Zsh 5.9 executable. Keep each run separate from test workloads.

```bash
export MENU_BENCH_STARTUP=1 PYTHONDONTWRITEBYTECODE=1
cases=(small color rsync ffmpeg hit miss custom map timeout)
unset MENU_BENCH_ZSH
python3 -B tools/menu_benchmark/terminal.py 40 "${cases[@]}" > "$MENU_BENCH_DIR/bash.jsonl"
MENU_BENCH_ZSH="$(command -v zsh)" python3 -B tools/menu_benchmark/terminal.py 40 \
    "${cases[@]}" > "$MENU_BENCH_DIR/zsh.jsonl"
```

For the historical P2 frame count, use the controller from `a671753`. The [current controller](../tools/menu_benchmark/terminal.py) also checks FFmpeg detail levels and scrolling. The PTY comparison discards one warm-up pair, alternates revision order and starts a new helper for each Alt-H. It first checks agreement between the two predicted sequences, then times each key through equality with all decoded text cells. Sessions start at 100×24, shrink to 60×16 and return to 100×24. The harness checks the cancelled buffer and cursor, an execution marker and the presence of fixed help requests on misses and warm-up. `F` opens an empty favourites list in a disposable data home. `v` opens the color chooser on the Git log case. Memory samples use the helper's Linux high-water mark. Physical display time and cold filesystem reads remain unmeasured.

## Saved option feedback

The v0.7.0-alpha browser reads saved flags once at interactive open. This makes the action visible before the first key. In a local comparison against deferring that read until the first save, the median first frame differed by less than 0.5 ms in each of nine combinations. The first save took 0.05–0.12 ms less with the snapshot. These small differences describe this host and fixture only.

| Menu at 80×24 | Open with status (ms) | Open deferred (ms) | Save with snapshot (ms) | Save deferred (ms) |
| --- | ---: | ---: | ---: | ---: |
| rsync | 17.126 | 17.052 | 0.738 | 0.860 |
| FFmpeg | 123.893 | 124.096 | 0.954 | 1.071 |
| git log | 16.213 | 16.099 | 0.960 | 1.020 |

The comparison used Python 3.14.4 on Ubuntu 26.04.1. For each bundled profile and 60×16, 80×24 and 100×24 split screen, alternate the order of the two variants for two warm-ups and 20 measured pairs. Use a disposable data home with an empty saved list. Measure `Browser` construction through the first [simulated frame](../tests/test_numerical_presentation.py), then the first save through redraw. In the deferred variant omit both favourite bindings for the initial draw and call `load_favourites()` just before saving. Remove the saved flag outside the timed section. Both variants reread under lock. This excludes interpreter startup, terminal transport and slow or large stores.

A separate 50-sample replay at 80×24 used the same screen and two warm-ups. Start in category zero with an unrelated applied query, replace the query and draw while editing, then draw the applied filter. The median applied redraw took 0.955 ms for rsync `--force`, 0.887 ms for Git log `-n` and 3.600 ms for FFmpeg `bps`. The first two exact jumps and redraws took 0.908 and 1.227 ms. The unit query had no exact destination. The browser caches the destination until the applied query changes. [Selection and editor checks](audit-history.md#exact-search-and-saved-option-feedback)

## Measurement plan

Use the working tree as the serial reference. Run timing blocks sequentially with warm files, a fresh helper per open, isolated Bash, C.UTF-8 and discovery off for static menus. Keep CPU instrumentation, memory sampling and correctness checks separate from latency comparisons.

| Step | Cases and controls | Measurements and checks |
| --- | --- | --- |
| 1. Open and interact | FFmpeg, filtered FFmpeg and git worktree remove. Alternate the saved pre-redesign renderer and current renderer, with identical profiles. | Decode complete PTY frames. Record median and nearest-rank p95 for opening, filtering, navigation and level changes. Attribute constructor, prose, match, width and wrapping costs separately. |
| 2. Idle and resize | Both menus at 80×24 and 60×16, over repeated 10-second windows. | Count draws and measure helper CPU and context switches. Check resize, navigation, insertion, cancellation and restored terminal state. |
| 3. Load collections | Fresh processes with just the selected profile, subsets, the bundled collection and a larger collection. | Time load and validation, CPU and peak RSS. Check longest match, custom precedence, malformed files, changed files and full collection validation. |
| 4. Resolve discovery | Fixed help and manual fixtures with empty and fresh caches, an identity-guarded executable, stale cache, wrong identity and failed probe. | Separate identity, subprocess, parsing and cache times. Count actual requests, check cache reuse and rejection or fallback. |
| 5. Compare worker counts | Profile the eager row preparation first. Compare serial, fixed threads, fixed processes and workload-bounded automatic counts with affinity restricted to one CPU, two CPUs and the normal set. | Include pool setup, ordered results and shutdown before drawing. Compare complete first frames, subsequent key latency, total CPU and simultaneous process-tree memory. Check all-row and search parity, both terminal sizes and worker cleanup. Verify supported interpreter builds. |

Use 40 measured launches per primary comparison after warm-up and report smaller diagnostic samples separately. Apply the existing 30% large-menu median improvement target, improved p95, interaction/control p95 tolerance of max(5 ms, 10%) and memory tolerance of max(2 MiB, 5%). Record one decision per investigation and an acceptance test for each proposed follow-up. [Comparison protocol](ffmpeg-menu-performance-plan.md#before-and-after-measurement)

## P1 opening and unit search

**Retain the serial formatter changes.** On December 17, 2026, the six FFmpeg cases opened 36.2–36.5% faster at the median and improved at p95. Completing the first `bps` filter took 40.6–41.5% less time. The [measurement criteria](#measurement-plan) allow the greater of 5 ms or 10% for interaction and control p95, and the greater of 2 MiB or 5% for memory. All comparisons stayed within those limits.

### Where the time went

A local pilot prepared each row only on first access. With FFmpeg already loaded, the unfiltered constructor fell from 307 ms to 0.22 ms but the first draw rose from 0.74 to 3.41 ms. Typing `b` rose from 0.71 to 34.95 ms. After `bps` and a repeat, a no-match query took 273 ms instead of 2.16 ms. These are diagnostic CPU medians from an 80×24 simulated screen, five baseline and seven pilot samples after warm-up. The pilot failed the interaction requirement. The cost resurfaced when the sidebar needed counts and the browser had to check every remaining row.

The retained [presentation code](../cli_help/presentation.py) cleans a summary once for both the list and the combined description. It keeps the final combined cleanup because joining wrapped lines can expose repetitions. Compiled substitutions run only when the line has the markers they require. For example, a release heading requires a version followed by an optional qualifier and a colon, while a parenthetical version note can occur without any digits. URL removal skips plain lines, including during unit indexing. Original prose, formatter output and evidence still enter the search text. No new cache, profile loading policy or process is involved.

Across 12 alternating CPU sweeps with preloaded profiles, all 76 constructor medians decreased. FFmpeg went from 318.61 to 133.31 ms, rsync from 39.11 to 16.60 ms, fzf from 37.37 to 17.14 ms and Git worktree remove from 0.40 to 0.13 ms. Eight separate instrumented FFmpeg replays measured the following inclusive CPU medians. Nested times overlap.

| Operation | Before (ms) | P1 (ms) |
| --- | ---: | ---: |
| Browser construction | 355.69 | 156.64 |
| All `option_text` calls | 352.42 | 153.55 |
| `description_blocks` | 217.41 | 63.72 |
| `concise_description` (7,919 → 6,160 calls) | 245.67 | 67.38 |
| `value_text` with shared references | 55.55 | 42.11 |
| First Simple draw | 0.75 | 0.78 |
| First `bps` query and draw | 9.64 | 5.38 |
| `terminal_prose` during that query (284 calls) | 4.57 | 0.39 |
| Repeat draw with the same filter | 0.81 | 0.81 |

Matching on the repeat draw took 0.17 ms with P1. The measurements give little reason to add a second cache for matches or wrapping. Keep the existing per-row unit aliases and shared value formatting. Reconsider if new workloads show substantial repeated work.

### Matched Bash sessions

The baseline was `9d450b2` on Ubuntu 26.04.1, Python 3.14.4 and Bash 5.3.9. Each row covers 40 alternating pairs after a discarded warm-up pair. Each Alt-H launched a fresh helper in isolated Bash with C.UTF-8, xterm-256color, warm files, discovery off and no project bytecode. The timer stopped when all decoded cells matched the baseline screen. These measurements cover the default split view on one host. Cold reads, other machines and physical display latency remain unmeasured.

Times are **median/p95 in milliseconds**, baseline → P1. The initial filter, if present, was cleared before entering `b`. First search times the following `ps` through the complete `bps` screen. Repeat times restoring `s` after Backspace. The final column is median helper high-water memory in MiB before dismissal.

| Terminal | Pending command | Open | Reduction | First search | Repeat | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 80×24 | FFmpeg | 526.35/537.06 → 334.17/348.14 | 36.5% | 25.61/28.13 → 15.11/16.44 | 2.54/3.08 → 2.53/2.70 | 54.73 → 54.76 |
| 80×24 | FFmpeg `-map` | 520.87/535.98 → 331.71/352.93 | 36.3% | 25.35/26.68 → 14.95/16.59 | 2.50/2.76 → 2.53/2.68 | 54.78 → 54.80 |
| 80×24 | FFmpeg `-rw_timeout` | 518.15/531.51 → 329.43/336.52 | 36.4% | 25.46/26.53 → 14.97/15.95 | 2.49/2.91 → 2.48/2.62 | 54.74 → 54.77 |
| 80×24 | Git worktree remove | 196.61/201.36 → 195.30/199.55 | 0.7% | 1.85/2.22 → 1.84/2.13 | 0.95/1.02 → 0.94/1.00 | 49.18 → 49.19 |
| 80×24 | rsync `--ar` | 237.11/241.72 → 214.50/219.92 | 9.5% | 21.54/23.24 → 14.73/16.29 | 1.30/1.40 → 1.29/1.44 | 49.42 → 49.41 |
| 80×24 | fzf | 235.87/238.30 → 215.66/222.68 | 8.6% | 18.64/19.44 → 13.65/14.88 | 1.41/1.51 → 1.39/1.49 | 49.37 → 49.35 |
| 60×16 | FFmpeg | 515.46/526.50 → 329.10/335.28 | 36.2% | 19.95/20.70 → 11.85/12.57 | 1.73/1.96 → 1.71/1.77 | 54.70 → 54.71 |
| 60×16 | FFmpeg `-map` | 518.15/529.40 → 330.59/340.38 | 36.2% | 20.02/20.88 → 11.71/12.45 | 1.73/1.89 → 1.72/1.80 | 54.76 → 54.77 |
| 60×16 | FFmpeg `-rw_timeout` | 518.39/532.49 → 330.43/335.73 | 36.3% | 20.06/22.20 → 11.85/12.93 | 1.73/2.11 → 1.72/2.00 | 54.69 → 54.71 |
| 60×16 | Git worktree remove | 197.08/201.01 → 196.24/200.95 | 0.4% | 1.42/1.60 → 1.41/1.68 | 0.61/0.64 → 0.60/0.63 | 49.17 → 49.17 |
| 60×16 | rsync `--ar` | 236.40/241.64 → 214.21/219.50 | 9.4% | 20.90/22.04 → 14.32/15.15 | 0.88/1.01 → 0.87/0.92 | 49.39 → 49.42 |
| 60×16 | fzf | 235.89/244.55 → 214.60/219.07 | 9.0% | 18.27/19.55 → 13.00/13.85 | 1.01/1.05 → 0.99/1.05 | 49.37 → 49.37 |

The 960 measured opens matched 16,000 complete frames. The controller checked all three levels, available Details scrolling and row movement, category changes where available, filtering, a miss, a rapid `'ms'` query, clearing, applying and resizing in both directions. Alternating Enter and cancellation preserved the expected Readline line, cursor and terminal modes. Execution markers stayed absent. The largest interaction p95 increase was 0.95 ms for the rapid query on 60×16 FFmpeg.

A separate 100×24 [fixture replay](../tools/menu_benchmark/terminal.py) used 40 pairs per case, with 3,680 decoded frames including shrink and growth. The custom rsync override opened in 197.82/201.82 → 197.74/204.32 ms. Fixture discovery took 238.13/242.58 → 238.23/248.29 ms on a miss and 197.96/206.11 → 197.04/200.37 ms on a hit. The 5.71 ms miss p95 increase was within its 24.26 ms tolerance. These controls establish no material startup benefit.

RSS and high-water checkpoints were read outside key timers after opening, returning to a short or empty query, navigating and just before dismissal. The largest median increase across all cases was 0.04 MiB. A separate six-pair diagnostic at each size sampled the FFmpeg and Git helper trees about every 5 ms via [sample_tree](../tools/menu_benchmark/phase1/terminal_matrix.py). Median peak RSS grew by at most 0.053 MiB and proportional memory by at most 0.038 MiB. Sampling can miss short peaks.

### How to reproduce P1

Use the P1 checkout for the controllers. The two test trees differ only in `cli_help/presentation.py`. Set `decoder` to a Python interpreter with the [media dependencies](../tools/requirements-media.txt). Keep timed blocks separate from the CPU and correctness runs.

```bash
export MENU_BENCH_DIR="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 LC_ALL=C.UTF-8
bench="$PWD/tools/menu_benchmark"
for variant in before after; do
    tree="$MENU_BENCH_DIR/$variant"
    mkdir "$tree"
    git archive 9d450b2 VERSION bash cli_help config profiles tests tools | tar -x -C "$tree"
done
cp cli_help/presentation.py "$MENU_BENCH_DIR/after/cli_help/"
"$decoder" "$bench/prose/paired.py" --extended --cases ffmpeg map timeout small rsync fzf > "$MENU_BENCH_DIR/paired.jsonl"
"$decoder" "$bench/terminal.py" 40 custom miss hit > "$MENU_BENCH_DIR/other.jsonl"
python3 "$bench/constructor.py" > "$MENU_BENCH_DIR/constructors.jsonl"
for variant in before after; do
    tree="$MENU_BENCH_DIR/$variant"
    for component in presentation discovery; do
        (cd "$tree" && python3 "$bench/phase1/components.py" "$component") > "$MENU_BENCH_DIR/$component-$variant.jsonl"
    done
    python3 "$bench/parity.py" "$tree" > "$MENU_BENCH_DIR/model-$variant.jsonl"
    python3 "$bench/prose/screens.py" "$tree" > "$MENU_BENCH_DIR/screens-$variant.jsonl"
done
for record in model screens; do
    cmp "$MENU_BENCH_DIR/$record-before.jsonl" "$MENU_BENCH_DIR/$record-after.jsonl"
done
```

Group the timing records by case, starting width and revision. Use the mean of the middle two sorted observations for the median and the 38th of 40 for p95. Compare each interaction separately. Divide the `memory` fields in KiB by 1,024 for MiB. The [offline verification record](audit-history.md#p1-menu-opening-and-search-latency) lists test coverage and local evidence.

## Opening and interaction

The original three-pair check reported 508 ms before the redesign and 528 ms after, with other suites running. The repeat used 40 alternating pairs per pending line at the historical harness's 100×24 geometry. Neither snapshot contained project bytecode. Each invocation ended only when the decoder matched the complete menu, including selection and footer.

| Pending line | Pre-redesign median / p95 (ms) | Current median / p95 (ms) |
| --- | --- | --- |
| ffmpeg | 518.2 / 533.0 | 548.1 / 564.3 |
| `ffmpeg -map` | 516.8 / 532.6 | 547.2 / 561.5 |
| `ffmpeg -rw_timeout` | 519.1 / 529.2 | 551.6 / 577.7 |
| `git worktree remove` | 219.4 / 225.3 | 223.8 / 227.4 |

The current renderer was slower in all 120 FFmpeg pairs. Median paired differences were +30.8, +29.9 and +32.3 ms respectively. The small Git control's paired median was +3.7 ms. This confirms the direction of the earlier observation for the combined redesign on this host. It cannot assign the delay to any single detail level, unit alias or category label. A preliminary run that pointed at the checkout and an older saved tree had unequal project bytecode caches and was excluded. The worker matrix below uses a common entry wrapper and the current checkout's ordinary bytecode state. Compare results **within** each experiment.

Median / p95 key-to-complete-frame times below are in milliseconds. “First key” enters `b`. “Unit search” sends the remaining `ps` together and ends on the complete `bps` results frame. “Resize” changes to the other listed geometry. There are 40 observations per 80×24 cell and six per 60×16 cell.

| Serial input | FFmpeg 80×24 | Git 80×24 | FFmpeg 60×16 | Git 60×16 |
| --- | --- | --- | --- | --- |
| Detailed | 2.2 / 2.3 | 1.9 / 2.0 | 1.3 / 1.4 | 1.3 / 1.5 |
| Expanded | 2.8 / 3.2 | 1.8 / 1.9 | 1.9 / 1.9 | 1.2 / 1.2 |
| Simple | 2.3 / 2.4 | 1.5 / 1.6 | 1.4 / 1.5 | 1.1 / 1.1 |
| Move row | 2.0 / 2.2 | 1.6 / 1.6 | 1.2 / 1.2 | 1.0 / 1.1 |
| First key | 2.5 / 2.6 | 1.6 / 1.7 | 1.7 / 1.7 | 1.1 / 1.1 |
| Unit search | 48.8 / 50.0 | 1.7 / 2.1 | 25.0 / 25.4 | 1.3 / 1.3 |
| Resize | 1.9 / 2.0 | 1.6 / 1.7 | 3.2 / 3.3 | 2.0 / 2.1 |

The first unit search stood out from navigation. The serial FFmpeg menu took 48.8 ms at 80×24 and 25.0 ms at 60×16. The draw path requests filtered counts for visible sidebar categories, and the first unit query builds lazy prose aliases for rows it scans. Repeating a query after that work is cached measures a different operation. All timing comparisons matched the expected full cells, including the shorter labels, selection, summaries and full category header. Independent real-terminal assertions verified the `-b:v` guidance, a searchable `bps`, the 9/7/3 and 5/3/2 visible-row counts and the full custom title at both sizes.

### CPU attribution

Eight separately instrumented real FFmpeg opens attributed 295.0 ms of constructor CPU to the historical browser and 320.8 ms to the current one. Median loader CPU stayed at 114.0 / 113.7 ms, context resolution at 0.53 / 0.53 ms and first draw at 0.99 / 0.93 ms. Most of the extra opening cost occurred before drawing.

A separate, more heavily instrumented replay of the current 1,759-row constructor measured 350.7 ms CPU versus 0.42 ms for Git's three rows. Across 7,919 cleanup calls, `concise_description` consumed 244.4 ms inclusive. Of this, 202.6 ms came from preparing the description blocks, 24.4 ms from the direct row-summary call and 17.1 ms from value prose. The complete value-text path took 54.2 ms inclusive. These nested figures must not be added together.

| Current FFmpeg operation, 80×24 | Median CPU (ms), eight replays |
| --- | ---: |
| Simple / Detailed / Expanded draw with no filter | 0.74 / 0.84 / 1.18 |
| Declaration width, initial category, all three views | 0.02 |
| Detail wrapping, Detailed / Expanded | 0.03 / 0.29 |
| First Simple `bps` query and draw / repeat draw | 46.44 / 1.25 |
| Option matching within those two operations | 45.75 / 0.61 |

The first-frame and interaction results favor testing exact-input reuse in the serial prose path. Width and wrapping were small for these selections. Any later cache for unit searches must preserve both legacy substring matches and semantic aliases, their order and current category selection.

## Idle redraws

At a fixed geometry the menu completed 66 redraws in each 10-second window. Each row below gives the observed range across three windows. Linux CPU accounting used 10 ms ticks. Redraws were counted at return from the actual draw function and only timestamps inside the measured window were included.

| Columns | Menu | Draws | User CPU (ms) | System CPU (ms) | Voluntary switches | Involuntary switches | Resize median (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 80 | ffmpeg | 66 | 40 | 0–10 | 66 | 2–5 | 2.0 |
| 80 | small | 66 | 20 | 0–10 | 66 | 0–10 | 1.7 |
| 60 | ffmpeg | 66 | 30–40 | 0 | 66 | 2–7 | 3.3 |
| 60 | small | 66 | 20–30 | 0 | 66 | 5–8 | 2.2 |

After each window the harness changed geometry, checked the decoded frame, cycled all views, moved the row, searched and resized back. It alternated literal insertion and cancellation and verified Readline's exact buffer, cursor and terminal mode flags. Independent tmux tests covered alternate-screen exit, scrollback and the minimum-size recovery path. The resize timings above are observed recoveries after these particular idle windows. The unsignalled fallback can wait for the existing 150 ms poll.

## Startup profile loading

The requested command and its 1,613-byte Git profile stayed fixed while unrelated files were added. Each size used 20 fresh interpreters after warm-up, alternating ascending and descending order. Load wall time starts inside the fresh interpreter and includes JSON reading, decoding and runtime validation. Context lookup is separate. Peak RSS is the whole measurement process's image high-water mark, including imported fixture code. The 152-file case adds 76 synthetic distinct command paths, adjusted for schema restrictions, to the shipped set.

| Files | MiB on disk | Load wall median / p95 (ms) | Load CPU (ms) | Context CPU (ms) | Image peak RSS (MiB) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.0015 | 0.40 / 0.42 | 0.40 | 0.35 | 28.0 |
| 19 | 1.56 | 19.9 / 20.4 | 19.9 | 0.38 | 31.6 |
| 76 | 8.66 | 118.1 / 122.2 | 118.1 | 0.47 | 48.6 |
| 152 | 17.1 | 226.1 / 230.5 | 226.0 | 0.55 | 67.8 |

In 12 separate instrumented loads, reading and JSON-decoding the 75 unrelated files took 47.2 ms of CPU and validating them took 99.8 ms. The selected file took 0.03 and 0.07 ms respectively. Across the collection, 20,144 calls to the text validator accounted for 64.3 ms inside validation. Instrumentation adds overhead, especially around these small calls. The 75 unrelated bundled files added roughly 118 ms and 20.6 MiB to the Git control. Longest-path resolution remained below 1 ms. All static, discovered and guarded requests pay the collection cost. A loading experiment must keep resolution based on the command tuple inside each file, exact-path custom precedence, same-directory duplicate errors and the current behavior when an unrelated file is malformed. Each open must see edited, added and deleted files. An edited override was reloaded, removing it restored bundled data, and an unrelated malformed custom file made the real `--check` exit 1. Full `--check` must still enumerate and validate the complete collection. A persistent index or a change in when invalid profiles become visible requires a separate architecture decision.

## Guarded discovery

Twelve measured repetitions used real fixture executables in a private PATH and cache, with the example yq driver enabled. The ordinary miss ran the fixed help and manual commands. The guarded `yq eval` miss ran the fixed version and eval-help commands and displayed the curated profile. The “Variant” column includes the version subprocess. “Stat identity” is the separate cache-key metadata work. Cache time includes validation and serialization. Times are milliseconds and exclude the initial bundled profile load.

| Route | Cache / identity | Probes | Context wall median / p95 | Variant | Help + man | Parse + merge | Cache read + write | Stat identity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| discover-tool | miss | 2 | 39.4 / 40.5 | 0.00 | 37.4 | 1.4 | 0.31 | 0.05 |
| discover-tool | hit | 0 | 0.40 / 0.42 | 0.00 | 0.00 | 0.00 | 0.17 | 0.05 |
| discover-tool | expired | 2 | 39.1 / 40.1 | 0.00 | 37.1 | 1.4 | 0.36 | 0.04 |
| yq eval | miss | 2 | 23.5 / 24.6 | 10.9 | 10.6 | 0.82 | 0.29 | 0.05 |
| yq eval | hit | 1 | 11.3 / 11.9 | 10.8 | 0.00 | 0.00 | 0.18 | 0.05 |
| yq eval | expired | 2 | 23.6 / 24.4 | 11.0 | 10.8 | 0.83 | 0.36 | 0.05 |
| yq eval | bad-identity | 1 | 10.9 / 11.9 | 10.7 | 0.00 | 0.00 | 0.00 | 0.00 |

Expiring an entry repeated the appropriate probes. The wrong yq variant and a timed-out version request both failed before the cache could authorize a menu. The module freshness fixtures also verified the different policy for an unverified Python module fingerprint. It fetches fresh help while bypassing cache reads and writes. Ordinary fallback, executable replacement, corrupt cache and pending-argument isolation passed their existing tests. A cache hit already removes ordinary subprocess cost. Reusing a previous guard or skipping help on a guarded miss would change which requests succeed. The fixture evidence does not justify that change.

## Worker pools and CPU limits

The hottest independent work was formatting a profile's rows before the first frame. It walks Python objects, builds strings and invokes many short regular-expression operations. On these GIL-enabled CPython builds, threads added scheduling and batch-cache overhead. There was no demonstrated long GIL-releasing native kernel in this path. File reads and subprocess waits can release the GIL, but warm profile loading consumed nearly its elapsed time in CPU, and guarded discovery has ordering and identity requirements. Neither was a reason to parallelize terminal access or probes.

The cells below give first-frame median / p95 in milliseconds. “Small” is the three-row Git worktree remove profile. The 80×24 normal allocation has 40 measured opens per policy. Restricted allocations have eight each and the 60×16 sensitivity check has six each, so their nearest-rank p95 is the largest observation. The automatic policies selected 1, 2 and 4 for FFmpeg as the allocation grew, and 1 for Git in all cases. The fixed two-worker policies deliberately oversubscribed the one-CPU allocation.

| Allocation and menu | Serial | 2 threads | 2 processes | Auto threads | Auto processes |
| --- | --- | --- | --- | --- | --- |
| 1 CPU · ffmpeg | 499.4 / 530.7 | 518.0 / 537.9 | 579.3 / 586.8 | 500.0 / 542.6 | 498.9 / 554.9 |
| 1 CPU · small | 176.6 / 177.6 | 191.2 / 195.3 | 202.5 / 213.1 | 177.2 / 179.2 | 176.8 / 178.3 |
| 2 CPUs · ffmpeg | 493.7 / 496.6 | 512.1 / 515.4 | 398.2 / 459.7 | 511.8 / 530.0 | 395.0 / 404.8 |
| 2 CPUs · small | 173.0 / 176.5 | 187.4 / 189.5 | 196.4 / 198.8 | 173.8 / 181.6 | 174.0 / 175.4 |
| 64 CPUs · ffmpeg | 498.4 / 507.7 | 521.5 / 539.7 | 404.2 / 408.6 | 531.0 / 538.6 | 322.9 / 337.6 |
| 64 CPUs · small | 176.4 / 179.9 | 191.8 / 195.7 | 199.9 / 204.5 | 177.0 / 179.5 | 176.9 / 180.6 |
| 64 CPUs, 60×16 · ffmpeg | 495.2 / 497.4 | 519.8 / 521.5 | 403.9 / 433.2 | 528.1 / 538.0 | 321.1 / 330.7 |
| 64 CPUs, 60×16 · small | 176.6 / 179.1 | 190.9 / 194.6 | 199.4 / 204.9 | 175.9 / 177.0 | 176.5 / 177.6 |

With the normal allocation, four processes reduced the unfiltered FFmpeg median by 35.2% and improved p95. For an initial `-map` filter, serial median/p95 was 502.0/512.1 ms and four processes measured 323.0/336.1 ms. For `-rw_timeout` the corresponding figures were 500.9/509.4 and 325.8/336.7 ms (40 opens each). Both filtered cases also exceeded the 30% median target. The largest subsequent interaction p95 increase for automatic processes across these cases and the two unfiltered controls was under 1 ms. Two processes on a two-CPU allocation reduced the median by 20.0%. Two fixed processes on one CPU increased the median by 16.0%. Serial execution avoided a 23.5 ms median penalty on Git compared with a fixed two-process pool. The first FFmpeg unit search still took about 49 ms at 80×24 with four processes because the pool had already closed.

### Total cost through dismissal

Each row gives medians from five separately instrumented opens with the same search, navigation, view changes, resize and cancellation. CPU includes the helper and its waited children. Worker IDs identify threads or processes that actually executed a batch. A serial open counts the main thread as one. Short-lived children between RSS samples can make the Git process peak particularly low.

| Menu | Policy | Executing workers | Total CPU (ms) | Peak summed RSS (MiB) | Peak summed PSS (MiB) |
| --- | --- | --- | --- | --- | --- |
| ffmpeg | serial | 1 | 560.0 | 54.2 | 42.2 |
| ffmpeg | thread-2 | 2 | 580.0 | 56.6 | 44.5 |
| ffmpeg | process-2 | 2 | 649.9 | 158.5 | 81.7 |
| ffmpeg | thread-auto | 4 | 590.8 | 57.0 | 45.0 |
| ffmpeg | process-auto | 4 | 671.4 | 235.9 | 89.9 |
| small | serial | 1 | 191.3 | 45.2 | 33.6 |
| small | thread-2 | 1–2 | 198.5 | 46.2 | 34.2 |
| small | process-2 | 2 | 221.6 | 46.3 | 34.3 |
| small | thread-auto | 1 | 190.0 | 45.3 | 33.4 |
| small | process-auto | 1 | 191.9 | 45.3 | 33.6 |

Four processes raised FFmpeg's peak PSS by 47.7 MiB and total CPU by 19.9%. Even after apportioning shared pages, the memory increase exceeded the project's max(2 MiB, 5%) review threshold. On the stock read-only Ubuntu 24.04 test targets, both CPython 3.10.20 and 3.12.3 raised `EROFS` when the process pool attempted to create a POSIX semaphore. Threads worked there. With a private writable `/dev/shm` and a two-CPU quota, the same images passed FFmpeg and Git view equality, search ordering, interruption and failure cleanup (1,762 rows each), and the automatic rule detected two CPUs. All three interpreters were ordinary GIL-enabled builds. No free-threaded interpreter or alternate start method was benchmarked.

### Workload size

Eight runs per cell used evenly spaced rows from the real FFmpeg profile in a custom override. Both serial and pool runs loaded the same override. Values give median / p95 first-frame time in milliseconds.

| FFmpeg rows | Auto workers | Serial | 2 processes | Auto processes |
| --- | --- | --- | --- | --- |
| 64 | 1 | 196.9 / 202.1 | 216.0 / 227.9 | 197.9 / 207.3 |
| 160 | 1 | 215.7 / 223.4 | 247.2 / 251.3 | 216.8 / 218.7 |
| 320 | 1 | 245.5 / 247.1 | 250.2 / 260.0 | 247.0 / 251.8 |
| 640 | 2 | 311.9 / 317.8 | 291.1 / 297.0 | 293.2 / 294.8 |
| 960 | 3 | 372.2 / 375.4 | 331.5 / 334.3 | 302.5 / 304.2 |

The first sampled two-process win was at 640 rows. At 320 rows the fixed pool still lost. The crossover lies between those sampled sizes for this input and host. A row count alone cannot describe the cost of every custom profile.

A second automatic policy also required 65,536 summary-plus-detail characters per worker. With 640 authentic rows it chose two workers and measured 292.3/297.9 ms median/p95 versus 311.6/316.0 serial. With the same 640 flags, minimal summaries and no row value metadata, the row-only policy still chose two and measured 222.7/226.0 ms, slower than serial at 203.9/213.7 ms. The size-aware policy chose one and measured 204.5/207.9 ms. Each cell has eight samples. The full 1,759-row profile has 457,021 prose characters. These cutoffs are experimental and depend on content, hardware and launch costs.

The host comparison checked full option fields, lazy Detailed and Expanded content, unit aliases and ordered search results for all 6,487 rows in all 76 menus. The supported container checks covered the same properties on FFmpeg and Git. A malformed task and a parent interruption during construction left one main thread and zero worker processes. In a separate real Bash check, `q` was queued 70 ms after curses initialization, while all four FFmpeg workers were active. Median time to restored Readline was 284.7 ms serial, 315.3 ms with threads and 117.2 ms with processes (six opens each, including the buffer-snapshot wait). The edit and terminal flags matched, and worker PIDs disappeared in all runs. Input remains queued until synchronous construction finishes. [Queued cancellation check](../tools/menu_benchmark/phase1/queued_cancel.py)

## Verification and limits

All 138 focused host tests passed, including independent Bash/tmux checks at both sizes. All worker policies in the PTY matrix matched the complete serial cells at every scripted checkpoint. Host full-collection parity and the two supported container checks cover different scopes as reported above. The timing distributions describe one warm Linux host. Cold filesystem reads, WSL, free-threaded Python, alternate process start methods, sub-5-ms memory spikes and real installed discovery tools were outside the measurements.

## Reproducing the measurements

The serial runtime is commit `1f26c69202cbd2231e51889d273a55e6a24c0479`. The tracked tree was clean at the start. All timing helpers are developer tools. The experiment used the existing Bash widget, Python runtime, profiles and release inputs. An unrelated untracked Codex environment file appeared during the run and was excluded from the benchmark inputs. The host ran Ubuntu 26.04.1, Bash 5.3.9 and standard CPython 3.14.4 on a Threadripper 3970X (32 physical cores, 64 logical CPUs). Static helpers used xterm-256color and C.UTF-8. System-library bytecode and filesystem reads were warm. Each Alt-H launched a new helper. No machine-wide cache flush or exclusive host reservation was used.

The pre-redesign inputs are the saved Stage 1 versions of `ui.py`, `presentation.py` and `value_semantics.py`. Their SHA-256 digests begin with `71b43fbe53f4`, `adb5ddc8fc69` and `9c40bf505b41`. The corresponding working versions begin with `0926328f2eb3`, `14276893a184` and `0874e08fad5f`. The SHA-256 of the sorted compact JSON path-to-digest map for all 76 profile files is `97dda0651ce09e5b0209e2b3ce6842cf5d360bf2f54fd9c5180d50e53269dcb9`. The two trees read identical current profile bytes, including FFmpeg (`b03e892648cf`) and Git worktree remove (`3e59b87eca74`). For the historical comparison, copy current `bash/` and `cli_help/` **without** project bytecode to both snapshot roots, replace just the three files under `before/cli_help/`, and link `VERSION`, `config/`, `profiles/`, `tests/` and `tools/` from both roots to the checkout. Set `PYTHONDONTWRITEBYTECODE=1` for the controller and children. The old renderer predicts its own expected cells. For pool comparisons the unmodified serial renderer predicts every variant's cells.

Run from the checkout in Bash. Set `decoder` to a Python with the project's [media decoder dependencies](../tools/requirements-media.txt). Raw JSON Lines stay under the ignored local directory `tests/reports/menu-costs/`. The saved pre-redesign files are also reproducible from commit `2797f1c` and the [small Stage 1 reconstruction patch](../tools/menu_benchmark/phase1/pre-redesign.patch). The setup below assumes a fresh report directory.

```bash
report="$PWD/tests/reports/menu-costs"
bench=tools/menu_benchmark/phase1
export PYTHONDONTWRITEBYTECODE=1
for variant in before after; do
    tree="$report/matched/$variant"
    mkdir -p "$tree/cli_help"
    cp -r bash "$tree/"
    cp cli_help/*.py "$tree/cli_help/"
    for entry in VERSION config profiles tests tools; do ln -s "$PWD/$entry" "$tree/$entry"; done
done
for module in presentation ui value_semantics; do
    git show "2797f1c:cli_help/$module.py" > "$report/matched/before/cli_help/$module.py"
done
patch -s -d "$report/matched/before" -p1 < "$bench/pre-redesign.patch"
MENU_BENCH_DIR="$report/matched" "$decoder" tools/menu_benchmark/terminal.py 40 ffmpeg small map timeout > "$report/matched.jsonl"

# The existing terminal harness imports its serial oracle from this root.
mkdir -p "$report/current"
ln -snf "$PWD" "$report/current/before"
export MENU_BENCH_DIR="$report/current"
"$decoder" "$bench/terminal_matrix.py" --repeats 40 ffmpeg small > "$report/normal.jsonl"
for limit in 1 2; do
    "$decoder" "$bench/terminal_matrix.py" --cpus "$limit" --repeats 8 ffmpeg small > "$report/cpu-$limit.jsonl"
done
"$decoder" "$bench/terminal_matrix.py" --width 60 --repeats 6 ffmpeg small > "$report/narrow.jsonl"
"$decoder" "$bench/terminal_matrix.py" --resources --repeats 5 ffmpeg small > "$report/resources.jsonl"
for width in 80 60; do
    "$decoder" "$bench/terminal_matrix.py" --idle --width "$width" --repeats 3 --modes serial ffmpeg small > "$report/idle-$width.jsonl"
done
for check in load load-stages discovery presentation; do
    python3 "$bench/components.py" "$check" > "$report/$check.jsonl"
done
for rows in 64 160 320 640 960; do
    "$decoder" "$bench/terminal_matrix.py" --rows "$rows" --repeats 8 --modes serial,process-2,process-auto ffmpeg > "$report/subset-$rows.jsonl"
done
"$decoder" "$bench/terminal_matrix.py" --repeats 40 --modes serial,process-auto map timeout > "$report/filtered.jsonl"
for control in full compact; do
    extra=()
    if [ "$control" = compact ]; then extra+=(--compact); fi
    "$decoder" "$bench/terminal_matrix.py" --rows 640 "${extra[@]}" --repeats 8 --modes serial,process-auto,process-sized ffmpeg > "$report/size-$control.jsonl"
done
STAGE1_INSTRUMENT=1 MENU_BENCH_DIR="$report/matched" "$decoder" tools/menu_benchmark/terminal.py 8 ffmpeg small > "$report/phases-pty.jsonl"
python3 "$bench/queued_cancel.py" > "$report/queued-cancel.jsonl"
python3 "$bench/check_workers.py" --all
PYTHONPATH=tests python3 -m unittest test_menu_levels test_numerical_presentation test_discovery test_module_freshness test_module_discovery test_core test_terminal_screen
```

The stock compatibility command was run for `noble310` and `noble312`. The second run used the same archive, offline image and unprivileged user. The following reproduces the two-CPU container override without changing the sandbox runner.

```bash
target=noble310  # Repeat for noble312.
python3 -I tests/run_sandbox.py --target "$target" --include "$bench/check_workers.py" --include "$bench/workers.py" -- python3 -I "$bench/check_workers.py"
python3 - "$target" <<'PYTHON'
import subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path("tests").resolve()))
import run_sandbox as sandbox
target = sys.argv[1]
files = {Path("tools/menu_benchmark/phase1") / n for n in ("workers.py", "check_workers.py")}
with tempfile.TemporaryFile() as archive:
    sandbox.snapshot(archive, files)
    cmd = sandbox.sandbox_command(target)
    pos = cmd.index(sandbox.image_name(target))
    cmd[pos:pos] = ["--tmpfs=/dev/shm:rw,nosuid,nodev,noexec,size=16m,mode=1777", "--cpus=2"]
    subprocess.run([*cmd, "python3", "-I", "tools/menu_benchmark/phase1/check_workers.py"],
                   stdin=archive, check=True)
PYTHON
```

In the worker comparison, the serial control and candidates use the same Python entry wrapper. The non-serial path cuts the ordered option list into contiguous batches. Each batch formats its own shared value references. The parent collects results in submission order, associates them with the original objects and closes the pool before the first draw. Pool imports, task dispatch, pickling in both directions, teardown and terminal decoding all fall inside the opening measurement. Workers never handle input, curses or discovery. The process experiment explicitly uses Linux `fork` in a single-threaded helper. Other process start methods would need their own measurements. [Temporary adapter](../tools/menu_benchmark/phase1/workers.py) · [PTY matrix](../tools/menu_benchmark/phase1/terminal_matrix.py)

Automatic selection uses the smallest of four workers, detected CPU capacity, and one worker per 320 rows rounded down, with a minimum of one. A count of one calls the existing serial constructor directly. Capacity is the minimum of the interpreter-reported count, available affinity and any visible cgroup v2 CPU quota up the process's hierarchy. Fractional quotas round down, with a floor of one. Older interpreters fall back to `os.cpu_count()` plus available limit information, then one if no count is reported. The benchmark does not detect cgroup v1 quotas or hidden ancestor limits. The host had affinity 0–63 and no visible finite quota. Restricted host runs used CPUs 0 and 0–1. A separate container check imposed a two-CPU quota.

The resource pass uses helper and waited-child user plus system CPU through dismissal. External sampling reads simultaneous RSS and PSS from the helper tree's `smaps_rollup` at approximately 5 ms intervals, excluding the Bash controller. The observed peak can miss shorter allocations. Summed RSS counts shared pages once per process. Proportional set size (PSS) apportions those pages. The ordinary timing pass reads the main helper's RSS checkpoints outside key timers. Constructor instrumentation reports inclusive CPU, so nested function times overlap. Discovery instrumentation reports wall time, including subprocess waits. [Component fixtures](../tools/menu_benchmark/phase1/components.py) · [Worker correctness checks](../tools/menu_benchmark/phase1/check_workers.py)

## Decisions

| Investigation | Affected menus and measured cost | Decision and smallest next experiment | Acceptance checks |
| --- | --- | --- | --- |
| Opening and interaction | The [three-level redesign](#opening-and-interaction) added 30–32 ms to FFmpeg opening at the median. Prose cleanup dominated. | **Retain [P1](#p1-opening-and-unit-search).** Avoid redundant cleanup within each row. Defer [P3 paragraph reuse](#p3-ffmpeg-paragraph-cleanup) and the earlier [general cache](serial-prose-reuse-experiment.md). | Compare every view field, ordered matches, original evidence and rendered guidance, including custom, discovered and preview menus. Re-run 40 paired opens for all three FFmpeg cases and the small controls. Target 30% lower FFmpeg median and improved p95. Apply the existing control, interaction and memory limits. |
| Idle redraws | Both baseline menus performed 66 full draws per 10 seconds with no input. [Idle evidence](#idle-redraws) | **Retain unchanged-timeout suppression.** All twelve idle windows had zero redundant draws. [Follow-up measurements](#idle-redraw-experiment) | Zero redundant draws during each stable 10-second window, lower CPU, and resize detected within the existing poll interval plus one draw. Verify insertion, cancellation, scrollback, all levels and terminal restoration at both sizes. |
| Startup profile loading | All menus load 76 files. The unrelated 75 cost about 118 ms on the Git control. [Collection evidence](#startup-profile-loading) | **Retain the serial printable-text check.** Full enumeration and diagnostics matched. [Follow-up measurements](#serial-profile-validation-experiment) | Match all current acceptances, errors and diagnostics, including mixed controls, Unicode, duplicates and invalid unrelated files. Retain longest match, override freshness and full `--check`. Require lower loader CPU and improved small-menu first-frame median and p95 without a threshold regression. Selective loading or a persistent index requires separate approval. |
| Guarded discovery | Ordinary fixture hit 0.4 ms, guarded hit 11.3 ms and guarded miss 23.5 ms. [Discovery evidence](#guarded-discovery) | **Defer** a discovery change. The remaining guarded-hit probe establishes present executable identity. | Preserve fixed arguments, fresh identity checks, cache validation and route-specific failure behavior. Revisit if representative installed-tool traces show a material spend beyond required probes. |
| Multi-core processing | On FFmpeg four processes brought first frame from 498 to 323 ms, peak PSS from 42 to 90 MiB and total CPU from 560 to 671 ms. Threads slowed opening. [Worker evidence](#worker-pools-and-cpu-limits) | **Defer pools and retain serial execution** across production menus. In an experimental selector use one worker on a single CPU or below the measured workload cutoff. | Reconsider after serial improvements only if a bounded process prototype still meets first-frame, control and memory criteria, handles unavailable semaphores, preserves all content and ordering, and cleans up on cancellation and failure. Adding production processes requires architecture approval. |

## Idle redraw experiment

The November 25, 2026 baseline was the working tree at `cc30ade99d1ddf2f593b409f66bd05dc0029f44c`. Only ROADMAP.md and the release and release-candidate guides had uncommitted edits at the start. The host was Ubuntu 26.04.1, CPython 3.14.4, Bash 5.3.9 and xterm-256color. Benchmarks used warm files, fresh helpers, isolated Bash and discovery off. The timing blocks ran sequentially, separately from the test suites.

Previously, a 150 ms input timeout returned to the top of the loop and redrew the complete frame. The experiment keeps the last drawn geometry and page capacity across timeouts. Each poll still reads the controlling terminal size. A key (including KEY_RESIZE) invalidates the frame, and a changed geometry triggers a redraw even without a key.

| Starting size | Menu | Idle draws before → after | Helper CPU before → after (ms) | Time to resized frame after change (ms) |
| --- | --- | --- | --- | --- |
| 80×24 | FFmpeg | 66 → 0 | 40–50 → 0 | 2.0–2.1 |
| 60×16 | FFmpeg | 66 → 0 | 30 → 0 | 3.3–3.4 |
| 80×24 | git worktree remove | 66 → 0 | 20–30 → 0 | 1.9–2.0 |
| 60×16 | git worktree remove | 66 → 0 | 20–30 → 0–10 | 2.3–2.5 |

Each cell covers three 10-second windows after warm-up for each revision. CPU is the sum of helper user and system ticks at 10 ms resolution. A zero reading means no tick accrued in that interval. All windows retained 66 voluntary context switches. In four additional candidate opens, the first key after ten idle seconds changed Simple to Detailed in 1.6–2.5 ms. Resize without a signal can take the remainder of the existing polling interval plus the draw.

To reproduce the idle rows, use the [phase 1 PTY controller](../tools/menu_benchmark/phase1/terminal_matrix.py) with `--idle --modes serial --repeats 3 --width 80 ffmpeg small`, then repeat at width 60. Run once per checkout with its Bash adapter, helper and identical profiles. Use the baseline renderer as the cell oracle. The local experiment directory `tests/reports/idle-validation-cc30ade/` contains the source hashes, snapshot-specific runner, raw JSON Lines and post-idle key replay. Inert executables in the private PATH detected target execution. The controller compared complete frames at both sizes, cycled all three views, moved selection, searched, resized back and alternated exact literal insertion and cancellation. Readline buffers and cursor offsets matched, terminal mode flags were restored and the execution marker stayed absent.

**Decision: retain idle redraw suppression.** All twelve stable candidate windows had zero redundant draws and lower measured CPU. All 13 focused host checks passed, including an unsignalled resize between timeouts, a shrink below minimum and recovery, scrollback preservation, all three detail levels and alternate-screen restoration. The frozen v0.4.0-alpha candidate predates this change.

## Serial profile validation experiment

Both comparison trees contain the retained idle loop. Only `cli_help/core.py` differed between their runtime inputs. Each load still reads every file and validates every field, in the same order. Most display fields contain only printable characters. A single `str.isprintable()` call now recognizes plain built-in strings of that kind. String subclasses retain the original character-by-character check. For a string containing a nonprintable character the original scan still distinguishes permitted tabs and newlines from rejected controls. Type, empty-string and field-specific diagnostics use the original checks.

| Warm workload | Loading wall time, median / p95 (ms), before → after | Loader CPU, median / p95 (ms), before → after |
| --- | --- | --- |
| All 76 bundled files | 118.52 / 120.99 → 74.12 / 76.69 | 118.36 / 120.91 → 74.04 / 76.33 |
| Bundled + two custom files | 119.30 / 122.81 → 74.98 / 81.03 | 119.25 / 122.71 → 74.97 / 80.94 |

Forty alternating pairs per workload followed one discarded warm-up pair. Each sample used a fresh system Python process with warm filesystem reads. The custom collection replaced both the Git worktree parent and its remove leaf. Seventy-eight files produced 76 effective commands. The 118.52 ms bundled baseline reproduced the earlier 118.1 ms observation.

| Instrumented loader stage | Bundled median CPU (ms), before → after | With overrides, before → after |
| --- | --- | --- |
| Read file and decode UTF-8 | 8.41 → 8.54 | 8.54 → 8.44 |
| Parse JSON | 47.52 → 47.50 | 47.76 → 47.37 |
| Validate profiles, inclusive | 100.83 → 55.71 | 100.80 → 55.35 |
| Validate text, within profile validation | 65.12 → 21.18 | 64.99 → 21.06 |

These are 12 separate pairs with CPU timing wrappers. Instrumentation increases times, especially across the 20,144 text checks per bundled load. The last row is already included in the preceding row. The comparison uses the same files on both sides. The historical single-file measurement represents a different workload.

| Menu | Terminal | First frame median (ms), before → after | First frame p95 (ms), before → after |
| --- | --- | --- | --- |
| Bundled Git worktree remove | 80×24 | 223.8 → 179.8 | 231.6 → 185.1 |
| Bundled Git worktree remove | 60×16 | 223.8 → 181.1 | 228.6 → 187.6 |
| Git with parent and leaf overrides | 80×24 | 223.2 → 179.1 | 228.3 → 184.1 |
| Git with parent and leaf overrides | 60×16 | 222.8 → 179.2 | 225.5 → 183.8 |
| FFmpeg | 80×24 | 550.3 → 503.7 | 572.6 → 522.5 |
| FFmpeg | 60×16 | 550.7 → 508.5 | 572.5 → 529.2 |

Each of the six rows covers 40 alternating pairs after warm-up. The controller timed the first fully matched terminal frame, then checked navigation, search, detail levels, resize and dismissal. The largest increase in interaction p95 was 0.36 ms on the FFmpeg unit search. The largest increase in median checkpoint RSS or high-water memory was 0.012 MiB. Both were below the review limits of the greater of 5 ms or 10% for latency, and 2 MiB or 5% for memory. The raw logs and percentile calculations are in the local experiment directory.

To repeat the validation comparison, place two copies of the same source tree in `$MENU_BENCH_DIR/before` and `$MENU_BENCH_DIR/after`. Use the retained idle loop in both. Restore only `cli_help/core.py` from `cc30ade` in the before copy. Remove project bytecode from the disposable copies. In a separate custom directory, copy the bundled Git worktree remove profile to `leaf.json` and change its first option to `--fixture`, its summary to `Read café 日本`, and its detail to `First line\nSecond\tfield.` in JSON. Copy it to `parent.json` with the command path `["git", "worktree"]`.

From each comparison root, use the same [component controller](../tools/menu_benchmark/phase1/components.py) with `load-one profiles` and `load-stages`, appending the absolute custom directory to each command for the override workload. For the first-frame comparison, use an absolute `MENU_BENCH_DIR`, the [paired Bash/PTY controller](../tools/menu_benchmark/prose/paired.py) and the [media decoder dependencies](../tools/requirements-media.txt). Supply private inert Git and FFmpeg stubs in the test PATH. The controller launches both helpers with the system interpreter.

```bash
"$decoder" tools/menu_benchmark/prose/paired.py --cases small ffmpeg
"$decoder" tools/menu_benchmark/prose/paired.py --cases small --git-override "$custom/leaf.json"
```

The Unicode comparison evaluated each of the 1,114,112 code points alone and embedded between a printable prefix, newline, tab and combining-text suffix. Both revisions returned identical verdicts and error text. They also agreed on empty strings, other input types and the serialized effective profiles. An invalid unrelated JSON file, a control in an unrelated description and a duplicate custom command each produced identical exit status, stdout and stderr in both real `--bash` and `--check` invocations. In a single Bash session per revision, reopening after editing and deleting the leaf inserted `--fixture`, then `--changed`, then the bundled `-f`. Each insertion preserved the suffix, the cursor and the unexecuted command.

**Decision: retain the serial printable-text check.** Bundled loader CPU fell by 44.32 ms at the median. Both the bundled and overridden Git controls reached a usable first frame sooner at the median and p95 at both sizes. The complete collection still participates in every open. Both improvements postdate the frozen v0.4.0-alpha candidate and are included in the v0.4.1-alpha source.

## Combined offline verification

All 13 focused idle tests and all 20 focused loader tests passed on the host. The strict numerical gate initially flagged the two edited runtime source fingerprints. Review confirmed that the changed sources contain the timeout and printable-field checks and that no numerical declarations changed. Updating those fingerprints restored a clean strict check.

All three sandboxes verified the same 1,015 tracked files before starting the suite. The SHA-256 of that manifest was `ff1fd7523b6866aa4511171e630bed4d307182e44b763cb39edd16c8c3ac1664`. Each run included the two pinned yq binaries, fixture setup scripts and its Ubuntu-specific client packages. The package tests built from the tested source. After verification, only the documentation was edited to record the outcomes.

| Target | Ubuntu | Python | Pass | Fail | Skip | Suite (s) | End to end (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| host | 26.04.1 | 3.14.4 | 1,890 | 0 | 1 | 2,452.3 | 2,463.4 |
| noble310 | 24.04.5 | 3.10.20 | 1,890 | 0 | 1 | 2,720.8 | 2,739.5 |
| noble312 | 24.04.5 | 3.12.3 | 1,890 | 0 | 1 | 2,455.0 | 2,469.2 |

All three runs exited zero. The only skip on each target was the Windows-specific probe limitation, because POSIX completed the probe normally. The direct Noble launches initially stopped at `newuidmap` before any test ran. The documented transient user-service launch allowed rootless Podman to start each offline suite. End-to-end times include snapshot creation, fixture setup and preflight. The target logs, `source.sha256` and exact per-target argument lists are under `tests/reports/idle-validation-cc30ade/`. The candidate artifact checksum file and all five entries it covers still matched the original release record. [Sandbox procedure](development.md#isolated-local-debugging) · [Candidate verification and Noble launch method](release-candidate.md#combined-candidate-verification)
