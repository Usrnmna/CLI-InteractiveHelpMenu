# Project roadmap

## Remaining work

The [development recommendations](docs/development-recommendations.md#choose-a-task) give the order of work, reproduction steps, acceptance criteria and test selections for maintainers and agents. The checklist below tracks proposals and dependencies. Completed work and earlier release obligations remain in Phases 1–5.

**Current state.** The development checkout adds [list guidance](docs/recent-option-usability.md#u7-list-guidance) to the [unit filter improvements](docs/menu-cost-measurements.md#p4-applying-unit-filters), U6, V5 and H1a. Bash and split navigation remain the defaults. Linux Zsh is available with `--shell zsh`. The 60–79 column screen sequence requires `CLI_HELP_NARROW_MENU=1`. Recent options require `CLI_HELP_RECENT_OPTIONS=1`. The [v0.7.0-alpha candidate](docs/release-candidate.md#v070-alpha-local-candidate) predates U7, P4, U6/V5/H1a, S4/T2/R2 and V4/P2/T1.

### Recommended next milestones

Compare the new list prompts with the previous version using [first-time readers](docs/recent-option-usability.md#first-time-reader-comparison). Keep recency opt-in and defer frequency collection pending evidence of a benefit over existing routes. The [release handoff](#local-v070-alpha-candidate) remains a separate decision. Use [one integrated verification run per ready batch](docs/development-recommendations.md#group-verification-by-changed-inputs).

#### Separate experiments and decisions

- [x] [P3 · Profile FFmpeg text preparation](docs/development-recommendations.md#p3-profile-ffmpeg-text-preparation). The [paired comparison](docs/menu-cost-measurements.md#p3-ffmpeg-paragraph-cleanup) reduced median construction CPU by 16.3% and median opening time by 6.4–7.5%. All six FFmpeg p95 times fell. Defer the runtime change under the 30% rule. Retain the profiler and terminal benchmark fixes. [Verification](docs/audit-history.md#p3-verification)
- [x] [P4 · Applying a unit filter](docs/development-recommendations.md#p4-applying-a-unit-filter). The exact-jump lookup now filters only categories with candidate spellings. Median Enter latency fell 89–95% for three FFmpeg unit queries in Bash and Zsh. Opening selection and match order stayed unchanged. The [offline matrix](docs/audit-history.md#final-p4-offline-runs) ran 2,235 tests per target with zero failures. [Measurements](docs/menu-cost-measurements.md#p4-applying-unit-filters) · [Verification](docs/audit-history.md#p4-verification)
- [x] [H1a · Usability review](docs/recent-option-usability.md). The newest choice and first favourite each took three keys. Direct navigation, stable favourites and main search each won in other cases. [Scripted checks and limitations](docs/audit-history.md#h1a-usability-review)
- [x] [U7 · Clarify recent options and favourites](docs/development-recommendations.md#u7-clarify-recent-options-and-favourites). The lists explain empty results, recovery, removal and saving after review. [All 180 scripted selections](docs/audit-history.md#u7-list-guidance) preserved spelling, key count and storage access. The [integrated matrix](docs/audit-history.md#final-u7-offline-runs) completed 2,239 tests per target with zero failures.
- [ ] [U7 · First-time reader comparison](docs/recent-option-usability.md#first-time-reader-comparison). Alternate the old and new prompts using disposable examples. Check unaided recovery and wrong-list removals before moving on to H1b.
- [ ] [H1b · Popularity and combinations](docs/development-recommendations.md#h1b-popularity-and-combinations). Defer collection. Compare a synthetic frequency view against the best existing routes including the cost of switching. Decide on bounded counts and multi-switch suggestions separately.
- [ ] [H1c · Command-line recall](docs/development-recommendations.md#h1c-command-line-recall). Compare native history with a separately approved session-only experiment. Resolve exposure, exclusions, erasure, explicit replacement and cancellation before handling real lines.

### B · Find and review options

- [x] [U6 · Filter saved options](docs/development-recommendations.md#u6-filter-saved-options). Press **/** inside **F** to filter spellings. Escape restores the prior selection. Removing a stale entry refreshes the list without changing the main search.
- [x] [V5 · Explain Git color overrides](docs/development-recommendations.md#v5-explain-git-color-overrides). Details and the chooser flag a later known color mode when argument boundaries are clear. Preserve the literal preview and all existing switches.
- [x] [H1a · Recent options](docs/development-recommendations.md#h1a-recent-options). **R** reviews opt-in, per-command recent identities from successfully emitted single-option edits to bundled profiles. [Limits, exclusions and deletion](docs/usage.md#recent-options) · [Startup check](docs/menu-cost-measurements.md#h1a-opt-in-startup-check)
- [x] [Combined verification](docs/audit-history.md#final-u6-v5-and-h1a-offline-runs). All 190 focused cases passed on each target. One shared offline matrix ran 2,232 cases per target with zero failures. All 11 new tests passed and all earlier outcomes and skip reasons matched.

### A · Reliable shell edits and verification

- [x] [S4 · Validate Bash edit replies](docs/development-recommendations.md#s4-validate-bash-edit-replies). Check helper success, framing, line and character offset before changing either Readline variable. Cover Emacs, Vi insertion and installed Bash.
- [x] [T2 · Reproducible offline runs](docs/development-recommendations.md#t2-make-offline-runs-reproducible). [Preflight the archived inputs](docs/development.md#prepared-offline-audits), retain per-target summaries and reject interrupted or mismatched evidence.
- [x] [R2 · Release source check](docs/development-recommendations.md#r2-verify-the-release-source). Compare the Git tree with the manifest and both archives without modifying the first build. The [candidate mismatch](#local-v070-alpha-candidate) remains open.
- [x] [Combined verification](docs/audit-history.md#s4-t2-and-r2-verification). One full offline run per target passed with 2,221 tests each. All 14 additions passed. The 2,207 earlier results and skip reasons were unchanged. Each summary matched the transcript and each full run matched a fresh preflight.

### Completed V4, P2 and T1 milestone

The development checkout after `0db6250` passed [one shared offline matrix](docs/audit-history.md#final-v4-p2-and-t1-offline-runs) on December 18–19. Each target ran 2,207 tests with no failures and the same skips as the v0.7.0-alpha candidate. The candidate and its handoff remain separate.

- [x] [V4 · Reviewed Git color choices](docs/development-recommendations.md#v4-extend-reviewed-values-to-git-log-color). Press `v` on `git log --color` to [choose bare, auto, always or never](docs/usage.md#git-option-controls). Both shell editors preserve the quoted suffix and cursor.
- [x] [P2 · Trace startup](docs/development-recommendations.md#p2-measure-startup-before-changing-the-renderer). Deferring discovery imports [reduced median opening time](docs/menu-cost-measurements.md#p2-discovery-imports) for Git worktree removal by 35 ms in Bash and 36 ms in Zsh. Keep full validation.
- [x] [T1 · Pilot focused fzf tests](docs/development-recommendations.md#t1-expand-focused-test-selection). The [91 selected tests](docs/test-selection-plan.md#fzf-selection) matched the manual and full runs on all targets. Shared edits and incomplete inputs still require full verification.

### Local v0.7.0-alpha candidate

- [x] [U4 · Exact search jump](docs/development-recommendations.md#u4-jump-to-an-exact-search-result). Press `e` after applying a filter. The [literal survey](docs/audit-history.md#exact-search-and-saved-option-feedback) reached all 6,487 requested rows while preserving search order.
- [x] [U5 · Saved option feedback](docs/development-recommendations.md#u5-make-saved-options-visible). Show saved state and the intended action. The same save or removal in two open shells cannot silently reverse the first change. [Timing comparison](docs/menu-cost-measurements.md#saved-option-feedback)
- [x] [R1 · Combined local candidate](docs/development-recommendations.md#r1-qualify-the-combined-release). Set `0.7.0-alpha` once for this scope. Share [one offline matrix](#how-to-audit-a-batch) across U4, U5 and the first package set. The local qualification record is `tests/reports/v070/HANDOFF.md`. It holds the actual results and hashes outside packaged inputs. Earlier [E1–E3 results](docs/audit-history.md#final-e1e3-offline-runs) serve as the comparison baseline.
- [ ] **Maintainer handoff.** The December 19 local comparison found that 1,244 of 1,246 first-build source hashes match `0db6250`. The roadmap and development recommendations include later H1 text. Both archives also differ from Git in four executable bits. Reconcile the source and package permissions or qualify a new snapshot. [R2 evidence and checks](docs/development-recommendations.md#r2-verify-the-release-source). Confirm hosted CI and any public downloads separately. Commits, pushes, tags and uploads remain maintainer decisions.

### Subsequent proposals

Provider work remains [evidence-dependent](#unresolved-provider-findings). Keep the existing [performance and CI conditions](#conditional-decisions) and the [historical release follow-ups](#phase-1--close-release-follow-ups) visible independently. The following phases retain the previous decisions, evidence and verification procedure.

### Phase 1 · Close release follow-ups

The maintainer owns commits, pushes, tags, release edits and uploads. Both releases have exact-package offline verification. Use the recorded first build for each published tag.

- [x] Verify the published v0.6.0-alpha prerelease. The tag resolves to `7b2b9c5`, which matches all 1,228 packaged source hashes in `dist/candidate-v0.6.0-alpha/BUILD-INFO.json`. The release body matches the prepared notes, and all eleven public downloads are byte-identical to the first build. The roadmap is itself packaged, so later roadmap edits belong to a later source snapshot. [Published prerelease](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/releases/tag/v0.6.0-alpha) · [Local verification record](docs/release-candidate.md#v060-alpha-local-candidate)
- [x] Record the v0.6.0-alpha tag workflow conclusion at `7b2b9c5`. All three Linux test jobs passed (Python 3.10, 3.12 and 3.14). The tag workflow finished with a failure because the documentation job stopped before its retry. Lychee reported 27 GitHub HTTP 503s, 90 timeouts and 20 cached errors for URLs also listed as timeouts. The separate `main` workflow passed all three Linux jobs and documentation links at the same commit. [Tag workflow](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/46092894464) · [Main workflow](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/46092727284)
  - The revised retry rule accepts the tagged report. The Podman and OpenSSH documentation now cites verified upstream files at the original revisions. A local recheck of the 99 distinct affected URLs passed 91 after the bounded retry. Eight Ubuntu Noble manual pages still timed out locally. On `afcd4ee`, the hosted retry ran and recorded zero timeouts. Across 3,314 link occurrences, 39 initial GitHub HTTP 503s fell to nine after retry. The anonymous Contents API returned HTTP 403 rate-limit errors for all six plain file links. Three line references required successful page checks. A subsequent authenticated API check confirmed all nine targets, including the cited lines. The hosted documentation job exited with status 2. [Documentation job](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/actions/runs/46098927992/job/140836677232)
  - CI now supplies its read-only token to the Contents API after repeated GitHub source-page 503s. A local replay of the two hosted reports verified all nine remaining URLs at their linked revisions, including three line references across eight distinct files. The replay used live public API responses. Hosted verification of the token path is pending.
  - The retry tests capture simulated GitHub Actions annotations. All 22 retry tests passed locally with zero annotations in the test output. A separate invocation of the documentation checker with a failing report emitted a warning and an error, wrote a failed job summary and exited with status 1.
- [ ] Reconcile the v0.5.0-alpha prerelease at `9274a1a`. The public sizes and digests match the superseded `d13b3e6` build for all eleven entries, including the two files shared by both builds. The maintainer replaces the nine differing assets from `dist/v0.5.0-alpha-9274a1a/`, retains the existing tag and prerelease setting, and applies the prepared body. Close after comparing all eleven public downloads to the corrected first build and confirming the body. If the correction is deferred, record the maintainer's disposition and keep the mismatch visible. [Corrected artifacts and exact-package results](docs/release-candidate.md#files-for-the-existing-github-prerelease) · [Published prerelease](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/releases/tag/v0.5.0-alpha)

### Phase 2 · Decide the narrow layout and search behavior

- [x] Implement [S1 initial option selection](docs/development-recommendations.md#s1-initial-option-selection). Alt-H prefers an exact spelling, then the same name with `=`, then a prefix, then the first search match. The bundled survey fell from 608 spelling differences to zero across 3,067 cases. Explicit search retains its original matching order. [Verification record](docs/audit-history.md#s1-initial-option-selection)
- [x] Verify S1 on all three local targets. Each full offline run completed 2,092 tests with zero failures. The host skipped three checks and each Noble target skipped one. [Results and skip reasons](docs/audit-history.md#final-s1-offline-runs)
- [x] Implement [S2 search cancellation](docs/development-recommendations.md#s2-search-cancellation). Escape during search restores the previous filter, category, option, focus and reading position. All eight Bash/tmux comparisons restored the opening cells. Five focused regressions passed on each local target, including resize, paging, insertion and cancellation with a quoted suffix. [Verification record](docs/audit-history.md#s2-search-cancellation)
- [x] Verify S2 on all three local targets. Each full offline run completed 2,097 tests with zero failures and the same skips as S1. [Results and skip reasons](docs/audit-history.md#final-s2-offline-runs)
- [x] Implement [U1 match explanations](docs/development-recommendations.md#u1-show-why-an-option-matched). Both layouts explain the selected match and underline visible occurrences. All 1,520 bundled search comparisons preserved result order and opening selection. [Verification record](docs/audit-history.md#u1-search-match-explanations) · [Updated demo](docs/assets/option-insertion.gif)
- [x] Verify U1 on all three local targets. Each full offline run completed 2,111 tests with zero failures and the same skips as S3. [Results and skip reasons](docs/audit-history.md#final-u1-offline-runs)
- [x] Implement the [U2 keyboard reference](docs/development-recommendations.md#u2-keyboard-reference). The guide shows effective bindings in the current layout. F1 works during search and `?` remains printable. Closing restores the paused view. [Controls](docs/usage.md#keyboard-reference) · [Verification record](docs/audit-history.md#u2-keyboard-reference)
- [x] Verify U2 on all three local targets. Each full offline run completed 2,119 tests with zero failures and the same skips as U1. All 608 paired navigation checks preserved the rendered state and selection outcome. [Results and skip reasons](docs/audit-history.md#final-u2-offline-runs)

#### Narrow terminal navigation preview

The maintainer accepted Categories → Options → Details for the preview, the split view for wide terminals and all six resize cases. Verification at `266e756` closed that review. Case B preserves the reading phrase and case F closes with Ctrl-L at the Bash prompt. In v0.6.0-alpha, the preview requires `CLI_HELP_NARROW_MENU=1` and switches to split view at 80 columns. [Preview controls](docs/usage.md#narrow-menu-preview) · [Completed resize verification](docs/terminal-resize-review.md#phase-4--verify-the-accepted-changes-together)

- [x] Implement [U3 narrow navigation](docs/development-recommendations.md#u3-narrow-terminal-navigation). The path, category and position stay visible during search. The keyboard reference wraps full titles. Reopening the same Details page from Options restores the reading position. [Controls](docs/usage.md#narrow-menu-preview) · [Verification record](docs/audit-history.md#u3-narrow-terminal-navigation)
- [x] **Maintainer decision — retain opt-in.** Keep split view by default for existing installations and new shells. Only `CLI_HELP_NARROW_MENU=1` enables separate screens at 60–79 columns. Unset and `0` retain split view. Both settings use split view from 80 columns. [79-column comparison and navigation costs](docs/terminal-resize-review.md#u3-narrow-navigation-comparison)
- [x] Repeat the six resize cases, S1 selection, S2 cancellation and [five demos](docs/menu-demo-storyboards.md). The guide, filter, selected option, reading phrase and exact edits survived the tested transitions. The existing [Ctrl-L recovery](docs/terminal-resize-results.md#f-recovery) still applies after growing a wrapped Bash prompt. [Current captures](docs/terminal-resize-review.md#resize-replay)
- [x] Verify U3 on all three local targets. Each full offline run completed 2,123 tests with zero failures and the same skips as U2. All 1,204 simulated Details round trips restored the original cells. [Results and skip reasons](docs/audit-history.md#final-u3-offline-runs)

#### Coordinated Git milestone

- [x] Implement [V1 option relationships](docs/development-recommendations.md#v1-option-relationships). Show prerequisite state, conflicts, overrides and related rows in the bundled worktree list and log menus. Press `r` to follow a link without inserting a flag. [Updated walkthrough](docs/menu-demo-storyboards.md#3-git--list-worktrees-for-a-script)
- [x] Implement [V2 argument choices](docs/development-recommendations.md#v2-argument-value-browser). Press `v` on `git log --pretty` for the bare form, five named layouts and two custom prefixes. Direct Enter keeps the existing equals spelling.
- [x] Implement [V3 multiple option selection](docs/development-recommendations.md#v3-multiple-option-selection). Mark reviewed `git log` switches with `x`, review with Shift+X or Enter, and confirm one ordered edit. Reject unsupported combinations without losing earlier marks. [Controls and limits](docs/usage.md#git-option-controls)
- [x] Verify the [combined milestone](docs/development-recommendations.md#consolidated-verification) in Phase 5. Keep operand-taking batches and additional providers deferred pending separate source and interaction review.

#### Diagnostics and collection management

- [x] Implement [L1 readable diagnostics](docs/diagnostics.md#readable-reports). Doctor and explain offer text summaries with source and correction guidance. Keep JSON defaults, reason codes, redaction and passive behavior.
- [x] Implement [L3 collection inspection and backup preview](docs/collection-recovery.md#preview-collection-precedence). Compare proposed overrides, flag stale reviews and show changed files without writing. Restoration remains a separate snapshot-bound choice.

#### Favourites and Linux Zsh

- [x] Implement [L2 personal favourites](docs/usage.md#personal-favourites). Store explicit command paths and option spellings in private per-user data shared across shells. Resolve against the current menu and allow stale rows to be removed.
- [x] Implement [L4 Linux Zsh support](docs/installation.md#linux-zsh). Register a ZLE widget, protect existing bindings and preserve the Bash default. Support shell-specific passive diagnostics and installer selection.
- [ ] Consider [other adapters](docs/development-recommendations.md#later-improvements) only with demonstrated demand, separate approval and native verification. Fish, PowerShell and macOS remain deferred.

### Phase 3 · Reconcile provider evidence and discovery

#### AWS help excerpts

- [x] Implement [S3 description boundaries](docs/development-recommendations.md#s3-aws-description-boundaries). The normalized S3 copy, S3 sync and EC2 instance captures retain trailing examples as unassigned context. Option summaries, order and argument requirements are unchanged. Both complete manual sets produced identical profiles before and after the fix. [Verification record](docs/audit-history.md#s3-aws-description-boundaries) · [Recognition limits](docs/discovery-and-safety.md#aws-help-excerpts)
- [x] Verify S3 on all three local targets. Each offline run completed 2,103 tests with zero failures. The 56 other normalized captures matched the earlier parser results. [Results and skip reasons](docs/audit-history.md#final-s3-offline-runs)

#### Unresolved provider findings

The Ubuntu audit and its reviewed usage guidance are complete. Reopen the affected invocation when its trigger below is met. Identify its edition, image, path, provider and revision, and record the matching source digest or fixed request and reply before proposing a declaration. Record a supported choice or retain guidance with the next reopening condition. [Invocation ledger](docs/ubuntu-command-coverage/phase1-review.tsv) · [Provider evidence](docs/ubuntu-coverage-audit.md#phase-2-follow-up-on-retained-guidance)

| Finding | Evidence or decision needed | Action when available |
| --- | --- | --- |
| `/usr/bin/ptardiff -h` | A matching Perl revision resolves the conflict between the manual and the packaged script. | Compare the manual and script, then check bare `-h` and the value-taking form with the matching provider. Declare help if the documented arity and observed behavior agree. |
| `/usr/sbin/lxc` and `/usr/sbin/lxd` | A Server Default, Server Minimized or Server Cloud image or matching fixture identifies the installed LXD snap revision and supplies its command tables. | Verify the client and daemon tables separately. Record each wrapper's result for the applicable image and preserve guidance for images whose snap revision is unknown. |
| Choices after required operands | A matching provider documents a root form, or an explicitly approved representation supports the later argument position. | Check the FUSE helpers, `fprintd-delete`, `xsetmode` and `wpa_action` at their documented positions. Verify insertion preserves required preceding operands and the pending suffix. |
| Plus-prefixed and punctuation spellings | An explicitly approved representation supports the exact literal or alias. | Check `+w`, `+c`, shell toggles, `-?` and `-#` against their respective providers. Verify literal insertion and shell quoting with a pending operand. |
| Delegated and compound arguments | Fixed evidence identifies the owning program, revision and argument form. A grammar change requires explicit approval. | Verify provider ownership, exact spelling and argument boundaries. Keep guidance where the owning provider varies or the spelling cannot be inserted faithfully. |
| Noble optional packages | The matching archive publishes a package supplying `magick` at rank 62 or `starship` at rank 95. The Noble amd64 archive still showed ImageMagick 6 and no `imagemagick-7.q16` or `starship` publication on November 27, 2026. | Verify the executable, matching manual and option arity. Update the affected optional inventory row and installation guidance, then run the edition and optional-rank checks. [Ranked inventory](docs/ubuntu-command-coverage/optional.tsv) · [Ubuntu primary archive](https://launchpad.net/ubuntu/+archive/primary) |

- [ ] Group eligible provider rows by matched source, fixture or argument boundary. Run focused host routing, provider revision, arity and pending-buffer checks as each group changes. Use the shared replay and verification in Phase 5 after evidence and changes are ready. [Provider root tests](tests/test_ubuntu_provider_roots.py) · [Provider argument tests](tests/test_ubuntu_provider_arguments.py) · [Edition and rank tests](tests/test_ubuntu_command_coverage.py)

### Phase 4 · Measure conditional improvements

- [x] Implement [P1 opening and unit search](docs/development-recommendations.md#p1-menu-opening-and-search-latency). Across 40 pairs per case, all six FFmpeg opening medians fell 36.2–36.5% and p95 improved. The first `bps` search improved 40.6–41.5%. Retain complete search text and the faster serial cleanup. Deferred row formatting moved too much work into filtering. [Measurements and reproduction](docs/menu-cost-measurements.md#p1-opening-and-unit-search) · [Parity and probe checks](docs/audit-history.md#p1-menu-opening-and-search-latency)

#### Conditional decisions

The Ubuntu handoff is complete. The Noble package trigger is tracked in Phase 3. Start each experiment when its trigger is met. Run comparable timing samples on an otherwise quiet host and share fixtures where the workload permits. Record the result and whether to adopt, defer or close the proposal before including any related change in Phase 5.

| Trigger | Steps and completion criterion |
| --- | --- |
| A new trace shows material menu or discovery costs after P4 | Isolate the costly operation and repeat the [P1 comparisons](docs/menu-cost-measurements.md#how-to-reproduce-p1). Verify search, selection, resize, cancellation and insertion. For discovery, compare actual probes, matching, stale and mismatched identities and required fallback behavior. Selective loading, a persistent index or additional processes require explicit architecture approval. [Performance plan](docs/ffmpeg-menu-performance-plan.md#deferred-follow-up-on-prose-and-redraws) · [Measurement criteria](docs/menu-cost-measurements.md#measurement-plan) |
| Focused test selection still leaves substantial cost | Time the focused edit loop with its current selector and fixtures. If a bounded group still warrants reuse, pilot opt-in reuse on one pinned target. Verify new or changed source paths and modes, tests, binaries, fixtures, target and environment, plus failed or interrupted runs. Compare executed, reused, failed and skipped counts and reasons against an ordinary full run on the same inputs. Record parity and savings before proposing CI selection. [Result reuse](docs/test-selection-plan.md#5-reuse-green-results-only-after-selection-works) |
| The maintainer requests another hosted sharding pair and matching runner images are available per target | Reuse the manual workflow. Run the timed control and three-shard pilot on the same commit with matching image and interpreter revisions for every target. Require equal test IDs, outcomes and skip reasons, successful required jobs, and recorded wall time, queue time and runner-minutes. The previous pair matched 2,066 IDs and outcomes per target, and its required image comparison failed. Keep ordinary unsharded CI until a valid pair succeeds and the maintainer separately approves a default change. [Recorded comparison](docs/audit-history.md#hosted-sharding-comparison-at-v050-alpha) · [Manual workflow](docs/development.md#manual-three-shard-pilot) |

### Phase 5 · Verify and close the ready batch

- [x] [E1 · Preserve an active delimiter](docs/development-recommendations.md#e1-preserve-an-active-delimiter). An active `--` before another word stops lookup. A trailing prefix remains editable.
- [x] [E2 · Preserve required operands](docs/development-recommendations.md#e2-keep-required-values-with-their-option). Refuse changes that detach a declared separate operand. Retain the original spelling when accepting the same option, including a legacy row displayed with `=`.
- [x] [E3 · Verify both shell integrations](docs/development-recommendations.md#e3-shell-integration-checks). Check Readline and ZLE restoration, shared favourites, shell wording, shortcut changes, external paths and Bash-only manifest migration.

- [x] Verify [E1–E3 together](docs/development-recommendations.md#combined-edit-verification). Each target passed 318 focused tests and all 14 new cases. The [final offline runs](docs/audit-history.md#final-e1e3-offline-runs) retained all prior test IDs in order, with three expected skips on the host and one on each Noble target. The checkout and fixtures matched throughout the final matrix.

- [x] Verify [L2 and Linux Zsh L4 together](docs/development-recommendations.md#combined-shell-verification). All 181 focused tests passed on each target. Each full run discovered 2,176 tests with zero failures and the previous skips. All 16 new tests passed, including actual Bash and Zsh sessions. Checkout and fixture hashes matched. [Results and scope](docs/audit-history.md#final-l2-and-l4-offline-runs)
- [x] Verify [L1 and L3 together](docs/development-recommendations.md#shared-verification). All 173 focused tests and all 14 new cases passed on each target. One full matrix discovered 2,160 tests per target with zero failures and unchanged skips. Checkout and fixture hashes matched. [Final results](docs/audit-history.md#final-l1-and-l3-offline-runs)
- [x] Verify V1–V3 together on all three offline targets. Each passed 241 focused checks with one Windows skip and all 15 rendering rechecks. The three unsharded runs each discovered 2,146 tests with no failures. All 20 new cases passed. P1 skip reasons and the frozen inputs matched. [Evidence and final results](docs/audit-history.md#coordinated-git-milestone)

- [x] Verify P1 across all three offline targets. Each run discovered 2,126 tests, with no failures and the same skips as U3. The working tree and fixtures matched throughout the runs. [Final results](docs/audit-history.md#final-p1-offline-runs)

#### How to audit a batch

1. Collect accepted changes with passing host checks. Prepare the target fixture loaders once, include any required new inputs, and verify the combined affected render and fixed-source cases on `host`, `noble310` and `noble312`. Combine cases sharing the same target setup and count an existing focused result when its inputs and covered cases match. Use the local selector for covered families during iteration and include shared consumers for shared changes.
2. Before freezing a provider or runtime batch, replay the two-edition Ubuntu inventory when its inputs changed, reconcile reviewed numerical facts and fingerprints, validate both collections and pass the strict numerical gate. Check documentation links and refresh affected media against the reviewed behavior. Evidence-only or prose-only closures use the applicable evidence and documentation checks. For published releases, use their existing exact-package results while the tag and artifacts still match.
3. If the batch is a release candidate, set the version in shipping order and update the changelog before freezing. Freeze the combined source and record the target fixture identities. For a candidate, build twice, compare the outputs, and verify the first build and historical upgrade fixture before attaching them to the final runs. This lets the final matrix also cover the candidate's package tests. Run the applicable installed-prefix checks on the first build. [Versioning](docs/versioning.md#assigning-the-next-number) · [Exact-package verification](docs/release-candidate.md#final-source-and-package-checks)
4. Run one ordinary unsharded `bash tests/run.sh` offline per target on the frozen inputs. Record the discovered IDs, outcomes, skip reasons, exit code and timing as each target finishes. Close when all targets pass with the expected skips accounted for. On failure, reproduce with a focused check before repeating expensive work. Retain completed target evidence only when source, fixtures and relevant execution inputs still match. A changed shared snapshot needs the affected verification on the corrected inputs. [Command-help audit procedure](docs/development.md#auditing-command-help) · [Offline target setup](docs/test-selection-plan.md#reproduce-the-paired-offline-baseline) · [Preflight, run and compare](docs/development.md#prepared-offline-audits)

## Recording progress and finishing the audit

Close each item with the maintainer's decision, verified fix or recorded guidance disposition, as applicable. Keep the next action and its dependency here for work that remains open. Record completed reviews, source and fixture identities, published artifact checks and test outcomes in the relevant family or release audit, or in the [audit history](docs/audit-history.md).
