# Product lab status

## Current direction

Make ProofRun detect changes to untracked symbolic links as Git inputs.
ProofRun 1.8.5 fingerprints link target text and type without reading the
link destination, fixing false VALID results after equal-content/broken/directory
retargets and file/link replacement.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.5 is a narrow input-state correctness release; receipt schema v5.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 stay. No dependency, command, workflow or gate expansion.
- Four symlink regressions enter the existing ProofRun suite. Regular-file
  digests, nested Git-root behavior and Git process counts remain unchanged.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-09, started 19:59 PST)

- Started clean/synchronized at 33ee1a8. Inspected Git/history, memory,
  root/product docs, code/tests, To-Sam, opportunities, validator/workflow and
  public GitHub issues/CI/license/origin. Baseline 48227722944 green; public/MIT;
  no new feedback or Sam reply. Optional outreach remains attempt 1/3, independent.
- Full warning-strict baseline passed 153 tests (one optional skip), twelve
  reproducible builds, six installs and all release/behavior/integrity checks.
- Reproduced a strict-valid receipt after an untracked symlink changed target
  between equal-byte files. Directory and broken links used stable unreadable
  sentinels; regular-file/link replacements with equal bytes also collided.
- Added four regressions first; old code failed six assertions. Corrected target
  and full focused suites passed: 65 tests each on Python 3.11 and 3.14, one
  optional pytest skip. Live symlink fixtures skip Windows.
- For links, hash filesystem-encoded readlink text and add a symlink: type prefix.
  Regular files retain their exact streamed digest. No destination is opened.
- Added recovery/scope guidance: old link receipts need fresh verification, not
  history deletion. Ignored/external destination contents are not covered via
  a link; Git-visible targets are covered under their own paths.

## Changes since the prior run

The prior run corrected nested-directory path bases. This run corrects the
meaning of one untracked Git input: a symlink is its target text and type,
not its destination bytes. Nested/root command behavior remains intact.

## External-user value

Switching an untracked configuration/workspace link invalidates its evidence,
including when the destination files currently have identical content or are
missing. A check that retargets the link is rejected as a mutator. State hashing
no longer reads potentially large or external destination contents through it.

## Known issues

- Untracked-link state values now carry a symlink: prefix. Old link-containing
  receipts may become stale after upgrade; fresh verification rebinds evidence.
  Schema v5, existing audit/history, and regular-file fingerprints stay compatible.
- Evidence is Git-bound. External/ignored destination bytes and restored transient
  edits are not observed through the link. No watcher or full filesystem proof.
- Live symlink coverage is POSIX-only; no native Windows/junction claim.
- Existing unreadable-regular-file behavior and whole-tree scope remain; no
  broad filesystem policy or input discovery was added.
- No outside adoption, outreach or retention claim.

## Decisions

- Use readlink without resolving targets. Prefix link state so a regular file
  containing identical bytes cannot impersonate that input type.
- Keep regular-file hashing bytes and receipt serialization/chain logic intact.
- Use existing tests and release validation rather than another mandatory gate.
- Publish only validated source, then verify exact public source before changing
  only ProofRun consumer pins. Other five pins remain unchanged.

## Validation

- Regular/file-link transitions, file/directory/broken retargets, drift, strict
  status, mutation rejection, audit and no destination reads passed targeted tests.
- Full focused suites pass as above. Full post-change warning-strict portfolio
  passed 157 tests (one optional skip), twelve reproducible builds, six installs,
  all contracts and complete integrity before publication. Modified code/tests
  parse with Python 3.10 grammar; diff checks passed.
- Public installed acceptance passed before consumer pin refresh.
- Public source 9bb84c5b5503143ccac0f04f71b2f3c4d4d7d570 installed through pipx
  1.7.1/Python 3.11 on macOS; metadata/module version confirmed the exact source.
  Actual CLI passed file/directory/broken retarget, file/link transition,
  mutation rejection, recovery and audit checks from a nested project.
- Previous regular-file receipts remained valid; previous link receipts stayed
  auditable and recovered through fresh verification. External destination data
  changes stayed outside the Git map. Existing installed-command replay passed.
- Only ProofRun install/checkout/current-document pins advance; other five stay.
- Source CI 48470043058 passed Python 3.10–3.15. All 74 checked local links and
  anchors across nine entry points, ten release claims, old install aliases,
  source-pin preservation and diff checks pass. Runtime/tests remain exactly
  the accepted public source.

## Recommended next steps

1. Preserve the distinction between Git-visible link text and destination data.
2. Use actual workflow reports or reproduced defects to choose subsequent work.
3. Preserve optional outreach limits and December 19 platform review.

No human input is required for repository implementation.
