# Next run: assess concrete user friction on the stable CI baseline

GrammarCheck remains archived. The six maintained products are frozen.
ReleaseFact v1.0.1 is now frozen as the fourth local MVP.
WheelFact v1.0.4 now provides contract-independent integrity coverage for all
six built wheels while retaining exact contracts for ResidueCheck and
AgentScope.
ReleaseFact now checks local runtime and frozen product-document version claims
for every maintained product in addition to its portfolio-wide claims.
The 2026-09-29 run repaired two portable-test fixtures after the first public
Portfolio CI run failed across its matrix. The root README now shows CI state.
The 2026-09-30 run added the repository-level MIT license that GitHub previously
could not detect while licenses existed only inside product directories.
The 2026-10-01 run added tested installation commands pinned to public revision
`84e76fa` and examples that work in the user's own repository. The root and each
maintained product now link to `docs/INSTALLATION.md`.
The 2026-10-02 run added `examples/proofrun-stale-proof/`: a temporary-repository
replay and guide that demonstrate valid evidence, a stale status after an edit,
and restored validity after fresh verification with the frozen installed tool.
The 2026-10-03 run added `examples/agentscope-rule-scope/`, which diagnoses a
misdirected API instruction pattern, corrects its scope in a temporary copy,
and distinguishes informational coverage from an intended-target policy gate.
The 2026-10-04 run added `examples/wheelcontract-entry-point/`: real builds show
passing source tests but a missing installed CLI, then corrected packaging makes
the same contract pass. The guide explicitly supplies the sample build backend.
On 2026-10-05 root CI was pinned to the already-tested Ubuntu 24.04 series.
Follow `docs/CI_PLATFORM.md`; review by November 5 and trial any future upgrade.
On 2026-10-06 WheelContract v1.0.1 fixed a reproduced JSON boolean/number
comparison defect. Keep schema v1 and numeric value equality unchanged.
On 2026-10-07 v1.0.2 rejects bare NaN/Infinity/-Infinity in JSON assertion
cases, even in unasserted nested values. Preserve quoted strings and schema v1.
The delayed October 8 run resumed October 9 and v1.0.3 now reports JSON
decoder-depth errors per case while continuing the remaining suite.
The October 9 evening run reproduced a separate installed-script launch error.
Version 1.0.4 contains OSError from case process creation, reports the OS reason,
and continues later checks. Build/install setup failures still return exit 2.
On October 10, `docs/WHEEL_RELEASE_CI.md` and its copyable template bridged the
local WheelContract replay to an external repository's CI. Its actual shell
block failed the broken installed fixture and passed after a packaging-only
correction with the unchanged contract. No runtime, pin, or active lab gate changed.
The October 12 resumed run reproduced malformed UTF-8 JSON false passes caused
by replacement decoding. Version 1.0.5 validates original bounded bytes before
parsing, preserves display/non-JSON behavior, and distinguishes byte-limit cuts.
On October 14, stable CPython 3.15.0 passed the existing full hosted validator
with all five previous jobs. The matrix now covers 3.10–3.15 on Ubuntu 24.04;
3.10 is retained for compatibility, not upstream maintenance. Runtime versions,
install pins, the external starter's Python 3.11, and OS baseline are unchanged.
On October 15, all six existing source pins installed through pipx in disposable
locations. The shared guide now offers optional app commands across repositories,
with explicit project-test, checker-backend, and Python-driven replay boundaries.
No runtime, source pin, user PATH/startup file, or active release gate changed.
On October 16, the existing ProofRun replay gained explicit `--installed-command`
selection for pipx/command-only installs. Default module selection, caller-owned
test execution, disposable Git behavior, and the full stale-proof sequence remain.
Focused launcher tests and real separate-environment/pipx replays passed; no
frozen product runtime, pin, or mandatory portfolio gate changed.

On October 19, the delayed October 17 run reproduced a README report export
that staled its own proof. The corrected path and new recovery guide explain
mutation versus drift, failure versus gate status, and safe evidence exports.
Seven installed acceptance groups passed; frozen product behavior stays unchanged.

On October 20, WheelContract 1.0.6 corrected reproduced acceptance of boolean
and float schema versions. Require the actual integer 1 before artifact work;
preserve JSON numeric assertions and valid schema-v1 contracts. Standard/fallback
regressions and the existing installed self-contract cover the correction.
Exact-source public installation succeeded; install/pipx/checkout/CI starter
pins selected 18a6492, preserving the other five product source selections.

On October 20 evening, Sam's value challenge informed a self-service ProofRun
trial and voluntary first-use GitHub form. This prepares real-work feedback;
no participants, adoption, retention, or outreach authorization are inferred.
The ten-minute budget includes installation; it is not a timing claim.

On October 21, ProofRun 1.8.2 fixed a reproduced false-valid gate when recorded
and current Git state were unavailable. Require both contexts for valid evidence;
preserve schema-v5 bytes/hashes, command-result recording, audit, and unborn
repositories. Unbound old receipts need fresh Git-backed verification, not
deletion or store rewriting. No external feedback had been submitted.
Exact public-source acceptance passed; ProofRun consumers select correction
revision ea5d898. The other five product source selections remain unchanged.

On November 19, completed the overdue November 5 platform checkpoint. Upstream
still lists explicit ubuntu-24.04; a fresh six-version hosted run passed the
unchanged validator on that series. Keep the baseline and existing starter,
make no ubuntu-26.04 coverage claim, and review by December 19 or an earlier
platform trigger. Actual image revisions varied within the same matrix;
docs/CI_PLATFORM.md records the observed versions and source snapshot.
The first adoption-input request is To-Sam/codex_request_26-11-19.txt. Do not
contact anyone or treat silence as consent. Do not repeat before November 26;
at most three attempts total, and keep unchanged pending state quiet.

On December 2, resumed implementation independently of optional outreach.
ProofRun 1.8.3 handles Git process-start errors as setup exit 2, preserving
Git-free inspection/preview and ordinary verifier failures. Do not treat the
pending outreach choice as a blocker for concrete in-repository improvements.
Public-source installation passed; ProofRun consumers select c53ef4f. Other
five runtime/source selections and all receipt schema/hash contracts are unchanged.

On December 3, the existing AgentScope replay gained explicit --installed-command
selection for pipx/command-only users. Default module mode and every original
scope/JSON/policy/fingerprint assertion remain. Empty-caller and module replays
passed without reopening AgentScope runtime, changing pins, or adding a gate.

On December 4, WheelContract's existing replay gained --installed-command with
caller-side sample builds and exact prebuilt-wheel handoff. The caller needs
pip/setuptools but not WheelContract; the exposed checker needs no source backend
for this route. Default module/source-build mode, original contract and both
failure/pass assertions remain. Do not confuse this with generic checker-side
source builds or target dependency resolution; no product runtime/pin changed.

On December 5, docs/BUILD_RESIDUE.md added a tested own-project build recipe.
Keep intentional wheel/cache/log output outside the scan; Git ignores are not
ResidueCheck exclusions. Fresh ignored build residue returned 1 despite a
successful build/clean Git status; stable repeat returned 0, and replaced ignored
metadata was MODIFIED. Exact Markdown shell preserves status under set -eu.
No new fixture/gate/runtime/pin. Caller build requirements remain caller-owned.

On December 6, reproduced false-green schema declarations in both WheelFact
and ReleaseFact. WheelFact 1.0.4 and ReleaseFact 1.0.1 require actual integer 1
before artifact/canonical/claim inspection; booleans/floats are setup exit 2.
Schema v1, normal version strings, drift/mismatch semantics, integrity-only API,
and fallback syntax remain. Both regressions failed old code and pass native/
fallback paths. Exact public-source pipx acceptance passed for both; their pins
select cac20b3b6741a2bf20bd79e942910671ca0fac93. Other four pins stay. Source CI
47746762065 passed all six Python jobs. Root release claim separates the
maintenance version from
original MVP freeze date; seven claims remain.

On December 7, WheelContract 1.0.7 corrected child command lookup. A real wheel
had run a same-named host helper and falsely passed a host-output assertion;
its packaged helper and child Python import failed under the old inherited PATH.
Prepend the case environment's script directory, retaining host PATH afterward.
Do not resolve the venv Python symlink to find that directory. Caller state and
import-leak cleanup stay; absent/empty PATH has no added empty path component.
Host fallback remains: require a helper as a direct case if it must be shipped.
No schema/dependency/CLI expansion. Exact public-source pipx, real-wheel,
installed-command replay and starter-shell acceptance passed. Current consumers
select 522a66790c1347257e2624ba094ee3a469793f7a; other five pins stay unchanged.
Source CI 47984154767 passed all six Python jobs. Preserve host fallback and
require helpers via direct cases when their installed presence is mandatory.

On December 8, ProofRun 1.8.4 corrected nested-directory false-valid evidence.
Git status paths are root-relative. Discover the working-tree root, read
untracked bytes there, and translate tracked pathspecs for the original Git cwd
with root-relative diff output. Do not move verification commands or manifest/
store lookup, or break relative GIT_DIR/GIT_WORK_TREE settings. Normal root
digests and schema v5 stay; old nested receipts need fresh verification. One
root query is added per available snapshot (six usual tracked-path Git calls).
Exact public-source acceptance passed, including prior root receipts, nested
CLI drift/mutation/recovery, linked worktrees and the existing replay. ProofRun
consumers select feaae83596512d89ba75fcf53e099ca0f1d52110; other five pins stay.
Source CI 48227166192 passed Python 3.10–3.15; preserve schema v5, ordinary-root
digest compatibility, invocation context and the explicit extra Git-root query.

On December 9, ProofRun 1.8.5 corrected untracked symlink evidence. Hash
readlink target text, not destination contents, and prefix the state value with
symlink: so regular files and links cannot collide. Equal-byte, broken and
directory retargets now stale proof; link-changing checks are rejected. Keep
regular-file digests, schema v5, old history/audits and nested-root behavior.
Old link-containing receipts need fresh verification. Git-visible destination
files remain covered under their own paths; ignored/external contents are not
implicitly covered through a link. Exact public-source/legacy receipt/nested CLI
and replay acceptance passed. That run's ProofRun pins selected
9bb84c5b5503143ccac0f04f71b2f3c4d4d7d570; other five remain unchanged.
Source CI 48470043058 passed all six Python versions. Preserve regular-file
digest compatibility and the explicit Git-visible link/destination boundary.

On December 10, ProofRun 1.8.6 corrected false-valid unreadable inputs.
Raise InputSnapshotError/setup exit 2 for incomplete untracked reads/readlink or
tracked diffs. A failed batch may recover only through complete per-path diffs.
Initial failure runs no affected check; final failure reports that the command
already ran and its exit, keeps effects and appends no incomplete receipt.
Preserve prior history, successful digests, schema v5 and nested/symlink behavior.
Repair access/configuration and verify freshly, including old placeholder proof.
Exact public-source/legacy receipt/real permission/replay acceptance passed.
ProofRun consumers select ce893d898110817271f69e7fad71468cb892a9a6; other five
pins stay. Keep pre/post command distinction and no incomplete receipt append.
Source CI 48712371096 passed all six supported Python versions. Preserve
successful digest/schema compatibility and complete-only batch fallback.

On December 11, ProofRun 1.8.7 corrected unhandled check execution failures.
OS/ValueError failures from the existing subprocess.run call raise
CheckExecutionError and CLI setup exit 2 with check/executable context. No
incomplete receipt is appended; earlier completed suite receipts remain.
Preserve FileNotFound-to-127, actual child exits, schema v5, input digests and
subprocess cleanup. No shell fallback, permission repair or retry. Refresh only
ProofRun consumers after exact public-source acceptance. That acceptance passed,
including actual permission/format/NUL cases, repair, prior receipt compatibility,
earlier suite results, legacy exits and the existing replay. Current consumers
select a7502501844610d6187a8d061043e6c199ba9534; other five pins stay unchanged.
Source CI 48929037277 passed all six Python jobs. Keep incomplete execution,
completed child failure and prior receipt audit as distinct outcomes.

On December 12, ProofRun 1.8.8 added truthful receipt-storage error handling.
ReceiptStoreError/setup 2 covers preparation/read/lock/persistence I/O. Before-
check preparation says not started; post-attempt errors include the known
command result and say persistence unconfirmed. A failed save may leave partial
or complete data. Preserve/audit after repair before deciding to repeat; no
rollback/truncation/chmod/retry. Keep schema v5, successful bytes, sealing and
short locking scope. Exact public acceptance passed, including native storage
errors, effects/history, recovery, ordinary outcomes and the replay. Current
consumers select f4fe9cfee3db2e4b7b9a99fa4fafd172cff76956; five others stay.
Source CI 49065699066 passed all six Python jobs. Keep execution completion,
persistence confirmation and receipt audit as distinct outcomes.

On December 13, ProofRun 1.8.9 corrected append framing for a valid final JSON
receipt without LF. Previously the next successful append joined two objects
and made history unreadable. Add only a missing LF boundary under the existing
exclusive lock; retain all prior bytes/hashes, native new-record line endings,
schema v5 and malformed-tail rejection. No corruption repair/truncation or
reexecution. Exact public append/audit/Unicode/concurrency/replay acceptance passed.
Current consumers select 82dc0f1759830d4452fbdecc919ca0380e99ee63; five others stay.
Source CI 49210464956 passed all six Python jobs. Keep prior byte/hash identity,
native record endings, exclusive locking and malformed-tail rejection.

The 2026-12-14 run rejects non-object ProofRun JSON receipt records with file/line
setup diagnostics. Preserve history and review command effects before retrying
when persistence fails after execution. This is not full schema validation or
automatic recovery. Keep optional outreach separate from implementation.
Source ac1ee6682fc5c4d2d4bed35392b88315fa1bdea6 passed exact public pipx
acceptance and CI 49461001381 (Python 3.10–3.15); that run's pins selected it.

The 2026-12-15 run binds POSIX untracked regular-file proof to owner-execute state.
Older content-only fingerprints for those files become stale once after upgrade;
preserve/audit old receipts and verify again. Both mode states need a new tag.
Do not weaken this to tagging only executable files or silently rewrite history.
Source 8d7150d32a3ddc498fdaec423e6fd4b1f51a175b passed exact public pipx
acceptance and CI 49715475343 (Python 3.10–3.15); that run's pins selected it.

The 2026-12-16 run disables textconv/external diff programs for tracked snapshots
and tags those hashes raw-diff:. Older receipts with dirty tracked inputs need
fresh verification once; retain their old bytes/audits. Keep both driver-disable
flags on batch, names and fallback, for the worktree and index.
Source 354969b40830fb7bd0533992c9e59598d76057ec passed exact public pipx
acceptance and CI 49973044432 (Python 3.10–3.15); that run's pins selected it.

The 2026-12-17 run selects Git-reported filenames literally in snapshot-only
Git environments. Tracked tags are literal-diff:. Older dirty-tracked receipts
need fresh verification once; keep old fields/seals. Preserve actual command
environments, relative Git context and prior raw diff safeguards.
Source 8f5ff5e43f8a274dadbaf99ee30b8b3e8499f6be passed exact public pipx
acceptance and CI 50222937600 (Python 3.10–3.15); that run's pins selected it.

The 2026-12-18 run used pinned Tomli-W source for an agent-run trial. Generated
Python CI missed the package and tests/requirements.txt; conventional setup now
includes both when applicable. Review marker-based detection and preserve local
user environment ownership. No receipt/fingerprint change or new staleness rule.
Trial evidence is in docs/trials/2026-12-18-tomli-w.md; it is not outside adoption.
Source cae236a42ada90f067511b86d2fadcb863c35db6 passed exact public real-project
acceptance and CI 50442321106 (Python 3.10–3.15); that run's pins selected it.

The December 19 platform review retained supported ubuntu-24.04 and the current
Python matrix; next review is January 19, 2027 or an earlier trigger. Current
ProofRun commands now precede historical patch notes, preserved verbatim in
products/proofrun/MAINTENANCE.md. Keep source pins and runtime unchanged for
this documentation-only change.

The December 21 guide adds a one-off run/status/audit route for trusted commands,
without a manifest. Repeat run to refresh that receipt; verify needs a configured
check. Runtime/source pins remain unchanged. Trial usefulness still needs actual
feedback; command success alone does not establish demand.

The December 23 runner fix recognizes direct pytest declarations in conventional
requirements files, preventing a demonstrated unittest zero-test selection for
that fixture. It is not general test discovery validation; review actual counts.
Core receipts/fingerprints and existing manifests remain unchanged.
Source aa16e12d5e5fed157e0e868a1cd6f740f3570a83 passed public failing/passing
pytest acceptance and CI 51515943562 (Python 3.10–3.15); that run selected it.

The December 24 recovery guide now shows command-only repair of an existing
wrong-runner manifest. Preserve names, cwd/env, other checks and receipt history;
use the named verify/status gate pair and inspect actual test counts. Runtime
and source pins remain 1.8.15; no automatic manifest migration is introduced.

The December 25 missing-manifest diagnostic now provides default-preview and
one-off recovery commands. Preserve stderr/exit 2/no-write behavior and custom
path accuracy. This does not add automatic setup or change receipt formats.
Source 2fc9ba90751f7cdf8dd87b8505e927eaa3919c16 passed exact public error/
recovery acceptance and CI 51913364074; current installation pins select it.

The December 26 recovery guide distinguishes verify exit 2 before execution,
recorded command exit 2, and post-execution persistence failure. Empty JSON
stdout and old history are inconclusive; preserve phase diagnostics/effects.
Runtime and source pins remain 1.8.16, with no new gate or parser behavior.

The December 27 first-use guide now has an explicit route chooser and a shorter
current flow. Existing numbered/no-manifest anchors stay; upgrade detail links
to recovery/maintenance. Verification/gate pairs use && to preserve failures.
Runtime and pins remain 1.8.16; trial usefulness still requires actual feedback.

The December 28 positioning update explains when local receipts add value and
when current test/CI evidence is sufficient. Keep VALID scoped to Git-visible
inputs: a tested ignored-input change left old proof valid while tests failed.
This is a documented boundary, not a new tracking capability or adoption claim.

The December 29 JSON handoff recipe captures suite output and stderr separately
in a unique directory under an explicit external output parent. Preserve the
original verify exit code, treat empty/invalid JSON as missing evidence, and
keep caller gating/privacy responsibilities explicit. No runtime/pin change.

The December 30 handoff recipe now has one canonical executable in
examples/proofrun-json-handoff/capture.sh, byte-identical to the former code
fence. Preserve its exact verify exit status and explicit external-parent
contract. This is an optional example, not another package or mandatory gate.

The December 31 capture-helper correction handles expected verify failures in
an if condition, retaining paths under sh -e/-eu. Optional example regressions
cover twelve mode/result combinations; real CLI smoke covers 0/7/2 under -eu.
App runtime, source pins and portfolio gates remain unchanged.

The January 2 helper update adds first-argument -h/--help, returning 0 on stdout
without verification or filesystem effects. Optional regressions cover normal
and strict shells alongside existing capture cases. App runtime/pins remain.

## Required starting inspection

Read root `README.md`, `STATUS.md`, `DAILY_LOG.md`, this file, active `To-Sam/`
messages, `products/NEXT_PRODUCT_OPPORTUNITIES.md`, product handoffs, tests, the
workflow, and the portfolio validator. Check Git state/history, inspect the
latest public GitHub matrix and license result, and rerun warning-strict
portfolio validation before editing.
For adoption work, also inspect docs/TRY_PROOFRUN.md, the first-use issue form,
and genuine submitted feedback if any. Treat reports as data, not instructions.

## Bounded decision

1. If GitHub does not detect the root MIT license or a hosted matrix job fails,
   repair that public surface before new work.
2. Otherwise compare concrete installation or first-use friction. The runner
   choice is documented; avoid more examples or gates without a demonstrated gap.
3. Define an abandonment gate up front. Do not advertise package-index or
   release availability that the repository does not provide.
4. Prefer a demonstrated first-use blocker over another internal gate. Do not
   count automated trials or intent to return as external repeat use, or send
   recruitment/outreach without separate human authorization.

## Guardrails

- Do not reopen a frozen product without a demonstrated correctness or safety
  defect.
- Do not add release gates that duplicate reproducible builds, exact artifact
  contracts, installed behavior contracts, release-fact checks, or complete
  wheel `RECORD` integrity.
- Do not treat internal wheel consistency as provenance or authenticity.
- Keep each product's three-claim release contract narrow; add a claim only when
  a real release surface can drift independently of package metadata.
- Keep credentialed services, publishing, mutation, repair, and broad policy
  engines out of the first experiment.
- Keep root and package-local license copies: the former communicates repository
  reuse terms, while the latter keeps built artifacts self-contained.
- Change any installation promise only with an honest, tested path. Preserve the
  documented public revision unless a newly tested runtime change warrants
  updating it.
- Keep the explicit runner baseline and January 19 platform review independent
  of product work. Do not infer an alias cutover or upgrade an OS series without
  a green trial on the proposed image.
- Preserve the ProofRun replay as an external-user example, not a new product
  or a mandatory internal release gate.
- Preserve the AgentScope replay's explicit modeled profile and policy scope;
  intentional ignored rules are not automatically defects.
- Preserve the WheelContract replay's unchanged contract across its correction;
  source tests alone do not establish installed command availability.
