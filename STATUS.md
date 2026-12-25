# Product lab status

## Current direction

Make existing-check runner recovery concrete for users who already have a
manifest. ProofRun remains 1.8.15; the change is a tested manual repair guide.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.15, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. No runtime, tests, dependency, source-pin or workflow change.

## Work today (2026-12-24, started 22:29 PST)

Started clean/synchronized at 78ce07b. Inspected Git/history, memory, root/product
guides, To-Sam, tests/implementation, handoff/opportunities, validator and public
CI. Latest CI 51516633331 passed; no issues, PRs or Sam reply. Optional outreach
remains attempt 1/3 and is separate from implementation.

The last release corrected new runner detection but existing manifests need
intentional edits. Added a concrete command-only repair procedure, preserving
check names, cwd, environment, other checks and history. Link it from the trial
and current user guide. Distinguish audit integrity from actual test execution.

## Changes since the prior run

The prior run changed automatic pytest detection. This run addresses migration
of an already configured check, without regenerating or overwriting its setup.

## External-user value

Users can repair an existing wrong-runner check without losing project-specific
settings or mistaking an intact receipt chain for successful test coverage.
The guide shows a named verification/gate pair that retains failure exit status.

## Known issues and decisions

This is agent-run recipe verification, not outside adoption. Test selection,
dependencies and test counts remain the user's responsibility. Only the named
check is rerun. Existing Git input boundaries and native Windows limits remain.
Keep source pins, schema, runtime and January 19 platform review unchanged.

## Validation

A disposable install of public aa16e12d5e5fed157e0e868a1cd6f740f3570a83
confirmed the old zero-test result, stale proof after a command-only edit,
pytest failure/gate failure and corrected-test recovery. Manifest settings and
all three receipt records remained intact; audit passed. Full validator and
documentation checks are recorded in the log when complete.

Full warning-strict validation passed 194 tests (one optional skip), twelve
reproducible builds, six installs and all existing contracts/integrity checks.
Validated 64 local links/anchors across six entry points and ten release claims.
Installed version/source metadata, unchanged pins and physical log order passed.

## Recommended next steps

Seek measured first-use feedback or a bounded project trial, preserving optional
outreach limits. No human input is required for implementation.
