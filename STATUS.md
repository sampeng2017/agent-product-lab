# Product lab status

## Current direction

Offer a shorter first ProofRun trial for developers who already have a trusted
command: run it directly, gate its named receipt, and rerun without creating a
manifest. ProofRun remains 1.8.14 with schema v5.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six products remain maintained: ProofRun 1.8.14, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. Runtime, tests, dependencies, source pins and workflows stay.

## Work today (2026-12-21, started 20:22 PST)

Started clean/synchronized at b682086. Inspected Git/history, memory, root/product
guides, active To-Sam, code/tests, handoff/opportunities, validator and public CI.
Latest CI 50578776764 passed; public/MIT; no issues, open PRs or Sam reply.
Optional outreach remains attempt 1/3; implementation is not blocked.

The trial guide required configuration even for a known command, although the
existing run command supports a one-off receipt. Added a no-manifest route to
the trial and linked it from both READMEs. Explain immediate execution, unused
names, dependencies, named gates and repeating run rather than verify.

## Changes since the prior run

The prior run improved command-reference navigation and completed the platform
review. This run removes a configuration step from the first-use route using
existing functionality; reusable configuration remains available.

## External-user value

Developers can evaluate freshness tracking around an existing command without
creating a manifest or workflow. The guide distinguishes successful execution
from usefulness and asks whether the gate changed an actual decision.

## Known issues

This is documentation of existing capability, not independent user feedback.
Outside adoption remains unproven. Actual commands need correct dependencies,
select real tests and may have effects. Existing Git-boundary, packaging marker
and native Windows limits remain.

## Decisions

Use the existing run/status/audit interface; add no command, gate or dependency.
Keep configuration for reusable checks, and never overwrite existing setup for
a trial. Preserve source pins and the January 19 platform review.

## Validation

Installed public source cae236a42ada90f067511b86d2fadcb863c35db6 in a disposable
pipx environment. A native one-test Git project passed, became STALE after an
edit, failed verification/gate with a failing assertion, then recovered VALID.
Audit stayed intact; no manifest/workflow or Git-visible setup changes existed.
Full warning-strict baseline and documentation checks are recorded in the log.

Full validation passed 192 tests (one optional skip), twelve reproducible builds,
six isolated installs and existing contracts/integrity checks. Documentation
checks passed 56 local links/anchors across five changed entry points and ten
release claims. Source pins and chronological log append were verified.

## Recommended next steps

Seek measured first-use feedback or another bounded project trial. Preserve
optional outreach limits and the January 19 platform review. No human input
is required for repository implementation.
