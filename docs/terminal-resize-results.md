# Phase 2 terminal resize results

These R4 captures replay the six resize cases with the runtime at `3127347` on Ubuntu 26.04.1, Bash 5.3.9 and tmux 3.6. APT used installed discovery. The rsync, Git and FFmpeg sessions used bundled profiles. The [capture record](assets/resize-review/phase2/terminal-cells.json) preserves the synthetic terminal cells, timing, layout and cursor positions. The tests check settled frames. Physical window dragging and transient flicker remain unmeasured.

## A · Editing a search

At 80 columns the split view showed `Search: aste`. At 79 the guided menu kept the partial query, the selected match and the Enter/apply and Esc/restore hints. Finishing `asterisk` and pressing Enter selected `--purge` under the applied filter. In a separate pass Esc restored `--pur`. Both returned to `apt install --pur▏ 'graphviz'`. A split-layout control stayed split at 79 and a monochrome guided replay retained the same text.

| Before | After |
| --- | --- |
| ![Active APT search at 80×24](assets/resize-review/phase2/A-apply-before.png) | ![Same partial search at 79×24](assets/resize-review/phase2/A-apply-narrow.png) |

[Applied filter](assets/resize-review/phase2/A-apply-result.png) · [Restored filter](assets/resize-review/phase2/A-restore-result.png) · [Split control at 79 columns](assets/resize-review/phase2/A-control-narrow.png) · [Monochrome at 79 columns](assets/resize-review/phase2/A-mono-narrow.png)

## B · Reading a long explanation

In split view, resizing from 160×40 to 60×16 moved the qualification “fractions are supported” from row 6 to row 7 of the explanation while keeping it visible. At 80 columns, reducing height from 24 to 16 retained “Input NB · B/s” on row 8. All 13 input/unit pairs stayed in order. All 58 narrow lines and all 55 lines at 80×16 matched independent fresh opens.

With the narrow layout enabled, shrinking while reading opened Details on the same phrase. Space advanced to the next page. The selected option stayed at 2/38 in Network.

| Before | After |
| --- | --- |
| ![Expanded rsync description at row 6 in a wide three-column table](assets/resize-review/phase2/B-width-before.png) | ![Same qualification visible after reflow to one column](assets/resize-review/phase2/B-width-after.png) |

[80×24](assets/resize-review/phase2/B-height-before.png) · [80×16](assets/resize-review/phase2/B-height-after.png) · [Final suffix and rounding rule](assets/resize-review/phase2/B-width-suffix.png) · [Bottom of Details](assets/resize-review/phase2/B-width-last.png) · [Guided Details after shrink](assets/resize-review/phase2/B-guided-narrow.png) · [Next page after Space](assets/resize-review/phase2/B-guided-read.png) · [Restored width](assets/resize-review/phase2/B-width-return.png)

## C · Resizing a moving summary

One session widened 0.272 seconds after highlighting the clipped bandwidth summary. Another widened after motion had begun. In both, the entire summary fit at 160×24 and the frame stayed still for the 2.25-second observation. After shrinking to 60×16 again, the first movement was observed at 2.008 and 2.029 seconds respectively. Other rows and the option name stayed fixed. With the keyboard motion toggle off, the clipped text stayed still through the 3.55-second return observation.

| Before | After |
| --- | --- |
| ![Only the selected bandwidth summary has begun moving](assets/resize-review/phase2/C-moving-active.png) | ![The full bandwidth summary fits after widening](assets/resize-review/phase2/C-moving-wide.png) |

[Opening hold](assets/resize-review/phase2/C-pause-before.png) · [Clipped again](assets/resize-review/phase2/C-moving-again.png)

## D · Navigating a long option list

PageDown selected `-color_primaries` at 13/92 in the 120×30 codec menu. End selected `-trellis` at 92/92. At 79×24, the selected row and its count stayed visible in Options. The second Details page reached “Argument required.” Growing restored the split view. Up selected `-ticks_per_frame` at 91/92 and Down returned to `-trellis`.

| Before | After |
| --- | --- |
| ![FFmpeg selected at the bottom of the wide codec list](assets/resize-review/phase2/D-before.png) | ![The final codec option remains selected in narrow Options](assets/resize-review/phase2/D-after.png) |

[PageDown](assets/resize-review/phase2/D-page.png) · [Open Details](assets/resize-review/phase2/D-details.png) · [Final explanation](assets/resize-review/phase2/D-last.png) · [Return to 120×30](assets/resize-review/phase2/D-return.png)

## E · Crossing the minimum size

At 59×16 and 60×15 the menu displayed the minimum-size instruction with Escape available. Enter and Down while undersized left the menu open. Growing back to 60×16 restored the original selected `--patch` frame cell for cell. Escape while undersized restored the quoted command and cursor. Queuing widths 80 → 79 → 60 → 80 at height 24 without delays produced the same final cells as the starting 80×24 frame. This checks the settled frame after the burst.

| Before | After |
| --- | --- |
| ![Git selection at the supported minimum](assets/resize-review/phase2/E-before.png) | ![A single-column shrink displays the recovery instruction](assets/resize-review/phase2/E-width.png) |

[Height-only warning](assets/resize-review/phase2/E-height.png) · [Recovered menu](assets/resize-review/phase2/E-width-back.png) · [Escape below minimum](assets/resize-review/phase2/E-cancel.png) · [Before resize burst](assets/resize-review/phase2/E-burst-before.png) · [Settled burst result](assets/resize-review/phase2/E-burst-after.png)

## F · Returning to a wrapped Bash edit

After a shrink to 60×16, Esc and Ctrl-C each restored the original Unicode command at character offset 108. Enter inserted `--archive` once before the quoted destination and placed the cursor at 114. Each exit produced one visible prompt and retained all 80 scrollback markers. Reopening worked and the execution marker stayed clear.

**Visible defect.** After Esc or Ctrl-C, growing the Bash prompt from 60 to 80 columns left a duplicate tail of the command above the prompt. The cells still showed it after reopening and cancelling. The extra text was on screen only. The Readline buffer was exact. This reproduced with and without querying the buffer before the resize. The Enter run showed a clean prompt. Plain Bash at its ordinary bottom-of-screen prompt was also clean. Moving plain Bash’s prompt to the top with Ctrl-L before growing reproduced the same stray row.

| Before | After |
| --- | --- |
| ![The pending command wraps cleanly after Esc at 60×16](assets/resize-review/phase2/F-esc-exit.png) | ![A duplicate tail appears above the prompt at 80×24](assets/resize-review/phase2/F-esc-grow.png) |

[Menu before shrink](assets/resize-review/phase2/F-esc-open.png) · [Menu after shrink](assets/resize-review/phase2/F-esc-small.png) · [Wrapped prompt](assets/resize-review/phase2/F-esc-prompt.png) · [Inserted option](assets/resize-review/phase2/F-insert-exit.png) · [Plain Bash bottom control](assets/resize-review/phase2/F-plain-grow.png) · [Plain Bash top control](assets/resize-review/phase2/F-plain-top-grow.png) · [Reopened menu](assets/resize-review/phase2/F-esc-reopen.png)

[Resize review and maintainer decisions](terminal-resize-review.md#phase-3--review-the-frames-and-choose-development-work)

## B and F follow-up

The original review accepted A–E and recorded Ctrl-L recovery for F. The [R4 follow-up](assets/resize-review/bf/terminal-cells.json) includes the split and guided reading positions and eight redraw controls.

**B · Reading position.** With rsync’s bandwidth Details scrolled so the top left column ends a sentence with “supported”, shrinking from 160×40 to 60×16 keeps “fractions are supported” on the first text row. Guided navigation opens directly in Details. The split layout keeps the phrase in its Details pane. Growing back restores the same wide cells and line range (6–24 of 41). On the separate 80×24 → 80×16 height change, “Input NB · B/s” stayed at the top. All 55 lines at the destination matched a fresh open, including 13 input forms and one shared zero rule.

| Split at 60×16 | Guided at 60×16 |
| --- | --- |
| ![Split pane shows the fraction explanation below the list](assets/resize-review/bf/B-split-narrow.png) | ![Guided menu stays on the fraction explanation in Details](assets/resize-review/bf/B-guided-narrow.png) |

[Guided starting phrase at 160×40](assets/resize-review/bf/B-guided-reading.png) · [Split starting phrase](assets/resize-review/bf/B-split-reading.png)

**Shared value rules.** Expanded Details gives each unit its own label and states a shared special value once within its applicable forms. For rsync, 12 bare and suffixed forms share the zero rule. The one-byte offset expression keeps its own grammar. For Go’s two timeout spellings, six suffix forms share a zero rule. The literal spellings and compound duration are still listed. This formatting also applies to custom profiles, positional groups and component values. Distinct meanings and version variants keep separate explanations.

![One zero rule shared by bare numbers and suffix forms, with separate unit and offset notes](assets/resize-review/bf/B-grouped.png)

### F recovery

Widening a top-positioned prompt with the cursor before the quoted destination reproduced the duplicate row after Esc, after Ctrl-C, and in Bash with the menu adapter absent. The width-only control also reproduced it. A height-only change, a bottom-positioned prompt, a cursor at the end, and the Enter insertion each left a clean viewport. The captures isolate the display behavior to a case plain Bash and tmux can reproduce. They do not identify which implementation draws the stale row.

At the Bash prompt, the default Ctrl-L binding redrew the pending command once. All eight controls retained the exact buffer, cursor offset and all 80 scrollback markers after the redraw. The execution marker stayed clear. In the pair below, the caret is at character 108 both times.

| Before Ctrl-L at 80×24 | After Ctrl-L at 80×24 |
| --- | --- |
| ![An extra command tail is visible above the Bash prompt](assets/resize-review/bf/F-escape-before.png) | ![The same edit and cursor with the stray row cleared](assets/resize-review/bf/F-escape-after.png) |

[Plain Bash before Ctrl-L](assets/resize-review/bf/F-plain-before.png) · [Plain Bash after Ctrl-L](assets/resize-review/bf/F-plain-after.png)

**Historical verification.** On host, noble310 and noble312, 121 focused tests passed per target. After the final-page adjustment, 10 focused checks per target passed, including the new end-of-page and cross-command regressions. A separate rendering pass prepared Expanded text for all 76 bundled profiles, including 4,096 options with value declarations. Both collection checks and the strict numerical gate passed with 4,426 of 4,426 required records complete. The [Phase 4 record](terminal-resize-review.md#phase-4--verify-the-accepted-changes-together) covers the combined offline suite.
