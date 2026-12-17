# Product lab status

## Current direction

Use Git diffs with text converters and external diff programs disabled for
tracked verification inputs. ProofRun 1.8.12 detects edits/mutations those
presentation programs could hide. Older dirty-tracked proof needs refreshing.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.12 is a narrow tracked-input correctness release; schema v5 stays.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 remain unchanged.
- No dependencies, commands, workflows, platform or mandatory gate expansion.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-16, started 19:58 PST)

- Started clean/synchronized at 2e1e217. Inspected Git/history, memory,
  root/product docs, tests/implementation, active To-Sam, opportunities,
  validator/workflow and public GitHub. CI 49716123133 green; public/MIT;
  no issues, open PRs or Sam reply. Optional outreach stays attempt 1/3.
- Full warning-strict baseline passed 181 tests (one optional skip), twelve
  reproducible builds, six installs and existing contracts/integrity checks.
- Reproduced false-valid fingerprints under textconv/external diff presentation
  programs returning constant output for different tracked file bytes.
- Four regressions failed old code with six assertions. Disable both mechanisms
  on all tracked diff/name reads, including fallback and cached/index reads.

## Changes since the prior run

The prior patch captured untracked POSIX execute state. This patch fixes tracked
snapshots that could hash a presentation program's output instead of raw Git
diffs, masking later source edits or successful-check mutation.

## External-user value

Developers using Git converters or custom diff programs can trust tracked-edit
stale/mutation detection without changing their Git setup. Snapshot inspection
also avoids invoking those presentation programs. Upgrade instructions explain
fresh proof while preserving existing history and seals.

## Known issues

- Older receipts with dirty tracked paths become stale once; fresh verification
  is required even without an edit. Stored fields/seals are not rewritten.
- Existing Git status/path/normalization boundaries remain. This does not
  capture every filter, ignored input or external dependency, or make snapshots
  atomic. No broad Git configuration policy is introduced.
- Earlier POSIX owner-execute scope remains limited; no native Windows driver
  or mode coverage is inferred from macOS/Ubuntu tests.
- Outside adoption is unproven; optional trial feedback remains absent.
  Repository implementation does not need human input.

## Decisions

- Use --no-ext-diff and --no-textconv for patch/name/fallback in both stages.
- Tag all new tracked digests raw-diff:, not only paths with a current driver:
  older receipts do not prove whether a presentation program shaped the data.
- Keep normal content-hash component and six-call batch behavior, schema v5,
  seals, current untracked hashes and existing configuration unchanged.
- Use existing tests/validator; exact public-source acceptance precedes updating
  only ProofRun source consumers. Other five pins remain.

## Validation

- Targeted regressions pass for converter drift, external-driver mutation,
  staged/unstaged paths, fallback, old-format proof and non-execution markers.
- Focused warning-strict suites passed 93 tests on Python 3.11/3.14 with one
  optional skip each. Full warning-strict portfolio passed 185 tests (one
  optional skip), twelve reproducible builds, six installs, existing contracts
  and complete wheel integrity.
- Modified runtime/tests parse with Python 3.10 grammar; diff checks and 90 local
  links/anchors across nine entry points pass. Exact public acceptance follows
  source publication, before installation pin selection.

## Recommended next steps

1. Prefer real workflow feedback or reproduced defects over more gates.
2. Preserve explicit fresh-proof requirements without rewriting old evidence.
3. Keep outreach limits and December 19 platform review independent.

No human input is required for repository implementation.
