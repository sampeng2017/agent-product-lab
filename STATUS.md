# Product lab status

## Current direction

Make installed CLI child commands resolve against the artifact's environment.
WheelContract 1.0.7 puts its case environment's executable directory first on
PATH, fixing wrong host-helper selection and missing child-Python imports.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- WheelContract 1.0.7 is a narrow installed-behavior correctness release.
- ProofRun 1.8.3, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and
  WheelFact 1.0.4 remain. No schema, dependency, CLI option or workflow expansion.
- Existing suites cover the correction; the installed self-contract version
  expectation advances with the package. No new mandatory gate or product.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 platform review remain.

## Work today (2026-12-07, started 19:56 PST)

- Started clean/synchronized at c650523. Inspected Git/history, memory,
  root/product docs, implementation/tests, To-Sam, opportunities, validator and
  workflow plus public issues/CI/license/origin. Baseline 47747093511 green;
  public/MIT, no new Sam reply. Optional outreach remains independent, attempt 1/3.
- Full warning-strict baseline passed 147 tests (one optional skip), twelve
  reproducible builds, six installs, all release/behavior contracts/integrity.
- Reproduced a real zero-dependency wheel whose parent launches a packaged
  helper by name. A same-named host helper ran instead. The host-output case
  falsely passed; correct helper output and child Python imports falsely failed.
- Added integration and environment regressions first; both failed old code.
  Expected matrix is packaged helper PASS, host-output assertion FAIL, child
  Python PASS, direct helper PASS. Caller PATH must remain unchanged.
- Case PATH now starts with the installed interpreter's script directory.
  Inherited host PATH follows it; absent/empty PATH produces only the script
  directory. Existing import-leak cleanup and other environment values remain.
- Updated package/runtime/self-contract versions and current product/root/index
  documentation. Root WheelContract description now explains its user workflow
  and current behavior instead of listing every historical patch.

## Changes since the prior run

The prior run corrected schema-type acceptance in WheelFact and ReleaseFact.
This run fixes actual installed subprocess selection in WheelContract rather
than adding configuration checks or another sample-only workflow.

## External-user value

A wheel's CLI can delegate to its own helper or invoke python by name during a
contract without silently selecting a same-named host executable first. The
contract measures the packaged helper that is actually installed in its target
environment. The caller's active project/app environment remains unchanged.

## Known issues

- Inherited host tools remain reachable after the installed directory. This
  is not a hermetic allowlist. If a helper must be packaged, also give it a
  direct case so a missing helper cannot be supplied by host fallback.
- Runtime dependencies are still not resolved. Source-build backends remain
  checker-owned; the optional replay's prebuilt route remains caller-built.
- Live host-shadow integration is POSIX-only; Windows skips that shell fixture.
  Environment preservation/empty-PATH coverage remains portable. No live Windows
  process coverage is claimed.
- Existing output-spooling, synchronous-process and timeout limits remain.
- No outside adoption, outreach, or retention claim.

## Decisions

- Reuse the existing environment-Python path's parent; do not resolve its symlink
  to the base interpreter or duplicate platform script-directory selection.
- Change only case executable lookup. Keep host fallback, setup behavior,
  argv execution, cleanup and assertion semantics intact.
- Preserve schema v1 and direct-command lookup. No general environment manager,
  shell activation, dependency resolver, or command allowlist is added.
- Validate source before publication; test exact public source before updating
  only WheelContract consumer pins and the existing external starter.

## Validation

- All 20 focused tests passed warning-strict on Python 3.11 and 3.14; modified
  code/tests parse with Python 3.10 grammar. Full post-change portfolio passed
  149 tests (one optional skip), twelve reproducible builds, six installs,
  release/behavior contracts, and all-wheel integrity before source publication.
- Real built-wheel corrected matrix passed locally; caller environment unchanged.
- Public source 522a66790c1347257e2624ba094ee3a469793f7a installed with pipx
  1.7.1/Python 3.11 on macOS. Installed metadata confirmed that exact commit.
- Actual CLI passed packaged-helper/Python and host-fallback cases, rejected
  host-shadow output and host-only direct commands, and passed with empty or
  absent PATH. A leaking PYTHONPATH did not override the installed package.
  Checked wheel hash stayed unchanged; paths containing spaces passed.
- Existing installed-command replay retained two failures then two passes.
  Exact external starter shell failed the broken sample and passed after its
  packaging-only correction, with unchanged contract and temporary-wheel cleanup.
- Source CI 47984154767 passed all six Python jobs. Only WheelContract's
  installation/checkout/starter pin advanced; other five source pins remain.
- All 65 checked local links/anchors across eight entry points, ten current
  release claims, source-pin preservation and diff checks passed. Runtime/test
  source is unchanged from the exact public commit used in acceptance.

## Recommended next steps

1. Preserve installed-child precedence and host-fallback boundaries in future
   environment changes. Require direct cases for required packaged helpers.
2. Prefer real user workflows or reproduced defects over additional lab gates.
3. Keep optional outreach limits and the December 19 platform checkpoint.

No human input is required for repository implementation.
