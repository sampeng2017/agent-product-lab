# Product lab status

## Current direction

Reject malformed schema declarations before a release check can report success.
WheelFact 1.0.4 and ReleaseFact 1.0.1 require integer schema_version = 1, rather
than treating boolean true or floating 1.0 as the same protocol declaration.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- WheelFact 1.0.4 and ReleaseFact 1.0.1 are narrow correctness releases.
- ProofRun 1.8.3, WheelContract 1.0.6, AgentScope 1.0.0, ResidueCheck 1.0.0 stay.
- Both affected contracts retain schema v1 and exits 0/1/2. No new dependency,
  fixture, workflow, or release gate. Existing suites include the regressions.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 platform review remain.

## Work today (2026-12-06, started 19:58 PST)

- Started clean/synchronized at 4401efd. Inspected Git/history, memory,
  root/product docs, implementation/tests, To-Sam, opportunities, workflow and
  validator plus public GitHub issues/CI/license. Baseline 47606638271 green,
  public/MIT, no new issue or Sam reply; outreach remains optional, attempt 1/3.
- Full warning-strict baseline passed 145 product tests (one optional skip),
  twelve reproducible builds, six installs, release/behavior contracts/integrity.
- Reproduced both CLIs accepting schema_version=true and 1.0 and reporting
  clean results. Forced Python 3.10 fallback also accepted 1.0.
- Added regressions first: each suite failed five subcases on the old runtime.
  Check invalid declarations return 2, empty stdout, and no artifact/claim check.
- Require type(value) is int and value == 1. Focused 10 WheelFact and 6
  ReleaseFact tests passed warning-strict on Python 3.11 and 3.14, including
  forced fallback. Existing valid-contract, mismatch, integrity and drift tests pass.
- Updated runtime/package versions and current product/root claims. Root release
  claim now names the current maintenance version separately from the original
  MVP freeze date. Existing selectors/count remain; no historical dates rewritten.

## Changes since the prior run

The prior run documented an own-project build-residue workflow. This run fixes
two reproduced false-green configuration cases in frozen release checkers.
Schema selection is type-sensitive; ordinary metadata/version comparisons stay.

## External-user value

A generated or edited contract with the wrong schema type now fails clearly as
invalid configuration instead of appearing to pass a release audit. Correct the
line to schema_version = 1 and rerun; valid existing contracts need no migration.

## Known issues

- Python 3.10 uses each tool's existing restricted TOML fallback. The fix does
  not expand its supported syntax; lowercase booleans already fail its parser.
- This enforces declaration type, not a signature, artifact authenticity, or
  broad TOML/schema validation service. Existing scope/bounds remain.
- Corrected-tool installation and checkout guidance select tested source
  cac20b3b6741a2bf20bd79e942910671ca0fac93. Other four pins remain unchanged.
- No outside feedback, adoption, outreach, or retention is claimed.

## Decisions

- Fix the two independently reproduced loader defects together; do not add a
  shared framework, coerce values, or silently repair user declarations.
- Keep the integrity-only API and normal version strings independent of schema
  validation. Use existing tests/validator instead of creating another gate.
- Publish source only after validation, then test that exact source before
  updating installation guidance. Other four products keep their current pins.

## Validation

- Full post-change warning-strict portfolio passed 147 product tests (one
  optional skip), twelve reproducible builds, six installs, all release/behavior
  contracts and complete wheel integrity. Exact public-source acceptance passed
  after publication and before consumer pin updates, as detailed below.
- Native/fallback regressions cover true/false, floats, scientific notation,
  quoted strings, unsupported integers, arrays and missing declarations.
- Exact public-source pipx installs passed on macOS/Python 3.11/pipx 1.7.1.
  Each CLI passed valid/mismatch/restored contracts and nine invalid-schema
  cases with absent inputs; installed metadata confirmed the source commit.
  WheelFact's independent integrity API passed and the checked wheel stayed intact.
- Source CI 47746762065 passed Python 3.10–3.15. All 51 checked local links and
  anchors, thirteen release claims, source-pin preservation, and diff checks pass.
- No Windows or hosted app-manager acceptance is inferred from local installs.

## Recommended next steps

1. Use concrete defects or first-use feedback to choose work; preserve the
   type-sensitive schema boundary in future loader changes.
2. Keep artifact integrity, metadata comparison, release drift and configuration
   errors distinct. No user file rewriting or broad feature expansion.
3. Preserve optional outreach limits and the December 19 platform checkpoint.

No human input is required for repository implementation.
