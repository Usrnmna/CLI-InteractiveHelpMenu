# Option detail levels at two terminal sizes

The original design review compared the same FFmpeg selection at two widths. The [six current Bash captures](2026-11-24-menu-detail-levels-preview.png) and [accessible terminal text](2026-11-24-menu-detail-levels-verification.md) show the implemented browser in R4. All six use Stream codecs, no filter and `-b:v BITRATE` at 5/10. [Implementation plan](2026-11-24-menu-detail-levels.md)

| Terminal | Simple · options visible | Detailed · options visible | Expanded · options visible |
| --- | ---: | ---: | ---: |
| 80×24 | 9 | 7 | 3 |
| 60×16 | 5 | 3 | 2 |

Counts refer to selectable rows in the right pane. The left pane scrolls independently. The original mockups remain in the history of this document.

## Simple

[80x24](2026-11-24-menu-detail-levels-verification.md#simple-80x24) · [60x16](2026-11-24-menu-detail-levels-verification.md#simple-60x16)

## Detailed

[80x24](2026-11-24-menu-detail-levels-verification.md#detailed-80x24) · [60x16](2026-11-24-menu-detail-levels-verification.md#detailed-60x16)

## Expanded

[80x24](2026-11-24-menu-detail-levels-verification.md#expanded-80x24) · [60x16](2026-11-24-menu-detail-levels-verification.md#expanded-60x16)
