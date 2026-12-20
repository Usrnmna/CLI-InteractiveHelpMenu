# Completed development

[Open roadmap](../ROADMAP.md) · [Current proposals](development-recommendations.md) · [Verification records](audit-history.md) · [Reproduction procedures](milestone-checks.md)

Use this index to find the outcome of a phase or task. The links identify the source, measurements and limits of each result. Completion here can mean a local implementation, a qualified candidate or a concluded experiment. Publication is recorded separately in [release history](releases.md).

## Foundations

| Area | Delivered outcome | Evidence |
| --- | --- | --- |
| Shell editing and distribution | Explicit shortcut, editable replies, per-user installation, updates and recovery. | [Bash and distribution](audit-history.md#bash-integration-distribution-and-compatibility) |
| Command coverage | Bundled menus, fixed help and manual probes, reviewed discovery drivers, import and authoring tools. | [Bundled families](audit-history.md#bundled-menu-progress) · [Discovery](audit-history.md#discovered-command-help) |
| Numerical guidance | Steps 1–2 defined the inventory and contract. Steps 3–4 migrated and preserved source facts. Steps 5–7 exposed and enforced them. Steps 8–9 checked integration and handoff. Later work resolved the original debt and extended terminal coverage. | [Numerical phase outcomes](numerical-inventory/README.md#numerical-development-history) · [Presentation](audit-history.md#value-guidance-and-terminal-presentation) |
| Three levels of help | The original design's P0–P5 delivered representative frames, Simple, Detailed and Expanded views, switching, unit search, spacing and end-to-end verification. These local phase numbers predate the performance tasks below. | [Implementation record](superpowers/plans/2026-11-24-menu-detail-levels.md#implementation-record) |
| Resize review | Phases 1–4 established the compact header, exercised six live Bash/tmux cases and verified the accepted changes. The wrapped-prompt case retained a documented Ctrl-L recovery. | [Resize evidence](terminal-resize-review.md) · [Recovery limits](terminal-resize-results.md#f-recovery) |
| Ubuntu coverage | Edition-aware inventories, root and argument checks, package and builtin help, optional ranks and guidance for unresolved providers. | [Ubuntu handoff](audit-history.md#ubuntu-coverage-handoff-acceptance) · [Coverage audit](ubuntu-coverage-audit.md) |
| Test infrastructure | Focused execution, timing, measured fixture improvements and explicit local selection completed the first four selection phases. Reuse remains conditional. | [Selection evidence](test-selection-plan.md) · [Hosted comparison](audit-history.md#hosted-sharding-comparison-at-v050-alpha) |

## Roadmap phases 1–5

The phase numbers here refer to the former project roadmap. The table covers delivered work only. The [release follow-ups](../ROADMAP.md#release-follow-ups), [provider findings](../ROADMAP.md#unresolved-provider-findings) and [conditional decisions](../ROADMAP.md#conditional-decisions) remain open independently.

| Phase | Finished work | Outcome |
| --- | --- | --- |
| 1 · Release checks | Compared the v0.5 and v0.6 first builds with public artifacts and diagnosed documentation failures. | [Recorded release evidence](#release-and-ci-evidence) separates verified downloads from outstanding decisions. |
| 2 · Navigation and editing | S1–S2, U1–U3, V1–V3 and L1–L4 | Predictable selection and cancellation, visible matches, keyboard help, optional narrow pages, guided Git edits, diagnostics, favourites and Linux Zsh. |
| 3 · Provider evidence | S3 and retained Ubuntu guidance | AWS descriptions stop at unrelated sections. Unsupported forms retain guidance until their provider evidence changes. |
| 4 · Performance | P1 | Measured menu startup and interaction costs and retained only the changes meeting the relevant criteria. |
| 5 · Verification | E1–E3 and full target comparisons | Protected pending delimiters and values, verified actual shell buffers and recorded per-target outcomes. [Editor evidence](audit-history.md#edit-safeguards-and-shell-integration) |

## Through the local v0.7.0-alpha candidate

| ID | User-visible result | Record |
| --- | --- | --- |
| S1 | Opening prefers an exact spelling, then a missing trailing equals sign, then a prefix or ordinary match. The original 608 spelling differences fell to zero across 3,067 checks. | [Opening selection](audit-history.md#s1-initial-option-selection) |
| S2 | Escape restores the original filter, category, selection and reading position during a search edit. | [Cancellation](audit-history.md#s2-search-cancellation) |
| S3 | AWS S3 and EC2 descriptions exclude unrelated examples and output while retaining option guidance. | [Boundaries](audit-history.md#s3-aws-description-boundaries) |
| U1, U2 | The menu explains the match source and shows contextual controls, including remapped keys. | [Match explanations](audit-history.md#u1-search-match-explanations) · [Guide](audit-history.md#u2-keyboard-reference) |
| U3 | Split navigation remains the default. At 60–79 columns, `CLI_HELP_NARROW_MENU=1` enables Categories, Options and Details pages. | [Resize results](terminal-resize-review.md#u3-narrow-navigation-comparison) · [Verification](audit-history.md#u3-narrow-terminal-navigation) |
| P1 | Faster serial cleanup reduced median FFmpeg opening times by 36.2–36.5% and the first `bps` search by 40.6–41.5%. Deferred formatting slowed filtering. | [Timing and decisions](audit-history.md#p1-menu-opening-and-search-latency) |
| V1, V2, V3 | Reviewed Git relationships, value selection and ordered multi-switch proposals with explicit review. | [Git verification](audit-history.md#coordinated-git-milestone) |
| L1, L3 | Readable diagnostics, collection inspection and backup previews preserve passive operation. | [Diagnostics and collections](audit-history.md#diagnostics-and-collection-management) |
| L2, L4 | Private per-command favourites and native Linux Zsh integration. Bash remains the default. | [Both shells](audit-history.md#favourites-and-linux-zsh) |
| E1, E2, E3 | Protected active delimiters and required operands, verified cursor restoration and cancellation in both editors. | [Edit safeguards](audit-history.md#edit-safeguards-and-shell-integration) |
| U4, U5 | Explicit exact jump without reordering search, visible saved status and idempotent favourite actions. The literal replay reached 6,487 rows. | [Exact jump and saved state](audit-history.md#exact-search-and-saved-option-feedback) |
| R1 | Prepared and locally qualified the first v0.7.0-alpha build. Later source drift is tracked separately. | [Candidate scope](release-candidate.md#earlier-v070-alpha-builds) |

## After the candidate

These changes followed the original R1 build. The [R3 local build](release-candidate.md#earlier-v070-alpha-builds) includes them under the same unpublished version.

| ID | Outcome | Record |
| --- | --- | --- |
| V4, P2, T1 | Added reviewed Git log color values, deferred discovery imports for static menus and verified focused selection for 91 fzf cases. | [2,207 cases per target](audit-history.md#git-color-choices-startup-and-fzf-selection) |
| S4, T2, R2 | Rejected malformed Bash replies before editing, made offline inputs reproducible and added source and mode comparisons. R2 exposed the original candidate mismatch. | [2,221 cases per target](audit-history.md#s4-t2-and-r2-verification) |
| U6, V5, H1a | Added spelling filters to both lists, later Git color override guidance and opt-in recent identities for eligible bundled edits. | [2,232 cases per target](audit-history.md#u6-v5-and-h1a-verification) · [Recall comparison](recent-option-usability.md) |
| P3 | Profiled FFmpeg paragraph preparation. Retained the measurement tools and declined the runtime change because opening improved only 6.4–7.5% against a 30% goal. | [Experiment](audit-history.md#p3-verification) |
| P4 | Skipped unrelated prose work during exact-jump lookup. Median application time fell 89–95% for three FFmpeg unit queries in Bash and Zsh. | [2,235 cases per target](audit-history.md#p4-verification) |
| U7 | Clarified empty lists, missed filters, contextual help and save versus remove. All 180 scripted routes preserved selection, action counts and storage access. No human comprehension claim was made. | [2,239 cases per target](audit-history.md#final-u7-offline-runs) |
| U8–U10 | [Scope and refinement](usage.md#narrow-a-search) preserve literal phrases and unit aliases. Both [lists](usage.md#filter-either-list) support all-fields matches for current rows. | [Search and shell verification](audit-history.md#search-ordering-and-privacy) |
| H1b.1–H1b.2 | [Manual favourite placement](usage.md#reorder-favourites) uses one confirmed update with conflict checking. [Privacy controls](usage.md#inspect-or-clear-saved-options) separate passive status, identity inspection and erasure. No change to storage format or automatic collection. | [Runtime costs](menu-cost-measurements.md#search-and-private-list-comparison) |
| S5 | Updated Bash and Zsh widgets pass one bounded request through fd 3 before discovery. Legacy direct calls remain available. | [Protocol and limits](runtime-architecture.md#1-one-alt-h-request) · [Verification](audit-history.md#search-ordering-and-privacy) |
| E4 | Reject excess Zsh reply bytes before updating the line or cursor, including trailing line feeds in both insertion maps. | [Protocol](runtime-architecture.md#1-one-alt-h-request) · [Regression](audit-history.md#editor-and-package-verification) |
| S6 | Exclude copied option lists and interrupted writes from Git and package selection at any depth. | [Release inputs](releases.md) · [Package tests](../tests/test_release_snapshot.py) |
| T3 | Accept an explicit build and pinned upgrade pair in offline audits. Refuse stale inputs and incomplete package results. | [Runner procedure](development.md#exact-package-inputs) |
| R3 | Reconcile executable modes and prepare a fresh local v0.7.0-alpha candidate with the newer features. | [Source comparison and qualification record](release-candidate.md#earlier-v070-alpha-builds) |

## After the R3 build

The [R4 candidate](release-candidate.md#earlier-v070-alpha-builds) incorporates the five changes at `3127347`. These were developed after [R3](release-candidate.md#earlier-v070-alpha-builds) and share its unpublished version.

| Step | Delivered behavior | Evidence |
| --- | --- | --- |
| U11 | [Long queries](usage.md#narrow-a-search) show the edited end in the browser, favourites and recent options. Matching uses the full phrases. | [Display and editor checks](audit-history.md#search-navigation-and-git-guidance) |
| U12 | [Matching categories](usage.md#move-between-matching-categories) use remappable `n` and `N` from filtered Options. Arrows can still reach empty groups. | [Traversal costs](menu-cost-measurements.md#matching-category-scans) |
| H1b.5 | The bundled Git log profile links four mailmap spellings and explains unambiguous overrides. Edits remain explicit. | [Mailmap checks](git-log-manual-inventory.md#mailmap-order) |
| T4 | Two fixed-size filter transitions in successful discovery tests wait for the expected frame. | [Timing and coverage](audit-history.md#search-navigation-and-git-guidance) |
| P5 | The selected category's count and the action bar reuse that draw's filtered selection. | [Matched replays](menu-cost-measurements.md#p5-filtered-rows-within-a-frame) |

The R4 preparation also refreshed [usage media](assets/README.md#capture-evidence), checked the published v0.6 baseline, extended private-file exclusions, aligned contributor guidance and added hosted source and installed ZLE checks. [R4 verification record](audit-history.md#r4-candidate-preparation)

[R5](release-candidate.md#v070-alpha-local-candidate) adds a bounded retry for Ubuntu documentation HTTP 503s. The installed shell widgets and helper are unchanged. [Retry evidence](audit-history.md#ubuntu-documentation-retry)

## Release and CI evidence

See [version policy](versioning.md), [release records](releases.md) and [candidate evidence](release-candidate.md).

The 0.3 series expanded command help. The local v0.4.0-alpha candidate introduced selectable explanation levels and reused shared value formatting on each open. The v0.4.1-alpha candidate skipped unchanged idle frames and shortened serial validation. [Publication was skipped for both](audit-history.md#local-release-verification). [Verified 0.4 patch](../CHANGELOG.md#version-041---alpha) · [Menu performance evidence](ffmpeg-menu-performance-plan.md)

The 0.5 series introduced edition-aware Ubuntu package and builtin help and a command reference for minimal images.

The 0.6 navigation release introduced a three-screen workflow, keyboard scrolling preview and preservation of the reading position during resize. It included APT guidance and a scenario gallery. [Five recorded workflows](menu-demo-storyboards.md) · [Resize verification](terminal-resize-review.md#phase-4--verify-the-accepted-changes-together)

The v0.7.0-alpha candidate moves from navigating help in Bash to reviewing and reusing edits across Bash and Linux Zsh. Users can save exact options, jump to a literal search result and review ordered Git edits before insertion. These workflows and the protections for existing arguments share one minor increment.

| Release or candidate | Change to the working program | Evidence for inclusion |
| --- | --- | --- |
| v0.7.0-alpha (local R5 candidate) | Find, save and review options across Bash and Zsh. | [Candidate](release-candidate.md#v070-alpha-local-candidate) · [Release notes](release-notes-v0.7.0-alpha.md) |
| v0.6.0-alpha (previous) | Navigate help and read option details across terminal sizes. | [Candidate](release-candidate.md#v060-alpha-local-candidate) · [Release notes](release-notes-v0.6.0-alpha.md) |
| v0.5.0-alpha (previous) | Browse Ubuntu package-manager verbs, builtin topics and applicable shipped and optional command help. | [Accepted handoff](audit-history.md#ubuntu-coverage-handoff-acceptance) · [Exact-package verification](release-candidate.md#v050-alpha-local-candidate) |

The recorded v0.6.0-alpha tag matched the first build, release body and all eleven downloads. All three Linux jobs passed. The tag documentation job failed while the main workflow passed. An authenticated local check verified nine outstanding source links, including the cited lines. [Workflow results and retry evidence](audit-history.md#published-v060-alpha-and-documentation-ci)

The v0.5.0-alpha comparison found all eleven published entries matched the superseded `d13b3e6` build. Two entries also matched the corrected first build for `9274a1a`. [Correction and disposition](../ROADMAP.md#earlier-releases-and-ci) remain with the maintainer.
