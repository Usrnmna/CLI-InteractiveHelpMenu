# Project roadmap

[Active development recommendations](docs/development-recommendations.md) · [Completed phases and milestones](docs/completed-development.md) · [Audit history](docs/audit-history.md)

## Remaining work

**Fix Zsh reply validation first.** At `846ad91` the widget accepted a malformed reply with a trailing newline and replaced the pending line. The review also found a gap in the packaging exclusions for copied option lists. Both findings remain open. [Completed search, ordering and privacy work](docs/completed-development.md#after-the-candidate) · [Last checkout audit](docs/audit-history.md#final-search-and-privacy-runs) · [Resource comparison](docs/menu-cost-measurements.md#search-and-private-list-comparison)

### Recommended next steps

| Order | Open work | Completion evidence |
| --- | --- | --- |
| 1 | [E4 · Reject surplus Zsh reply bytes](docs/development-recommendations.md#e4-reject-surplus-zsh-reply-bytes) | Reject trailing newlines in both insertion maps. Preserve the exact line and cursor on every failed edit and accept valid Unicode replies. |
| 2 | [S6 · Protect copied private files](docs/development-recommendations.md#s6-keep-copied-option-lists-out-of-packages) | Exclude both saved lists and temporary copies from Git and release inputs. Keep public fixtures and media. |
| 3 | [R3 · Qualify a fresh candidate](#local-v070-alpha-candidate) | Agree on source, version and executable paths. Verify reproducibility, exact source identity, both installed widgets and upgrades. |
| 4 | [U11 · Keep typed text visible](docs/development-recommendations.md#u11-keep-the-edited-end-of-a-filter-visible) | Display the end of long queries in the browser and both lists across resize, restore and clear. |
| 5 | [U12 · Move between matching categories](docs/development-recommendations.md#u12-move-between-matching-categories) | Reach the next populated category in one action. Preserve normal navigation, both phrases and the exact jump. |
| 6 | [H1b.5 · Reviewed Git guidance](docs/development-recommendations.md#h1b5-reviewed-option-relationships) | Verify the four `git log` mailmap spellings against supported clients before adding advisory links. Keep every edit explicit. |

For E4, first extend the existing Zsh malformed-reply case with the [failing byte sequences](docs/development-recommendations.md#e4-reject-surplus-zsh-reply-bytes). The three [prepared host checks](docs/development.md#prepared-offline-audits) below passed without those cases. Reproduce the failure before changing the widget and repeat after the fix.

```bash
python3 -IB tests/offline_audit.py --target host --run --selected \
  test_zsh.ShellFavouritesTests.test_bad_responses_never_replace_the_buffer \
  test_bash_pty.BashIntegrationTests.test_complete_edit_replies_emacs \
  test_bash_pty.BashIntegrationTests.test_complete_edit_replies_vi
```

### Testing and performance

- [T3 · Exact package inputs](docs/development-recommendations.md#t3-make-exact-package-runs-repeatable) would make the first build and upgrade fixture explicit in offline audit plans. Until then, use the [exact-package procedure](docs/release-candidate.md#final-source-and-package-checks) for R3.
- [T4 · Shared terminal checks](docs/development-recommendations.md#t4-profile-the-shared-terminal-checks) is the first timing investigation. Two modules accounted for 45–46% of the last full runs. Isolate setup, polling and redraw costs while preserving complete terminal evidence.
- [P5 · Repeated matching](docs/development-recommendations.md#p5-measure-repeated-matching-within-one-frame) merits a small replay before any runtime change. Prefer reuse within a draw when measurements justify it. Keep the [resource limits](docs/development-recommendations.md#runtime-cost-limits).

### Deferred decisions

| Proposal | Reopen only when |
| --- | --- |
| [H1b.3 · Session weights](docs/development-recommendations.md#h1b3-session-only-weighted-preferences) | A concrete need justifies learning. Approve bounded per-command scores, state ownership and reset semantics. |
| [H1b.4 · Encrypted persistence](docs/development-recommendations.md#h1b4-encrypted-persistent-preferences) | A separate opt-in, retention, OS key storage, migration and failure policy are agreed. No plaintext fallback. |
| [H1b.6 · Learned combinations](docs/development-recommendations.md#h1b6-learned-combinations) | Explicit approval defines eligible multi-option edits, retention, explanations and erasure. |
| [H1c · Command-line recall](docs/development-recommendations.md#h1c-command-line-recall) | Indefinitely deferred. Leave history to the shell. |
| Removing legacy direct input | Inventory older widgets, passive scripts, installed upgrades and native callers. Require a separate compatibility decision. Updated widgets stay on the [dedicated pipe](docs/runtime-architecture.md#1-one-alt-h-request) without fallback. |
| Other platforms | Demonstrated demand and separate approval justify Fish, PowerShell or macOS. Verify native editor offsets, quoting, terminal ownership and lifecycle before claiming support. |

Keep [learning deferred](docs/development-recommendations.md#recommended-security-defaults), recents opt-in and favourites independent. No shell history, monitoring, network reporting, human trials, polls, surveys or background tests are planned.

## Release follow-ups

The maintainer controls commits, tags, publication and asset replacement. Verify current hosted state before acting on the recorded findings.

### Local v0.7.0-alpha candidate

The local first build and `846ad91` both report `0.7.0-alpha`. Each archive is missing 13 files from that commit. Another 53 files differ in content and four differ in executable mode. Preserve the [original handoff](docs/release-candidate.md#v070-alpha-local-candidate) and `tests/reports/v070/HANDOFF.md`. Use [R3’s comparison and build steps](docs/development-recommendations.md#r3-qualify-a-fresh-candidate) for a release containing the newer features.

- [ ] Select the shipping revision, [version](docs/versioning.md#assigning-the-next-number) and mode policy. Resolve E4 and S6 for the current checkout. Align release notes and usage claims before freezing.
- [ ] Compare two fresh builds and require zero differences against the chosen Git tree for the packaged sources and their modes. Run the [candidate audit](#how-to-audit-a-batch) with the verified first build and upgrade fixtures.
- [ ] Record installed Bash and Zsh behavior before and after shell restart, expected skips and remaining limitations. Confirm hosted CI and public assets separately.

### Earlier releases and CI

- [ ] Check the [v0.5.0-alpha prerelease](https://github.com/Usrnmna/CLI-InteractiveHelpMenu/releases/tag/v0.5.0-alpha) against the [corrected first build](docs/release-candidate.md#files-for-the-existing-github-prerelease) at `9274a1a`. If the superseded build is still public, replace the nine differing assets from `dist/v0.5.0-alpha-9274a1a/` and apply the prepared body while retaining tag and prerelease status. Verify all eleven downloads and the body, or record explicit deferral.
- [ ] Confirm a hosted documentation run actually exercised the [authenticated fallback](scripts/retry_documentation_links.py) for repeated GitHub failures. Record the run, commit and verification of exact source revisions and line ranges without exposing tokens. Keep unresolved targets failing. [Previous CI evidence](docs/completed-development.md#release-and-ci-evidence)

## Unresolved provider findings

Reopen a row only when matching evidence is available. Identify edition, image, path, provider and revision. Record the source digest or fixed request and reply. Retain guidance when arity or placement cannot be established. [Invocation ledger](docs/ubuntu-command-coverage/phase1-review.tsv) · [Provider evidence](docs/ubuntu-coverage-audit.md#phase-2-follow-up-on-retained-guidance)

| Finding | Evidence or decision needed | Action when available |
| --- | --- | --- |
| `/usr/bin/ptardiff -h` | A matching Perl revision resolves the conflict between the manual and the packaged script. | Compare the manual and script, then check bare `-h` and the value-taking form with the matching provider. Declare help if the documented arity and observed behavior agree. |
| `/usr/sbin/lxc` and `/usr/sbin/lxd` | A Server Default, Server Minimized or Server Cloud image or matching fixture identifies the installed LXD snap revision and supplies its command tables. | Verify the client and daemon tables separately. Record each wrapper's result for the applicable image and preserve guidance for images whose snap revision is unknown. |
| Choices after required operands | A matching provider documents a root form, or an explicitly approved representation supports the later argument position. | Check the FUSE helpers, `fprintd-delete`, `xsetmode` and `wpa_action` at their documented positions. Verify insertion preserves required preceding operands and the pending suffix. |
| Plus-prefixed and punctuation spellings | An explicitly approved representation supports the exact literal or alias. | Check `+w`, `+c`, shell toggles, `-?` and `-#` against their respective providers. Verify literal insertion and shell quoting with a pending operand. |
| Delegated and compound arguments | Fixed evidence identifies the owning program, revision and argument form. A grammar change requires explicit approval. | Verify provider ownership, exact spelling and argument boundaries. Keep guidance where the owning provider varies or the spelling cannot be inserted faithfully. |
| Noble optional packages | The matching archive publishes a package supplying `magick` at rank 62 or `starship` at rank 95. The Noble amd64 archive still showed ImageMagick 6 and no `imagemagick-7.q16` or `starship` publication on November 27, 2026. | Verify the executable, matching manual and option arity. Update the affected optional inventory row and installation guidance, then run the edition and optional-rank checks. [Ranked inventory](docs/ubuntu-command-coverage/optional.tsv) · [Ubuntu primary archive](https://launchpad.net/ubuntu/+archive/primary) |

Use [provider root](tests/test_ubuntu_provider_roots.py), [argument](tests/test_ubuntu_provider_arguments.py) and [edition and rank](tests/test_ubuntu_command_coverage.py) checks for affected paths. Check routing, revision and arity on the host. Include pending-buffer behavior and the relevant [coverage replay](docs/ubuntu-coverage-audit.md#reproducing-coverage-checks).

## Conditional decisions

Use the [runtime cost review](docs/development.md#reviewing-runtime-costs) for affected actions. Record increases, evidence and the decision to adopt, defer or close each proposal.

| Trigger | Steps and completion criterion |
| --- | --- |
| A change touches storage, ordering or list loading | [Near-limit synthetic favourites](docs/menu-cost-measurements.md#favourites-file-size) added about 28 ms to opening and 6 MiB to peak memory compared with 20 entries. A [1,000-entry recent rewrite](docs/menu-cost-measurements.md#return-to-the-editor-with-recents) added about 17 ms to return. Compare revisions at matching sizes. Avoid extra reads, per-key writes and delays shifted to acceptance. Verify freshness, locking and failure recovery. |
| A new trace shows material menu or discovery costs after P4 | Isolate the costly operation and repeat the [P1 comparisons](docs/menu-cost-measurements.md#how-to-reproduce-p1). Verify search, selection, resize, cancellation and insertion. For discovery, compare actual probes, matching, stale and mismatched identities and required fallback behavior. Selective loading, a persistent index or additional processes require explicit architecture approval. [Performance plan](docs/ffmpeg-menu-performance-plan.md#deferred-follow-up-on-prose-and-redraws) · [Measurement criteria](docs/menu-cost-measurements.md#measurement-plan) |
| Focused test selection still leaves substantial cost | Time the focused edit loop with its current selector and fixtures. If a bounded group still warrants reuse, pilot opt-in reuse on one pinned target. Verify new or changed source paths and modes, tests, binaries, fixtures, target and environment, plus failed or interrupted runs. Compare executed, reused, failed and skipped counts and reasons against an ordinary full run on the same inputs. Record parity and savings before proposing CI selection. [Result reuse](docs/test-selection-plan.md#5-reuse-green-results-only-after-selection-works) |
| The maintainer requests another hosted sharding pair and matching runner images are available per target | Reuse the manual workflow. Run the timed control and three-shard pilot on the same commit with matching image and interpreter revisions for every target. Require equal test IDs, outcomes and skip reasons, successful required jobs, and recorded wall time, queue time and runner-minutes. The previous pair matched 2,066 IDs and outcomes per target, and its required image comparison failed. Keep ordinary unsharded CI until a valid pair succeeds and the maintainer separately approves a default change. [Recorded comparison](docs/audit-history.md#hosted-sharding-comparison-at-v050-alpha) · [Manual workflow](docs/development.md#manual-three-shard-pilot) |

## How to audit a batch

1. Start with passing host checks. Prepare the target fixtures, include new inputs and verify affected render and fixed-source cases on `host`, `noble310` and `noble312`. Count earlier focused results only when inputs and covered cases match. Use the local selector for covered families during iteration and include shared consumers for shared changes.
2. Before freezing a provider or runtime batch, replay the two-edition Ubuntu inventory when its inputs changed, reconcile reviewed numerical facts and fingerprints, validate both collections and pass the strict numerical gate. Check documentation links and refresh affected media against the reviewed behavior. Evidence-only or prose-only closures use the applicable evidence and documentation checks. For published releases, use their existing exact-package results while the tag and artifacts still match.
3. If the batch is a release candidate, set the version in shipping order and update the changelog before freezing. Freeze the source and record the target fixture identities. For a candidate, build twice, compare the outputs, and verify the first build and historical upgrade fixture before attaching them to the final runs. This lets the final matrix also cover the candidate's package tests. Run the applicable installed-prefix checks on the first build. [Versioning](docs/versioning.md#assigning-the-next-number) · [Exact-package verification](docs/release-candidate.md#final-source-and-package-checks)
4. Run one ordinary unsharded `bash tests/run.sh` offline per target on the frozen inputs. Record the discovered IDs, outcomes, skip reasons, exit code and timing as each target finishes. Close when all targets pass with the expected skips accounted for. On failure, reproduce with a focused check before repeating expensive work. Retain completed target evidence only when source, fixtures and relevant execution inputs still match. A changed shared snapshot needs the affected verification on the corrected inputs. [Command-help audit procedure](docs/development.md#auditing-command-help) · [Offline target setup](docs/test-selection-plan.md#reproduce-the-paired-offline-baseline) · [Preflight, run and compare](docs/development.md#prepared-offline-audits)

## Recording progress and finishing the audit

Keep unresolved decisions, their owners and reopening conditions here. Move finished outcomes to [completed development](docs/completed-development.md) and evidence to [audit history](docs/audit-history.md) or the relevant family or release record. Include changed inputs, versions, scope, skips, failures and limitations. Follow the [handoff template](docs/development-recommendations.md#handoff-template).
