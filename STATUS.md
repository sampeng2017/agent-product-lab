# Product lab status

## Current direction

Make missing-manifest verification failures actionable. ProofRun 1.8.16 suggests
default setup preview or a one-off command while preserving setup exit 2.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. No dependency, receipt, workflow or mandatory gate change.

## Work today (2026-12-25, started 20:05 PST)

Started clean/synchronized at 9ef1468. Inspected Git/history, memory, root/product
guides, To-Sam, source/tests, handoff, validator and public CI. CI 51757754034
passed; no issues, PRs or Sam reply. Optional outreach remains attempt 1/3.
Full baseline passed 194 tests (one optional skip), twelve reproducible builds,
six installs and existing contracts/integrity checks.

Missing-manifest errors named the problem without a next command. Added safe
preview and one-off hints with explicit default/custom-path scope. A regression
failed all three prior cases, then passed normal, JSON and custom manifest modes.

## Changes since the prior run

The prior run documented manual runner recovery. This run improves the actual
CLI diagnostic at a common entry-point mistake instead of relying on discovery
of that documentation. No command executes and no configuration is auto-created.

## External-user value

A developer gets a concrete next step directly from a failed verify invocation.
The hint distinguishes reusable configuration from immediate one-off execution.

## Known issues and decisions

This is diagnostic guidance, not automatic recovery. Custom paths need the
intended manifest. Users must choose a trusted command with actual tests.
Existing runner heuristics, Git input boundaries and native Windows limits stay.
Outside adoption remains unproven. Preserve January 19 platform review and
source promotion only after exact public acceptance and hosted CI.

## Validation

Targeted normal/JSON/custom-path cases pass exit-code, output and no-write checks.
Full validation and exact public acceptance are recorded below when complete.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Python 3.10 grammar, diff checks, 107 local links/anchors and ten release claims
passed. This run exceeded the timebox; exact public acceptance follows publication.

Public source 2fc9ba90751f7cdf8dd87b8505e927eaa3919c16 passed installed
version/source metadata and native normal/JSON/custom missing-manifest controls.
Both suggested recovery routes ran successfully with named gates and audit.
Source CI 51913364074 passed all six Python 3.10–3.15 jobs. Only ProofRun
consumer pins advance; prior anchors and other five product pins stay.

## Recommended next steps

Prefer measured first-use friction or actual feedback. Preserve optional outreach
limits; no human input is required for implementation.
