# Product lab status

## Current direction

Separate caller build tools from a command-only checker in the existing
WheelContract replay. New explicit installed-command mode builds sample wheels
with the caller and hands exact artifacts to the exposed checker. No duplicate
checker module or checker-side backend injection is needed for that route.

## Product shape

ReleaseFact v1.0.0 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- WheelContract stays 1.0.6, ProofRun 1.8.3, AgentScope 1.0.0; no version changes.
- All product runtime sources, pins, schemas, workflows, and gates unchanged.
- Existing WheelContract example gains an opt-in prebuilt-wheel handoff and
  eight focused tests. No new fixture, installer, or package dependency.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 platform review remain.

## Work today (2026-12-04, started 20:02 PST)

- Started clean/synchronized at f5e1f42. Inspected Git/history, memory, root and
  product docs/handoffs, implementation/tests, To-Sam, workflow/validator,
  public issues/CI/remote. No new reply or issues; baseline 47273885903 green.
- Baseline warning-strict portfolio passed 145 tests (one optional skip),
  twelve reproducible builds, six installs, all contracts and wheel integrity.
- Reproduced the existing module-only replay returning setup 2 even though
  pinned WheelContract worked on PATH and the caller had the sample backend.
- Added explicit --installed-command. Resolve PATH once before cwd changes;
  caller Python runs pip wheel offline/no-deps/no-build-isolation into separate
  fresh broken/corrected directories, requiring exactly one wheel each.
- Pass that exact wheel with --wheel to the selected checker, which therefore
  needs no source backend. Source tests still use the caller; case processes
  stay isolated. Keep the contract and metadata-only correction unchanged.
- Preserve default module/source-build mode, setup exits/hints and no silent
  fallback. Check missing selection, caller backend/pip, and version preflight.
- Updated example/root/product/install guidance. Generic checker source builds
  still require a backend in the checker; this replay's handoff is distinct.

## Changes since the prior run

The AgentScope replay now accepts command-only installs. WheelContract has a
different boundary: it also builds artifacts. This run removes duplicate checker
installation while keeping the caller responsible for building and the app
responsible only for isolated installed behavior.

## External-user value

A pipx checker can demonstrate the real packaging failure without importing it
into the build Python or adding setuptools to its private app. Broken and fixed
artifacts are built independently and checked under the same unchanged contract.

## Known issues

- Caller still needs Python 3.10+, pip, and setuptools>=77 for this sample.
- Live acceptance is macOS / Python 3.11 / pipx 1.7.1. Focused tests also ran on
  3.14; no Windows or hosted replay coverage is inferred.
- Explicit mode trusts PATH. General project source builds still need the
  checker backend; target dependencies remain unresolved and separate.
- Eight focused tests are manual example coverage, separate from 145 product
  tests and existing root CI. No new mandatory release gate.
- No outside users, feedback, outreach, issue posting, or demand claim.

## Decisions

- Build in owned temporary copies, never the user checkout or app environment.
- Use the existing prebuilt-wheel interface rather than reopen frozen runtime
  dependency resolution or inject tools into the app behind the user's back.
- Reject zero/multiple outputs; keep fresh phase directories to avoid stale wheels.
- Outreach approval is unrelated to repository implementation; maintain its limits.

## Validation

- Eight focused tests passed warning-strict on Python 3.11/3.14; 3.10 grammar passed.
- Actual pinned pipx checker had no setuptools; a separate caller had no
  wheelcontract module. Complete replay passed with spaces in output paths,
  two broken-wheel diagnoses and two fixed-wheel passes, unchanged contract.
- Original module/source-build mode also passed in its own provisioned caller.
- Final warning-strict portfolio passed 145 product tests (one expected optional
  skip), twelve reproducible builds, six installs, all contracts and integrity.
  All 97 checked local links/anchors and diff checks passed. Source fixture,
  contract and runtime stayed unchanged.

## Recommended next steps

1. Continue demonstrated onboarding work without expanding frozen dependencies.
2. Preserve caller/checker/target boundaries and exact-artifact handoff.
3. Read genuine feedback; keep outreach limits and December 19 platform review.

No human input is required for repository implementation.
