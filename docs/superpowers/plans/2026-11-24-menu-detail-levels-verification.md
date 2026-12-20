# Rendered terminal verification

The R4 replay uses the runtime at `3127347` and a private Bash/tmux session. With `ffmpeg ` pending, press Alt-H, Right and Down four times to highlight `-b:v BITRATE`. Press Shift+D twice to compare the three levels. Escape restores the original command and cursor. These are actual terminal rows, including blank rows. [Side-by-side comparison](2026-11-24-menu-detail-levels-preview.png)

<a id="simple-80x24"></a>

## 80 × 24 · Simple

```text
Interactive help | ffmpeg                          Simple   Shift+D change view
Category 2/42 | Stream codecs

CATEGORIES ━━━━━━━━━━━━ │ OPTIONS * ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 5/10
                        │ -b:v/-b:a: bare N in bits/second (bps)
  Files and selection   │   -c:v CODEC             Choose the codec for video …
                        │
> Stream codecs         │   -c:a CODEC             Choose the codec for audio …
                        │
  Help and components   │   -c:v:0 CODEC           Choose the codec for the fi…
                        │
  Formats and mapping   │   -c:a:0 CODEC           Choose the codec for the fi…
                        │
  Seek & time           │ > -b:v BITRATE           Set video bitrate
                        │
  Rates & limits        │   -b:a BITRATE           Set audio bitrate
                        │
  Stream filters        │   -filter:v FILTERGRAPH  Filter video before encoding
                        │
  Frame timing          │   -filter:a FILTERGRAPH  Filter audio before encoding
                        │
  Audio and subtitles   │   -vn                    Exclude video from an input…
Unsaved · f save  F favourites
↑↓ move   enter insert   esc cancel   ←→ category   / search             ? keys
```

<a id="detailed-80x24"></a>

## 80 × 24 · Detailed

```text
Interactive help | ffmpeg                        Detailed   Shift+D change view
Category 2/42 | Stream codecs

CATEGORIES ━━━━━━━━━━━━ │ OPTIONS * ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 5/10
                        │ -b:v/-b:a: bare N in bits/second (bps)
  Files and selection   │   -c:a CODEC             Choose the codec for audio …
                        │
> Stream codecs         │   -c:v:0 CODEC           Choose the codec for the fi…
                        │
  Help and components   │   -c:a:0 CODEC           Choose the codec for the fi…
                        │
  Formats and mapping   │ > -b:v BITRATE           Set video bitrate
                        │
  Seek & time           │   -b:a BITRATE           Set audio bitrate
                        │
  Rates & limits        │   -filter:v FILTERGRAPH  Filter video before encoding
                        │
  Stream filters        │   -filter:a FILTERGRAPH  Filter audio before encoding
-b:v BITRATE ─────────────────────────────────────────────────────────────────
Use 2M for 2,000,000 bits/s.

Enter the number and suffix without /s.
Unsaved · f save  F favourites
↑↓ move   enter insert   esc cancel   ←→ category   / search             ? keys
```

<a id="expanded-80x24"></a>

## 80 × 24 · Expanded

```text
Interactive help | ffmpeg                        Expanded   Shift+D change view
Category 2/42 | Stream codecs

CATEGORIES ━━━━━━━━━━━━ │ OPTIONS * ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 5/10
                        │ -b:v/-b:a: bare N in bits/second (bps)
  Files and selection   │   -c:a:0 CODEC           Choose the codec for the fi…
                        │
> Stream codecs         │ > -b:v BITRATE           Set video bitrate
                        │
  Help and components   │   -b:a BITRATE           Set audio bitrate
-b:v BITRATE ──────────────────────────────────────────────────── Lines 1–11/37
Use 2M for 2,000,000 bits/s.
Input             Result (bps)
N                 N
  N: Numeric target bitrate in bits/second; encoder constraints apply
NK or Nk          N × 1,000
NM                N × 1,000,000
NG                N × 1,000,000,000
NKi               N × 1,024
NMi               N × 1,048,576
NGi               N × 1,073,741,824
NB                N × 8
Unsaved · f save  F favourites
↑↓ move   enter insert   esc cancel   Space next   ←→ category           ? keys
```

<a id="simple-60x16"></a>

## 60 × 16 · Simple

```text
Interactive help | ffmpeg      Simple   Shift+D change view
Category 2/42 | Stream codecs

CATEGORIES ━━━━━━ │ OPTIONS * ━━━━━━━━━━━━━━━━━━━━━━━━ 5/10
                  │ -b:v/-b:a: bare N in bits/second (bps)
  File selection  │   -c:v:0 CODEC     Choose the codec fo…
                  │
> Stream codecs   │   -c:a:0 CODEC     Choose the codec fo…
                  │
  Help & parts    │ > -b:v BITRATE     Set video bitrate
                  │
  Formats & maps  │   -b:a BITRATE     Set audio bitrate
                  │
  Seek & time     │   -filter:v FILT…  Filter video before…
Unsaved · f save  F favourites
↑↓ move   enter insert   esc cancel   ←→ category    ? keys
```

<a id="detailed-60x16"></a>

## 60 × 16 · Detailed

```text
Interactive help | ffmpeg    Detailed   Shift+D change view
Category 2/42 | Stream codecs

CATEGORIES ━━━━━━ │ OPTIONS * ━━━━━━━━━━━━━━━━━━━━━━━━ 5/10
                  │ -b:v/-b:a: bare N in bits/second (bps)
  File selection  │   -c:a:0 CODEC     Choose the codec fo…
                  │
> Stream codecs   │ > -b:v BITRATE     Set video bitrate
                  │
  Help & parts    │   -b:a BITRATE     Set audio bitrate
-b:v BITRATE ─────────────────────────────────────────────
Use 2M for 2,000,000 bits/s.

Enter the number and suffix without /s.
Unsaved · f save  F favourites
↑↓ move   enter insert   esc cancel   ←→ category    ? keys
```

<a id="expanded-60x16"></a>

## 60 × 16 · Expanded

```text
Interactive help | ffmpeg    Expanded   Shift+D change view
Category 2/42 | Stream codecs

CATEGORIES ━━━━━━ │ OPTIONS * ━━━━━━━━━━━━━━━━━━━━━━━━ 5/10
                  │ -b:v/-b:a: bare N in bits/second (bps)
  File selection  │ > -b:v BITRATE     Set video bitrate
                  │
> Stream codecs   │   -b:a BITRATE     Set audio bitrate
-b:v BITRATE ───────────────────────────────── Lines 1–5/43
Use 2M for 2,000,000 bits/s.
Input             Result (bps)
N                 N
  N: Numeric target bitrate in bits/second; encoder
  constraints apply
Unsaved · f save  F favourites
↑↓ move   enter insert   esc cancel   Space next     ? keys
```

## Category titles and controls

At 60 columns the unfiltered sidebar has 16 cells for each name. All 302 category
names in 76 bundled profiles fit, and their labels are unique within each profile.
The category header retains the original name. A custom 89-character category
was navigated in a real Bash session at both sizes. Its entire title was readable
in each level by scrolling when needed. The FFmpeg test also applied a `bps` filter,
cycled the level, cancelled, and checked the original command and cursor.

| Terminal | Simple options | Detailed options | Expanded options |
| --- | ---: | ---: | ---: |
| 80 × 24 | 9 | 7 | 3 |
| 60 × 16 | 5 | 3 | 2 |

Counts describe the captured FFmpeg selection. They change with selected content,
wrapping, and the space required by shared guidance.

## Color and performance checks

The measurements and regression results below belong to the original November 2026 review. The refreshed screens above use the R4 runtime.

In tmux, the same unselected ls flag produced ANSI cyan with a reported black
background and ANSI blue with a reported light background. The captured screens
above use the default monochrome fallback. Selection, focus, the category divider
and option gaps remain visible in monochrome. With representative xterm RGB
values, cyan on black had a 10.61:1 luminance contrast and blue on white had
9.40:1. Linear-RGB simulations of protanopia, deuteranopia and tritanopia kept
both pairs above 5.9:1. Actual terminal palettes can differ.

Three paired host runs used the pre-change working tree and the implemented
browser, with each renderer predicting its own PTY frames. Median FFmpeg opening
time was 508 ms before and 528 ms after. The small git menu measured 205 ms and
204 ms. The first FFmpeg search keystroke measured 1.6 ms and 2.9 ms.
Other test suites were running during these local measurements.

## Regression results

| Isolated target | Passed | Skipped |
| --- | ---: | ---: |
| Ubuntu 26.04.1, Python 3.14 | 1,887 | 1 |
| Ubuntu 24.04.5, Python 3.12 | 1,887 | 1 |
| Ubuntu 24.04.5, Python 3.10 | 1,887 | 1 |

Each target covered the same 1,888 distinct tests across four groups. The skip
covers Windows-only behavior on Linux. The previous release candidate failed the
source-inventory check, so the 15 package tests were rerun successfully with
fresh temporary builds on each target. The final spelled-out-unit search change
also passed 34 focused tests per target, including the native viewport checks.
