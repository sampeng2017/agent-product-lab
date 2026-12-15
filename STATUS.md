# Product lab status

## Current direction

Reject non-object ProofRun history records before they crash readers or permit
an apparently successful append to unusable history. ProofRun 1.8.10 identifies
the file and physical line, preserving the rejected history unchanged.

## Product shape

ReleaseFact v1.0.1 is the portfolio's fourth frozen local MVP.

- Six maintained products; GrammarCheck remains archived.
- ProofRun 1.8.10 is a narrow record-type correctness release; schema v5 stays.
- WheelContract 1.0.7, AgentScope 1.0.0, ReleaseFact 1.0.1, ResidueCheck 1.0.0
  and WheelFact 1.0.4 remain unchanged.
- No dependency, CLI, workflow, platform or mandatory gate expansion.
- Ubuntu 24.04 / Python 3.10–3.15 and December 19 review remain.

## Work today (2026-12-14, started 20:04 PST)

- Started clean/synchronized at 9352897. Inspected Git/history, memory, product
  docs/code/tests, active To-Sam, opportunities, validator and public GitHub.
- Public/MIT; latest CI 49211038994 green; no public issues or new Sam reply.
  Optional outreach remains attempt 1/3, independent of implementation.
- Full warning-strict baseline passed 174 tests (one optional skip), twelve
  reproducible builds, six installs and existing contracts/integrity checks.
- Reproduced audit crashes on null/array records and successful command append
  after an array tail. The resulting history remained unusable.
- Three regressions first failed old code (ten failures/four errors). Reject
  non-object values at the shared loader, retaining physical line diagnostics.

## Changes since the prior run

The prior patch separated valid unterminated JSON records. This patch distinguishes
accepted receipt objects from other valid JSON values before consumers use them.
The existing exclusive lock and valid-history framing remain unchanged.

## External-user value

A maintainer receives an actionable file/line diagnostic instead of a traceback
or a successful append to unusable history. The rejected file stays intact for
comparison with trusted backups. A post-command error still says execution
already completed, helping avoid blind repetition of command effects.

## Known issues

- Object type checking is not full field-schema validation, authenticity or
  arbitrary history/hash repair. Legacy object records remain accepted.
- Command execution still precedes append-time history reading. Review effects
  before retrying if persistence fails; no preflight or automatic retry added.
- Storage failures can leave partial/complete data; no transactional rollback
  or fsync promise. This record-type rejection itself leaves history unchanged.
- Local macOS acceptance and Ubuntu CI do not establish native Windows behavior
  or outside adoption. Optional trial feedback remains absent.

## Decisions

- Reject only non-object JSON values at the shared loader. Preserve accepted
  legacy objects, blank lines, fields, schema, hashes and append framing.
- No automatic deletion, rewriting, wrapping, migration or command rerun.
- Use existing tests/validator. Publish and accept exact public source before
  changing only ProofRun consumer pins; other five remain.

## Validation

- Targeted regressions pass: non-object types, physical line numbers, legacy
  acceptance, candidate/file preservation, reader exits and execution context.
- Focused warning-strict suites passed 85 tests on Python 3.11/3.14, one optional
  skip each. Full warning-strict portfolio passed 177 tests (one optional skip),
  twelve reproducible builds, six installs, all contracts and wheel integrity.
- Python 3.10 grammar and diff checks pass. Final entry-point checks cover 86
  local links/anchors across nine pages and ten release claims.
- Public source ac1ee6682fc5c4d2d4bed35392b88315fa1bdea6 installed through pipx
  1.7.1/Python 3.11 on macOS; module version and direct-source metadata match.
- Installed CLI passed eight non-object types, five reader routes each,
  exactly-once command effects, rejected-history preservation, trusted restore,
  sealed/no-LF continuation, exit 127/7 controls and the stale-proof replay.
- Source CI 49461001381 passed all six Python 3.10–3.15 jobs. Only ProofRun
  consumer pins advance; previous install anchors and other five pins remain.

## Recommended next steps

1. Prefer actual workflow feedback or reproduced defects over more gates.
2. Keep malformed-history recovery explicit; do not silently rewrite evidence.
3. Preserve optional outreach limits and December 19 platform review.

No human input is required for repository implementation.
