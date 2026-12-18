# Product lab status

## Current direction

Select Git-reported filenames literally during snapshots. ProofRun 1.8.13
prevents names with Git selection syntax from hiding tracked edits or mixing
fallback paths. Older dirty-tracked proof needs fresh verification once.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.13 is a narrow tracked-path correctness release; schema v5.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 remain unchanged.
- No dependency, command, workflow, platform or mandatory gate expansion.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-17, started 20:02 PST)

- Started clean/synchronized at efc0f20. Inspected Git/history, memory,
  root/product docs, tests/implementation, active To-Sam, opportunities,
  validator/workflow and public GitHub. CI 49973557377 green; public/MIT;
  no issues, open PRs or Sam reply. Optional outreach stays attempt 1/3.
- Full warning-strict baseline passed 185 tests (one optional skip), twelve
  reproducible builds, six installs and existing contracts/integrity checks.
- Reproduced VALID after editing a tracked file literally named :(exclude)*.
  Literal manual Git diff showed the new bytes; snapshot path selection did not.
- Four regressions failed old code with six assertions. Snapshot Git children
  now receive literal selection in a copied environment; checks retain theirs.

## Changes since the prior run

The prior patch removed diff presentation drivers from fingerprints. This run
corrects which paths Git selects, including root/nested invocations and fallback.
Literal selection and raw diff settings are independent required safeguards.

## External-user value

Developers can verify projects whose filenames contain Git wildcard/magic
syntax without renaming files or changing Git settings. Edits/mutations are
identified by the actual path. Upgrade guidance preserves old evidence and
explains fresh verification instead of silently accepting ambiguous proof.

## Known issues

- Older dirty-tracked receipts become stale once; old fields/seals stay intact.
- Actual checks still inherit user Git selection settings, including settings
  the user may need to correct for that command. Only snapshots override them.
- Existing Git status/normalization/input boundaries and non-atomic snapshots
  remain; this does not capture ignored inputs or every external dependency.
- Colon/star fixtures are native POSIX; Windows filename/environment behavior
  is not established by macOS/Ubuntu validation.
- Outside adoption remains unproven. Optional trial feedback remains absent;
  repository implementation is not blocked on human input.

## Decisions

- Copy the Git subprocess environment, remove glob/noglob/icase path selectors
  and set GIT_LITERAL_PATHSPECS=1. Never mutate os.environ or Git configuration.
- Keep all other Git environment, including relative GIT_DIR/WORK_TREE context.
- Tag tracked digests literal-diff: so older path selection cannot look current.
- Preserve raw diff options, batching, schema, current untracked hashes and seals.
- Use existing tests/validator; exact public-source acceptance precedes updating
  only ProofRun source consumers. Other five pins remain.

## Validation

- Targeted regressions pass for exclusion-style names, staged/unstaged and
  nested state, mutation, fallback isolation, selector env and check inheritance.
- Focused warning-strict suites passed 97 tests on Python 3.11/3.14 with one
  optional skip each. Full warning-strict portfolio passed 189 tests (one
  optional skip), twelve reproducible builds, six installs, existing contracts
  and complete wheel integrity.
- Modified runtime/tests parse with Python 3.10 grammar. Final checks cover 95
  local links/anchors across nine entry points, release claims and diff checks.
  The documented manual command works with inherited selector conflicts.
- Public source 8f5ff5e43f8a274dadbaf99ee30b8b3e8499f6be installed through pipx
  1.7.1/Python 3.11 on macOS; module version/direct-source metadata match.
- Five real 1.8.12 histories passed upgrade acceptance: dirty tracked proof
  stale once, clean/current untracked-only proof valid, fresh proof valid,
  old bytes/audits/config preserved.
- Installed CLI passed colon filenames in worktree/index, root/nested status,
  edits/mutations, five selector modes and original check-env inheritance,
  including relative Git context and a sentinel. Stale-proof replay passed.
- Source CI 50222937600 passed all Python 3.10–3.15 jobs. Only ProofRun consumers
  advance; prior install anchors and other five source pins remain.

## Recommended next steps

1. Prefer actual workflow feedback or reproduced defects over more gates.
2. Keep literal path selection separate from raw diff and command environments.
3. Preserve optional outreach limits and December 19 platform review.

No human input is required for repository implementation.
