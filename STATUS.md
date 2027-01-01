# Product lab status

## Current direction

Keep capture paths visible when the optional JSON helper runs under shell
error-exit modes. ProofRun remains 1.8.16; this corrects the example wrapper.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. App runtime, app tests, dependencies, pins and workflows stay.

## Work today (2026-12-31, started 20:10 PST)

Started clean/synchronized at 077d03a. Inspected Git/history, memory, root/product
guides, active To-Sam, implementation/tests, handoff, validator and public CI.
CI 52911941672 passed; no issues, PRs or Sam reply. Outreach stays attempt 1/3.

With sh -e, failed verification aborted the helper before it printed the capture
path. A regression reproduced six strict-mode failures. Handle the command
inside an explicit conditional, save its result and retain final path/status.
Add optional helper-only regressions without changing the portfolio pipeline.

## Changes since the prior run

The prior run promoted the wrapper to an executable. This run corrects its
behavior under strict shell flags and removes the outdated warning forbidding
error-exit mode. Other helper output/containment/privacy contracts remain.

## External-user value

CI/script callers using strict shells can locate captured failure evidence and
still receive verification's original nonzero result.

## Known issues and decisions

This is POSIX helper coverage, not native Windows support or outside adoption.
The caller chooses an external private output parent; no containment check or
automatic upload is added. A strict caller can stop after the helper returns.
No app version/pin, receipt behavior or mandatory release gate change.

## Validation

Full baseline passed 195 tests (one optional skip), twelve builds, six installs
and existing contracts/integrity checks. Optional regression passed twelve
shell-mode/result combinations. Native pinned-equivalent CLI under sh -eu
confirmed exact 0/7/2, valid completed JSON, separate noisy logs and empty setup
output with diagnostic logs. Shell syntax and document checks follow below.
Completion extended into January 1 and exceeded the requested timebox.

Validated 38 local links/anchors across five entry points, ten release claims,
unchanged consumer pins, current strict-mode guidance, shell syntax and physical
latest-entry order. Optional helper regression is independent of root CI gates.

## Recommended next steps

Measure actual handoff use or first-use feedback; preserve January 19 platform
review and optional outreach limits. No human input is required.
