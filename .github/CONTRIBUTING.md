# Contributing

[Project overview](../README.md) · [Documentation index](../docs/README.md) ·
[Architecture and validation](../docs/development.md)

## Reports and proposals

Bug reports should identify the project revision or package, Linux distribution,
Bash or Zsh version, editing mode, Python version, and a minimal reproduction with synthetic arguments. Describe
expected behavior and observed buffer, cursor, or display changes separately.
Feature and compatibility requests should explain the intended interaction.
Command requests should identify the implementation, version, route, and public
documentation where available.

For Ubuntu coverage reports, identify the image, exact invocation and package or
snap revision. Include the builtin spelling or executable path when names overlap.
For a guidance-only menu, cite the source that establishes the option owner,
spelling and argument position. [Provider findings](../docs/ubuntu-coverage-audit.md#phase-2-follow-up-on-retained-guidance)

Credentials, private paths, command histories, saved option lists, raw captures and unredacted
diagnostic reports should remain local. Summaries of reason codes and relevant
configuration choices are usually sufficient. See
[passive diagnostics and privacy boundaries](../docs/diagnostics.md).

## Local changes and validation

The browser supports Linux Bash 4.4+ and Zsh 5.9+ with ZLE. Use Python
3.10+ with `curses` and a UTF-8 terminal of at least 60×16 cells. Installation
requires Bash and Readline resize recovery uses `stty`. Linux sessions under WSL can provide the development
environment. Follow applicable repository instructions and keep changes focused
on the described problem.

Choose open work and its acceptance criteria from the [roadmap](../ROADMAP.md#remaining-work).
For command-help changes, follow the [batch audit procedure](../docs/development.md#auditing-command-help).
The [sandbox guide](../docs/development.md#isolated-local-debugging) covers testing
working-tree edits, including new fixtures. Local iproute2, fzf and yq audits can use
the impacted suite. Record the target, selected tests, required fixtures and any
fallback to full discovery. Hosted CI runs the complete suite on each target.

For a local release candidate, combine the finished changes before freezing the
source. Use the first reproducible build for one full offline run on each target.
Use the [exact-package runner](../docs/development.md#exact-package-inputs)
with the v0.1.1-alpha fixture. Record installed Bash and Zsh, upgrades,
removal, restoration, all skip reasons and the [candidate checklist](../ROADMAP.md#local-v070-alpha-candidate).

Run relevant checks from the repository root. For runtime changes, the full
validation entry point is:

```bash
bash tests/run.sh
```

GCC, Git, tmux and Zsh 5.9+ are required for complete Linux verification. The
[development guide](../docs/development.md#source-layout-and-validation) describes
the test environment, focused suites, and evidence limits. Documentation-only
changes can use link and rendered-content checks appropriate to the edited files;
the [documentation workflow](../docs/development.md#continuous-integration)
documents the pinned link checker.

For Git ignore and attribute changes:

```bash
python3 -B -m unittest discover -s tests -p test_repository_config.py -v
git diff --check
```

For numerical-description inventory changes, run:

```bash
python3 -B scripts/inventory_numerical_descriptions.py --check --summary
python3 -B -m unittest discover -s tests -p test_numerical_inventory.py -v
```

The [inventory guide](../docs/numerical-inventory/README.md) defines source
coverage, counting rules, review identities, and unresolved work. New or changed
entries require review before their annotations or fingerprints are updated.
Reconciliation checks annotation integrity; it does not establish correct units.
The implemented [numerical contract](../docs/numerical-value-contract.md) supplies
the separate structural and completeness APIs. Record reviewed and
unresolved coverage separately. A complete local inventory can contain source
paths and raw-help excerpts; share the summary rather than the full report.

For maintained command/category/option/keyword/component or fixture changes,
also run the offline prospective numerical gate:

```bash
python3 -B scripts/check_numerical_coverage.py --summary
python3 -B -m unittest discover -s tests -p test_numerical_coverage.py -v
```

The [coverage policy and contributor workflow](../docs/numerical-inventory/step7-enforcement.md)
defines classification, metadata, provenance, display/search propagation and
exact exceptions. New and relevant changed content cannot inherit legacy debt.
Inspect full diagnostics without `--summary`; resolve heuristic disagreements
through source review rather than guessed units. Current prospective success
does not by itself establish full maintained completeness. Run strict mode
separately with `python3 -B scripts/check_numerical_coverage.py --mode strict --summary`.
The [debt-resolution account](../docs/numerical-inventory/debt-resolution.md)
records the zero-debt maintained baseline; preserve it without adding exemptions.
Raw external captures need explicit census review,
not fabricated verified contracts. Runtime legacy loading remains compatible.

For changes crossing numerical parsing, cache, authoring or presentation owners,
run `python -X utf8 -B -m unittest discover -s tests -p test_numerical_integration.py -v`.
The [integrated verification guide](../docs/numerical-inventory/step8-verification.md)
maps criteria to evidence and distinguishes passive success from native/platform
acceptance. A small repair needs a demonstrated failing guarantee and a regression
test; unresolved numerical migration must not be hidden by expanding debt.

Keep tests independent of real operational workloads. Browsing or inserting help
must leave the pending command unexecuted. Fixed help/version/manual probes have
separate [execution boundaries](../docs/discovery-and-safety.md). Terminal changes
require rendered evidence in addition to logical buffer assertions; recorded
versions and environments limit the scope of those results.

### Focused verification

Apply checks relevant to the changed behavior rather than reporting unrelated
suites as evidence for a different boundary.

| Changed area | Evidence to include |
| --- | --- |
| Terminal interaction | Visible cells, cursor, alternate screen, scrollback, and relevant resize/reopen behavior; mixed-width text and delayed key sequences for display/input changes |
| Menu performance | Command route, data source, display level (Simple, Detailed or Expanded), baseline and candidate on the same host, and parity of visible text, search results and insertion. See the [measurement procedure](../docs/ffmpeg-menu-performance-plan.md#before-and-after-measurement). |
| Compatibility and argument syntax | Captured implementation/version, fixed documentation requests, exact option names, attached values, declared bundles, argument/child boundaries, driver activation/precedence, and unchanged legacy defaults |
| Diagnostics and caching | Privacy, absence of target processes and writes in passive modes, provenance, redaction, and relevant cache invalidation |
| Collection or update recovery | Stale evidence, concurrent edits, uncertain locks, unsafe paths, interruptions, and preservation of original bytes |
| Repository configuration | Root and nested ignore rules, visible maintained fixtures/templates/releases, binary attributes and editor exclusions, workflow lint, strict failure handling, and explicitly scoped uploads |
| Numerical inventory | Independent counts, automatic discovery beyond sentinels, stable identities, annotation reconciliation, deterministic passive generation, and explicit semantic uncertainty |
| Numerical coverage | Prospective gate, shared contract diagnostics, exact debt/exception invalidation, omission/growth mutations and actual display/search propagation; strict readiness and factual verification remain separate |
| Release preparation | Exact candidate source manifest, checksums, actual-package lifecycle checks, and installed rendered adapter evidence; rebuild after changing included inputs and distinguish local candidates from publication |

## Generated files and release inputs

Use `.cache/` for downloaded tools and local environments, `tests/reports/` for
test/capture evidence, `dist/` for local release builds, and `generated-help/` for
checkout-local generated collections. Maintained help fixtures and public
documentation media remain trackable. The
[media guide](../docs/assets/README.md) explains actual terminal capture and
regeneration; screenshots and recordings should reflect observed behavior.
Inspect changed assets in rendered documentation, including complete GIF playback
and a narrow viewport. Keep an asset inventory with source/workflow mappings,
current versus historical status, regeneration commands, and verification limits.
When a test adds a temporary-directory prefix, keep `.gitignore`, the link-scan
exclusions in `lychee.toml`, and release selection in `scripts/build_release.py`
consistent. Check both excluded temporary content and retained public media.

Numerical inventory facts belong in `tests/reports/numerical-inventory/`.
The guide and `docs/numerical-inventory/review.json` are maintained inputs and
remain visible to Git. Inventory test sessions use ignored `.cache/` snapshots;
`cli-help-inventory-*` directories are also excluded at any depth. Matching
release-source and link-scan rules exclude disposable inventory sessions.

Git ignore rules do not remove tracked files or control release packaging.
Inspect the diff and selected files before submitting. Preserve historical
release artifacts; new builds belong in a separate output directory. See
[release provenance and validation](../docs/release-candidate.md).

## Pull requests

Explain the concrete problem and resulting behavior. Include the checks actually
run, their results, and material compatibility limits. Distinguish fixture tests,
live help probes, rendered terminal checks, package checks, and hosted CI results.
Repository configuration changes should report ignore/attribute checks and
workflow validation when relevant. Local builds and local tests do not establish
publication or a passing hosted workflow.
