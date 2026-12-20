# Project roadmap

[Active development recommendations](docs/development-recommendations.md) · [Completed phases and milestones](docs/completed-development.md) · [Audit history](docs/audit-history.md)

## Remaining work

The next decision is whether to support manual ordering of favourites. The [existing comparison](docs/recent-option-usability.md#would-frequency-help) favours a predictable saved list over routinely switching to a frequency sort. No reader study, survey, background test or substitute feedback collection is planned. This roadmap proposes work without authorizing implementation, new collection or a release.

### Recommended next milestones

| Priority | Proposal | Decision to make |
| --- | --- | --- |
| First | [H1b.1 · Manual favourite ordering](docs/development-recommendations.md#h1b1-manual-favourite-ordering) | Choose move controls and confirm how filtered and stale entries behave. Reuse the current file format. |
| High | [H1b.2 · Privacy controls](docs/development-recommendations.md#h1b2-privacy-controls-and-data-boundaries) | Define local status, explicit inspection and deletion. Decide how to handle existing readable files. |
| High | [S5 · Shell request transport](docs/development-recommendations.md#s5-shell-request-transport) | Review a dedicated pipe for Bash and Zsh. Approve the protocol, compatibility and failure rules before changing the architecture. |

[Recommended security defaults](docs/development-recommendations.md#recommended-security-defaults) keep learning off, recents opt-in and favourites independent. Exclude shell history, background monitoring and network reporting. Store no command lines, argument values or keystrokes.

### Deferred decisions

| Proposal | Reopen only when |
| --- | --- |
| [H1b.3 · Session weights](docs/development-recommendations.md#h1b3-session-only-weighted-preferences) | A concrete need justifies learning. Approve bounded per-command scores, state ownership and reset semantics. |
| [H1b.4 · Encrypted persistence](docs/development-recommendations.md#h1b4-encrypted-persistent-preferences) | A separate opt-in, retention, OS key storage, migration and failure policy are agreed. No plaintext fallback. |
| [H1b.5 · Reviewed relationships](docs/development-recommendations.md#h1b5-reviewed-option-relationships) | A specific command has documented prerequisites, conflicts or useful companions. Prefer these over learned associations. |
| [H1b.6 · Learned combinations](docs/development-recommendations.md#h1b6-learned-combinations) | Explicit approval defines eligible multi-option edits, retention, explanations and erasure. |
| [H1c · Command-line recall](docs/development-recommendations.md#h1c-command-line-recall) | Indefinitely deferred. Leave history to the shell. |
| Other platforms | Demonstrated demand and separate approval justify Fish, PowerShell or macOS. Verify native editor offsets, quoting, terminal ownership and lifecycle before claiming support. |

## Release follow-ups

The maintainer controls commits, tags, publication and asset replacement. Verify current hosted state before acting on the recorded findings.

### Local v0.7.0-alpha candidate

- [ ] Resolve [source and permission drift](docs/release-candidate.md#compare-the-release-source-with-git). The recorded first build matched 1,244 of 1,246 source hashes at `0db6250`. The roadmap and recommendations differ, and both archives have four mode differences. Review `tests/reports/v070/HANDOFF.md`. Reconcile source and permissions or qualify a fresh snapshot. Confirm hosted CI and public assets separately. The checkout's version string alone cannot identify the verified build.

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

Run comparable timing samples on an otherwise quiet host. Record the measurements and the decision to adopt, defer or close each proposal.

| Trigger | Steps and completion criterion |
| --- | --- |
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
