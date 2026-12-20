# Returning to an option

**Keep recent options opt-in.** In the development checkout at `36fee4d`, returning to the latest eligible edit took three keys from an open menu. The first favourite tied it and stayed in place as other options were used. Direct navigation won for an adjacent row. Main search could find options missing from either list and match units or descriptive text.

The [U7 prompts](#u7-list-guidance) now explain how to keep a recent item. The original screen observations below describe the pre-U7 interface. The [frequency experiment](#would-frequency-help) gives little reason to retain more data yet. These are scripted interaction costs and observations of visible controls. Human discovery rates, reading time, preferences and typical workloads remain unknown.

## Picking a route

Start after Alt-H on the command and a space with no initial query. Count one action per letter, shifted letter, navigation key or Enter, through returning an option from the menu. Exclude opening the menu, enabling recency and an earlier **f** to save a favourite. A list jump takes one Enter to review and another to accept. Main search takes one Enter to apply and one to accept. A list filter adds an extra Enter to apply. None of these steps submits the shell line.

| Target | Recent list | Favourites | Main search |
| --- | --- | --- | --- |
| Git log `--no-merges` | **3** at row 1 | Unsaved | 8 with `/no-me` |
| Git log `--graph` | 4 at row 2 | 4 at row 2 | 6 with `/--g` |
| Git log `--first-parent` | 12 with nine Downs, 8 with `R/par` | **3** at row 1 | 7 with `/-fir` |
| Git log `--reverse` | **4** with End | 5 with End then Up | 13 with `/--reverse`, Enter, **e**, Enter |
| Git log `--color` | Evicted | **4** with End | 7 with `/colo` |
| rsync `--checksum` | **3** at row 1 | **3** at row 1 | 6 with `/sum` |
| rsync `--fuzzy` | Absent | Unsaved | **7** with `/fuzz` |
| rsync `--exclude=` | **4** with End | **4** at row 2 | 6 with `/exc` |
| FFmpeg `-rw_timeout` | **3** at row 1 | Unsaved | 6 with `/-rw` |
| FFmpeg `-b:v` | 4 with End | **3** at row 1 | 6 with `/bps` |

Other queries and shortcuts may be shorter. End assumes knowledge of the last entry. At 16 rows the list shows 11 entries. Page Down followed by two Up presses reaches row 10 in six actions including open, review and accept. At 24 rows it shows 19 entries and Page Down reaches row 20. The same key can therefore land on a different option after resize.

- **Check the opening selection.** In split view, Down and Enter reached `--graph` in two actions. Guided view needed Right first. With `git log --colo` already typed, Enter alone accepted `--color`.
- **Account for misses.** Opening either list before searching for `--fuzzy` took nine actions instead of seven. Opening **R**, backing out, then searching for `--color` took nine actions versus seven for search alone. A list miss costs more if the user starts filtering. Filtering **R** for `bps`, escaping twice and using main search took 13 actions versus six directly. The list searches spellings even though summaries are visible.
- **Keep a useful repeat.** On an unsaved recent item, **R**, Enter, **f**, Escape saved the spelling and cancelled the edit without moving the recent entry. Pressing **f** inside **R** removes it from recents. See [using the lists](usage.md#recent-options).

## What the screen reveals

These observations describe the H1a baseline at `36fee4d`.

| Situation | Observed behavior | Implication |
| --- | --- | --- |
| Empty list | Favourites explains how to save. Recents says only that none exist. Both still advertise jump and remove. | Explain the qualifying edit and suppress actions with no target. |
| Looking for a shortcut | The initial Git log action bar showed **F** and enabled **R** at all tested widths. At 60×16 in split view, the footer omitted main search. A save notice could displace **R**. | Preserve access through the keyboard guide. A missing hint alone does not indicate a disabled feature. |
| Looking for help | At 16 rows the Git log guide put favourites on page 2 and recents on page 3. At 24 rows both appeared on page 2. Inside either list **?** opened a single page and **F1** worked while typing. The list footer omitted both help hints. | Make the existing contextual help easier to find. |
| Missing or stale row | An empty filter result still offered jump and remove. A stale spelling stayed marked and rejected Enter. | Explain spelling-only filtering and keep stale removal available. |

## U7 list guidance

The development checkout adds [contextual guidance](usage.md#filter-either-list) to both lists. Empty recents explain how a single edit creates a record. During filtering, the footer offers F1 and the divider explains text entry. A miss shows how to return to main search. The number of Esc presses depends on whether the filter is being edited or has been applied.

With default keys and an unsaved recent row, the two lines at 60 columns read as follows.

```text
Enter to review, then f to save if Unsaved.
Esc back   enter jump   f remove here   / filter     ? keys
```

The list guide distinguishes **f** from **Enter then f**. The latter goes through normal option review. The [automated comparison](audit-history.md#u7-list-guidance) checks returned spellings, key counts and storage access. Whether first-time readers can follow these prompts unaided remains open.

### First-time reader comparison

Use the [replay setup](#repeating-the-comparison) with a fresh disposable home for each version. Compare `2aa6566` and U7 in the same shell and at the same size. Alternate which version goes first across readers. Include a 60×16 session and a wider session. Start each task in an open menu, use synthetic choices only and clear each returned line without submitting it. Show only the task text to the reader. Keep the two versions anonymous.

| Task text | Facilitator setup and success check |
| --- | --- |
| Repeat the option just chosen for rsync. | Put `--checksum` first in recent options. Verify the returned spelling. |
| Keep that choice handy even after it drops off the recent list. Leave the command unchanged. | Start with the same recent item and no favourites. Verify a saved favourite, unchanged recent entry and cancelled edit. |
| Remove only the recent copy. | Seed both lists with the same item. Check that the favourite remains. |
| Find the video bitrate option by its unit, bps. | Start in FFmpeg recents with `-b:v` present. Check that the reader can recover from a spelling miss and find the option in main search. |

For each version and task, tally attempts, unaided completions, wrong-list removals and help requests. Count recovery actions from a miss to a useful result. Ask readers to explain the difference between saving and inserting. Report aggregate outcomes and sample sizes only. Separate first exposure from repeat attempts to make learning effects visible. Revisit any ambiguous prompts before evaluating [frequency ranking](development-recommendations.md#h1b-popularity-and-combinations).

## Would frequency help?

A **synthetic calculation** compared the current order with a hypothetical one-key switch inside **R**. No count store, usage instrumentation or new shortcut was added. The question was whether a better first row could offset the cost of switching views.

Start each row independently with 20 distinct identities `ABCDEFGHIJKLMNOPQRST` in emission order, oldest first. For the final two rows append `ABCDAEFGAHIJ` as warm-up. Before each request, order the last 20 distinct identities by recency. For the alternative, sort those identities by descending occurrences in the previous 20 emissions, keeping recency order on ties. Append the request only after scoring it. The occurrence window is a modelling assumption. The existing file discards repetitions and cannot reconstruct these counts.

| Next 12 requests | First-row hits, recent → frequency | Recent only | Always switch | Better of recent or switch | Better of recent or favourite A |
| --- | ---: | ---: | ---: | ---: | ---: |
| `AAAAAAAAAAAA` | 11 → 11 | 37 | 49 | 37 | 36 |
| `ABACADAEAFAG` | 0 → 4 | 48 | 56 | 48 | 42 |
| `ABCDEFABCDEF` | 0 → 0 | 72 | 84 | 72 | 66 |
| `AKLMANOPAQRS` | 0 → 3 | 54 | 57 | 48 | 45 |
| `KLMNKOPQKRST` | 0 → 0 | 52 | 63 | 51 | 52 |

The last four columns total key actions. For each target start at row 1, add the shortest movement using Up, Down, Home, End and page keys clamped to the list, then add three for opening, reviewing and accepting. Switching adds one. Page sizes 11 and 19 gave the same totals here. The last two columns assume perfect knowledge of the cheaper route per request. Favourite A was already saved first. No search, scan time or cost of mistakes is modelled.

In the stable fourth sequence, choosing the frequency view only when helpful saved six actions. An existing favourite saved nine. After the switch to K in the last sequence, frequency saved one action even with perfect foreknowledge. More first-row hits alone would be a poor adoption criterion. See [H1b decision criteria](development-recommendations.md#h1b-popularity-and-combinations).

## Repeating the comparison

Use a disposable home, separate empty data and state directories, discovery and summary scrolling off, default bindings and `CLI_HELP_RECENT_OPTIONS=1`. Use the checkout's [browser loop](../tests/test_functional_matrix.py) with [cell captures](../tests/test_numerical_presentation.py) and [private fixtures](../tests/test_recent_options.py). Seed favourites in the order shown with `change(..., save=True)`. Call `record_recent` in reverse order of each recent list below. The fixtures isolate list position from earlier typing costs.

| Command | Favourites in save order | Recents, newest first before eviction |
| --- | --- | --- |
| `git log` | `--first-parent --graph --reverse --color` | `--no-merges --graph --decorate --stat --patch --oneline --all --source --mailmap --first-parent --notes --no-notes --abbrev-commit --no-abbrev-commit --relative-date --no-decorate --no-mailmap --no-source --expand-tabs --reverse --color` |
| `rsync` | `--checksum --exclude=` | `--checksum --dry-run --archive --update --exclude=` |
| `ffmpeg` | `-b:v` | `-rw_timeout -map -y -ss -c:v -c:a -b:v` |

1. Check empty lists first. Seed the lists, confirm eviction of `--color` from recents only, then run each route in a fresh browser. Assert the returned spelling. Stop before emission so the next case sees the same order. Repeat at 60×16, 79×16, 80×24 and 100×24 in split view and at 60×16 with `CLI_HELP_NARROW_MENU=1`.
2. For the 36 selections per configuration, include the alternative routes above. Test a miss before main search with **F** for `--no-merges`, **R** for `--color` and each list for `--fuzzy`. Compare Page Down at 16 rows for `--first-parent` and at 24 rows for `--reverse`. From an initial `--colo` also try **R** and **F** with `/graph` and three Enters to replace the initial selection.
3. Check the two Escape steps during filtering, a stale row, disabled recording, save and remove scope, the guide, and a pre-existing query. Restore the fixtures between mutations.
4. In [private Bash and Zsh terminals](../tests/test_zsh.py), start empty with the cursor between the spaces in `rsync  'quoted path'`. Search for `sum`, save with **f**, check recents is still empty, and accept. Restore the original pending line without executing it. Repeat through **R** and **F** at 100×24 and repeat the three routes at 60×16. Verify the buffer, cursor and execution marker after each edit. Remove the recent row, cancel and confirm the favourite survives.

[Verification record](audit-history.md#h1a-usability-review) · [Existing startup measurements](menu-cost-measurements.md#h1a-opt-in-startup-check)
