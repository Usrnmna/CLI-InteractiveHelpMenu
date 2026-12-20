# Setup, browser controls, and keybindings

[Project overview](../README.md) · [Documentation index](README.md)

This guide describes the current checkout. The [R3 build of v0.7.0-alpha](release-candidate.md#v070-alpha-local-candidate) predates long-query clipping from the left, matching-category shortcuts and mailmap links. Run commands from the repository root unless stated otherwise.

## Requirements and quick start

- Linux with Bash 4.4+ or Zsh 5.9+ and ZLE. The installer runs in Bash.
- Python 3.10 or newer with its standard-library `curses` module.
- A UTF-8 locale and a terminal of at least 60 columns by 16 rows.
- The standard Linux `stty` utility enables automatic Bash recovery after resizing.
- Optional: the Linux `man-db` tools and locally installed manual pages for
  manual-page discovery. Help-output discovery also works without `man`.

For persistent per-user setup, use the [install and uninstall scripts](installation.md).
For a temporary session without installation, run this from the project directory
in Bash:

```bash
source "$PWD/bash/interactive-help.bash"
```

For one interactive Zsh session, run `source "$PWD/zsh/interactive-help.zsh"`.
See [persistent Zsh setup](installation.md#linux-zsh) and [shortcut selection](#zsh-shortcuts).

### Run in a terminal pane

For an editor or app with an integrated terminal, set its working directory to
the checkout root. Use the following launch command for a temporary Bash
session with bundled profiles and discovery off.

```bash
env CLI_HELP_DISCOVERY=off bash --noprofile --rcfile ./bash/interactive-help.bash -i
```

Use a UTF-8 terminal pane at least 60×16. At 80×24 more rows fit beside the
selected option. Type `ffmpeg ` (including the trailing space), press Alt-H
and use the arrow keys and uppercase `D` to explore. Escape returns to the
pending line. Press Ctrl-U **at the Bash prompt** to discard that line.
[Compare the two terminal sizes](superpowers/plans/2026-11-24-menu-detail-levels-verification.md)

### First option insertion

Type `rsync --ar` without pressing Enter, then press **Alt-H**. The text at the
cursor supplies the initial filter. With `--archive` selected in the options pane,
press Enter to replace the partial flag and return to `rsync --archive `.
The inserted flag has a trailing space; the command remains pending at the shell
prompt. This bundled static profile does not require an installed `rsync`.

### Which option opens highlighted

Alt-H uses the token at the cursor as the initial filter. Across all categories,
the browser prefers an exact spelling, then the typed text followed by `=`,
then the first name starting with the typed text. These comparisons are
case-sensitive. Ties follow display order. If no spelling qualifies, the first
ordinary search match is highlighted. An empty filter opens normal browsing.

For example, `rsync --force` highlights `--force` even though another option's
description mentions it. At the end of the line, accepting `rsync --bwlimit`
inserts `--bwlimit=` and leaves the cursor after the equals sign. The opening
priority applies to supported keywords and both menu layouts. Other matches stay in place and category
counts include them.

Press Ctrl-U in the browser to clear the initial filter and browse all categories.
To search descriptions, press `/`, type a term and press Enter to apply it.
Press Enter again on an option to select it. While typing a search, press
Escape to return to the previous selection. Press Escape again or use Ctrl-C
at any time to restore the original command and cursor. Alt-H can also be entered as
Escape followed by `h` in terminals that do not transmit Alt combinations directly.

### Why an option matched

With a filter active, read the divider above the options for one reason the
selected row matched. With [two phrases](#narrow-a-search) the divider gives
the reasons in phrase order, for example `summary + unit`. Underlining tracks
the phrase being edited. It updates while typing and when moving between rows.
The narrow preview also shows the reason on the Details screen.

| Reason | What matched |
| --- | --- |
| Matches flag or Matches keyword | The spelling that Enter inserts |
| Matches argument | A placeholder such as `PATTERN` |
| Matches unit | A recognized unit or alias, even when the text uses a different spelling |
| Matches summary or Matches details | The short description, longer explanation or value guidance |
| Matches source | A searchable reference or qualification that stays hidden in the menu |
| Matches across fields | A phrase spanning adjacent fields, such as `--archive copy` in rsync |

The `>` marker and reverse video identify the selection. Bold underlining
marks complete, case-insensitive occurrences within a visible field or line,
including with color disabled. A clipped match can come into view as the
summary scrolls. Use Shift+D to read more. A unit alias or source match can
have no visible occurrence.

Try opening help after `rsync ` and typing `/--force`. The first result,
`--delete-missing-args`, shows **Matches details**. Press Enter to apply the
filter, then press **e** or ↓ to see **Matches flag** on `--force`. Clear the filter with
Ctrl-U and type `/KiB/s` to see **Matches unit** on `--bwlimit=RATE`.
Applying that filter and accepting the row inserts only `--bwlimit=`.

### Jump to an exact result

Apply a search with Enter. When **e exact** appears above the footer, press
**e** to highlight the matching spelling, even in another category. The
comparison is case-sensitive. A literal name wins over the same name with a
trailing `=`. For example, `-v` and `-V` are distinct. Prefixes, unit aliases
and references in prose alone give no destination. The shortcut does nothing
when the exact row is already selected or absent. With two phrases the
spelling must match the last phrase exactly and still satisfy the first.

For example, open help after `ffmpeg `, type `/bps` and press Enter inside
the menu. The filter keeps matching rate options. There is no **e exact**
shortcut because the bundled menu has no flag named `bps` or `bps=`.
Accepting an option inserts its spelling, leaving its value for editing.

The jump keeps the filter, result order, counts and Git marks. Narrow Details
stays open at the start of the new explanation. Only a separate acceptance
can insert the option. While typing a search, `e` enters text. Remap
`jump_exact` in the [key configuration](#configurable-keybindings) if an
existing binding already uses `e`. The older assignment takes precedence.

### Editing before existing arguments

In Bash and Zsh, Alt-H checks the whole word under the cursor. An empty position
between two spaces lets the browser add an option without replacing either
neighbour. Keep each example pending. Never press Enter at the shell prompt.

| Pending line | Cursor and action | Result |
| --- | --- | --- |
| `rsync -- --delete` | On either dash or immediately after the pair, press Alt-H | The menu stays closed. To insert before the delimiter, add a second space before it and move between the spaces. |
| `rsync --` | At the end, press Alt-H and accept `--archive` | The prefix completes normally. |
| `git log -n 10 HEAD` | On `-n`, choose `--oneline` | The editor keeps the original line and cursor. Edit `-n` and `10` together manually. |
| `rsync --bwlimit 5000` | On `--bwlimit`, accept the highlighted `--bwlimit=` row | The spelling stays separate. The cursor moves past the first separator, before `5000`. |
| `rsync --ar "private dir" dest` | On `--ar`, accept `--archive` | Only the prefix changes. The quotes and following arguments stay in place. |

The same checks apply after a favourite jump and to reviewed Git actions.
Protection depends on the [declared value forms](argument-syntax.md#protecting-existing-words).
Review the resulting line at the prompt before running it.

### Other pending input examples

On supported Ubuntu editions, type `apt install ` and press Alt-H to browse
that verb’s options. In Bash, `builtin read ` opens the installed Bash topic
and `echo ` selects the builtin. Zsh rejects Bash builtin help.
Use `/usr/bin/echo ` in either shell for the external utility. Keep the trailing space after
the command or verb. Escape returns to the pending line. [Ubuntu terminal snapshots](assets/README.md#ubuntu-command-menus)

Examples of supported pending input:

```text
rsync --ar
grep --
ls 
tar --
git commit --m
git log --
sudo -n env LABEL='café' rsync --ar
python3 -m pip install --
ip address show de
ffmpeg -i 'movie.mp4' -c:v
git -C "project directory" branch --
docker run --
docker --context local container run --
```

The bundled profiles cover specific paths in Linux, development, cloud, and embedded command families. The [family inventories](audit-history.md#bundled-menu-progress) list their manual coverage and release-specific limits. Ordinary static profiles do not require installed
commands. Vendor/version-guarded profiles require identity verification. Custom
profiles replace bundled definitions for matching paths. See
[prefix/module forms and structured entry](invocation-and-structured-arguments.md)
for the supported grammar and mode-specific exceptions. For other
installed commands, the browser automatically extracts options from `--help`
output and locally installed man pages. For example, type `cp --` or `sed --`
and press Alt-H. Automatically generated profiles are cached.
The [supplied-driver activation and composition guide](profiles-and-drivers.md#activation-and-manual-composition)
describes explicit setup for Compose, Kubernetes, and GitHub CLI routes.
`--doctor` reports the selected collection; `--explain` identifies route and
profile provenance without running discovery. See the
[passive diagnostic interfaces](diagnostics.md) for buffer/cursor inputs.

Automatic discovery may invoke the installed program's fixed help route.
The [discovery and safety guide](discovery-and-safety.md) explains manual-only
mode, static-only mode, and execution boundaries.

The installer manages persistent loading through a marked startup block.
Alternatively, add a source statement using the actual checkout path to
`~/.bashrc` manually. Sourcing the adapter itself does not modify startup files:

```bash
source /absolute/path/to/CLI-InteractiveHelpMenu/bash/interactive-help.bash
```

## Browser controls

| Default keys | Action |
| --- | --- |
| `?` or F1 | Open or close the [keyboard reference](#keyboard-reference). Use F1 while editing a search |
| Up/Down or `k`/`j` | Move within the focused pane |
| PageUp/PageDown | Scroll the focused category or option list by one page |
| Home/End | Move to the first or last item |
| Left/Right or `h`/`l` | Change category in the split view, or go back/forward one screen in the narrow menu |
| Tab | Switch between Categories and Options. In narrow Details, return to Options |
| Shift+D | Cycle Simple → Detailed → Expanded → Simple |
| `m` | Toggle horizontal scrolling of the highlighted option summary for this menu |
| Space | Next page of Details when text overflows. At the end, return to the top |
| `[` / `]` | Scroll the selected explanation one line, including a clipped category title |
| `/` | Edit the search filter |
| `s` | Switch between option names and all fields outside the editor |
| `&` | [Add a phrase](#narrow-a-search) after applying a main search |
| Ctrl-U | Clear the current phrase while typing. Outside search, reset the filter and scope |
| `e` | [Jump to an exact result](#jump-to-an-exact-result) after applying the filter |
| `n` / Shift+N | In filtered Options, [move to the next or previous category with matches](#move-between-matching-categories) |
| Enter | Open the focused category, insert the selected option or review marked Git switches |
| `f`, Shift+F | [Toggle a favourite or open this command’s favourites](#personal-favourites) |
| Shift+R | Review [recent options](#recent-options) for this bundled command when enabled |
| `r`, `v`, `x`, Shift+X | [Git option controls](#git-option-controls) for related options, value choices, marking and review |
| Escape, Ctrl-C, or `q` | Cancel without changing the pending input |

While editing a search, Backspace removes one character and Ctrl-U clears the
active phrase. Enter applies the filter. Escape restores the filter, category, option,
focused pane or narrow screen, detail level and reading position from the start
of that search. After a resize, Details rewraps around the saved phrase. If the
reader was on the last page, Space still returns to the top. Ctrl-C closes the
entire browser even during search.

For example, open help after `rsync `, type `/zz` and press Escape. The browser
returns to Transfer. Apply `/zz` with Enter, move down to `--no-fuzzy`, then
start another search. Ctrl-U followed by Escape restores `zz` and `--no-fuzzy`.

Filtering matches option names, original summaries and descriptions,
argument placeholders, and numerical
explanations, including units, scales, accepted forms and source qualifications.
Source evidence remains searchable even when omitted from the concise display.
While a filter is active, each category displays its matching count.
Editing the filter with `/` keeps the current category while it has matches
and starts at its first matching row. Otherwise the first matching category
is selected automatically. The [opening highlight](#which-option-opens-highlighted)
applies only when the browser opens.

Simple opens with a one-line purpose for each option and gives spare rows to the
option list. Detailed adds a short explanation of the selection. Expanded includes
the available forms, conversions, constraints, examples and version qualifications.
Each Details section has a distinct heading. Related spellings with the same meaning share a group. Resizing keeps the reading phrase visible where the available text permits. [Live rsync resize](terminal-resize-results.md#b-and-f-follow-up)

The level key shown at the top preserves selection and filtering. Use `[` and `]`
when a line counter is visible. Long lists in Details use up to three columns
when the entries fit. Read down each column, then move to the top of the next.
Details uses bold section labels, paragraph spacing and underlined terms in both
layouts. Flags, placeholders, numbers and words such as “default” and “requires”
stand out in running text. Color terminals also distinguish section labels from
terms. Value-list explanations wrap in the same column as their literal, and
rules that apply to several values span the pane. Forms with the same special
value and meaning share one explanation. Different units, meanings and
version-specific rules keep their own labels. Resizing while reading Details
keeps the current phrase visible, or the ending if reading the final page. For Bash builtins with a
matching help declaration, the selected option's behavior appears first.
Expanded keeps the rest of the builtin reference available below it.

Category names use short sidebar labels. The header shows the original category
title. A title wider than the header can be read in full in the scrollable pane.
Both lists start on the same row, with a blank row between choices. A rule
separates the controls from content. The footer uses arrow symbols and shows
only shortcuts that fit in full. Press **Space** for the next page of Details
when the footer shows `Space next`. At the end, `Space top` returns to the first
page. The `[` and `]` keys still move by one line.

The `>` marker identifies the selection and `*` marks the focused split pane.
Color terminals use separate accents for option names, headings and shortcuts
when their palette supports enough contrasting pairs. `NO_COLOR=1` preserves
the layout, markers and emphasis in monochrome.

### Choosing a way back to an option

| What you remember | Where to start |
| --- | --- |
| A choice just made for this command | With [recent options](#recent-options) enabled, press **R**, then Enter to review the newest item. |
| A spelling you want to keep handy | Save it with **f** on the option. Open [favourites](#personal-favourites) with **F**. Use **T** then Enter to keep it first. |
| A unit or part of a description | Use **/** in the main menu. For example, `bps` finds FFmpeg’s `-b:v`. Inside a [list](#filter-either-list), press **s** to include descriptions and units. |
| Part of the flag already on the command line | Check the initial highlight after Alt-H. If another row matched first during search, check for [**e exact**](#jump-to-an-exact-result). |

### Narrow a search

The main menu starts with **all fields**. Press **s** before typing or after applying a search to check only flag and keyword spellings. **Names** appears beside the filter. Press **s** again to restore all fields. Switching scope keeps the selected row when it still matches.

1. Open help after `ffmpeg `. Type `/audio` and press Enter.
2. Press **&**, type `bits per second` and press Enter. Each result must match both phrases on the same option, possibly in different fields. Spaces stay part of the phrase. The divider explains both matches. The exact jump **e** looks for the last phrase within these results.
3. Press **/** to edit the second phrase. **Ctrl-U** and Enter remove just that phrase. **Esc** while editing restores the prior view. Press **Ctrl-U** outside the editor to remove both phrases and restore all fields.

The main menu accepts two phrases at most. Scope applies to both. Printable keys, including `s`, `&`, `n` and `N`, enter literal text while typing. Search terms stay in the open menu. In narrow Details, return to Options first.

Long searches keep the last characters visible as the terminal shrinks. The menu shortens the fixed phrase first. An ellipsis on the left of the active phrase marks hidden text. The complete text still participates in matching, including in Favourites and Recent options.

### Move between matching categories

After applying a search, focus **Options**. Press **n** for the next category with results or **Shift+N** for the previous one. Each jump selects the first matching row and starts its explanation at the top. Both phrases, the search scope and any Git marks stay in place. At either end the menu keeps the current selection and reports that there is no further match in that direction.

For example, in the bundled FFmpeg menu apply `audio`, then add `bps` with **&**. From Stream codecs, press **n** to reach Alternate spellings and **n** again for Codec parameters. **Shift+N** returns to Alternate spellings. Use **e** for an exact spelling. Arrows and Tab keep their usual behavior. These jumps leave the command line untouched.

### Personal favourites

Above the footer, **Unsaved · f save** or **Saved · f remove** describes the
highlighted option. The menu reads the current command’s saved spellings on
open. Open the list to refresh after changes in another shell. Pressing `f`
requests the displayed action even if another session has already made the
same change. The shortcut never reverses that change. If the menu reports
**Favourites unavailable**, check the store and reopen the list. After a
failed read the first `f` retries the read without writing.

1. Type `rsync --ar` and press Alt-H. With `--archive` selected, press **f** to save it. Escape cancels the pending edit. The explicit save persists.
2. Open the menu again for `rsync` and press **Shift+F** (`F`). The list uses your saved order and ignores the current filter. Move with arrows, Home, End or page keys. Escape, `q` or `F` returns to the previous view. Ctrl-C closes the entire menu.
3. Press **Enter** to clear the filter and highlight the exact spelling in its current category. Review its details and press Enter again to use the normal insertion controls. Existing Git marks still require review.
4. Press **f** in the saved list to remove a row, including a `[stale]` row. Missing spellings cannot be selected. A different alias or a changed trailing `=` counts as a different spelling. In Options or narrow Details, `f` toggles the highlighted spelling.

The actions are `toggle_favourite` and `show_favourites` in the [key configuration](#configurable-keybindings). An older binding that already uses either default wins. Reassign the affected action to a free key. Search treats printable shortcuts as text. Review previews and passive diagnostics do not read or change favourites.

Bash and Zsh share `${XDG_DATA_HOME:-$HOME/.local/share}/cli-interactive-help-user/favourites.json`. Only a resolved profile command path and exact flag or keyword are saved. The favourites file contains no pending line, operand, argument value, filter, history or description. The list resolves against the current profile every time it opens. A spelling that still exists uses the current definition. Inspect it before insertion if a profile has changed.

Opening the list creates nothing. The first save creates a private directory (0700) and file (0600). A busy, inaccessible, shared, oversized (over 1 MiB) or invalid store can prevent changes. Check ownership, permissions and the absolute data directory, then retry. Other menu actions remain usable. Updates and removal retain this file. [Inspect or clear saved options](#inspect-or-clear-saved-options)

### Reorder favourites

Open **F**. Clear any applied filter with **Ctrl-U**. Highlight a row and press **K** to move it up, **J** down, **T** first or **B** last. Home and End still navigate before a move. A move beyond the end leaves the list unchanged.

The first move starts a preview. Repeat the move keys as needed. **Enter** saves the final placement once and stays in the list. **Esc** discards the preview. **Ctrl-C** cancels the menu. A confirmed order survives later cancellation. If another session changed this command’s list, review the refreshed order and retry. A busy lock or failed write leaves the previous file intact.

New saves append. A stale row can move or be removed. It cannot be inserted. Recents keep their newest-first order.

### Filter either list

Open **F** or **R** and press **/**. Type part
of a spelling, such as `arch` for `--archive`. The list matches literal text
without regard to case, including stale spellings. It keeps the original order
and shows the position, match count and total. The footer shows **? keys**
in the list and **F1 keys** while typing with default bindings. Printable
shortcuts enter text while typing. The guide follows [custom bindings](#configurable-keybindings).

- **Enter** applies the list filter. **Esc** while typing restores the prior
  list and selection. **Backspace** deletes a character. **Ctrl-U** clears
  the filter. Outside typing, use the configured clear-search action.
- **f** removes the selected entry from this list only. **Enter** on an
  available spelling jumps to the current menu row for review. It clears the
  main filter. A stale row stays removable and cannot insert text.
- **Esc** outside typing closes the list and preserves the previous menu,
  including its filter. **Ctrl-C** cancels the whole menu.

After applying a list filter, press **s** to include the current descriptions,
arguments and units for entries in this list. For example, `bps` can find a
saved FFmpeg `-b:v`. Stale rows still match only their spelling. Press **s**
again to restore spelling search. **Ctrl-U** outside the editor restores the
unfiltered spelling view. List filters take one phrase. To search the full
menu or add a second phrase, close the list with Esc.

Empty lists and filters with no matches hide jump and removal shortcuts.
On a **[stale]** entry, removal remains available. With a live spelling,
the first Enter returns to the main option for review.

### Recent options

**Off by default.** Enable recording for a
Bash or Zsh session with `export CLI_HELP_RECENT_OPTIONS=1`. Type
`git log --color`, press Alt-H, then **v**, **↓**, **Enter** to choose
`--color=auto`. Clear the line without submitting it. Open Alt-H on
`git log ` and press **R**. The list shows `--color` first. Press **Enter**
to review it. The previous value is never filled in.

**To keep a recent choice**, look for the review and save hint above the
footer in **R**. Press Enter to review the option. If it says **Unsaved**,
press **f** to save it. Escape cancels the edit and keeps the favourite.
Pressing **f** while still inside **R** removes the recent entry instead.

If the list is empty, check that recording was enabled when the choice
was made and that the command path matches. Saving a favourite alone
leaves the recent list unchanged.

The helper records a validated single-option edit after writing and flushing
the reply. This does not establish that the shell applied the edit or ran
the command. Opening, filtering, saving a favourite, cancelling, failed
emission and marked batches create no history. Custom profiles, discovery
results and review previews are excluded. Main search ranking stays unchanged.

Bash and Zsh share the private file
`${XDG_STATE_HOME:-$HOME/.local/state}/cli-interactive-help-user/recent-options.json`.
It contains only resolved bundled command paths and exact option spellings
in newest-first order. These identities can reveal usage patterns. No shell
lines, operands, argument values, queries, timestamps or counts are saved.
A repeat moves to the top. The oldest entries drop off beyond 20 per command
or 1,000 overall. The file is limited to 1 MiB. Use an absolute state
directory. The application creates its directory with mode 0700 and file
with mode 0600. Busy, invalid or inaccessible storage may skip recording
or prevent list access. Normal editing remains available.

Run `unset CLI_HELP_RECENT_OPTIONS` to stop automatic reads and writes in
that shell. Disabling, updating or uninstalling retains the file. Close
other menus before clearing to avoid a new edit repopulating the list.

### Inspect or clear saved options

`--privacy-status` prints JSON with the effective
recording policy, scope and limits. File availability stays `unchecked`. This
command reads neither list and reports no identities or paths. Disabling
recents retains existing data. Both stores remain usable for explicit
inspection and clearing with recording disabled.

```bash
python3 cli_help/main.py --privacy-status
# Explicit inspection prints identities in saved order
python3 cli_help/main.py --list-favourites
python3 cli_help/main.py --list-recent-options git log
python3 cli_help/main.py --list-favourites rsync --flag=--exclude=
# Remove one exact spelling, including a trailing equals sign
python3 cli_help/main.py --clear-favourites rsync --flag=--exclude=
python3 cli_help/main.py --clear-recent-options git log --flag=--graph
# Remove one exact command path
python3 cli_help/main.py --clear-recent-options git log
python3 cli_help/main.py --clear-favourites git log
# Remove an entire store, independently
python3 cli_help/main.py --clear-all-recent-options
python3 cli_help/main.py --clear-all-favourites
```

Run only the desired command from the checkout root. A matching native launcher can replace `python3 cli_help/main.py`. Spell out each action. A command path matches exactly. Use `--flag=SPELLING` with the command to target one identity. List commands print private data, and command arguments may appear in shell history. Keep this output out of shared diagnostics. Clear commands act immediately without a prompt. An absent store stays absent. Only explicit clear-all can remove a corrupt private file. Check ownership, links and permissions if an operation fails.

Both files are **local plaintext**. Their spellings and order can reveal interests to anyone with access to the account, its files or backups. The project keeps no usage scores, reads no shell history and does not encrypt these lists. Updates, downgrades and uninstall leave the files in place. Older helpers may lack these controls. Clearing the active file cannot erase copies, backups or an open menu’s in-memory snapshot.

## Git option controls

These shortcuts are available for the bundled
`git worktree list` and `git log` menus. Custom replacements, discovery results
and review previews keep their existing controls. During search the printable
shortcuts type into the filter.

**Check a relationship.** Open Alt-H on `git worktree list -z`. Details shows
whether `--porcelain` is missing, present, disabled by a reset or uncertain.
Press **r** to clear the filter and jump to the linked option. Enter now
replaces `-z` with `--porcelain`. Reopen help to add `-z` separately.
The jump alone leaves the line untouched. In `git log`, try `-g` with
`--reverse` or compare `--no-walk` and `--do-walk`. The hints cover selected
relationships only. They do not validate a whole command or prevent direct
insertion. [Worktree walkthrough](menu-demo-storyboards.md#3-git--list-worktrees-for-a-script)

**Compare mailmap settings.** In `git log`, `--mailmap` and `--use-mailmap`
request canonical identities. Their `--no-` forms turn off automatic
substitution. Explicit mailmap-aware format placeholders still request
canonical identities. Place the cursor after `--mailmap` in
`git log --mailmap --no-use-mailmap HEAD`. Details identifies the later
override. Press **r** to clear the filter and inspect that spelling. Escape
restores the pending edit. With uncertain argument boundaries the hint
only identifies the counterpart. [Git evidence](git-log-manual-inventory.md#mailmap-order)

**Choose a layout.** Open Alt-H on `git log --pretty`. Direct Enter inserts
`--pretty=` for manual entry. Press **v** to see the choices, use ↑↓ to move,
then check the **Insert** preview and press Enter.

| Choice | Pending text and cursor |
| --- | --- |
| (bare) | `--pretty` with the cursor past the separator. Git uses medium. |
| `oneline`, `short`, `medium`, `full`, `fuller` | The name follows `=`, as in `--pretty=oneline`. The cursor moves past the separator. |
| `format:`, `tformat:` | The cursor stays immediately after the colon in `--pretty=format:` or `--pretty=tformat:`. Finish the format and any quoting in the shell. |

**Choose a color mode.** Open Alt-H on `git log --color`. Press **v**, move
with ↑↓ and check **Insert** before pressing Enter. For example, Down once
selects `--color=auto`. Each choice moves the cursor past the separator.
Direct Enter on the ordinary row leaves the cursor after `--color=` for
manual entry. The choice affects Git output only.

| Preview | Terminal | Redirected output |
| --- | --- | --- |
| `--color` | Color | Color |
| `--color=auto` | Color on a capable terminal | Plain |
| `--color=always` | Color | Color |
| `--color=never` | Plain | Plain |

A later `--no-color` disables color. A later `--color=always` enables it.
Place the cursor just after `--color` in
`git log --color --no-color HEAD`. Details and the chooser show
**Later --no-color takes precedence.** Use **r** in the menu to inspect a
linked row when available. The advisory follows the last recognized color
switch after the edit, skips declared operands and stops at `--`. Unclear
boundaries suppress the advice. No other switch is removed or reordered.
The chooser preserves other options in place. The [packaged Git checks](../tests/test_git_commit_log_packaged.py)
compare a terminal and a pipe with the pager disabled.

**Insert several switches.** After `git log `, open Alt-H and focus Options.
Press **x** on `--oneline`, move down to `--graph` and press **x** again.
A star marks each choice. **Shift+X** or **Enter** in Options opens the review.
Check the proposed `--oneline --graph`, then press **Enter** to apply both in
one edit. Press **x** on a marked row in either screen to unmark it. Removing
the last mark returns to ordinary selection. Marks retain their order across
categories, filters and resizes. Marking a row again after removal appends it.

- Eligible switches are `--oneline`, `--graph`, `--all`, `--first-parent`,
  `--no-merges`, `--reverse`, `--mailmap` and its alias `--use-mailmap`.
- Repeats, duplicate aliases and conflicts such as `--graph` with `--reverse`
  leave prior marks intact and display a reason. The check includes switches
  on either side of the token being replaced, up to `--`. Other existing
  switches, ambiguous argument boundaries and incomplete separate values
  require individual editing. Start at an empty position to preserve every
  existing token. Clear all marks before choosing a layout or color mode.
- In either panel **Esc** or **q** goes back. Leaving review keeps remaining
  marks. **Ctrl-C** cancels the whole menu. Cancelling the browser restores
  the original line and character cursor. Only Enter at the shell prompt runs
  the command.

### Keyboard reference

Press **?** or **F1** in the browser to check the keys for the current pane
or narrow screen. The right edge of the footer shows the available shortcut.
The guide groups navigation, filtering, reading and selection controls. It
uses the current bindings, including alternate keys and the summary motion
setting. In a collection preview, the selection action inspects an option.

- **During search**, F1 shows filtering first. Printable keys, including
  `?`, `q` and `m`, still type into the filter. Enter applies the search.
  Enter on an option after applying the filter inserts it or opens a pending Git review.
- **In the guide**, PageUp and PageDown or ↑ and ↓ change pages. Space
  advances and wraps to the first page. The counter updates after a resize.
  At 60×16 the default guide uses two pages.
- **To return**, press Escape, the guide shortcut or `q`. The menu keeps the
  selection, filter, reading position and any unfinished search. Summary
  scrolling resumes where it paused. Enter in the guide never inserts an
  option. Ctrl-C cancels the entire browser.

For example, type `rsync --ar` and press Alt-H. Press `?` to review the
controls, then Escape to return to `--archive`. A second Escape restores
the original shell line.

### Narrow menu preview

Run `export CLI_HELP_NARROW_MENU=1` in the shell session with the adapter
loaded. Open a menu with **Alt-H** in a 60–79-column terminal. The setting
is read on each open. Only `1` enables the preview. With the variable unset
or set to `0`, categories and options stay side by side. At 80 columns and
above both settings use the split view. The minimum size is 60×16.

The path at the left of the second row
ends at the current screen. The right side shows the category and position.
For example, `Network · 2/38` means the second of 38 filtered options in
Network. On Categories, the count refers to categories. Press **?** or F1
and page to **Current location** to read the full command and category.
During search use F1. [Compare the two layouts](terminal-resize-review.md#u3-narrow-navigation-comparison)

**Shift+D** cycles Simple → Detailed → Expanded → Simple on any of the three screens.
The header shows the active level. When a long command needs more room, the menu shortens “Interactive help” to “Help” and can drop the prefix entirely. For longer paths it also drops “change view” before clipping the command. The level and its key stay visible. Categories and Options keep their lists visible.
Use **→** to read the selected option at that level on the Details screen, where
**Shift+D** changes the explanation in place. **←** returns to the same option and filter.

| Screen | Actions |
| --- | --- |
| Categories | Select a category with ↑↓ and open it with → or Enter. Use / to search and Escape during search to return to Categories. A single category or an initial filter opens directly in Options. |
| Options | Read short summaries. Press → for Details, Enter to insert or review marks, or ← for Categories. Use / to search. `Search` shows an edit in progress and `Filter` shows the applied query. |
| Details | Read the selected option at full width. Space advances a page, and `[` or `]` moves one line. ← returns to Options. Esc cancels the entire menu. |

On overflowing Details pages the browser shows the visible
line range beside the flag when both fit. Press **←** then **→** to return
to the same passage. Changing options, visiting Categories or switching
levels starts the explanation at the top.

Run `unset CLI_HELP_NARROW_MENU` to restore the split view. For future
shells, add or remove the export in the selected shell’s startup file.

### Scrolling option summaries

Scrolling starts enabled in both layouts. Press **m** to toggle it for the open
menu. The keyboard reference shows the current setting under Reading. To open menus with
static summaries, set `export CLI_HELP_SCROLL_SUMMARIES=0` in the shell.

A highlighted summary that exceeds its column stays still for two seconds, then
slides horizontally once, one character at a time. The option name stays fixed.
The final words remain visible until the selection changes. Returning to an option
starts a fresh pause. During search entry, `m` types into the filter. The action
can be rebound as `toggle_summary_scroll` if another action already uses `m`.

A shared unit note names the options it covers. Search accepts forms such as
`bps`, `KiB/s`, `µs`, and `MHz` wherever the corresponding meaning is documented.
Option spelling and original descriptions also remain searchable. Source citations
are omitted from terminal explanations. `[review]`, `[unverified]`, and `[varies]`
flag conflicting, unverified, and target-dependent guidance respectively.

For example, with FFmpeg’s `-b:v BITRATE` selected, an 80×24 terminal shows
nine options in Simple, seven in Detailed and three in Expanded. At 60×16 it
shows five, three and two. Other selections can wrap differently.
[Compare the six captured screens](superpowers/plans/2026-11-24-menu-detail-levels-verification.md)

Labels and descriptions are clipped or wrapped in
terminal cells for ordinary wide and combining text. Ambiguous-width characters,
emoji sequences, terminal fonts, and screen-reader behavior remain environment
dependent. Keyboard/rendered tests establish only their recorded interactions,
not compatibility with assistive technology.

If fragmented terminal keys are mistaken for Escape, an explicit
`export CLI_HELP_ESCAPE_DELAY=250` permits more time for curses to receive the
sequence. Values are integer milliseconds from 20 through 1000; the default
remains 40. A larger setting also delays standalone Escape cancellation. It does
not change Readline's Alt-H binding or guarantee arbitrary delayed Alt sequences.
`--doctor` reports the selected value and `--check` validates it.

Attached-only selections leave the cursor directly against the inserted flag.
Type the value immediately, for example a quoted directory after 7-Zip `-o`.
See [supported value spellings and bundles](argument-syntax.md).

## Passive troubleshooting

Run `python3 cli_help/main.py --doctor --format text` to inspect runtime availability and selected
configuration without launching target programs. `--explain` uses the interactive
helper’s buffer and cursor inputs (`--shell zsh` for ZLE) to report command recognition, profile
provenance, cache state, and rejection codes while omitting pending operand values.
See [passive diagnostics and troubleshooting](diagnostics.md) for invocation
examples, statuses, privacy boundaries, and explicit active lookup instructions.
For imported collections, `--check-collection DIRECTORY` provides a separate
read-only consistency report. All three default to JSON and accept `--format text`.
[Collection inspection and recovery](collection-recovery.md) explains how to preview
profile and route overrides or see which files a backup would change.

## Terminal resizing and display recovery

The browser uses the terminal's alternate screen. Opening it from the bottom
row preserves earlier output and scrollback at unchanged terminal dimensions.
Resizing below 60 columns or 16 rows displays a minimum-size notice; Escape or
Ctrl-C can still close the browser.

When terminal dimensions change while the browser is open, the Bash adapter
uses Readline's `clear-screen` function after the widget returns. This redraws
the pending command at the top of the viewport and prevents duplicate wrapped
prompt rows in the tested Bash 5.2.21/tmux 3.4 environment. It retains the pending
buffer, cursor, and terminal scrollback. Unchanged dimensions retain the previous
viewport. Dimension detection uses the standard Linux `stty` utility.

Widening the terminal again at a top-positioned Bash prompt can leave a second
copy of a wrapped line on screen. This also occurred in plain Bash 5.3.9 with
tmux 3.6a. If stale rows remain, press **Ctrl-L at the Bash prompt**.
This redraws the pending command at the top of the viewport without executing
it. In the tested tmux environment, earlier output remains available in
scrollback. Ctrl-L changes the visible viewport rather than restoring its
previous arrangement. Custom Readline bindings can assign Ctrl-L differently.

The [rendered-screen validation notes](development.md#rendered-screen-regressions)
describe the reproduction, test dependencies, and validation limits.

## Configurable keybindings

In Bash, the launch shortcut is a Readline sequence. Set it before sourcing the
plugin, or call `cli_help_bind` after changing it:

```bash
CLI_HELP_KEY='\C-x\C-h'
source /absolute/path/to/CLI-InteractiveHelpMenu/bash/interactive-help.bash
```

This example uses Ctrl-X followed by Ctrl-H. The default is `\eh` (Alt-H).
For Vi insertion mode:

```bash
CLI_HELP_KEYMAP=vi-insertion
cli_help_bind
```

Supported maps are `emacs-standard`, `emacs-meta`, `vi-insertion`, and
`vi-command`. The `vi-insertion` setting maps to Bash's `vi-insert` keymap.
The default is `emacs-standard`. `emacs-meta` is normalized to that root map
with an Escape prefix so Readline can replay the dispatch macro. The internal
sequences `\e[988~` and `\e[989~` are reserved. In vi insertion mode, bare
Escape continues to switch to command mode. Readline can list this fallback
alongside longer Escape sequences. Other bindings that overlap either reserved
sequence prevent installation and retain their original behavior.
Rebinding removes the previously
installed plugin binding. Any existing binding on the new sequence is replaced;
previous third-party bindings are not saved or restored. `cli_help_unbind`
removes the plugin's current binding from the session.

### Zsh shortcuts

The ZLE widget uses Alt-H (Escape followed by lowercase `h`) in the active `emacs` or `viins` map. Choose the keymap before loading. The widget takes over the standard `run-help` binding on Alt-H or an unbound key. If another binding owns the key, choose a free Alt+letter. Set `CLI_HELP_ZSH_KEY` to one ASCII letter. Uppercase letters include Shift.

```zsh
cli_help_unbind
CLI_HELP_ZSH_KEY=H
cli_help_bind
```

To persist the choice, set the variable above the source line or managed block in `.zshrc`. Unbind before changing keymaps. `cli_help_unbind` restores the previous binding only if the widget still owns the key. `CLI_HELP_KEY` and `CLI_HELP_KEYMAP` apply to Bash. The Zsh adapter accepts the same [simple command forms](invocation-and-structured-arguments.md) for external tools. Bash builtin topics are unavailable. Use an explicit path such as `/usr/bin/echo` for the external tool. Aliases, functions, shell expansions and Zsh-specific syntax are outside the resolver.

### Browser shortcuts

Browser shortcuts are configured in JSON. Copy
[keys.example.json](../config/keys.example.json) to an editable location, then
export its path:

```bash
mkdir -p "$HOME/.config/cli-help"
cp -i config/keys.example.json "$HOME/.config/cli-help/keys.json"
export CLI_HELP_CONFIG="$HOME/.config/cli-help/keys.json"
```

Only overridden actions need to be included. For example:

```json
{
  "keys": {
    "next_category": ["n"],
    "previous_category": ["p"],
    "next_match": [">"],
    "previous_match": ["<"],
    "accept": ["a"],
    "keyboard_help": ["!", "f1"]
  }
}
```

The example above opens the guide with `!` or F1. If an older configuration
already assigns `?` to another action, that binding stays in place and F1
opens the guide. Keep a function key such as `f1` or `f6` in `keyboard_help`
to use the guide during search. A printable-only binding leaves that shortcut
unavailable while typing. The same page and movement bindings work in the
guide and the browser.

The exact jump uses `jump_exact` (`e`). Favourites use `toggle_favourite` (`f`)
and `show_favourites` (`F`). Recent options use `show_recent` (`R`).
Remap `next_match` (`n`) and `previous_match` (`N`) independently. An existing
assignment takes priority over either default. The example keeps `n` for
ordinary navigation and uses `>` and `<` to skip empty categories. The
Options guide lists the available actions while a filter is applied.
Use `toggle_scope` (`s`) in the menu or a list, and `refine_search` (`&`) in the menu.
Favourite placement uses `favourite_up` (`K`), `favourite_down` (`J`),
`favourite_first` (`T`) and `favourite_last` (`B`). The configured `accept`
key commits a move. Search editing still uses Enter to apply.
Both lists reuse `search`, `clear_search`, `accept` and `toggle_favourite`
for filtering, jumping and removing from the open list. An existing assignment takes priority over any
of these new defaults.

The Git actions are `related_option` (`r`), `choose_value` (`v`),
`mark_option` (`x`) and `review_marks` (`X`). If a previous binding already
uses one of these keys, it keeps the key. Assign the new action a free key
to enable that shortcut. Enter in Options still opens review with marks.

The example file lists the actions and default key names. A key may also be
one printable character. Duplicate assignments, unknown actions, and empty
binding lists are rejected. If an older configuration assigns `D` to another
action, the browser tries `V` and then `f6` for `cycle_detail`. If all three
are occupied, assign a free key to `cycle_detail`. The menu header shows the
effective key. The page action uses `space`. Older configurations that already
assign Space use `P` or `f6` if free, then fall back to their line-scroll keys.
Escape and Ctrl-C remain emergency cancellation
keys and cannot be assigned to another action. Search-entry editing keys remain
fixed. Configuration is read each time the browser opens.
