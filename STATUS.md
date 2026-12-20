# Product lab status

## Current direction

Make ProofRun's current commands easier to reach and keep its tested installation
platform guidance current. Historical corrections now have a separate linked
maintenance page. ProofRun remains 1.8.14 with schema v5.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.14, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. No runtime, dependency, source-pin, workflow or gate change.

## Work today (2026-12-19, started 20:00 PST)

Started clean/synchronized at a89960a. Inspected Git/history, memory, root/product
docs, tests/implementation, active To-Sam, opportunities, validator/workflow and
public GitHub. Latest CI 50443057422 passed; public/MIT; no issues, open PRs or
Sam reply. Optional outreach remains attempt 1/3, separate from implementation.

Completed the platform review due today using current upstream catalog and
Python lifecycle sources plus actual six-job setup logs. Retain supported
ubuntu-24.04; upstream now maps ubuntu-latest to 26.04. No untested OS promotion.
Next review: January 19, 2027 or an earlier documented trigger.

Moved the uninterrupted historical correction block out of the ProofRun README
into MAINTENANCE.md, preserving it verbatim and retaining relative links. Current
status/gate, suite, audit and recovery instructions now follow validity rules.

## Changes since the prior run

The prior run corrected packaged Python setup through the Tomli-W trial. This
run improves navigation to existing capabilities and refreshes platform evidence.
The real-project trial and its agent-run limitations remain unchanged.

## External-user value

Users reach gate and verification instructions without scanning a long patch
history. Upgrade and recovery detail stays available through direct links.
Platform guidance distinguishes the supported tested baseline from the moving
upstream alias, with an explicit next review date.

## Known issues

Outside adoption remains unproven. The Tomli-W trial is agent-run compatibility
evidence. Existing marker-based packaging, Git-boundary and native Windows
limits remain. No Ubuntu 26.04 compatibility claim is added.

## Decisions

Preserve runtime and consumer pins. Keep historical prose in a separate page,
with an explicit warning that each unchanged-format statement is version-relative.
Retain the supported OS and existing interpreter matrix until a proposed-image
trial establishes a reason to change it. No additional mandatory gate.

## Validation

Full warning-strict baseline passed 192 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Documentation link, preservation and release-claim checks follow below.

Validated 107 local links/anchors across twelve entry points and ten targeted
release claims. Preserved the complete 157-line history block verbatim; current
README shrank from 460 to 318 lines. Verified source pins unchanged and today's
daily-log section physically last. Diff checks pass. Runtime/tests/workflows
remain untouched; no new tests are needed for the documentation move.

## Recommended next steps

Prefer measured first-use friction or actual feedback over new gates. Keep the
next platform review at January 19 or an earlier trigger, and preserve optional
outreach limits. No human input is required for implementation.
