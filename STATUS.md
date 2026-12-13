# Product lab status

## Current direction

Make ProofRun receipt-storage failures actionable without misreporting execution.
ProofRun 1.8.8 reports storage setup exit 2 with preparation versus completed-
execution-attempt context, and treats persistence as unconfirmed after failure.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.8 is a narrow receipt-storage correctness/usability release.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 stay. No dependency, command, workflow or gate expansion.
- Four regressions enter the existing suite. Schema v5, successful receipt bytes,
  sealing/locking scope, command/input behavior and ordinary exits remain.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-12, started 20:01 PST)

- Started clean/synchronized at f12e4e4. Inspected Git/history, memory,
  root/product docs, code/tests, To-Sam, opportunities, validator/workflow and
  public issues/CI/license/origin. Baseline 48929542260 green; public/MIT;
  no new feedback or Sam reply. Optional outreach remains independent, attempt 1/3.
- Full warning-strict baseline passed 166 tests (one optional skip), twelve
  reproducible builds, six installs and all contracts/integrity checks.
- Reproduced a command running before read-only store append raised an uncaught
  PermissionError. The result had no clear persisted/attempted context.
- Four regressions first failed old code with five errors. Corrected focused
  suites passed 78 tests on Python 3.11/3.14 with one optional skip each.
- ReceiptStoreError now wraps preparation/read/lock/write I/O. Failed parent
  inspection is not confused with a missing store. Missing files remain empty.
- Run/check storage preparation failure says not started. Post-attempt storage
  failure includes the known command result and says persistence is unconfirmed.
  Preserve store/effects and audit after repair before deciding whether to repeat.

## Changes since the prior run

The prior run diagnosed commands that cannot execute. This run handles receipt
storage errors, including when a command has completed but the tool cannot
confirm the result was saved. It does not promise no data was appended.

## External-user value

Users can distinguish an unstarted check from a completed attempt with a storage
problem, avoiding blind duplicate execution. They get repair/inspection guidance
instead of a traceback, without automatic store modification or command retries.

## Known issues

- Writes are not transactional rollback or crash durability. An error can leave
  partial or complete new data; a partial tail can prevent history/audit parsing.
- Preserve a copy before manual recovery. No truncation, hash repair, access
  changes, retry or format migration is performed automatically.
- Read inspection needs access to the sibling lock. Store preparation does not
  guarantee future writeability; access can fail only after the command ran.
- Ordinary Git/input/execution behavior stays; missing-command 127 and actual
  child exits still apply when persistence succeeds. Library storage errors
  raise ReceiptStoreError; existing malformed-JSON read diagnostics remain.
- Live read-only-store fixture requires non-root POSIX; other platforms/root
  retain portable injected coverage. No native Windows/outside-adoption claim.

## Decisions

- Retain existing short receipt-lock scope and append/sealing format.
- Catch storage I/O in its own domain, not as a blanket catch for arbitrary bugs.
- Add truthful post-attempt context without claiming no receipt was written.
- Use existing tests/validator and test exact public source before only ProofRun
  consumer-pin changes. Other five pins remain.

## Validation

- Real read-only append errors retain effects and old bytes; preparation/read/
  lock setup errors are plain; injected partial and complete-before-late errors
  preserve evidence without automatic repair/retry. Recovery and audits pass.
- Focused suites pass as above; full portfolio precedes publication and exact
  public-source acceptance precedes consumer pin refresh. Full warning-strict
  portfolio passed 170 tests (one optional skip), twelve reproducible builds,
  six installs, all contracts and complete integrity. Modified runtime/CLI/tests
  parse with Python 3.10 grammar; diff checks passed.
- Public source f4fe9cfee3db2e4b7b9a99fa4fafd172cff76956 installed through pipx
  1.7.1/Python 3.11 on macOS; metadata/module version confirmed it. Actual CLI
  passed preparation-no-execution, read-only store results 0/7/127, effects
  exactly once, read/lock errors, inspection/recovery, prior receipt compatibility,
  ordinary exits and the existing replay. A malformed-tail fixture was preserved.
- Only ProofRun source consumers advance; the other five pins stay unchanged.
- Source CI 49065699066 passed Python 3.10–3.15. All 80 checked local links and
  anchors across nine entry points, ten release claims, legacy install aliases,
  pin preservation and diff checks pass. Runtime/tests remain the accepted source.

## Recommended next steps

1. Keep command completion, stored evidence confirmation and audit distinct.
2. Prioritize genuine workflow feedback or reproduced defects over more gates.
3. Preserve optional outreach limits and the December 19 platform review.

No human input is required for repository implementation.
