# Product lab status

## Current direction

Make ResidueCheck useful on an adopter's actual build. A copyable own-project
recipe keeps intentional wheel/cache/log output outside the scan and separates
successful-build residue from command failure.

## Product shape

ReleaseFact v1.0.0 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ResidueCheck stays 1.0.0, WheelContract 1.0.6, ProofRun 1.8.3, AgentScope 1.0.0.
- All runtime sources, schemas, pins, workflows, and gates unchanged.
- Existing command-only replays and exact-artifact handoff remain available.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 platform review remain.

## Work today (2026-12-05, started 19:58 PST)

- Started clean/synchronized at 57eff7c. Inspected Git/history, memory,
  root/product docs, implementation/tests, To-Sam, workflow/validator and public
  issues/CI/remote. No new reply or issues; baseline 47477614459 green. GitHub
  detects the public repository's MIT license.
- Warning-strict baseline passed 145 product tests (one expected optional skip),
  twelve reproducible builds, six installs, all contracts and wheel integrity.
- Reproduced a local setuptools build passing while Git status stayed empty
  and six ignored files were created. A stable repeat was clean; rebuilding
  stale ignored PKG-INFO reported one modification.
- Added docs/BUILD_RESIDUE.md: caller-owned build requirements, output outside
  the scan, wrapper status capture under set -e, residue versus command failure,
  literal exclusions, scan bounds and boundary-only observations.
- Linked the recipe from root/install/ResidueCheck entry points. No lab checkout
  is required to use it on an existing package.

## Changes since the prior run

The prior run removed duplicate checker installation from WheelContract's
replay. This run supplies an own-project ResidueCheck workflow rather than
another replay or release gate. No runtime or source pin changed.

## External-user value

Maintainers can identify the exact ignored files a successful build leaves or
changes without confusing intended wheel/log output with source-tree residue.
The guide explains what to inspect next and how to preserve the checker result.

## Known issues

- Recipe acceptance is macOS / Python 3.11 / setuptools 78.1.0. No Windows,
  arbitrary-backend, or hosted-recipe coverage is inferred.
- Caller must provide pip and the project's declared backend; checker
  installation does not provision build requirements.
- The scan observes its bounded root at command boundaries. It does not detect
  restored transient writes, clean old files, or roll back a command.
- Timestamp-only and directory-only changes are not reported. File contents,
  permission bits, and link state form the comparison, rather than every write.
- No new mandatory gate or persistent fixture. Live recipe checks are separate
  from the 145 product tests and existing root CI.
- No outside users, feedback, outreach, issue posting, or demand claim.

## Decisions

- Reuse the existing sample only in owned temporary acceptance copies. Do not
  add a replay framework or require adopters to clone the lab.
- Keep outputs and exclusions explicit. Do not hide metadata or clean user
  files to obtain a green result; a measured build can intentionally leave files.
- Preserve the public 1.0.0 pin and runtime; documentation fixes the first-use gap.
- Optional outreach approval is unrelated to repository implementation.

## Validation

- Seven public-pin installed groups passed: fresh build, stable repeat, modified
  ignored metadata, command exit 7, preflight bound, clean no-op, and post-command
  scan bound with command effects preserved.
- Boundary probes confirmed timestamp/empty-directory changes stay clean and a
  regular-file permission change is reported. Public guide/reference state it.
- Exact Markdown shell blocks passed fresh/repeat/modified builds under /bin/sh
  with set -eu and paths containing spaces. Wheel/cache/log output remained
  outside the root; ignored-path diagnostics matched the Git rule.
- Full baseline passed as above. All 57 checked local links/anchors across seven
  entry points/handoffs, ten release claims, and diff checks passed. Caller
  Python had setuptools 78.1.0 and no residuecheck module. Fixture, runtime,
  contract, validator, and workflows remain intact.

## Recommended next steps

1. Select the next change from actual first-use failures rather than add examples
   merely to cover every tool.
2. Preserve caller/checker/target boundaries and explicit inspection scope.
3. Read genuine feedback; keep outreach limits and December 19 platform review.

No human input is required for repository implementation.
