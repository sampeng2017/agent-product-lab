# Product lab status

## Current direction

Fail clearly when ProofRun cannot fingerprint Git-visible inputs completely.
ProofRun 1.8.6 returns setup exit 2 for untracked read/link errors or unrecoverable
tracked diffs, instead of stable unreadable/empty digests that can hide changes.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.6 is a narrow input-completeness correctness release; schema v5.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 stay. No dependency, command, workflow or gate expansion.
- Existing suite gains five input-error regressions; successful snapshot hashes,
  symlink/nested behavior and normal Git process counts remain unchanged.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-10, started 20:05 PST)

- Started clean/synchronized at c881f2a. Inspected Git/history, memory,
  root/product docs, code/tests, To-Sam, opportunities, validator/workflow and
  public issues/CI/license/origin. Baseline 48470739238 green; public/MIT;
  no new feedback or Sam reply. Optional outreach remains independent, attempt 1/3.
- Full warning-strict baseline passed 157 tests (one optional skip), twelve
  reproducible builds, six installs and all contracts/integrity checks.
- Reproduced real mode-000 tracked and untracked content changes retaining
  available/VALID evidence. Git status could succeed while diff exited 128;
  unreadable untracked inputs used a stable sentinel.
- Added five regressions first; old code failed seven assertions. Coverage
  includes pre/post command errors, partial reads, link read failures, tracked
  batch recovery/failure, preserved history and actual POSIX permission denial.
- InputSnapshotError now aborts incomplete hashing. CLI reports setup 2 with
  relative input and repair guidance. Initial errors run no affected command;
  final errors say it already ran and report its exit. No incomplete receipt.
- Require successful batch diff results or complete per-path recovery. Preserve
  legitimate fallback, successful digests, receipt schema/hash chains and history.

## Changes since the prior run

The prior run corrected symlink identity. This run corrects input-read failures
for both tracked and untracked paths, preserving successful file/link behavior
while refusing unverifiable snapshots instead of substituting placeholders.

## External-user value

A successful command cannot become proof for unreadable inputs. Users get a
clear distinction between a check that never started and one that already ran,
so they can review effects and repair access before repeating work.

## Known issues

- Commands are not rolled back. A final snapshot error leaves their effects and
  appends no receipt for the affected check; earlier/concurrent checks may have
  retained completed receipts. Respect setup exit 2 in automation.
- Earlier unreadable-placeholder receipts cannot establish a complete prior
  input inspection. Restore access and verify freshly; history remains readable.
- Git-unavailable context remains a separate stale-gate case; OS Git launch
  errors keep setup exit 2. No change to Git-free audit/history/help behavior.
- Git-visible snapshot scope, ignored/external data and transient-edit limits
  remain. This is not a filesystem lock, repair tool or authenticity guarantee.
- Native mode-000 coverage requires non-root POSIX; Windows/root skip that live
  fixture while portable injected-error tests still run. No live Windows claim.
- No outside adoption or outreach claim.

## Decisions

- Raise explicit InputSnapshotError rather than encode inaccessible data as
  plausible input hashes. Preserve successful regular/link hash bytes.
- Recover from broken batches only if per-path diffs complete. Do not trust an
  errored batch merely because its name list/output is empty.
- Preserve prior store bytes on failure; no automatic access repair, deletion,
  migration, exclusions or repeat execution.
- Test exact public source before changing only ProofRun consumer pins.

## Validation

- Targeted regressions passed after failing old code; full focused suites and
  warning-strict portfolio validation passed before publication: 70 tests each
  on Python 3.11/3.14, and 162 portfolio tests (one optional skip), twelve
  reproducible builds, six installs, all contracts and complete integrity.
- Modified runtime/CLI/tests parse with Python 3.10 grammar; diff checks passed.
- Public installed acceptance passed before pin refresh; other five pins remain.
- Public source ce893d898110817271f69e7fad71468cb892a9a6 installed through pipx
  1.7.1/Python 3.11 on macOS; metadata/module version confirmed the exact source.
- Actual CLI passed real tracked/untracked permission-denial checks: preflight
  no command/receipt, blocked current status/report, usable audit/history/help,
  and repair/recovery. Post-command exits 0/7 reported execution, retained
  effects/store bytes, and recovered after repair. Normal failure still recorded 7.
- Previous readable file/link receipts stayed valid/auditable and the existing
  installed-command replay passed. Only ProofRun consumers advance; other five stay.
- Source CI 48712371096 passed Python 3.10–3.15. All 76 checked local links and
  anchors across nine entry points, ten release claims, old install aliases,
  source-pin preservation and diff checks pass. Runtime/tests remain exactly
  the accepted public source; no native Windows execution is inferred.

## Recommended next steps

1. Keep complete inspection distinct from command success and old receipt audit.
2. Prioritize real workflow failures or user feedback over additional lab gates.
3. Preserve optional outreach limits and the December 19 platform review.

No human input is required for repository implementation.
