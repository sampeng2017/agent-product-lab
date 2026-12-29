# Product lab status

## Current direction

Explain when ProofRun adds useful local evidence and when a user should keep
existing test/CI controls. ProofRun remains 1.8.16 with schema v5.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. No runtime, test, dependency, source-pin or workflow change.

## Work today (2026-12-28, started 20:10 PST)

Started clean/synchronized at f73ec3d. Inspected Git/history, memory, root/product
guides, To-Sam, code/tests, handoff/opportunities, validator and public GitHub.
CI 52236358890 passed; no issues, PRs or Sam reply. Outreach remains attempt 1/3.

The portfolio bullet led with its latest error-message patch, rather than the
local evidence/handoff job. Replaced that with stable supported behavior and
added a fit/limits comparison before product quick start. Link the decision
from the trial so a user can choose before installing or adding a gate.

## Changes since the prior run

The prior run shortened execution routes. This run clarifies the decision to
try a route at all and the limits of a VALID result.

## External-user value

Users can compare their current evidence needs with what local receipts supply,
and avoid treating Git freshness as coverage of ignored or external inputs.
Keeping an existing adequate workflow is a legitimate trial result.

## Known issues and decisions

This is positioning grounded in existing behavior, not proof of demand. An
ignored local input can change while old proof stays valid. Existing Git/input,
runner, storage and native Windows limits remain. No new policy engine, gate,
tracking claim or adoption claim is introduced. Preserve January 19 review.

## Validation

Native smoke used runtime/test source identical to pinned public 2fc9ba9.
Changing an ignored configuration left old proof valid while rerunning its
actual test failed; restoring it and editing a Git-visible file staled proof.
Fresh verification recovered valid proof. Full/document checks follow below.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 59 local links/anchors across five entry points, ten release claims,
unchanged source pins and chronological append. Completion extended into
December 29 and exceeded the requested timebox.

## Recommended next steps

Seek actual first-use feedback or a bounded real-project trial. Preserve optional
outreach limits; no human input is required for implementation.
