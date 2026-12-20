# Changelog

## Version 0.7.0 - Alpha

**Local release candidate.** Changes since the published [v0.6.0-alpha](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/releases/tag/v0.6.0-alpha) (`7b2b9c5`). [Release notes](docs/release-notes-v0.7.0-alpha.md) · [Package verification](docs/release-candidate.md#v070-alpha-local-candidate)

### Shell integration and editing

- Use Alt-H in [Linux Zsh 5.9+](docs/installation.md#linux-zsh) with ZLE Emacs or Vi insertion mode. Install with `bash install.sh --shell zsh`. Bash remains the default. Shared prompts and quoting advice apply to both shells.
- Bash and Zsh send the pending line and character offset through a [bounded pipe](docs/runtime-architecture.md#1-one-alt-h-request). A failed helper, truncated reply, surplus bytes or invalid offset leaves the original edit intact. Update the helper and widget together, then restart the shell.
- [Midline edits](docs/usage.md#editing-before-existing-arguments) preserve `--` before another word and protect known required arguments. Reopening the same flag keeps its separate value, including when the menu shows a trailing `=`.

### Finding options

- Alt-H [highlights an exact spelling](docs/usage.md#which-option-opens-highlighted) before a trailing-equals form or prefix. Other matches keep their order. After applying a filter, `e` jumps to an exact result without inserting it.
- [Match explanations](docs/usage.md#why-an-option-matched) identify flags, descriptions, unit aliases and hidden evidence. Visible matches are underlined even without color. Use `s` to switch scope and `&` to [narrow with a second phrase](docs/usage.md#narrow-a-search). Long filters keep the edited end visible while matching the complete text.
- In filtered Options, `n` and Shift+N [jump between categories with results](docs/usage.md#move-between-matching-categories), stopping at either end. Escape during search restores the prior filter, selection, focus and reading position, including after resize.
- Press `?` or F1 for a [keyboard reference](docs/usage.md#keyboard-reference) that follows the current screen and custom keys. During search use F1. The [optional narrow view](docs/usage.md#narrow-menu-preview) keeps the path and position visible, shows full titles in help and remembers the Details page when returning from Options.
- Short [AWS help captures](docs/discovery-and-safety.md#aws-help-excerpts) keep trailing examples and output out of descriptions and searches. Older discovery caches rebuild on the next lookup.

### Saved options and privacy

- Press `f` to save or remove a [favourite](docs/usage.md#personal-favourites) and Shift+F to revisit it in either shell. The browser shows the current state and intended action. Concurrent changes cannot reverse that action. Preview a new order and confirm once to save it.
- [Recent options](docs/usage.md#recent-options) are off by default. Enable them to revisit eligible bundled selections with Shift+R. Both lists support filtering by spelling or by all fields, including units. Missing spellings can be removed.
- Separate local plaintext files hold command and option identities. [Privacy controls](docs/usage.md#inspect-or-clear-saved-options) report the policy without reading the lists and allow inspection or clearing of one list at a time.

### Reviewing Git edits

- In the bundled `git worktree list` and `git log` menus, `r` jumps to a [related option](docs/usage.md#git-option-controls). Details explains selected prerequisites, conflicts and overrides, including opposite mailmap spellings when argument boundaries are clear.
- In `git log`, `v` previews `--pretty` layouts and `--color` modes. The chooser flags later color overrides. Mark supported switches with `x`, review their order with Shift+X and confirm with Enter.

### Diagnostics, performance and maintenance

- Add `--format text` to `--doctor`, `--explain` and `--check-collection` for [readable diagnostics](docs/diagnostics.md#readable-reports). JSON remains the default. [Preview collection overrides and backups](docs/collection-recovery.md#preview-collection-precedence) without activation or writes.
- Large menus [reuse formatted text](docs/menu-cost-measurements.md#p1-opening-and-unit-search). Static menus defer discovery imports. Exact jumps skip unrelated prose for unit searches and handle Unicode unit spellings. The category count and action bar [reuse filtered rows for one redraw](docs/menu-cost-measurements.md#p5-filtered-rows-within-a-frame).
- The [release builder](docs/releases.md#build-from-source) excludes private option files, temporary writes, raw terminal recordings and local test directories. Archive executable modes follow the shell entry points and two directly invoked benchmark helpers. A [Git comparison](docs/release-candidate.md#compare-the-release-source-with-git) checks packaged paths, bytes and modes.
- [Offline audits](docs/development.md#exact-package-inputs) record comparable inputs, verify candidate and historical packages, and require installed Bash and Zsh checks. Focused selection covers fzf. [Fixed-size terminal tests](docs/test-selection-plan.md#fixed-size-filter-checks) check the applied filter, selected option and Details together. Hosted package checks now compare the build to Git and exercise installed Zsh. The [documentation check](docs/development.md#continuous-integration) retries temporary HTTP 503 errors on Ubuntu manual and package pages once. It can verify GitHub source revisions and cited lines after repeated source page failures. The [terminal gallery](docs/assets/README.md) shows the current controls.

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
