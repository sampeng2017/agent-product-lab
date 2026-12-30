# Product lab status

## Current direction

Provide a runnable local JSON capture recipe for agent/script handoffs: separate
results/logs and preserve verification's exact exit code. ProofRun stays 1.8.16.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. No runtime, tests, dependency, source-pin or workflow change.

## Work today (2026-12-29, started 20:40 PST)

Started clean/synchronized at 08062cd. Inspected Git/history, memory, root/product
guides, To-Sam, source/tests, handoff/opportunities, workflow/validator and public
GitHub. CI 52519810423 passed; no issues, PRs or Sam reply. Optional outreach
stays attempt 1/3 and does not block implementation.

Structured verify output existed, but local capture required combining stream,
output-location and failure-status guidance. Added a standalone POSIX recipe
with a caller-selected external parent, unique captures and exact exit forwarding.
Link it from the portfolio and product guide.

## Changes since the prior run

The prior run clarified product fit and input limits. This run supplies a concrete
handoff workflow using the existing JSON interface without adding an agent SDK.

## External-user value

Users can retain completed result JSON and noisy logs separately without a
successful print/report masking a failed check. Captures do not overwrite prior
runs and can stay outside the Git input boundary.

## Known issues and decisions

The caller must choose a private parent outside Git; the recipe does not check
containment. It is POSIX, not native PowerShell. Setup errors can leave empty
JSON, and captured files may include sensitive metadata. No upload or signing
is provided. A capture is not a freshness gate or outside-adoption evidence.
Preserve existing runtime, pins, input boundaries and January 19 platform review.

## Validation

A pinned-equivalent native fixture confirmed exits 0/7/2, valid completed JSON,
separate noisy stderr, empty setup output with diagnostics, unique capture paths
under a space-containing parent, and valid proof after external export.
Full/document validation is recorded below when complete.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 49 local links/anchors across five entry points, ten release claims,
shell syntax, byte-identical tested recipe, unchanged pins and log order.
Completion extended into December 30 and exceeded the timebox.

## Recommended next steps

Measure actual handoff usability or first-use feedback. Preserve optional
outreach limits; no human input is required for implementation.
