# Product lab status

## Current direction

Give ProofRun users actionable errors when a verification command cannot execute.
ProofRun 1.8.7 returns setup exit 2 for OS/argument execution failures without a
traceback or fabricated receipt, preserving completed history and legacy exits.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.7 is a narrow execution-error correctness/usability release.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 stay. No dependency, command, workflow or gate expansion.
- Four regressions enter the existing ProofRun suite. Receipt schema v5,
  successful input hashes, subprocess lifecycle and snapshot behavior remain.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-11, started 19:55 PST)

- Started clean/synchronized at 4973d29. Inspected Git/history, memory,
  root/product docs, code/tests, active To-Sam, opportunities, validator/workflow
  and public issues/CI/license/origin. Baseline 48712991487 green; public/MIT;
  no new feedback or Sam reply. Optional outreach remains independent, attempt 1/3.
- Full warning-strict baseline passed 162 tests (one optional skip), twelve
  reproducible builds, six installs and all contracts/integrity checks.
- Reproduced permission-denied and bad-format check scripts raising uncaught
  OS errors. Invalid NUL arguments raised ValueError; verify had a generic
  ValueError response while run/library paths could expose a traceback.
- Added four regressions first. Old code failed one assertion and raised five
  errors; missing-command/nonzero controls already passed. Corrected focused
  suites passed 74 tests on Python 3.11/3.14 with one optional skip each.
- CheckExecutionError now wraps only OS/ValueError failures around the existing
  subprocess execution call. CLI returns 2 with check/executable and repair
  guidance. No new receipt for the affected incomplete execution.
- Keep missing-command 127, actual child exits, earlier suite receipts, input
  snapshots, caller environment and subprocess cleanup unchanged.

## Changes since the prior run

The prior run rejected unreadable input snapshots. This run handles failure of
the verification executable itself, so ordinary setup mistakes produce clear
repair instructions without raw tracebacks or invented child results.

## External-user value

A maintainer can diagnose a non-executable script, invalid file format or bad
argument directly from ProofRun's check context, repair it, and verify again.
Earlier completed receipts remain auditable; no permissions or shell behavior
are changed automatically and the tool does not repeat the command.

## Known issues

- This is a setup error with no complete new execution result. Review any effects
  before retrying; OS failures can concern execution generally, not just lookup.
- FileNotFound errors keep legacy recorded 127. Other OS/argument failures return
  2 and append no receipt; ordinary actual exit codes remain recorded.
- JSON setup failures emit no suite JSON document; use exit 2 and stderr.
- Earlier/concurrent checks can have completed and retained their receipts.
- Live script permission/format fixtures are POSIX-only; portable injected-error
  coverage runs elsewhere. No native Windows or outside-adoption claim.

## Decisions

- Preserve subprocess.run and its stream/cleanup behavior; catch failures only
  around execution. Do not rewrite process management or catch arbitrary bugs.
- Never infer a shell, chmod user files, retry or fabricate an execution receipt.
- Preserve schema/history and all successful input/command behavior.
- Test exact public source before changing only ProofRun consumers.

## Validation

- Portable execution errors, JSON/no-append/store-byte preservation, native
  permission/format repair, legacy exits and earlier suite receipts passed.
- Full focused suites pass as above; full portfolio precedes publication and
  exact public installed acceptance precedes consumer pin refresh. Full
  warning-strict portfolio passed 166 tests (one optional skip), twelve
  reproducible builds, six installs, all contracts and complete integrity.
- Modified runtime/CLI/tests parse with Python 3.10 grammar; diff checks pass.
- Public source a7502501844610d6187a8d061043e6c199ba9534 installed through pipx
  1.7.1/Python 3.11 on macOS; metadata/module version confirmed it. Actual CLI
  passed native permission/format failures in run and JSON verify, real NUL
  argument context, earlier suite receipt retention, repair/exactly-once execution,
  old receipt compatibility, missing 127, ordinary exit 7 and replay checks.
- Only ProofRun source consumers advance; the other five pins remain unchanged.
- Source CI 48929037277 passed Python 3.10–3.15. All 78 checked local links and
  anchors across nine entry points, ten release claims, legacy install aliases,
  pin preservation and diff checks pass. Runtime/tests remain the accepted source.

## Recommended next steps

1. Keep setup/incomplete execution distinct from completed command failure.
2. Prefer fresh workflow reports or reproduced defects over additional lab gates.
3. Preserve optional outreach limits and the December 19 platform review.

No human input is required for repository implementation.
