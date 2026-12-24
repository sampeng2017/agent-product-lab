# Product lab status

## Current direction

Recognize pytest declared in conventional requirements when selecting a Python
verification command. ProofRun 1.8.15 corrects a demonstrated false-success
setup where unittest ran zero tests instead of a failing pytest function.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

Six maintained products remain: ProofRun 1.8.15, WheelContract 1.0.7, AgentScope
1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and WheelFact 1.0.4. GrammarCheck
is archived. No core receipt schema, hashing, dependency or gate expansion.

## Work today (2026-12-23, started 12:12 PST)

Started clean/synchronized at 95c3006. Inspected Git/history, memory, root/product
guides, To-Sam, code/tests, opportunities/handoff, validator and public GitHub.
CI 51112830144 passed; no issues, open PRs or Sam reply. Optional outreach
remains attempt 1/3 and does not block implementation.

Reproduced unittest exit 0 with zero tests for a failing pytest-style function
and a direct pytest declaration under tests/requirements.txt. Added twenty
positive declaration/file variants and negative comments/package-name controls;
the positive cases failed old code. Recognize the declared runner conservatively.

## Changes since the prior run

The prior run documented a one-off trial. This run fixes automatic initialization
for a concrete declared-pytest project rather than asking users to discover the
wrong runner themselves. Existing manifests are never rewritten automatically.

## External-user value

New configurations select the declared pytest runner instead of silently running
an empty unittest suite. Version/extras/marker/named-reference declarations work
in the same conventional files used by generated dependency setup.

## Known issues and decisions

This is direct declaration detection, not a full dependency resolver or general
zero-test rejection. Recursive includes, other managers and unmarked styles
need explicit commands. Users must confirm real test counts. Comments and
similarly named packages do not select pytest. Receipt comparisons are unchanged;
old manifests require intentional manual runner edits. Outside adoption remains
unproven and native Windows execution is not established by these local checks.

## Validation

Resumed the interrupted change at 21:10 PST. Fresh full validation passed 194
tests (one optional skip), twelve reproducible builds, six installs and all
existing contracts/integrity checks. The fresh Python 3.14 suite passed 102
tests with one optional skip. Python 3.10 grammar and 104 local links/anchors
across nine entry points passed. Exact public acceptance follows publication.
Keep the January 19 platform review and current six-job matrix.

Public source aa16e12d5e5fed157e0e868a1cd6f740f3570a83 installed through
disposable pipx with matching version/commit metadata. Actual preview selected
pytest without writes; a failing case returned 1 and failed the gate, then a
corrected case passed and restored valid proof. Audit and existing-file protection
passed. Source CI 51515943562 passed Python 3.10–3.15. Final checks cover 105
local links/anchors and release claims; only ProofRun consumers advance.

## Recommended next steps

Prefer measured first-use friction or actual feedback over more gates. Preserve
optional outreach limits. No human input is required for implementation.
