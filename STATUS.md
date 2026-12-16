# Product lab status

## Current direction

Bind untracked script evidence to POSIX owner-execute state. ProofRun 1.8.11
rejects stale/mutated proof when that bit changes even if file bytes do not.
Older content-only fingerprints for untracked regular files become stale once.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.11 is a narrow input-fingerprint correctness release; schema v5.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 remain unchanged.
- No dependencies, CLI, workflow or mandatory gate expansion.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-15, started 19:58 PST)

- Started clean/synchronized at 9156337. Inspected Git/history, memory,
  root/product docs, tests/implementation, active To-Sam, opportunities,
  validator/workflow and public GitHub. CI 49461430523 green; public/MIT;
  no issues or Sam reply. Optional outreach stays attempt 1/3.
- Full warning-strict baseline passed 177 tests (one optional skip), twelve
  reproducible builds, six installs and existing contracts/integrity checks.
- Reproduced false-valid proof after an untracked passing script lost execute
  permission; actual execution failed. The installed current public release
  reproduced it too. Prepared real old receipts for cross-version acceptance.
- Four regressions failed old code (eight assertions), then passed the fix.
  Include owner-execute state from fstat on the open content handle.

## Changes since the prior run

The prior patch rejected non-object history records. This run fixes incomplete
input fingerprints that could retain VALID after script execution semantics
changed, or accept permission mutation during a successful check.

## External-user value

A developer cannot rely on older passing proof after an untracked script loses
or gains owner-execute permission. In-check changes are identified by path.
Upgrade guidance explains why fresh verification is needed without deleting
old evidence or changing permissions merely to satisfy the gate.

## Known issues

- POSIX owner-execute only: not all mode bits, ACLs or ownership. Windows
  fingerprint behavior is unchanged; native Windows mode coverage is unproven.
- Older POSIX receipts containing untracked regular files become stale once.
  Their stored fields/seals remain intact; history/audit still work.
- This is not an atomic filesystem snapshot. Existing races between Git status,
  path/link selection and content reads are not eliminated.
- Tracked files retain existing Git-diff behavior/configuration. Ignored/external
  inputs remain outside the Git-visible input boundary.
- Outside adoption remains unproven. Optional trial feedback is absent;
  implementation is not blocked on human input.

## Decisions

- Tag both executable/non-executable POSIX regular files. Leaving the latter in
  the old format could let old executable proof match again after mode removal.
- Keep content hash component, symlink fingerprints, streaming, schema and seals.
- Read mode from the same descriptor as bytes; metadata failure is an incomplete
  snapshot error, not guessed permission state.
- Use existing tests/validator; exact public-source acceptance precedes updating
  only ProofRun source consumers. Other five pins remain.

## Validation

- Targeted regressions pass for both directions/core.filemode settings,
  mutation, legacy fingerprints, metadata failure and readable-mode controls.
- Focused warning-strict suites passed 89 tests on Python 3.11/3.14 with one
  optional skip each. Full warning-strict portfolio passed 181 tests (one
  optional skip), twelve reproducible builds, six installs, existing contracts
  and complete wheel integrity.
- Modified runtime/tests parse with Python 3.10 grammar. Final checks cover 89
  local links/anchors across nine entry points, release claims and diff checks.
- Public source 8d7150d32a3ddc498fdaec423e6fd4b1f51a175b installed through pipx
  1.7.1/Python 3.11 on macOS; module version/direct-source metadata match.
- Actual public 1.8.10 receipts with executable/plain untracked inputs became
  stale; old clean tracked-only proof stayed valid. Old bytes/audits remained
  intact, and fresh verification restored valid evidence.
- Installed CLI passed both mode directions/core.filemode settings, mutation
  path/result checks and the stale-proof replay. Actual directly executed and
  self-chmod scripts reproduced old false-valid/success and were corrected.
- Source CI 49715475343 passed all Python 3.10–3.15 jobs. Only ProofRun consumers
  advance; previous installation anchors and other five source pins remain.

## Recommended next steps

1. Prefer actual user workflow feedback or reproduced defects over new gates.
2. Preserve the explicit one-time upgrade stale state; never rewrite old proof.
3. Keep outreach limits and December 19 platform review independent.

No human input is required for repository implementation.
