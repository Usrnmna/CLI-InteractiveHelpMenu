# v0.7.0-alpha — Find, save and review options in Bash and Zsh

This [R3 local Linux candidate](release-candidate.md#v070-alpha-local-candidate) adds personal favourites and Zsh line editing to the Bash browser. Alt-H opens help on an unfinished command. Enter in the browser edits the pending line. Review the result before pressing Enter at the prompt. Escape cancels a pending edit.

## Try it

1. Type `rsync ` with a trailing space, press Alt-H, type `/--force` and press Enter. The first result mentions the flag in its details. Press **e** to highlight the exact spelling. The other matches stay in order.
2. Check for **Unsaved · f save**. Press **f** to save the row, then Escape. The command and cursor are unchanged. The save persists.
3. Reopen Alt-H and press **Shift+F**. Highlight `--force` and press Enter to revisit it. **Saved · f remove** identifies the action that removes it. Press **f**, then Escape. Clear the pending example without running it.

The [key guide](usage.md#keyboard-reference) follows custom bindings. Use **?** or F1 outside search and F1 during search. Escape during search restores the prior view. The split view remains the default. Set `CLI_HELP_NARROW_MENU=1` for separate screens at 60–79 columns.

## Find and organize options

- Press **s** to switch between names and all fields. Apply one phrase, then use **&** to [narrow the results](usage.md#narrow-a-search) with a second. Use **/** and **s** in either saved list.
- Press **Shift+T** in an unfiltered favourites list to preview a move to the top. Confirm with Enter or cancel with Escape. [Reordering controls](usage.md#reorder-favourites)
- [Recent options](usage.md#recent-options) are off by default. Enable them for eligible bundled edits to revisit option identities with **Shift+R**. [Privacy controls](usage.md#inspect-or-clear-saved-options) report the policy and let you inspect or clear each list.

## Other changes since 0.6

- Both shells preserve a delimiter before another word and protect required values during replacements. The [editing rules](usage.md#editing-before-existing-arguments) describe the limits of the known syntax.
- The bundled [Git menus](usage.md#git-option-controls) explain related flags. In `git log`, use **v** on `--pretty` to choose a layout or **x** on supported switches to mark an ordered edit. Shift+X opens review. Use **v** on `--color` to preview a color mode and check for later overrides.
- Search explains matches in prose, units and hidden evidence. Large menus reuse formatted text. AWS option descriptions stop before example output.
- [Text diagnostics](diagnostics.md#readable-reports) and [collection previews](collection-recovery.md#preview-collection-precedence) support read-only inspection. JSON remains the default diagnostic format.

## Install and remove

Use Linux with Bash 4.4+ for installation, Python 3.10+ with curses and a UTF-8 terminal of at least 60×16 cells. For Zsh use 5.9+ with ZLE. From the Linux x86_64 candidate directory, verify the installer and choose one startup registration. Bash is the default. Omit `--shell zsh` for Bash.

```bash
package=cli-interactive-help-v0.7.0-alpha-linux-x86_64.run
sha256sum -c "$package.checksum" &&
bash "$package" --verify &&
bash "$package" install --shell zsh
```

**Restart the shell after updating.** The new widgets send each request through a pipe. An already loaded older widget still uses environment variables. Install the helper and widget together. A failed or malformed reply leaves the pending edit intact, including when a Zsh reply ends with extra newlines.

Open a new interactive Zsh session. Type `rsync --ar`, press Alt-H, then Escape. The prompt should still contain `rsync --ar` with the cursor at the end. Clear the example before entering another command. Bash builtin help is specific to Bash.

For a default installation, remove the managed registration and unchanged files with the installed script.

```bash
bash "${XDG_DATA_HOME:-$HOME/.local/share}/cli-interactive-help/uninstall.sh"
```

Updates and removal preserve favourites, recent options and custom files. Clear unwanted lists before uninstalling. Read the [installation guide](installation.md#linux-zsh) for existing Bash registrations, alternate startup files and shortcut conflicts. The [package guide](releases.md#verify-and-install) covers updates and archive formats. Checksums establish file consistency. Verify the source of the package separately.
