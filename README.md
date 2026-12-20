# CLI Interactive Help Menu

[![Linux tests and documentation](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/workflows/ci.yml/badge.svg)](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/workflows/ci.yml)

Press **Alt-H** in an unfinished Bash or Zsh command to find a flag, check what its value means, and insert it at the cursor. Keep typing, or press **Esc** to recover the original line and cursor. The shell runs the command when you press Enter **at the prompt**.

**Linux · Bash 4.4+ or Zsh 5.9+ · Python 3.10+** · [v0.7.0-alpha candidate notes](docs/release-notes-v0.7.0-alpha.md)

[Get started](#get-started) · [Five live examples](#five-recorded-bash-scenarios) · [Ubuntu coverage](#ubuntu-command-coverage) · [Build a collection](#build-and-refine-a-help-collection) · [Documentation](docs/README.md)

![Bash session showing the keyboard guide, a KiB/s unit search and the resulting rsync command](docs/assets/option-insertion.gif)

*Follow the highlighted `rsync --bwlimit=RATE` through Simple, Detailed and Expanded, then insert the flag and type its value.* [Static menu](docs/assets/help-browser.png) · [Resulting command](docs/assets/option-inserted.png) · [Capture details](docs/assets/README.md)

## Get started

### Install for the current user

From the checkout or extracted source archive you want to install, run the following as your own user. A new interactive Bash session picks up the binding automatically. The second command enables it immediately in the current shell.

```bash
bash install.sh
source "${XDG_DATA_HOME:-$HOME/.local/share}/cli-interactive-help/bash/interactive-help.bash"
```

To obtain the public checkout, use `git clone https://github.com/Usrnmna/CLI-InteractiveHelpMenu.git`. Run the install commands inside `CLI-InteractiveHelpMenu`. To try a checkout for one session, source `"$PWD/bash/interactive-help.bash"` directly. The installer backs up changes to `.bashrc` and supports `--no-rc` and custom prefixes. [Installation guide](docs/installation.md) · [Binary packages and checksums](docs/releases.md#verify-and-install)

**Linux Zsh users** can run `bash install.sh --shell zsh` from this checkout, then open a new interactive Zsh session. For one session, run `source "$PWD/zsh/interactive-help.zsh"` in Zsh. [Zsh setup and shortcut conflicts](docs/installation.md#linux-zsh)

The [R4 local candidate for v0.7.0-alpha](docs/release-candidate.md#v070-alpha-local-candidate) includes Linux Zsh, [personal favourites](docs/usage.md#personal-favourites) and [optional recents](docs/usage.md#recent-options). Restart the shell after updating both the helper and widget. The [published v0.6.0-alpha packages](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/releases/tag/v0.6.0-alpha) support Bash. See [changes since that release](CHANGELOG.md#version-070---alpha).

### Insert the first option

1. Type `rsync --ar` and leave the cursor at the end.
2. Press **Alt-H**. The menu selects `--archive`, underlines `--ar` and shows **Matches flag**. A complete flag such as `--force` gets the first highlight even if another row mentions it.
3. Select **`--archive`** and press **Enter**. The shell returns to `rsync --archive `, ready for source and destination paths.

This example works from the bundled profile even without rsync installed. If your terminal intercepts Alt-H, press **Esc**, then **h**.

### Requirements

Linux, Bash 4.4+ or Zsh 5.9+ with ZLE, Python 3.10+ with standard-library `curses` and a UTF-8 terminal of at least **60×16** cells. Installation scripts use Bash. Bash resize recovery uses `stty`. Local manual lookup and import can use Linux `man-db`. WSL Bash has recorded validation. Bash builtin help is specific to Bash. Fish, PowerShell and macOS remain outside the supported scope. [Compatibility](docs/compatibility.md) · [Terminal-pane setup](docs/usage.md#run-in-a-terminal-pane)

## Using the browser

| While composing a command | Keys | Result |
| --- | --- | --- |
| Check shortcuts | **?** or **F1** | Open the [keyboard reference](docs/usage.md#keyboard-reference) for the current screen. During search use F1. Esc returns to the menu or search. |
| Find an option or unit | **/**, type, **Enter** | Filter by spelling, description or value such as `KiB/s`. Move with ↑↓ to see [why each option matched](docs/usage.md#why-an-option-matched). |
| [Jump to an exact result](docs/usage.md#jump-to-an-exact-result) | **e** after applying a filter | Highlight the literal flag or keyword without changing match order or inserting it. |
| [Move between matching categories](docs/usage.md#move-between-matching-categories) | **n** or **Shift+N** in filtered Options | Skip empty categories in either direction. Stop at the first or last match without wrapping. |
| Cancel a search | **Esc** while typing the filter | Return to the previous filter, selection and reading position. Press **Esc** again to return to the shell. |
| [Save or revisit a favourite](docs/usage.md#personal-favourites) | **f** or **Shift+F** | Check **Saved** or **Unsaved** above the footer. Save or remove the option, or open this command’s list. Enter jumps to the option for review. |
| Read the selected option | **Shift+D** | Cycle Simple → Detailed → Expanded while keeping the same selection and filter. |
| Read more Details | **Space**, or **[** / **]** | Page overflowing text or scroll one line. Resizing rewraps the text around the reading position. |
| Choose or cancel | **Enter** on an option, or **Esc** | Insert the literal spelling at the cursor, or restore the edit. A quoted operand after the cursor stays in place. |

[Midline edits](docs/usage.md#editing-before-existing-arguments) protect `--` when another word follows and refuse changes that would leave a required value behind. To add an option before `--`, place the cursor between two spaces before the marker.

Press **s** to switch between names and all fields. After applying a search, press **&** to [narrow the results with a second phrase](docs/usage.md#narrow-a-search). In **F** or **R**, **/** starts with spellings and **s** includes descriptions and units. In an unfiltered **F** list, press **T** to preview a favourite at the top, then Enter to [save its position](docs/usage.md#reorder-favourites).

Long searches show the end of the phrase being edited. Hidden text still counts toward the match. While editing, printable shortcuts such as **n** enter text.

[Recent options](docs/usage.md#recent-options) are off by default. Set `export CLI_HELP_RECENT_OPTIONS=1` to keep up to 20 distinct spellings per bundled command and 1,000 overall. Favourites and recents are separate local plaintext lists. [Check privacy settings or clear entries](docs/usage.md#inspect-or-clear-saved-options) independently. Updated Bash and Zsh widgets send the pending line through a [one-use pipe](docs/runtime-architecture.md#1-one-alt-h-request).

[Git option controls](docs/usage.md#git-option-controls) can take you to a prerequisite with **r**. In `git log`, press **v** on `--pretty` for a layout or on `--color` for a color mode. The chooser flags later color overrides. Use **r** to compare opposite mailmap settings. Details shows which takes precedence when the argument boundaries are clear. Press **x** to mark supported switches. Press **Shift+X** to review the exact text and **Enter** to apply it once.

### Read the value before you insert it

A bare `5000` for rsync’s bandwidth limit means **5,000 KiB/s**. FFmpeg’s `-b:v` uses **bits per second**. Search by unit to find the right option. Expanded Details groups related input spellings with their meanings, including qualifications for individual tools and versions.

![Expanded rsync Details showing the bare rate and accepted suffixes grouped with their meanings](docs/assets/numerical-guidance.png)

### Navigate a narrow terminal

The default split layout keeps categories and options side by side. For a dedicated screen per task at **60–79 columns**, set `export CLI_HELP_NARROW_MENU=1`. Use **→** for Categories → Options → Details and **←** to return. The split view resumes at 80 columns.

The [narrow menu](docs/usage.md#narrow-menu-preview) keeps the path, category and position visible during search. Press **?** to read a clipped title. Returning straight to Details after pressing **←** resumes the same page. [Compare the layouts at 79 columns](docs/terminal-resize-review.md#u3-narrow-navigation-comparison)

<details>
<summary>Watch the 60×16 rsync demo, including the two-second pause</summary>

![At 60 columns the selected bandwidth summary pauses, scrolls, opens Details at three levels and returns the chosen flag to Bash](docs/assets/scenarios/rsync-bandwidth.gif)

Only a clipped, highlighted summary moves. Press **m** to toggle motion for the open menu. Use `unset CLI_HELP_NARROW_MENU` to restore the default layout.

</details>

[Controls and keybindings](docs/usage.md#browser-controls) · [Before-and-after resize snapshots](docs/terminal-resize-results.md)

## Five recorded Bash scenarios

Each walkthrough shows actual terminal cells, compares more than one option, and follows the edit back to Bash. Open a walkthrough for the full-size frames and all three detail levels.

| Terminal | Task | What to look for |
| --- | --- | --- |
| **APT · 100×26** | [Preview installing Graphviz](docs/menu-demo-storyboards.md#1-apt--preview-a-package-install) | Complete `apt ins` before a quoted operand. Inspect simulation, locking and verbose versions. |
| **Bash · 112×36** | [Give a prompt five seconds](docs/menu-demo-storyboards.md#2-bash--time-out-a-prompt) | Read `builtin read -t` and `-r` guidance, then enter the timeout at the prompt. |
| **Git · 80×24** | [List worktrees for a script](docs/menu-demo-storyboards.md#3-git--list-worktrees-for-a-script) | Discover why `-z` uses `--porcelain` and assemble both options. |
| **rsync · 60×16** | [Limit a transfer](docs/menu-demo-storyboards.md#4-rsync--read-a-clipped-bandwidth-limit) | Compare the bandwidth limit with an inactivity timeout in the narrow layout. |
| **FFmpeg · 120×30** | [Find a codec setting](docs/menu-demo-storyboards.md#5-ffmpeg--find-a-codec-setting-and-return-to-an-edit) | Page through 92 codec parameters, inspect `-trellis` and `-threads`, then cancel before a quoted filename. |

<details>
<summary>Compare the APT simulation and Bash timeout Details screens</summary>

**APT · simulation plan at 100×26**

![APT Expanded Details identifies the simulated dpkg actions and the non-root configuration caveat](docs/assets/scenarios/apt-3b-expanded.png)

**Bash · timed input at 112×36**

![Expanded Details for builtin read -t showing the timeout sections and required argument](docs/assets/scenarios/bash-2-timeout.png)

</details>

## Ubuntu command coverage

Across six audited Ubuntu 26.04 amd64 images, **2,189 of 2,385 distinct shipped names** offer a selectable option or keyword on at least one applicable invocation. The other **196** have command-specific usage or documentation guidance. The same command can appear in several images.

![Selectable entries and usage guidance by Ubuntu image. Desktop Default 1860 and 181, Desktop Extended 1901 and 186, Server Default 1609 and 130, Server Minimized 1321 and 116, Ubuntu Base 506 and 36, Server Cloud 1424 and 76.](docs/assets/ubuntu-coverage.png)

| Command family | Verified scope |
| --- | --- |
| Package managers | Five APT tools cover 112 command-to-verb routes on Resolute and 104 on Noble. dpkg actions preserve aliases and operand boundaries. |
| Bash builtins | 61 builtin names use fixed Bash help topics. Bare `echo` and `/usr/bin/echo` select their respective providers. |
| Optional packages | 100 ranked packages cover 119 selectable command rows on Resolute and 117 on Noble. Optional tools install separately. |
| Kernel companions | All eight inventoried paths in the audited versioned kernel tools package have selectable results. |

[Per-image counts and provider limits](docs/ubuntu-coverage-audit.md) · [Shipped, optional and kernel inventories](docs/ubuntu-command-coverage.md)

## Compatibility and execution boundaries

The browser uses 76 bundled profiles, custom profiles, installed help and manuals, explicit drivers, and edition-matched Ubuntu references. APT options follow the selected verb. A manual-light installation can use its packaged reference for an eligible command. Example drivers need explicit activation and some profiles require a matching executable identity. [Supported commands and driver setup](docs/compatibility.md#enable-the-drivers)

```mermaid
flowchart TD
    A["Pending shell line"] -->|"Alt-H"| B["Browse help for this command and cursor"]
    B -->|"Select with Enter"| C["Insert a spelling at the cursor"]
    B -->|"Cancel with Esc"| D["Restore original line and cursor"]
    C --> E["Continue editing in the shell"]
    D --> E
    E -->|"Enter at the prompt"| F["Run the command"]
```

Automatic discovery may separately invoke an installed program’s fixed help route, which can have startup side effects. Use `export CLI_HELP_DISCOVERY=man` for manual-only lookup or `off` for static profiles. The parser supports simple commands with balanced quotes, bounded `sudo`, `env` and `command` prefixes, and selected subcommand routes. Pipelines, redirection, substitutions and alias/function resolution are outside the supported grammar. [Discovery modes](docs/discovery-and-safety.md) · [Invocation forms](docs/invocation-and-structured-arguments.md)

## Build and refine a help collection

Import a manual or scan installed commands. Review the generated options in a guided form, preview them in the browser, then save and activate the collection. The reviewer validates edits and keeps backups. [Preview overrides](docs/collection-recovery.md#preview-collection-precedence) before activation or [check which files a backup would change](docs/collection-recovery.md#preview-a-backup) before restoring.

![Guided reviewer editing an option argument placeholder in a disposable collection](docs/assets/guided-review.png)

[First collection walkthrough](docs/bulk-scan.md#first-collection-walkthrough) · [Import one manual](docs/manual-import.md) · [Guided editor](docs/review.md) · [Inspect or recover a collection](docs/collection-recovery.md)

## Updates and removal

Run `bash update.sh` from a new source directory to update an installation. Edited files and settings are preserved, and conflicts retain incoming copies and a backup. Use `bash update-from-github.sh --check --prerelease` to check published alpha releases. Run `bash uninstall.sh` to remove the default installation while retaining favourites, recent options, edited files and custom collections. [GitHub updates](docs/github-updates.md) · [Conflict review](docs/update-review.md) · [Installation and removal](docs/installation.md)

## Further documentation

[All guides](docs/README.md) · [Passive diagnostics](docs/diagnostics.md) · [Profiles and drivers](docs/profiles-and-drivers.md) · [Architecture and validation](docs/development.md) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) · [Development recommendations](docs/development-recommendations.md) · [Completed work](docs/completed-development.md)
