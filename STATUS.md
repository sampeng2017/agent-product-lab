# Product lab status

## Current direction

Make ProofRun evidence reliable when invoked inside a nested package directory.
ProofRun 1.8.4 anchors Git-relative input paths to the actual working-tree root
while keeping the verification command, manifest and store at the invocation site.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.4 is a narrow evidence-correctness release. Receipt schema stays v5.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0 and
  WheelFact 1.0.4 remain. No dependency, new command, workflow or gate.
- Existing ProofRun suite gains four regressions. Batched Git diffing remains
  constant in changed-file count, with one additional root-discovery Git call.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-08, started 20:03 PST)

- Started clean/synchronized at 480c73d. Inspected Git/history, memory,
  root/product docs, code/tests, active To-Sam, opportunities, validator/workflow,
  and public issues/CI/license/origin. Baseline 47984852397 green; public/MIT;
  no new feedback or Sam reply. Optional outreach remains independent, attempt 1/3.
- Full warning-strict baseline passed 149 tests (one optional skip), twelve
  reproducible builds, six installs and all contracts/integrity checks.
- Reproduced unchanged nested fingerprints after both tracked and untracked
  content edits. Root snapshots detected them. Git emits root-relative paths;
  ProofRun had applied those paths relative to the invocation directory.
- Added four regressions first; old code failed seven assertions. New focused
  suites passed 61 tests on Python 3.11 and 3.14 (one optional skip each).
- Discover Git's root, read untracked contents there, and translate tracked
  pathspecs to the Git invocation cwd. Keep Git process context for relative
  GIT_DIR/GIT_WORK_TREE; force root-relative diff output despite diff.relative.
- Root discovery removes only its line terminator, preserving meaningful path
  whitespace. Invalid/failed discovery yields unavailable context, never VALID.
- Commands, local manifest/store lookup and receipt execution context remain
  invocation-relative. Git drift/mutation paths remain repository-root-relative.

## Changes since the prior run

The prior run fixed WheelContract child command lookup. This run fixes a
reproduced false-valid evidence case in ProofRun's nested-project workflow.
No further WheelContract runtime, other product runtime, or dependency changes.

## External-user value

A developer can verify a package inside a larger Git repository and trust that
later content edits invalidate its evidence. A passing command that changes an
already-dirty file is rejected. The command still runs where the user requested.

## Known issues

- Evidence covers the whole Git working tree, not just the nested package.
  Unrelated Git-visible edits can invalidate it; ignored/transient changes stay
  outside the existing evidence boundary.
- Earlier nested receipts may contain incorrect input digests. Run fresh
  verification after upgrading; do not delete or rewrite receipt history.
- Normal root snapshots add a root query: six Git calls for the usual batched
  tracked-change path and two when no tracked diff is needed. Byte hashing and
  fallback per-path diffing remain; no claim of zero performance cost.
- Receipt schema v5 and ordinary root fingerprints remain unchanged. This is
  evidence applicability, not code correctness or authenticity.
- No outside adoption, outreach or Windows live-acceptance claim.

## Decisions

- Use Git's own working-tree-root query; do not infer root by walking .git
  directories, which would mishandle linked worktrees.
- Retain original Git cwd and translate pathspecs, preserving relative Git
  environment settings. Do not move commands to the Git root or search for manifests.
- Preserve receipt bytes/chain behavior and standard Git error handling.
- Test exact public source before updating only ProofRun consumer pins.

## Validation

- Root/nested snapshots, tracked/staged/untracked/shared edits, strict status,
  mutation rejection, cwd preservation, unavailable roots, path whitespace and
  relative Git context passed targeted coverage.
- Existing root legacy-digest comparison and batched/fallback checks pass with
  the expected extra root query. Full post-change warning-strict portfolio passed
  153 tests (one optional skip), twelve reproducible builds, six installs, all
  release/behavior contracts and complete integrity before source publication.
- Public source feaae83596512d89ba75fcf53e099ca0f1d52110 installed through pipx
  1.7.1/Python 3.11 on macOS; installed metadata/module version confirmed it.
- Actual CLI accepted an ordinary-root receipt created with the previous code,
  detected nested untracked and shared-file drift, preserved command cwd,
  rejected a successful tracked-file mutator, recovered on fresh verification,
  and detected content drift in a linked worktree. Audits remained clean.
- Existing installed-command stale-proof replay passed with a separate caller
  Python environment. Only ProofRun source consumers advance; five other pins stay.
- Local acceptance does not establish Windows execution or outside adoption.
- Source CI 48227166192 passed Python 3.10–3.15. All 72 checked local links and
  anchors across nine entry points, ten release claims, source-pin preservation
  and diff checks passed. Runtime/tests remain exactly the accepted public source.

## Recommended next steps

1. Keep Git evidence paths distinct from invocation/command context in future work.
2. Prioritize reproduced workflows or genuine feedback over additional gates.
3. Preserve optional outreach boundaries and the December 19 platform review.

No human input is required for repository implementation.
