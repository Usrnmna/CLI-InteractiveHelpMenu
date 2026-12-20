# Terminal runtime and JSON reference files

[Development guide](development.md) · [Help profiles and drivers](profiles-and-drivers.md)

## 1. One Alt-H request

```mermaid
sequenceDiagram
    actor User
    participant Bash as Bash Readline or Zsh ZLE
    participant Python as Python helper
    participant TTY as Controlling terminal
    User->>Bash: Alt-H with a pending command
    Bash->>Python: Start main.py --bash or --zsh with --request-fd 3
    Bash->>Python: Pipe character cursor, NUL, UTF-8 line, NUL and EOF
    Python->>Python: Validate request and close fd 3
    Note over Bash,Python: Shell waits for the edit response
    Python->>Python: Load JSON and resolve command context
    Python->>TTY: Open /dev/tty for curses input and output
    User->>TTY: Navigate, search, accept, or cancel
    TTY->>Python: Deliver input
    Python->>Python: Restore standard input and output
    alt Option accepted
        Python-->>Bash: Send cursor and edited line as two NUL-delimited fields
        Bash->>Bash: Update editor buffer and cursor
    else Cancel or helper error
        Python-->>Bash: Close pipe without an edit
    end
    Bash-->>User: Resume editing the pending command
```

The interactive shell owns the pending line. The key binding starts a fresh Python process and a concurrent shell builtin
writer for one request. The widget drops `CLI_HELP_LINE` and `CLI_HELP_POINT`
in the launching subshell. The helper receives the pipe on descriptor 3 and
`/dev/null` on standard input. Zsh disables `MULTIOS` locally so it cannot
combine those inputs. No external encoder, request file or persistent reader
is needed. The widget keeps pending text out of the helper's arguments and
initial environment. The shell, interpreter and helper must still be trusted.

The wire format is `cursor\0line\0` followed by EOF. The cursor has 1–12
ASCII decimal digits, from zero to the number of decoded characters. The
line has at most 65,536 UTF-8 bytes and cannot contain CR, LF or NUL. The
two-second deadline covers reading the entire request, including EOF. The
helper closes the pipe before profile resolution or probes. A missing pipe,
non-pipe descriptor, malformed input, surplus data, timeout or simultaneous
legacy input rejects the request without retrying. The adapter leaves the
pending line and cursor alone on failure.

For compatibility with existing widgets and passive callers, direct `--bash`,
`--zsh` and `--explain` without `--request-fd` retain their existing environment
input. That input can be visible to processes with access to
the initial environment. Use the updated widget and matching helper together.
[Passive pipe example](diagnostics.md#explain-a-command-context)

Curses draws and reads keys through the controlling terminal while the helper
reserves its original stdout for `cursor\0line\0`. Inside Bash's process
substitution, the widget appends a private success or failure field after the
helper exits. A missing final NUL merges the status with the line, so the
widget rejects the incomplete reply. The helper's
two-field protocol is unchanged. Readline receives an edit only on success
with exactly two terminated fields, a nonempty line without CR or LF and a
decimal cursor of one to twelve digits within the line's character length.
The widget checks the complete reply before changing either variable.
Empty output cancels silently. [Readline regressions](../tests/test_bash_pty.py)

Zsh uses `BUFFER` and `CURSOR` with multibyte input. On success the widget
appends a private `ok\0` inside command substitution. This prevents Zsh from
stripping surplus trailing newlines before validation. The marker alone means
cancel. An edit requires exactly two terminated fields followed by the marker
and no further bytes. The [widget](../zsh/interactive-help.zsh) checks character
bounds before assigning either variable and asking ZLE to redisplay. It never evaluates
the response. Neither adapter accepts the line. A subsequent Enter at the shell
prompt can execute it. Bash checks the terminal size before and after
the helper and requests a Readline redraw if it changed. The optional native
`cli-help` command uses `execvp` to replace its own process with Python for
runtime modes. The Alt-H binding invokes Python directly.
[Bash adapter](../bash/interactive-help.bash#L13) · [Zsh widget](../zsh/interactive-help.zsh) · [Python entry point](../cli_help/main.py) · [Native launcher](../native/cli_help.c#L14)


The curses browser presents the same selected option and filter in both layouts. At 60–79 columns an opt-in narrow view gives Categories, Options and Details their own screens. The path and counter come from the current screen and filtered rows. The search editor uses the same row as in split view. The keyboard guide wraps full command and category names without changing the list or reading area.

The shared renderer pages overflowing Details and anchors reflow to the text being read. Backing out to Options preserves the reading position for an immediate return. Only the Details screen handles narrow reading keys. The highlighted summary scrolls only after a two-second hold when clipped. Both layouts retain the same shell insertion and cancellation boundary. [Controls](usage.md#browser-controls) · [Resize evidence](terminal-resize-review.md#u3-narrow-navigation-comparison)

[Personal favourites](usage.md#personal-favourites) use a separate [user store](../cli_help/favourites.py).
An interactive menu with favourite bindings reads bounded JSON once on open.
The list refreshes the snapshot and maps exact spellings to current rows.
Previews and passive diagnostics skip this data. A save or removal takes a
nonblocking directory lock and rereads the file. It writes atomically only
when the requested membership differs, preserving changes from other shells.
A failed read disables edits until a successful refresh. Cancelling a pending
shell edit leaves explicit saves intact. Favourite moves preview a copy of
one command's rows in memory. Confirmation locks and rereads once, compares
that command's entire ordered snapshot, then replaces the file only for a
changed, current placement. Other commands keep their slots. A conflicting
snapshot refreshes the panel without writing. No lock spans user input.

The [privacy commands](usage.md#inspect-or-clear-saved-options) run before
profile loading. Status uses policy and configuration alone. Inspection reads
one validated store. Exact erasure uses its existing lock and replacement
rules, unlinking the file when the last entry goes. Explicit clear-all checks
ownership, mode, type and links and can unlink a corrupt file without parsing.

[Recent options](usage.md#recent-options) reuse the private file checks and
the filterable list UI. The state file is independent of the favourites
file. The entry point checks opt-in and the resolved profile's bundled
origin. Opening a list resolves current rows by exact spelling. A jump
returns to ordinary review and insertion. The browser keeps each list's
filter and selection separate from the underlying menu.

The [main filter](usage.md#narrow-a-search) evaluates a fixed phrase first
within each needed category. The editable phrase is tested against those
survivors afresh on each edit. This preserves unit matches that appear only
on adding a character. Scope and both phrases identify the cached exact jump.
Names-only checks use the spelling directly. All-fields list searches reuse
the browser's prepared text through the spelling map and fall back to spelling
for stale records. No persistent index or all-category live total is built.

The browser and both lists share `filter_prompt`. It budgets terminal cells
for the scope, editing cue and active suffix without modifying the query.
Matching-category navigation calls `Browser.options` in the requested
direction and stops at the first nonempty group. Only a successful move
resets the row and reading position. An unsuccessful move shows a notice.

Each draw computes the selected category's rows once. The visible count
uses those rows and the action bar receives the focused option from the
same draw. Other visible counts are evaluated on demand. No result list
survives into the next draw. See the [matching costs](menu-cost-measurements.md#p5-filtered-rows-within-a-frame).

The bundled Git log menu resolves [mailmap counterparts](git-log-manual-inventory.md#mailmap-order)
from reviewed spellings and the existing option context on either side of
the cursor. Unknown arguments and protected tokens suppress order-specific
hints. Following a link changes the selection only. It performs no Git
invocation, records no usage and leaves batch eligibility unchanged.

The [list controls and guide](usage.md#filter-either-list) use the filtered
selection and current spelling map to distinguish empty, stale and live rows.
The recent list offers a save hint only when the existing favourites snapshot
shows an unsaved live row and a toggle binding exists. Drawing and opening
help perform no storage operations. Guidance uses the divider above the
footer, preserving the page size of terminal height minus five rows.

Only after validating and flushing the two-field response does the helper
attempt to record a single option. A reviewed Git value records the row
name only. Marks are excluded. The helper cannot confirm shell application
or execution. A storage error after emission leaves the helper's success
status intact. The [Git relationship check](../cli_help/git_choices.py) uses
the active line's parsed switches independently of either file.

## 2. Which reference files are read

```mermaid
flowchart TD
    P["Read and validate all bundled and custom profile JSON"] --> C["Resolve command path and editable context"]
    D["Build Git, Docker and APT routes and overlay configured driver JSON"] --> C
    K["Merge browser defaults with optional keybinding JSON"] --> C
    C --> S{"Exact static profile?"}
    S -->|"Ordinary static match"| B["Use static profile"]
    S -->|"Guarded match or no match"| F["Resolve discovery route and check identity when required"]
    F -->|"Bash builtin in auto"| T["Read the fixed Bash help topic"]
    T -->|"Selectable rows"| A
    T -->|"Usage only"| X
    F -->|"Bash builtin in man"| X
    F -->|"Discovery disabled or request rejected"| X["Return diagnostic without a buffer edit"]
    F --> H{"Fresh valid discovery cache?"}
    H -->|Hit| M["Discovery result available"]
    H -->|"Miss or bypass"| Q["Run allowed help or man requests in sequence"]
    Q -->|"Parse, merge, and cache when eligible"| M
    Q -->|"Eligible Ubuntu root with missing declarations or an exact reviewed manual"| U["Read edition shard and match provider"]
    U -->|"Selectable declarations"| A
    U -->|"Usage or provider mismatch"| X
    M -->|"Guarded match"| G["Use static profile"]
    M -->|"No static match"| A["Use discovered profile"]
```

| Data | How the helper accesses it |
| --- | --- |
| `profiles/*.json` and optional `CLI_HELP_PROFILES/*.json` | Reads UTF-8 files in sorted order, validates every profile and retains the effective collection in memory. Custom files replace bundled entries by exact `command` tuple. Duplicate tuples in one directory fail validation. |
| Optional `CLI_HELP_DRIVERS/*.json` | Reads and validates the configured directory and overlays routes by executable and subcommand. Drivers supply fixed documentation requests and argument-boundary rules. The shipped `config/drivers.example/` collection requires activation. |
| Optional `CLI_HELP_CONFIG` | Reads one JSON file and merges its key bindings with the defaults in `ui.py`. |
| `config/ubuntu-reference/{noble,resolute}/*.jsonl` | For an eligible external root, reads the shard for its edition and initial. The lookup checks the installed path, target and provider evidence. An exact manual override also requires its reviewed fingerprint. [Reference lookup](../cli_help/ubuntu_reference.py) |
| Discovery cache | Looks up one JSON file by the hash of the resolved command, route, executable identity and discovery settings. It validates the stored identity, age and profile. Successful discovery can write a cache file using atomic replacement. |

The interactive helper validates the complete profile collection, drivers,
[discovery settings](../cli_help/discovery_settings.py) and keybindings on
startup. It imports the probe and help parsers when the resolver first needs
discovery. Explicit `--discover` requests load them directly.

Static profiles supply the displayed menu. A profile with an identity guard,
such as `yq eval`, requires successful discovery first and then displays its
curated rows. For an unprofiled command, fresh cache hits reuse parsed help.
The helper checks the remaining argument boundaries before opening the browser.
The default lifetime is 24 hours, and each entry is limited to 2 MiB. A cache
entry lives under `$XDG_CACHE_HOME/cli-interactive-help`, with `~/.cache` as the
default XDG cache root. `CLI_HELP_CACHE_DIR` overrides the location.
`CLI_HELP_CACHE_TTL=0` disables discovery caching. A cache hit still incurs
the initial profile load. Guarded-tool checks and auto-mode Python module
fingerprints can run before cache lookup. Replacing an
executable usually changes the cache key. The key tracks the `man` executable
and `MANPATH`, so a manual page edited in place may need expiry or an explicit
`--discover ... --refresh`. Discovery subprocesses receive fixed documentation
arguments without the pending line's operands or option values.
[Profile loader](../cli_help/core.py#L175) · [Context resolver](../cli_help/core.py#L248) · [Driver loader](../cli_help/drivers.py#L115) · [Discovery and cache](../cli_help/discovery.py#L1564)

## 3. Work while the menu is open

```mermaid
flowchart TD
    P["Prepare display and search text for every option in the selected profile"] --> R["Check terminal size, draw visible rows and details"]
    R --> W["Wait up to 150 ms for input"]
    W -->|"Timeout, same geometry"| W
    W -->|"Resize"| R
    W -->|"Guide key"| G["Show shortcuts for this screen"]
    G -->|"Page or resize"| G
    G -->|"Close guide"| R
    G -->|"Ctrl-C"| E
    W -->|"Navigation, search or level key"| U["Update selection, focus, filter, detail level or scroll"]
    U --> R
    W -->|"Choose value or review marks"| V["Preview exact insertion"]
    V -->|"Back"| R
    V -->|"Apply or cancel"| E
    W -->|"Accept or cancel"| E["Return selection or close"]
```

The [Git controls](usage.md#git-option-controls) use the active command path
and bundled ownership recorded by [the loader](../cli_help/core.py). A custom
override removes that path from eligibility. For the two supported paths,
[git_choices.py](../cli_help/git_choices.py) reads declared switch spellings
on either side of the replacement span, skips operands and stops at `--`.
The derived state retains no operand text. Relationship hints are display-only
and leave the search index unchanged.

Marks belong to one browser. The chooser and review pause summary scrolling.
Both the preview and `insert_option` check the proposal against the resolved
profile and the reviewed literals. A completed value or batch shares the
single-option separator and character-cursor logic. Custom layout prefixes
stay attached. Before discovery, `find_context` rejects an active `--` with a
later word. For a bare option followed by a possible required value, it records
the required count in `Context.protected_arity`. [Final insertion](../cli_help/core.py#L506)
checks this count and the selected spelling for direct edits, favourite jumps
and reviewed actions. Errors return no partial edit. The two-field shell reply,
profile and driver formats, review and collection round trips are unchanged.

The browser prepares display, detail and search text for every row of the
selected profile before drawing. A row's cleaned summary supplies both the
list and the combined description. Search retains original prose and evidence.
The first relevant unit query also checks operational prose for aliases and
keeps them on that row until the browser closes. Lines without `://` skip
URL cleanup after metadata and delegated grammar handling. This keeps
filtered counts and results available without deferring whole rows to the
first keystroke. [P1 measurements](menu-cost-measurements.md#p1-opening-and-unit-search)

Each new browser starts in Simple. Changing the level retains the filter and selected option while
reallocating space between the list and its explanation. The browser redraws the visible
window and recomputes filter matches and detail wrapping in the draw path.
The timeout lets it detect resizes when Bash process substitution prevents
delivery of the resize signal. A timeout at the same terminal size reuses the visible frame and its page capacity. The browser runs on the helper's main thread. When the helper exits,
its profile objects and formatted text are released, and the discovery cache
can survive on disk for the next request.

Opening and [exact jumps](usage.md#jump-to-an-exact-result) share the same
literal and trailing-equals comparison. Opening also checks prefix and
first-result fallbacks. For an applied filter, [the browser](../cli_help/ui.py)
checks each category's spellings first. Only a category containing a literal
candidate needs filtered positions for the jump. Earlier prose and unit
matches still count towards that position. The browser caches the result,
including a missing destination, until a phrase or the scope changes. Typing
never triggers this lookup. [P4 measurements](menu-cost-measurements.md#p4-applying-unit-filters)

Filtering and the selected row's explanation share `OptionText.matches_unit`.
[Unit matching](../cli_help/menu_units.py) checks for a required word or
rate symbol before running each pattern against the original prose.
The patterns still enforce word boundaries, phrase order and symbol case.
Only the selected result needs `match_reason`. It checks the declaration,
unit aliases, prose and source evidence, including phrases spanning fields in
the original search string. It never adds evidence to the visible text.
Both layouts use the existing divider for the reason. After clipping and
wrapping, `emphasize_matches` maps case-folded offsets back to terminal cells
and changes their attributes with `chgat`. A scrolling summary repeats this
step on its current slice. Neither step issues a discovery request or edits
the selected option.

The [keyboard reference](usage.md#keyboard-reference) uses the effective
`load_keys` mapping. The input loop keeps a separate guide page index,
pauses summary motion and routes input to the guide until it closes.
Search editing retains priority for printable text and fixed editing keys.
Resizes reflow the guide without moving the underlying selection or Details
anchor. Closing resumes the summary timer and redraws the saved browser or
search at the current dimensions.

[Browser and input loop](../cli_help/ui.py) · [Option presentation](../cli_help/presentation.py) · [Unit aliases](../cli_help/menu_units.py)

## Adding support

| Addition | Extension point |
| --- | --- |
| Command or subcommand | Use a profile keyed by the exact command path for curated entries. Use a driver route for fixed help requests or command-specific option arity. A conventional root `--help` can use generic discovery. Validate with `--check` and verify insertion, search and Details in a PTY. |
| Command version or variant | Use version-matched help or manual evidence. Record version-specific applicability in the profile when the syntax can be represented safely. The static-profile key has no general version or OS selector. Incompatible variants under the same name may require an explicit identity guard and fixed probe, as with Mike Farah `yq` v4. Verify both the intended variant and one that must be rejected. |
| Utility on another Linux distribution | Reuse profile and driver formats. Compare installed help, manual output and option spelling. Test the terminal path on that distribution before claiming support. |
| New operating system or shell | The runtime target is Linux, including Bash under WSL. Evaluate terminal and cursor handling, Bash/Readline integration, discovery process groups and manual renderer flags, plus installation and packaging. The Linux native launcher depends on `/proc/self/exe`. Treat platform support as a separate compatibility effort. |

[Profile and driver authoring](profiles-and-drivers.md) · [Compatibility evidence](compatibility.md) · [Installation requirements](installation.md)

## Local performance baseline

On November 23, 2026, local tests on Ubuntu 26.04.1, Bash 5.3 and Python 3.14
used 12 launches per case with a 100 × 24 PTY, warm filesystem reads, bundled
profiles and built-in drivers.
Latency runs from sending Alt-H to receipt of the first menu title. RSS is the
Python helper's resident memory sampled at first display. Discovery uses the
repository's small synthetic help and manual fixtures, so its timings are
specific to that fixture.

| Request | Median latency | Observed range | Median RSS |
| --- | ---: | ---: | ---: |
| Static `rsync --ar` | 190 ms | 187–197 ms | 40.4 MiB |
| Static `ffmpeg` with no filter | 684 ms | 677–710 ms | 46.1 MiB |
| Fixture discovery, cache miss | 194 ms | 192–198 ms | 40.3 MiB |
| Fixture discovery, cache hit | 153 ms | 150–159 ms | 40.2 MiB |

The checkout had 76 bundled profile files totaling 6.25 MB. A separate
12-run CPU probe measured 76 ms median to load and validate them all, under
1 ms for either static context lookup, and 37 ms for the `rsync` browser
constructor versus 526 ms for `ffmpeg` with its 1,759 rows. Every sampled helper
had one thread. In one idle `ffmpeg` window, the helper registered 20 voluntary
context switches and one 10 ms CPU accounting tick over 3.05 seconds.
These observations establish a local baseline. They leave terminal redraw
latency during rapid interaction, cold filesystem startup and other platforms
unmeasured. [PTY harness](../tests/test_bash_pty.py#L21) · [Discovery fixtures](../tests/test_discovery.py)

## Optimization candidates

The redraw loop checks geometry on each timeout and redraws after input or a resize. The loader validates every bundled and custom profile. It checks a whole printable field in one call and examines individual characters when it needs to distinguish allowed tabs and newlines from other controls. Ordinary discovery
cache hits made zero probes in the measured fixture. The guarded yq route
retained its required identity probe. Worker pools and a general prose cache
remain deferred. P1 reuses a cleaned summary only within its own row. The
[P3 trial](menu-cost-measurements.md#p3-ffmpeg-paragraph-cleanup) leaves the
runtime's final cleanup of joined paragraphs in place.
[Measurements and decisions](menu-cost-measurements.md#decisions) · [Prose cache experiment](serial-prose-reuse-experiment.md)

For future comparisons, record first display, key-to-redraw latency, idle CPU,
peak memory and probe counts on equivalent inputs. Exercise small and large
menus, ordinary and guarded discovery, resize, cancellation, insertion and
search. [Terminal tests](../tests/test_terminal_screen.py) · [Discovery tests](../tests/test_discovery.py)
