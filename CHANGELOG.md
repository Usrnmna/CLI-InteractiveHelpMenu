# Changelog

## Unreleased

- Long searches show the end of the edited phrase in the browser, favourites and recent options. [Jump between matching categories](docs/usage.md#move-between-matching-categories) with `n` and Shift+N after applying a filter.
- The bundled [Git log menu](docs/usage.md#git-option-controls) links opposing mailmap switches and identifies later overrides when the argument boundaries are clear.
- The menu [reuses filtered rows within a single redraw](docs/menu-cost-measurements.md#p5-filtered-rows-within-a-frame) for the selected category's count and action bar.
- The [terminal checks](docs/test-selection-plan.md#fixed-size-filter-checks) compare the applied filter, selected option and details directly at 60×16.

## Version 0.7.0 - Alpha

[Candidate notes](docs/release-notes-v0.7.0-alpha.md) · [Local verification](docs/release-candidate.md#v070-alpha-local-candidate)

- [Search](docs/usage.md#narrow-a-search) can switch between names and all fields or narrow an applied phrase with one more phrase. [Favourites and recent options](docs/usage.md#filter-either-list) can also match descriptions and units. The lists explain empty results, stale rows and how to review and save a recent choice.
- [Reorder favourites](docs/usage.md#reorder-favourites) with a preview and a single confirmation. [Privacy controls](docs/usage.md#inspect-or-clear-saved-options) report policy without inspecting files and support exact inspection or clearing of either store.
- Bash and Zsh now send pending text and the character cursor over a [bounded pipe](docs/runtime-architecture.md#1-one-alt-h-request). Update the helper and adapter together and restart the interactive shell to use it.
- Applying [unit filters](docs/usage.md#jump-to-an-exact-result) such as `bps` in FFmpeg now skips unnecessary work when checking for an exact jump. Unicode unit spellings accepted by the search patterns no longer cause lookup errors.
- [Recent options](docs/usage.md#recent-options) are opt-in for bundled commands.
- [Git log color guidance](docs/usage.md#git-option-controls) identifies a later color switch in Details and the chooser when its position and meaning are clear. The insertion preview stays literal.
- Bash and Zsh preserve the pending line and cursor when a helper exits unsuccessfully, truncates an edit, returns extra bytes or supplies an invalid character offset. [Shell edit protocol](docs/runtime-architecture.md)
- Maintainers can [check offline inputs and compare completed runs](docs/development.md#prepared-offline-audits) and [compare a release with a Git tree](docs/release-candidate.md#compare-the-release-source-with-git) before publishing.
- In the bundled `git log` menu, press `v` on `--color` to [preview a color mode](docs/usage.md#git-option-controls). Direct Enter still inserts `--color=`.
- [Static menus](docs/runtime-architecture.md) load discovery code only when resolution requires it. Startup still validates the profile collection and discovery settings.
- The [local impacted suite](docs/test-selection-plan.md#fzf-selection) covers fzf with a checked Ubuntu client for each target.
- The [release builder](docs/releases.md) excludes copies of private option files and temporary writes wherever they appear. Executable permissions match the shell entry points and both benchmark helpers.
- [Exact-package audits](docs/development.md#exact-package-inputs) verify the chosen build and historical installer before starting the installed tests.
- After applying a filter, press `e` to [jump to its exact spelling](docs/usage.md#jump-to-an-exact-result) without inserting it or reordering matches.
- Check the saved state and the next `f` action above the footer. A concurrent save or removal in another shell cannot reverse the displayed action.

- [Protect existing arguments](docs/usage.md#editing-before-existing-arguments) in Bash and Zsh. Alt-H preserves `--` before another word. Selecting a different flag cannot detach a known required value. Reopening the same option keeps its separate value, even when the menu shows a trailing `=`.
- [Passive explanations](docs/diagnostics.md#explain-a-command-context) distinguish a protected delimiter from an option that can be browsed with restricted edits. Shared help now uses shell-neutral prompts and quoting advice.

- Save an option with `f` and open [personal favourites](docs/usage.md#personal-favourites) with Shift+F. Missing flags are marked stale and can be removed.
- [Linux Zsh integration](docs/installation.md#linux-zsh) supports Alt-H in ZLE Emacs and Vi insertion modes. Install with `bash install.sh --shell zsh`. Bash remains the default. Doctor and explain accept `--shell zsh`.

- Add `--format text` to `--doctor`, `--explain` and `--check-collection` for [readable diagnostics](docs/diagnostics.md#readable-reports). JSON remains the default.
- [Preview collection overrides and backup changes](docs/collection-recovery.md#preview-collection-precedence) without activating a collection or writing files. Explicit restoration still requires the selected backup and a matching snapshot.

- [Git option controls](docs/usage.md#git-option-controls) show prerequisites, conflicts and overrides in the bundled `git worktree list` and `git log` menus. Press `r` to jump to a linked option. In `git log`, press `v` to choose a `--pretty` layout or `x` to mark reviewed switches. Shift+X previews the ordered edit before Enter applies it.
- Large menus open faster and the first unit search spends less time processing citations. The browser still searches every option, including original descriptions and source notes. [Opening and search measurements](docs/menu-cost-measurements.md#p1-opening-and-unit-search)
- The [narrow menu preview](docs/usage.md#narrow-menu-preview) keeps the navigation path, category and position visible while filtering. The keyboard reference shows full titles. Details shows the visible line range when it fits and resumes the same page after a trip back to Options.
- Press `?` or F1 for a [keyboard reference](docs/usage.md#keyboard-reference) that follows the current screen and custom bindings. During search F1 opens the guide and `?` types a question mark. Escape closes the guide without changing the pending edit.
- Filtered menus explain why the selected option matched, including unit aliases and hidden source references. Bold underlining marks visible matches in both layouts, including with color disabled. [Search examples](docs/usage.md#why-an-option-matched)
- Shortened AWS help captures keep trailing examples and output separate from option descriptions and searches. The argument requirements for `--include`, `--exclude` and `--recursive` are unchanged. Older discovery caches rebuild on the next lookup. [AWS help excerpts](docs/discovery-and-safety.md#aws-help-excerpts)
- Escape during search restores the previous filter, category, option, focus and reading position in both layouts, including after a resize. A second Escape returns to the unchanged shell line and cursor. [Browser controls](docs/usage.md#browser-controls)
- Alt-H now highlights an exact option or keyword first, followed in priority by the same name with a trailing `=`, then a prefix match. Both layouts retain all description matches in their original order. [Opening selection](docs/usage.md#which-option-opens-highlighted)

## Version 0.6.0 - Alpha

- Browse Categories, Options and Details on separate screens at 60–79 columns with `CLI_HELP_NARROW_MENU=1`. Wider terminals use the split view. Shift+D cycles the detail level while preserving the selected option and filter.
- Read clipped summaries after a two-second hold. Page overflowing Details with Space, follow labeled sections and grouped values, and preserve the reading position during reflow.
- Read option-specific APT guidance on Noble and Resolute and focused Bash builtin help. Five captured Bash scenarios show how to select, inspect, insert and cancel at different terminal sizes. [Scenario gallery](docs/menu-demo-storyboards.md) · [Release notes](docs/release-notes-v0.6.0-alpha.md)

## Version 0.5.0 - Alpha

This release covers the accepted Ubuntu coverage batch at `9274a1a`. [GitHub release notes](docs/release-notes-v0.5.0-alpha.md) · [Exact-package verification and upload files](docs/release-candidate.md#v050-alpha-local-candidate)

- Browse edition-specific APT verbs and dpkg actions while composing a command. The menu accounts for option aliases and required operands, including the three values for `dpkg --compare-versions`.
- Browse installed Bash help for 61 builtin names. A bare `echo` and `/usr/bin/echo` select their respective providers. Topics with no selectable switch give usage guidance.
- On supported Ubuntu installations, eligible roots can use packaged help when local documentation is missing. Reviewed declarations can also supply the menu for an exact installed manual and provider revision. Across six Ubuntu 26.04 amd64 images, 2,189 of 2,385 shipped names have a selectable root on at least one applicable invocation. The other 196 have command-specific guidance. All eight inventoried kernel paths and 119 command rows from 100 ranked optional packages have selectable results on 26.04. Ubuntu 24.04 supplies 117 of the ranked rows. [Ubuntu coverage audit](docs/ubuntu-coverage-audit.md)
- Expanded Details lays out supported value spellings and their explanations together in up to three columns as terminal width permits. [Rendered terminal results](docs/audit-history.md#phase-2-terminal-audit)

## Version 0.4.1 - Alpha

This patch combines two measured improvements to opening and using the menu. [Candidate verification](docs/release-candidate.md#v041-alpha-local-candidate)

- An idle menu continues checking terminal size while skipping redraws of an unchanged frame. In 10-second idle intervals on the Ubuntu 26.04.1 benchmark host, repeated redraws fell from 66 to zero in both the FFmpeg and small Git menus. [Idle measurements and resize checks](docs/menu-cost-measurements.md#idle-redraw-experiment)
- The loader validates an ordinary printable text field in one call. It still validates every bundled and custom profile, applies custom overrides in order and reports malformed fields. On the same host, median CPU time for loading 76 bundled profiles fell from 118.36 to 74.04 ms. [Validation and first-frame measurements](docs/menu-cost-measurements.md#serial-profile-validation-experiment)

## Version 0.4.0 - Alpha

The combined candidate was verified locally and remains unpublished. [Release notes and package provenance](docs/releases.md#version-040---alpha)

- The menu opens in Simple. Pressing the default `D` key cycles through Detailed and Expanded while preserving the current option and filter. Simple gives unused detail rows back to the list. Short category labels retain access to the full title. Shared unit notes and searchable unit abbreviations help users find applicable options. [Browser controls](docs/usage.md#browser-controls) · [Six captured terminal views](docs/superpowers/plans/2026-11-24-menu-detail-levels.md#review-record)
- The browser reuses formatted value guidance for eligible options during one menu open. In the pre-redesign Stage 1 comparison on Ubuntu 26.04.1 with Python 3.14.4, the median time from Alt-H to the first FFmpeg frame fell by 233–237 ms (31.0–31.5%) across three warm inputs. The 95th percentile improved for all three. [Stage 1 measurements and parity checks](docs/ffmpeg-menu-performance-plan.md#stage-1-evaluation) · [Subsequent measurements of the redesigned menu](docs/menu-cost-measurements.md)

## Version 0.3.1 - Alpha

Packages built from that checkout use the `v0.3.1-alpha` filenames. The sandbox runner can explain and run a focused selection of iproute2 and yq tests. [Selector verification](docs/test-selection-plan.md#phase-4-pilot-evidence) · [Build procedure](docs/releases.md#build-from-source)

## Version 0.3.0 - Alpha

The source for this version is [commit `6920a29`](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/commit/6920a29ca105036f385cf39f7eb844bb2fd11211).

- Bundled menus now cover the reviewed command manuals, with concise summaries, searchable qualifications and literal insertion forms. [Family inventories and verification](docs/audit-history.md#bundled-menu-progress)
- Discovery readers preserve command-specific options and their applicable descriptions across all three maintained tiers. [Discovery evidence](docs/audit-history.md#discovered-command-help)
- The Bash adapter handles the Vi insertion binding on Ubuntu 26.04. The offline sandbox supports focused commands and optional timing across the three Ubuntu/Python targets. [Compatibility results](docs/compatibility.md#ubuntu-and-python-test-results) · [Sandbox procedure](docs/development.md#isolated-local-debugging)

## Version 0.1.2 - Alpha

The `v0.1.2-alpha` prerelease contains the foundational command-context,
diagnostics, compatibility, terminal, collection, and packaging work below.
Preserved `0.1.1-alpha` artifacts remain unchanged. See the
[release notes](docs/release-notes-v0.1.2-alpha.md) and
[package validation procedure](docs/release-candidate.md).

- Release selection excludes nested credential homes, caches, recovery state,
  and generated evidence while retaining source fixtures and public media.
  Maintained symlinks and special files are rejected. Native compilation uses
  the captured source bytes recorded in the package manifest; output beneath
  maintained source directories is refused.
- Release review pins source reads against symlink/replacement races, bounds
  special-file rejection, and refuses names inconsistent with updater extraction.
  Candidate verification checks actual archives and the embedded installer payload
  before execution. Native/Bash missing-interpreter errors omit configured values.
- Repository configuration protects nested tool homes, runtime copies, and build
  sessions while retaining public fixtures. Extensionless launchers receive binary
  handling. CI retains artifact-policy evidence and uses fresh candidate directories.
- Package regressions exercise actual candidate artifacts, historical upgrades,
  source-only transitions, retained conflict-review source, custom-file
  preservation, passive privacy checks, collection recovery, and rendered Bash
  insertion. CI retains scoped package evidence without publishing binaries.
- Repository policy excludes installer scratch directories and retains source
  fixtures and public assets. Passive CI checks exercise invalid collections and
  missing bundle values with target-execution detection and scoped safe reports.
- Review fixes pin passive collection enumeration against symlink swaps, reject
  invalid directory/report layouts and noncanonical backup paths, validate driver
  schemas before recovery pairing, and enforce typed scan-state evidence.
  Bundle value errors distinguish missing payloads from disallowed spellings
  without echoing arguments or changing pending input.
- Explicit profile value styles distinguish separate, equals, joined, and
  attached-only values. Declared OpenSSH bundles retain exact-name precedence
  and child boundaries; static 7-Zip extraction subsets protect joined payloads.
- Browser clipping and wrapping account for wide and combining characters.
  An explicit escape-delay setting supports fragmented terminal keys while
  retaining the existing default; rendered tests cover the confirmed failures.
- Read-only collection consistency reports distinguish corruption, stale
  evidence, and uncertain locks. Explicit snapshot-bound review-backup recovery
  preserves original bytes, pins directories, and rechecks staged replacements.
- Passive diagnostics identify explicit driver activation and exact route-file
  provenance. Manual composition instructions document precedence, conflicts,
  and preservation of custom collections without changing activation defaults.
- Workflow and GNU baseline captures add 31 matrix routes. Compose run retains
  its service boundary; Kubernetes inherited arity protects omitted values.
  Parser corrections preserve required optional-prefix placeholders, exclude
  truncated numeric ranges, and invalidate old metadata with cache schema 10.
- Driver-report review redacts private configured help operands and manual
  aliases, retains valid static-only context explanations, and describes
  effective pytest and version-dependent Yarn help safely. Compression ranges
  remain excluded across alignment whitespace changes.
- Context review corrections validate executable tokens before diagnostics,
  protect attached parent values from replacement, and retain root-global literal
  operands. Passive diagnostics report invalid home expansion and actual shell
  locale requirements. Runtime and passive cache readers reject symlinks/special
  files and enforce actual read limits.
- Declared parent-option arity preserves leaf context for Compose file, project,
  and profile options without forwarding pending values to documentation probes.
- Passive `--doctor` and `--explain` JSON reports inspect configuration, context,
  provenance, and bounded cache state. Reason-coded errors omit rejected input
  values and arbitrary subprocess output.
- Module cache identity fingerprints fixed pip/pytest version responses under the
  selected interpreter before auto-mode cache reuse. Failed identity checks
  bypass caching; unchanged-version local edits require expiry or refresh.
- Third-party compatibility coverage includes all essential, next, and extended
  tiers: 162 command paths across 73 executable names, with loadable drivers,
  independent sentinel expectations, and captured help excerpts.
- Recognized sudo/env/command prefixes, selected-interpreter pip/pytest module
  help, literal ip keywords, concrete FFmpeg selectors, and repeated esptool
  address/file groups preserve buffer text and cursor offsets. Ambiguous lookup
  forms and incomplete groups fail closed without executing pending commands.
- Version guards distinguish Mike Farah yq, JavaScript Yarn, and current/legacy
  esptool syntax. Cache identity retains interpreter and executable context
  and invalidates entries predating Ansible's fixed UTF-8 probe locale.
- Live dependency checks corrected Go run's build-only output option, Podman's
  optional pull policy, and fzf's optional count aliases. Explicit nonnegative
  integer metadata supports separate fzf counts without consuming arbitrary text.
- Curated profiles and independent route fixtures cover Linux services, SSH,
  Python/Go/.NET tooling, networking, OpenSSL, JavaScript, Podman, PostgreSQL,
  terminal tools, Ansible, cloud CLIs, Git stash/worktree, and embedded tooling.
- Discovery recognizes aligned aliases, boolean negation shorthand, kubectl
  defaults, AWS typed values, jq two-value options, and partially optional
  placeholders. Fixed suffix-help routes support additional CLI conventions.
- Live compatibility reports record versions, tiers, argument-count checks, and
  exact insertion checks for every discovered flag. Known case selections retain
  their assertions; missing and unsupported commands remain explicit.
- GitHub release updater selects compatible archives, verifies sizes and SHA-256
  checksums, and preserves settings through the managed update workflow.
- Stable and prerelease channels, exact version selection, check-only operation,
  source-package selection, and deferred review are available through the CLI.
- Conflicts open the guided reviewer in a terminal, with retained verified source
  and resumable commands for deferred or interrupted work.
- Release selection, download failures, archive validation, concurrent updates,
  backups, and real-terminal review have dedicated offline tests.
- Additional routes cover GitHub PR viewing/creation, Cargo tests, Compose
  logs/exec, kubectl describe/logs, Helm upgrade, AWS S3 sync, and rclone sync.
- Discovery retains required values with optional suffixes and negative defaults;
  changed parser metadata invalidates older discovery caches.
- Terminal-size changes trigger a Readline redraw after browsing. Vi insertion
  maps to Bash's `vi-insert` map; reserved dispatch-key conflicts are rejected.
- Documentation and terminal demonstrations reflect the development tree.
  Source packages include the media generator and its optional requirements.
  Dependency updates cover pinned GitHub Actions and optional media tools.
- The README demonstration builds a multi-option rsync command and scrolls
  the twelve-option ls Display category. Capture checks verify visible states,
  valued insertions, cancellation, and pending commands without execution.

## Version 0.1.1 - Alpha

- Guided update-conflict merging accepts or rejects individual changed blocks
  directly in the terminal, with navigation, preview, and validation before queuing.
- Accepted merges use the existing backup, stale-input, ownership, and rollback
  safeguards. External-editor merging remains available.
- Linux release packages include a compiled convenience launcher, a self-extracting
  installer, complete runtime and source archives, build provenance, and SHA-256
  checksum files. Bash and Python remain runtime dependencies.

This alpha includes the Bash help browser, documentation discovery, command
drivers, manual import, bulk scanning, guided collection review, installation,
updates, and update-conflict review. Compatibility limits remain documented in
the [usage guide](docs/usage.md) and [release guide](docs/releases.md).
