# Three levels of option help

**Status** — The [reviewed mockups](2026-11-24-menu-detail-levels-preview.md) were approved for implementation. The browser now provides all three levels, compact category labels and a recoverable full title. [Actual terminal frames at both sizes](2026-11-24-menu-detail-levels-verification.md) record the implemented layout. See the [project history](../../completed-development.md) for related work.

**Goal** — Make it easy to scan a menu, distinguish adjacent options, and read as much guidance as the current choice needs.

**Implementation scope** — The existing Python curses browser serves bundled profiles, discovered help, custom profiles, and authoring previews. Keep the work in its existing presentation, rendering, and keybinding paths. The request covers how option information appears. Profiles, discovery, shell insertion, and release packaging have separate responsibilities.

## Reading an option

The [six full-screen mockups](2026-11-24-menu-detail-levels-preview.md) show the same FFmpeg selection in all three modes at 80×24 and 60×16. They illustrate proposed spacing, unit labels, and viewport behavior for human review.

| Level | What the user sees | Example for FFmpeg `-b:v BITRATE` |
| --- | --- | --- |
| **Simple** · proposed default | One short summary per option. Show the distinguishing action first. Reserve space for an existing review or uncertainty notice where applicable. | Set the target video bitrate. |
| **Detailed** | The list stays scannable. The selected option gets about two or three lines covering its purpose and the most useful input rule, constraint, or example. | Set the target video bitrate. Enter a value such as `2M` for 2,000,000 bps. Rate control depends on the encoder. |
| **Expanded** | The selected option gets the full scrollable usage explanation. Include the complete spelling, operand syntax, documented forms, defaults, exceptions, applicable versions, and examples wherever available. Show command-wide guidance once in its own labeled section when relevant. | Retain the Detailed guidance and explain decimal prefixes, the binary `i` suffix, and how a final `B` multiplies the rate by eight. Show the documented input forms and their qualifications. |

Line counts refer to ordinary terminal widths. A long flag, a narrow terminal, or a material warning can require another physical line. Keep the list summary visible in every mode. In Simple, allocate zero detail-body rows when the selected entry already shows its complete summary and declaration. Reclaim the unused detail footer/progress row as well. Reserve only the rows needed to recover clipped text or convey an essential warning. Give every remaining content row to the list, including when the user returns from Expanded. A short option can have the same explanation at all levels without repeating that sentence twice on screen.

**Source URLs have no place in any of the three views.** This applies to the list, shared notes, selected details, and authoring preview, including scrolled Expanded content. Omit citation labels, reference locators, and audit history too. Keep a limitation such as “the default varies by version” wherever it affects use. A URL operand or a URL scheme documented as command syntax is distinct from a citation. Maintain the existing profile evidence and search behavior independently of terminal formatting.

### Shared facts and spacing

A two-option excerpt illustrates the proposed spacing. The shared statement identifies exactly which inputs it describes.

```text
OPTIONS · Simple        D change detail
Bare bitrates use bps (bits/second)

> -b:v BITRATE    Set the target video bitrate.

  -b:a BITRATE    Set the target audio bitrate.
```

This excerpt uses the `-b:` filter in FFmpeg’s **Stream codecs** category. The heading fits the existing 39-cell option budget at 60 columns. Clear the filter and the category also contains codecs and filters. Use local unit labels in a mixed list unless the note explicitly names the subset and stays visible with it. A buffer size in bits cannot share a bit-rate heading.

A second kind of repetition occurs **inside a single option**. Today, FFmpeg's `-b:v` repeats “bits/second” across its suffix forms, even as the only search result. In Expanded, put the result unit in one heading and align the accepted literal inputs with their conversions. The excerpt below illustrates four forms. The full view retains every documented form, scope, range, and encoder constraint.

```text
-b:v BITRATE    Set the target video bitrate

Input for N      Rate in bps (bits/second)
N                N
Nk or NK         N × 1,000
NKi              N × 1,024
NB               N × 8
```

### Unit examples from the bundled menus

A planning inventory examined 6,487 option rows across 76 bundled profiles, following shared value definitions and component forms. The examples below pair existing guidance with proposed display and search vocabulary. Compact labels describe meanings. Each command still accepts exactly its documented input spellings.

| Menu and current guidance | Proposed presentation | Distinction to verify |
| --- | --- | --- |
| [rsync bandwidth](../../../profiles/rsync.json#L2855) repeats “1024 bytes/second” for a bare rate and binary suffixes | Use `KiB/s` for the bare rate. Group the other forms under a byte-rate heading, with `B/s`, `kB/s`, or `KiB/s` where appropriate. | Decimal `KB` and binary `K` are distinct rsync inputs. A byte-rate operand does not gain a bit-rate search alias. |
| [GNU ls display blocks](../../../profiles/ls.json#L1082) gives 1,024 and 1,000 bytes per unit across multiple spellings | Show the literal suffixes beside compact meanings such as `KiB`, `kB`, `MiB`, and `MB`. | Keep accepted casing, per-form bounds, and implementation-specific variants. |
| [Go test timeouts](../../../profiles/go-test.json#L56) repeats decimal fractions of a second and the same timeout rule across forms | Group units as `ns`, `µs`, `ms`, `s`, `min`, and `h`. State the shared rule once. [OpenSSL certificate validity](../../../profiles/openssl-x509.json#L1742) can show “days” directly in place of “86400 seconds” for each day. | Go accepts `m` for minutes and several microsecond spellings. Retain its bare-zero exception. OpenSSL takes a count of days. |
| [esptool flash clocks](../../../profiles/esptool-write-flash.json#L47) repeats both “20000000 hertz” and “20 MHz” for the same choice | Use a “Clock (MHz)” column and retain literal tokens such as `20m` and `40m`. | Preserve chip-specific choices and the separate meaning of `keep`. A search for MHz does not imply that `20MHz` is accepted input. |
| [FFmpeg video rate](../../../profiles/ffmpeg.json#L6261) and [audio sample rate](../../../profiles/ffmpeg.json#L8059) both use hertz | Show `fps` for frames per second and `Hz` for audio sample rate. Keep rational video rates such as `30000/1001`. | The subject determines whether `fps` applies. A frequency dimension alone is insufficient. |
| [fzf height](../../../profiles/fzf.json#L315) repeats terminal rows and “0.01 of terminal height.” [7-Zip memory](../../../profiles/7z-x.json#L1541) also uses percentages. | Group fzf’s forms under “rows” and “% of terminal height.” Label the 7-Zip percentage as “% of available decoder RAM.” | Keep the percentage basis and the effects of fzf’s negative and adaptive forms. |
| [Podman device bandwidth](../../../profiles/podman-run.json#L4524) and [device I/O rate](../../../profiles/podman-run.json#L4855) both use `PATH:RATE` | Label the rate component `B/s` or `IOPS` (I/O operations per second). | The literal flag `--device-read-bps` still matches a text search for `bps`. Its operand is a **byte** rate. The device path cannot inherit either unit. |
| [OpenSSH scp bandwidth](../../../profiles/scp.json#L735) repeats “1024 bits/second.” [ss connection info](../../../profiles/ss.json#L455) mentions bit rates only in prose. | Show “1 unit = 1,024 bps” for scp. Let `bps` find the ss options explaining output rates. | scp takes an integer without a suffix. ss describes reported output, so the search match must not create an operand hint. |
| [FFmpeg display rotation](../../../profiles/ffmpeg.json#L6913) repeats “degrees.” [PlatformIO monitor](../../../profiles/pio-device-monitor.json#L41) repeats “baud.” | Use `°` with the rotation direction. State “baud” once for the serial signalling rate. | Retain counterclockwise direction. Baud alone does not establish bits per second. |

### Search behavior

- Preserve the existing case-insensitive substring search over flags, original descriptions, and evidence, including queries spanning fields. Add unit aliases as an independent match on the same option. Return each match once in profile order. A change of level, filter, or selected row must not change an option's aliases.
- Make `bps`, `bits/s`, `bit/s`, and “bits per second” find documented bit rates. Cover scaled bit rates, individual forms, composite components, command-wide positional guidance where applicable, and explicit input **or output** units in prose-only help. Resolve shared definitions. Membership belongs to each documented option and scope, independent of whether the unit is visible, grouped, or abbreviated. Recognize explicit unit expressions in operational prose without inferring units from a flag, an arbitrary substring, or a reference URL.
- The original design for other surveyed units was to index the displayed abbreviation and its unambiguous expanded name per applicable form. Match unit symbols as complete aliases, preserving meaningful case and scale, including `b/s` versus `B/s` and `MB` versus `MiB`. Keep original literal-text matches. When variants disagree, allow discovery of each documented active alternative with its qualification. Exclude inactive declarations from semantic aliases and suppress shared headings for unresolved conflicts.

**Original controls and layout specification**

- Open each browser in Simple. Press `D` to cycle Simple → Detailed → Expanded → Simple for the current session. Show the active level and actual configured key. Switching retains the filter, focus, category, and selected option, and starts the new explanation at the top. In the search editor, the same printable key enters a search character.
- Use one blank terminal row between visible option entries when space permits and retain the aligned declaration/summary columns. Terminal cells are the layout unit. Keep categories independently scrollable. At the existing 60-column × 16-row minimum, use the compact layout if the spacer would prevent two options from fitting when two exist. Retain the marker and horizontal gutter in compact mode.
- Keep color optional. The design proposed a bold heading and one cyan accent for option names on a suitable theme. Use the terminal’s normal foreground for prose. Selection keeps the `>` marker and reverse video, and focus keeps the `*` marker. Match roles by label, position, and emphasis in monochrome. See the [terminal verification record](2026-11-24-menu-detail-levels-verification.md) for the color checks.

## Implementation record

| Phase | Delivered result |
| --- | --- |
| P0 | The six mockups were reviewed before implementation. |
| P1 | Simple, Detailed and Expanded use the same selected option. Expanded retains operational examples and target-specific values. Terminal views suppress citation URLs. |
| P2 | The configurable `cycle_detail` action defaults to `D` and works in the browser and authoring preview. |
| P3 | A shared note identifies options with the same verified bare unit. Expanded preserves literal suffixes. Search indexes active definitions, components, positional values and explicit units in prose. |
| P4 | Simple reclaims detail space. Compact category names fit the minimum sidebar across the bundled profiles. Original titles appear above the menu and oversized titles can be read in the scrollable pane. |
| P5 | The [terminal verification record](2026-11-24-menu-detail-levels-verification.md) contains the six real screens, viewport counts, color checks and paired timings. The [controls guide](../../usage.md#browser-controls) describes operation. |

## Review record

The design approval preceded implementation. The later terminal checks record what the implemented browser displayed.

| Reviewer | Phase and example | Decision or requested edit | Evidence or follow-up |
| --- | --- | --- | --- |
| User decisions | P3, P4 | Reclaim unused Simple detail rows. Make `bps` searchable wherever it applies. | Incorporated in the layout, unit vocabulary, search contract, and acceptance checks. |
| AI agent | P0–P5 · coverage and feasibility | Original findings incorporated into this revision. | [Review of the earlier draft](2026-11-24-menu-detail-levels-review.md) |
| User | P0 · revised mockups at 80×24 and 60×16 | “The mockups look good. Go ahead and implement the three detail levels, spacing, and searchable unit labels in the updated plan, then verify the menus at both 80×24 and 60×16.” | [Reviewed mockups](2026-11-24-menu-detail-levels-preview.md) |

The [implementation record](#implementation-record) lists the delivered changes. The terminal captures below show the same FFmpeg option selected through the Bash shortcut. A subsequent unpacked local build reproduced all six frames. Final human sign-off on the rendered screens is unrecorded.

| Captured terminal | Simple | Detailed | Expanded |
| --- | --- | --- | --- |
| 80×24 | [9 options](2026-11-24-menu-detail-levels-verification.md#simple-80x24) | [7 options](2026-11-24-menu-detail-levels-verification.md#detailed-80x24) | [3 options](2026-11-24-menu-detail-levels-verification.md#expanded-80x24) |
| 60×16 | [5 options](2026-11-24-menu-detail-levels-verification.md#simple-60x16) | [3 options](2026-11-24-menu-detail-levels-verification.md#detailed-60x16) | [2 options](2026-11-24-menu-detail-levels-verification.md#expanded-60x16) |
