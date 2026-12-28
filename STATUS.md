# Product lab status

## Current direction

Make the ten-minute ProofRun trial easier to follow: choose one route, run one
trusted check and judge an actual outcome. ProofRun remains 1.8.16/schema v5.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.16, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. No runtime, test, dependency, pin or workflow change.

## Work today (2026-12-27, started 21:59 PST)

Started clean/synchronized at 9c8c5e1. Inspected Git/history, memory, root/product
guides, active To-Sam, code/tests, handoff/opportunities, validator and public
CI. CI 52060971729 passed; no issues, PRs or Sam reply. Optional outreach stays
attempt 1/3 and is separate from implementation.

The trial had accumulated 210 lines mixing first use, multiple setup paths and
version-specific recovery. Reworked it to 140 lines with a three-route chooser,
separate one-off/configured paths, a common edit/outcome step and links to
existing recovery detail. Preserve previous section anchors. Use && for run/gate
pairs and keep audit optional for integrity questions.

## Changes since the prior run

The prior run explained exit-2 recovery. This run makes that material available
when needed without requiring every new user to read it before evaluating one
command. The outcome asks whether the gate changed a real decision.

## External-user value

A new user chooses an appropriate starting path and can stop after their own
trial, without accidentally completing both setup routes or masking a failed
command with a later inspection command.

## Known issues and decisions

Guide length is not a measured usability or adoption result. Detection remains
heuristic and users must confirm test selection/dependencies. Existing commands
can have effects. Preserve January 19 review, optional feedback privacy and
clear separation of agent-run compatibility evidence from independent adoption.

## Validation

Native smoke used checkout CLI code identical to pinned public 2fc9ba9. The
one-off pair passed, became stale after an edit, skipped an instrumented gate
on test failure, and recovered valid proof after correction. Audit passed and
no manifest/workflow was created. Full validator/document checks follow below.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 62 local links/anchors across six entry points and ten release claims,
preserved all previous guide section anchors/source pins, and confirmed the
latest dated log entry is physically last. Guide length is 210 to 140 lines.

## Recommended next steps

Measure real first-use outcomes or actual feedback; do not infer demand from
this shorter guide or its successful command replay. No human input is required.
