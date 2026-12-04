# Product lab status

## Current direction

Remove duplicate-install friction from the existing AgentScope instruction-scope
replay. An explicit installed-command mode uses an already-exposed CLI while
leaving the default caller-module route and all original scope checks intact.
This is onboarding functionality, not a frozen runtime feature or adoption claim.

## Product shape

ReleaseFact v1.0.0 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- AgentScope stays 1.0.0, ProofRun 1.8.3, WheelContract 1.0.6; other versions unchanged.
- All runtime sources, source pins, schemas, workflows, and required gates unchanged.
- Existing AgentScope example gains one opt-in launcher and five focused tests.
  No new replay fixture, installer, shared runtime helper, or package dependency.
- Ubuntu 24.04 / Python 3.10–3.15 baseline and December 19 review remain.

## Work today (2026-12-03, started 21:12 PST)

- Started clean/synchronized at 58efda1. Inspected Git/history, memory, root and
  product docs/handoffs, implementation/tests, active To-Sam, workflow/validator,
  public feedback/CI/remote, and AgentScope contributor instructions.
- No new reply or public issues; baseline CI 47036981050 green. Pending outreach
  remains separate from implementation authority; no contact or retry occurred.
- Full warning-strict baseline passed 145 tests (one optional skip), twelve
  reproducible builds, six installs, all contracts and wheel integrity.
- Reproduced the documented gap: exposed pinned AgentScope 1.0.0 worked, but
  the replay returned setup 2 from an empty caller Python despite that command.
- Added explicit --installed-command: resolve the trusted PATH selection once
  before changing cwd, print it, and reuse absolute shell-free argv. No fallback.
- Missing selection fails before fixture creation. Version-preflight nonzero,
  launch error, or timeout returns setup 2; unexpected replay outcomes stay 1.
- Preserve the modeled profile, ignored/applied JSON assertions, two-target
  coverage, expected policy exit, correction, and every inspection fingerprint.
- Updated example/root/product/install entry points without changing app pins.

## Changes since the prior run

The prior run repaired missing-Git diagnostics. This run removes a documented
first-use limitation for an existing command-only installation, rather than
reopening runtime behavior or adding another example for symmetry.

## External-user value

Pipx/command-only users can replay a missed instruction rule and its correction
without installing the same app into a second Python environment. The selected
executable is visible and fixed before entering the temporary project.

## Known issues

- Live new-mode evidence is macOS, pipx 1.7.1, Python 3.11 app, and callers
  3.11/3.14. It does not establish Windows or hosted command-only replay coverage.
- Caller needs Python 3.10+ and current example files; explicit mode trusts the
  user's PATH selection. AgentScope still models only its documented profiles.
- Focused replay tests are separate from the 145 product tests and are not
  automatically claimed as part of root portfolio CI.
- WheelContract's replay still needs its invoking environment/build backend.
- No outside participants, demand data, outreach, issue posting, or new consent.

## Decisions

- Prefer explicit opt-in over a silent global fallback or duplicate installation.
- Reuse the existing fixture and assertions; retain only if a caller unable to
  import AgentScope passes the full replay and default mode still works.
- Keep package/runtime freeze boundaries, readonly inspection, and policy scope.
- Outreach approval is not an implementation blocker; keep privacy/retry limits.

## Validation

- Five focused tests passed warning-strict on Python 3.11/3.14; both changed
  example files parse with Python 3.10 grammar.
- Empty-caller/pipx, original module, and Python 3.14 caller replays completed
  their full existing assertions. Source fixture and AgentScope runtime unchanged.
- Baseline and final warning-strict portfolio passed 145 tests (one expected
  optional skip), twelve reproducible builds, six installs, all contracts and
  wheel integrity. All 96 checked local links/anchors and diff checks passed.
- Additional live acceptance passed a relative PATH entry from a different
  caller cwd, inherited import/runtime-variable cleanup, default no-fallback,
  and real missing-command/missing-interpreter setup exit 2.

## Recommended next steps

1. Continue removing demonstrated first-use friction without runtime expansion.
2. Keep command/module and checker/project/target dependency boundaries explicit.
3. Read genuine feedback; retain outreach limits and December 19 platform review.

No human input is required for this delivery.
