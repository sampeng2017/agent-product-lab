# Product lab status

## Current direction

Offer the JSON handoff wrapper as a checked-in executable rather than requiring
manual extraction from Markdown. ProofRun remains 1.8.16/schema v5.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. App runtime, tests, dependencies, source pins and workflows stay.

## Work today (2026-12-30, started 20:12 PST)

Started clean/synchronized at 1d61af4. Inspected Git/history, memory, root/product
guides, To-Sam, code/tests, handoff, validator and public CI. CI 52729060614
passed; no issues, PRs or Sam reply. Optional outreach remains attempt 1/3.

The capture workflow required copying a full code fence into a local script.
Promoted that exact text to an executable optional example and replaced the
fence with invocation/links. A focused README describes working directory,
PATH, output-parent, exit/status and privacy responsibilities.

## Changes since the prior run

The prior run supplied a capture recipe. This run makes it directly runnable
and removes a second implementation copy from the guide to avoid drift.

## External-user value

Users can review and run or copy one canonical file, preserving verification's
failure status without manually transcribing shell code.

## Known issues and decisions

The helper still requires POSIX tools and an installed CLI. The caller chooses
an external private output parent; containment is not checked. Setup may leave
empty JSON. This is not a new product, upload service or freshness gate, and
agent-run smoke is not outside adoption. Preserve January 19 platform review.

## Validation

Executable bytes match the prior recipe exactly. Native direct-execution smoke
passed usage guards, exits 0/7/2, JSON/log separation, unique captures with spaces,
and valid success proof after external export. Full baseline passed 195 tests
(one optional skip), twelve builds, six installs and existing contracts/integrity.
Documentation/source-pin checks are recorded below. This run exceeded its timebox.

Validated 54 local links/anchors across six entry points and ten release claims.
Confirmed executable mode, byte-identical recipe content, shell syntax,
unchanged consumer pins and physical latest-entry log order.

## Recommended next steps

Measure actual handoff use or first-use feedback. No human input is required
for implementation; keep optional outreach limits.
