# Product lab status

## Current direction

Append safely to valid ProofRun histories whose final JSON value has no newline.
ProofRun 1.8.9 adds a missing record boundary under the existing exclusive lock,
preserving prior bytes/hashes instead of silently joining records into bad JSON.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.9 is a narrow receipt-framing correctness release; schema v5.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 stay. No dependency, command, workflow or gate expansion.
- Four regressions enter the existing suite. Sealing/locking scope, successful
  record serialization/native endings, input hashes and execution stay.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-13, started 20:00 PST)

- Started clean/synchronized at 49f6d5a. Inspected Git/history, memory,
  root/product docs, code/tests, To-Sam, opportunities, validator/workflow and
  public issues/CI/license/origin. Baseline 49066095193 green; public/MIT;
  no new feedback or Sam reply. Optional outreach remains independent, attempt 1/3.
- Full warning-strict baseline passed 170 tests (one optional skip), twelve
  reproducible builds, six installs and all contracts/integrity checks.
- Reproduced a valid/auditable final receipt without LF. A second check reported
  success, but the old writer concatenated JSON objects and broke history reads.
- Four regressions first failed old code with four assertions and one error.
  Corrected focused suites passed 82 tests on Python 3.11/3.14, one optional skip.
- Validate/read existing records as before, then inspect the last byte through
  the binary append handle. Prefix LF only for nonempty histories not ending in
  LF; serialize the new record with its existing native line ending.
- Keep boundary inspection/write inside the existing exclusive lock. No old
  bytes, fields or hashes are rewritten. Reject malformed JSON tails unchanged.

## Changes since the prior run

The prior run reported storage I/O failures honestly. This run fixes a successful
append that could itself corrupt a valid restored/copied history. Storage error
uncertainty and no automatic malformed-history repair remain.

## External-user value

A maintainer can continue a valid copied/restored receipt history even when an
editor or export omitted its final newline, without losing access to old/new
records or altering old hashes. Earlier checks do not need rerunning for framing.

## Known issues

- This is valid-history append framing, not arbitrary corruption/hash repair.
  Malformed JSON tails remain rejected; preserve them before manual recovery.
- Writes still have no transactional rollback/fsync promise. Storage failures
  may leave partial or complete new data; inspect after repair before repeating.
- Native record line endings remain; existing mixed LF/CRLF input is not
  rewritten. Legacy tolerated whitespace is retained, not canonicalized.
- Public app-manager acceptance is local macOS; hosted CI covers Ubuntu CPython.
  No native Windows or outside-adoption claim is inferred.

## Decisions

- Treat a missing final newline as accepted JSONL framing, not invalid data.
- Append only a separator and the next record after existing parsing succeeds;
  do not modify old JSON values, seal bytes or hashes.
- Preserve existing exclusive-lock scope and one cooperating-writer chain.
- Use existing tests/validator; exact public-source acceptance precedes changing
  only ProofRun consumer pins. Other five remain.

## Validation

- Unterminated sealed records, trailing whitespace/CR, empty and LF/CRLF stores,
  concurrent Unicode/unsealed legacy input, hash continuity, malformed-tail
  rejection and tail-read/storage failure controls passed targeted coverage.
- Full focused suites pass as above; full portfolio precedes publication and
  public installed acceptance precedes consumer pin refresh. Full warning-strict
  portfolio passed 174 tests (one optional skip), twelve reproducible builds,
  six installs, all contracts and complete integrity. Modified runtime/tests
  parse with Python 3.10 grammar; diff checks passed.
- Public source 82dc0f1759830d4452fbdecc919ca0380e99ee63 installed through pipx
  1.7.1/Python 3.11 on macOS; metadata/module version confirmed it. Actual CLI
  passed previous-version sealed no-LF/whitespace/CR/LF/CRLF histories with old
  prefix/hash preservation, linked audit, current validity and exactly-once jobs.
- Installed API concurrent appends from unsealed UTF-8 history, malformed-tail
  preservation/rejection and the existing installed-command replay passed.
- Only ProofRun source consumers advance; the other five pins remain unchanged.
- Source CI 49210464956 passed Python 3.10–3.15. All 83 checked local links and
  anchors across nine entry points, ten release claims, legacy install aliases,
  pin preservation and diff checks pass. Physical-LF JSON parsing independently
  confirmed all five sealed-history outputs. Runtime/tests remain the accepted source.

## Recommended next steps

1. Keep syntactically valid framing separate from malformed-history recovery.
2. Prefer real workflow feedback or reproduced defects over additional gates.
3. Preserve optional outreach limits and December 19 platform review.

No human input is required for repository implementation.
