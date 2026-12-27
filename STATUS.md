# Product lab status

## Current direction

Help users distinguish execution phases when verification exits 2, so a setup
or persistence error does not prompt blind repetition of command effects.
ProofRun remains 1.8.16 with schema v5.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. Runtime, tests, dependencies, pins and workflows remain unchanged.

## Work today (2026-12-26, started 21:05 PST)

Started clean/synchronized at b358bce. Inspected Git/history, memory, root/product
guides, active To-Sam, code/tests, opportunities/handoff, workflow/validator and
public CI. CI 51913713560 passed; no issues, PRs or Sam reply. Optional outreach
remains attempt 1/3 and does not block implementation.

The guide described status exit codes but did not walk through verify's
ambiguous exit 2. Added a decision table using suite JSON, phase diagnostics,
and matching receipt evidence; linked it from the user/trial guides. Explicitly
avoid treating empty stdout or old history as proof that nothing ran.

## Changes since the prior run

The prior run improved missing-manifest diagnostics. This run explains how that
before-execution failure differs from command-reported 2 and after-execution
storage errors with the same shell code.

## External-user value

Users can choose the appropriate recovery action and review effects before
rerunning commands that may already have executed. History/audit remain useful
without being confused with successful verification or current execution.

## Known issues and decisions

This is agent-run recipe verification, not independent user feedback. Storage
failures can leave partial/complete data; the guide adds no transactional or
automatic-repair guarantee. Existing Git boundaries/native Windows limits stay.
No new exit codes, gate, runtime feature or dependency is introduced. Preserve
January 19 platform review and optional outreach limits.

## Validation

Pinned public 2fc9ba90751f7cdf8dd87b8505e927eaa3919c16 was installed in a
disposable environment. A native fixture confirmed all three exit-2 cases;
a marker proved execution, and prior store bytes/audit survived the read-only
failure. Full validation and document checks are recorded when complete.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 67 local links/anchors across six entry points and ten release claims,
plus installed source/version identity, unchanged pins and log order.

## Recommended next steps

Prefer measured first-use friction or actual feedback. No human input is required
for implementation; outside adoption remains unproven.
