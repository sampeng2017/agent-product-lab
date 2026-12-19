# Product lab status

## Current direction

Remove generated Python CI setup friction found in a pinned real-project trial.
ProofRun 1.8.14 installs conventionally marked packages and nested test
requirements in generated workflows. Existing evidence comparisons stay stable.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.14 is a Python scaffold setup correction; schema v5 stays.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 remain unchanged.
- No runtime dependency, new command, portfolio gate or platform expansion.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-18, started 20:04 PST)

- Started clean/synchronized at 7924c00. Inspected Git/history, memory,
  root/product docs, tests/implementation, To-Sam, opportunities, workflow,
  validator and public GitHub. CI 50223472176 green; public/MIT;
  no issues, open PRs or Sam reply. Optional outreach stays attempt 1/3.
- Full warning-strict baseline passed 189 tests (one optional skip), twelve
  reproducible builds, six installs and existing contracts/integrity checks.
- Chose a real third-party project trial over another synthetic-only check:
  Tomli-W 1210bb6f5708a4dc084cc3deb4a3a3e3939f4d6d, public/MIT, isolated clone.
- The current public generator proposed pytest alone. Replaying that setup
  failed collection with missing tomli_w; upstream CI installs the package and
  tests/requirements.txt. Corrected setup passed 269 tests, two expected failures.
- Three regressions had two old-code failures. Extend conventional detection;
  keep preview generation free of build/install execution.

## Changes since the prior run

The prior patch fixed Git path selection. This run removes a real generated-CI
bootstrap blocker, without changing receipt schema, hashes or freshness policy.

## External-user value

A maintainer can generate useful Python CI for a conventional source-layout
package without manually discovering the omitted package/test dependency step.
A public pinned trial explains the failure, correction and limits. Generated
steps remain reviewable and existing workflows stay protected.

## Known issues

- Package detection uses setup.py or a standard build-system header, not full
  TOML/package-manager semantics. Customize nonstandard workspaces and groups.
- Local test environments are still user-managed. Generated setup runs in CI,
  not during init, dry-run or local verification.
- The trial is agent-run on third-party source. It establishes neither outside
  adoption nor a complete run of upstream's lint/coverage/OS matrix.
- Dependency versions are upstream's declared constraints, not a new lockfile.
- Existing Git input/snapshot and native Windows limits remain.

## Decisions

- Include tests/requirements.txt after existing root requirement files.
- Add the local package to the same generated pip step only with conventional
  packaging markers. Tool-only pyprojects retain their current setup.
- Detection never executes setup.py/build hooks; review before committing CI.
- Keep explicit custom commands opaque. Preserve existing files and raw/literal
  Git safeguards; add no mandatory gate or benchmark dependency.
- Publish/accept exact public source before updating only ProofRun consumers.

## Validation

- Focused warning-strict suites passed 100 tests on Python 3.11/3.14 with one
  optional skip each. Full warning-strict portfolio passed 192 tests (one
  optional skip), twelve reproducible builds, six installs, existing contracts
  and complete wheel integrity.
- Modified code/tests parse with Python 3.10 grammar. Final checks cover 102
  local links/anchors across ten entry points, release claims and diff checks.
- Public source cae236a42ada90f067511b86d2fadcb863c35db6 installed through pipx
  1.7.1/Python 3.11 on macOS; module version/direct-source metadata match.
- Actual public dry-run emitted correct setup without writes; existing files
  were protected. Original suite passed, an added failing test staled/failed
  proof, and correcting that trial-only test restored 270 passes/valid proof.
- Old history prefix/audits remained valid. An actual 1.8.13 dirty-tracked
  receipt stayed VALID unchanged; no new upgrade-staleness policy.
- Source CI 50442321106 passed all Python 3.10–3.15 jobs. Only ProofRun consumers
  advance; prior install anchors and other five source pins remain.
- Original upstream suite after corrected setup: 269 passed, 2 xfailed locally.

## Recommended next steps

1. Prioritize measured first-use friction or actual feedback over new gates.
2. Keep the pinned real-project report separate from outside adoption claims.
3. Preserve outreach limits and December 19 platform review.

No human input is required for repository implementation.
