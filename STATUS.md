# Product lab status

## Current direction

Continue independently verifiable repository work; outreach approval is separate.
ProofRun 1.8.3 fixes a reproduced first-use traceback when Git cannot be started,
returning an actionable setup error without running the check after failed
initial preflight. No outreach or adoption claim is made.

## Product shape

ReleaseFact v1.0.0 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun advances to 1.8.3 for a concrete CLI correctness/usability defect.
- Other five runtimes, schemas, dependencies, and source selections unchanged.
- Receipt schema v5, hashes, audit/history, gates, and Ubuntu 24.04 baseline stay.
- Platform review remains due December 19 or an earlier trigger.

## Work today (2026-12-02, started 20:06 PST)

- Started clean/synchronized at abe534f. Inspected memory, Git/history,
  README/status/log/handoff, selected product docs/tests/source, active To-Sam,
  public feedback/CI/remote, and the workflow/validator.
- No Sam reply or public issue submissions; baseline CI 44673015509 green.
- Following Sam's blocked-status question, stopped treating the unanswered
  optional trial request as an implementation blocker. No outreach consent.
- Reproduced a real missing-PATH Git traceback in run, verify, JSON verify,
  strict status, and report. Added failing real-child CLI regressions first.
- Wrap only Git process-start OS errors in GitInvocationError. CLI main catches
  that specific class and returns setup exit 2 with Git/PATH/directory guidance.
- Preserve Git-free help/audit/history/init preview, no check/no receipt after
  initial snapshot failure, and normal missing-verifier exit 127.
- Updated runtime/package version, current release claims, and README/index.
  Public-source installation passed; ProofRun consumer pins now select c53ef4f.

## Changes since the prior run

The prior update completed platform maintenance and asked about one voluntary
trial. That request still concerns outreach only; local improvements do not
depend on its answer. This run implements a reproduced onboarding error fix.

## External-user value

Users get an actionable missing/unlaunchable-Git setup error instead of a Python
traceback. They can still inspect existing receipt history/audit offline, and a
failed initial Git preflight does not execute the verification command.

## Known issues

- Git launch failure (setup 2) is distinct from Git reporting unavailable
  repository context (stale strict gate 1). No automatic installation or Git init.
- A later Git failure after a command ran does not undo command side effects.
- Receipt/authentication/ignored/transient mutation and platform limits remain.
- No actual outside trial, demand result, outreach, or issue posting occurred.
- To-Sam request remains attempt 1/3; silence is not consent or a code blocker.
- Intended timebox was exceeded; finish publication safely rather than adding work.

## Decisions

- Keep exception handling narrow to Git process-start failures, not all errors.
- Preserve receipt bytes/schema and ordinary command failure semantics.
- Do not add another gate or feature merely because feedback is absent.
- Treat outreach approval and in-repository implementation as separate authority.

## Validation

- Missing-Git regression failed before correction.
- All 57 ProofRun tests passed on Python 3.11/3.14 (one optional skip each).
- Modified runtime/tests parse with Python 3.10 grammar.
- Warning-strict portfolio passed 145 tests (one optional skip), twelve
  reproducible builds, six installs, all contracts and wheel integrity.
- Exact public c53ef4f installation passed version/source identity, all five
  missing-Git CLI paths, no check/receipt on initial failure, normal Git-backed
  verification, offline inspection, sealed-history preservation, and child exit 127.
- Existing installed stale-proof replay passed; other five source pins unchanged.
- All 78 local links/anchors, exact consumer pin checks, seven release claims,
  and diff checks passed. No new gate or outreach action was added.

## Recommended next steps

1. Keep ProofRun consumers aligned with its tested correction revision.
2. Continue concrete local improvements and read genuine feedback; do not wait
   on optional outreach approval to work in this repository.
3. Retain privacy/no-outreach boundaries and December 19 platform review.

No human input is required for repository implementation.
