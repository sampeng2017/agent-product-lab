# Product lab status

## Current direction

Make the optional JSON handoff executable self-describing before users run a
check. ProofRun remains 1.8.16; only the companion example/help changes.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. App runtime, app tests, dependencies, pins and workflows stay.

## Work today (2027-01-02, started 00:37 PST)

Started clean/synchronized at d28184b. Inspected Git/history, memory, root/product
guides, To-Sam, implementation/tests, handoff, validator and public GitHub.
CI 53165314161 passed; no issues, PRs or Sam reply. Outreach stays attempt 1/3.

The helper treated --help as an invalid output directory. Add first-argument
-h/--help with usage, prerequisites, output/exit and no-upload/gate scope. Missing
arguments still print usage to stderr and return 2. Document the read-only path.

## Changes since the prior run

The prior run fixed strict-shell capture failures. This run lets users inspect
that helper's contract without preparing an output path or invoking a check.

## External-user value

Users can learn invocation requirements from the executable, avoiding an
unhelpful path error or an accidental verification just to discover its usage.

## Known issues and decisions

Help is a POSIX example feature, not a new installed app command. Capture still
needs ProofRun and an external private output parent chosen by the caller.
No new containment, upload, signing or freshness guarantee. Outside adoption is
unproven. Preserve January 19 platform review and optional outreach limits.

## Validation

A new regression failed four help/mode cases on old code, then passed. Both
optional tests now pass: four read-only help cases plus twelve capture-mode/
result cases. Marker/artifact checks prove no verification or files on help.
Full baseline passed 195 tests (one optional skip), twelve builds, six installs
and existing contracts/integrity. Completion exceeded the requested timebox.

Validated shell syntax, 38 local links/anchors across five entry points, ten
release claims, unchanged consumer pins and physical latest-entry log order.

## Recommended next steps

Measure actual handoff use or first-use feedback; no human input is required
for implementation. No optional helper test is added to the root release gate.
