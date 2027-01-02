# Daily log

## 2026-07-08 — First run

Started from an empty Git repository. Researched current developer trust,
consumer subscription, and adult-learning needs, then evaluated three product
ideas: ProofRun, Renewal Radar, and Friction Deck. Selected ProofRun because the
AI-code verification gap is concrete, current, and small enough to address with
a useful local prototype.

Built the first dependency-free Python CLI. `proofrun run` now executes a named
command and stores a JSON Lines receipt containing timing, outcome, command, and
Git state. `proofrun status` reports whether each latest successful check still
applies to the current code, and `proofrun history` exposes recent evidence.
Added tests for successful, failed, expired, and working-tree-invalidated
receipts, plus product and run documentation.

Current state: runnable MVP with all three initial tests passing. The next run
should add a declarative check manifest and suite execution.

## 2026-07-08 — Manifest-driven verification

Continued ProofRun rather than revisiting product selection. The highest-value
gap from the previous state was repeatability: checks could be recorded one at
a time, but there was no standard suite entry point to dogfood inside this
repository. Implemented `proofrun verify`, which reads `proofrun.toml`, runs
all or selected checks, records one receipt per check, and can stop on first
failure with `--fail-fast`.

Added a repository-level `proofrun.toml` containing the unit-test workflow and
expanded tests to cover manifest loading, check selection, and fail-fast suite
execution. Updated README and product docs to make `verify` the primary
development workflow. Validation this run used both
`PYTHONPATH=src python3 -m unittest discover -s tests -v` and
`PYTHONPATH=src python3 -m proofrun verify`, both of which passed.

Current state: the project now supports both ad hoc checks and declarative
suite execution with append-only receipts. The next run should make `status`
more actionable by showing which files invalidated the last proof.

## 2026-07-09 — File-level invalidation reporting

Continued ProofRun on the same product path. The highest-value gap after the
manifest workflow was actionability: `proofrun status` could tell me that proof
went stale, but not which files caused the drift. Implemented a richer Git
snapshot in each new receipt by storing tracked-change digests and untracked
file digests alongside the aggregate fingerprint.

Updated `assess_receipts()` so stale working-tree proofs now carry structured
tracked and untracked path lists, and changed the CLI output to print those
paths inline when available. Kept backward compatibility for schema-v1 receipts
by falling back to the original generic message when old receipts only contain
the coarse fingerprint. Expanded tests to cover tracked edits, untracked-file
creation, and legacy-receipt reading.

Validation this run used `PYTHONPATH=src python3 -m unittest discover -s tests
-v`, which passed. The next run should add tamper-evident receipt chaining
and/or a compact export format so proof can be inspected or shared without
reading raw JSON Lines.

## 2026-07-09 — Tamper-evident receipt chain

Continued ProofRun and addressed the trust gap identified in the prior run:
the receipt file was append-only by convention, but ProofRun could not detect
if stored evidence had been edited. Schema-v3 receipts now contain a canonical
SHA-256 content hash and the digest of the preceding receipt. The new
`proofrun audit` command checks both each receipt and chain continuity, supports
human-readable and JSON output, and returns a failure exit code for a broken
chain. `proofrun status` also refuses to treat proof downstream of a detected
chain failure as valid.

Backward compatibility remains intentional. Schema-v1/v2 entries are shown as
legacy unsealed evidence, and the first new receipt links to the current legacy
tail. Added tests for valid sealing and links, tampering propagation through a
later receipt, and migration from a legacy store. Documented that a local hash
chain is tamper-evident rather than a digital signature and bumped the package
to 0.3.0.

Validation passed with 12 unit tests, the manifest-driven `proofrun verify`
workflow, human and JSON `proofrun audit`, `proofrun status`, and
`git diff --check`. Dogfooding reported six historical unsealed receipts and a
valid sealed chain. The next run should build a deterministic Markdown export
containing status and audit evidence for review or agent handoff.

## 2026-07-10 — Review-ready Markdown reports

Continued ProofRun and completed the shareability step selected in the previous
run. Added `proofrun report`, which renders repository state, evidence policy,
receipt-chain audit totals, and the latest result and metadata for every check
as Markdown. Stale checks include their reasons and, when available, the exact
tracked and untracked paths that invalidated them. Reports go to stdout or an
explicit `--output` path.

The renderer has stable ordering and a controllable assessment time for
deterministic tests. A damaged receipt store is still rendered for diagnosis,
but `report` exits nonzero so CI or agent workflows cannot mistake that artifact
for trusted evidence. Added coverage for report contents, changed-path output,
deterministic rendering, file export, and invalid-chain exit behavior; the suite
now has 14 tests. Also created the requested `To-Sam/` communication folder and
bumped ProofRun to 0.4.0.

Validation used the unit suite, `compileall`, `git diff --check`, report help,
and a live report against this repository's eight stored receipts. The next run
should add strict per-check `cwd` and `env` manifest options and record the
effective execution context in each receipt.

## 2026-07-11 — Reproducible per-check execution contexts

Continued ProofRun and implemented the multi-package workflow selected in the
previous handoff. Manifest checks now accept a repository-relative `cwd` plus a
`[checks.<name>.env]` string table. Commands inherit the process environment,
apply those overrides, and execute from the declared directory while their Git
snapshot continues to cover the full repository invocation root.

Made configuration failures safe and predictable: unsupported fields, invalid
environment entries, parent traversal, absolute paths, symlink escapes, and
missing directories are rejected, and every selected context is validated
before the first check starts. Schema-v4 receipts record the configured working
directory and environment overrides, and Markdown reports expose both. The
Python 3.10 dependency-free TOML fallback supports the same nested environment
tables. Documentation warns that override values are stored verbatim and must
not contain secrets.

Expanded the suite from 14 to 18 tests, covering actual cwd/env execution,
receipt and report metadata, strict manifest errors, preflight atomicity, and
fallback parsing. Validation passed with the full unit suite, `compileall`, and
`git diff --check`. The next run should add a compact path summary/limit for
large invalidation sets while retaining full path data in JSON output.

## 2026-07-12 — Compact invalidation path summaries

Continued ProofRun and completed the large-change readability improvement from
the previous handoff. Human `status` output and Markdown reports now display at
most 10 invalidating paths per check by default, followed by an exact overflow
count. Both commands accept `--path-limit N`, including zero for count-only
summaries. A shared presentation helper keeps ordering and limit behavior
consistent across both views.

The limit is deliberately presentation-only. `status --json` still returns
every tracked and untracked invalidating path, even when `--path-limit` is also
provided, so existing automation remains lossless. Added end-to-end coverage
for a 12-file drift across terminal status, structured JSON, and Markdown; the
suite now has 19 tests. Bumped ProofRun to 0.6.0 and updated user and product
documentation.

Validation passed with the full unit suite, `compileall`, `git diff --check`,
manifest-driven `verify`, audit, status, and a Markdown report export. The next
run should serialize concurrent receipt writers with a repository-local lock
to prevent receipt-chain forks or reordering.

## 2026-07-13 — Serialized concurrent receipt writers

Continued ProofRun and closed the chain-integrity race identified in the prior
handoff. Receipt append now acquires an OS-managed sibling lock before reading
the current tail, computing the previous link, sealing the new receipt, and
writing it. Readers coordinate through the same lock and cannot observe a
partial final record. Command execution remains outside this narrow critical
section, so independent verification work is not unnecessarily serialized.
The lock uses standard-library primitives on Unix and Windows and is released
by the operating system when a process exits.

Added a deterministic concurrency regression that releases eight writers at
once and deliberately slows receipt hashing to widen the historical race. The
test verifies that all eight records survive and every link audits as valid. A
second regression holds a writer mid-append and proves a reader waits for the
complete receipt; the full suite now contains 21 tests. Bumped ProofRun to 0.7.0
and documented the lock path, lifecycle, portability, and threat boundary.

Validation passed with the full unit suite, `compileall`, `git diff --check`,
and the manifest-driven ProofRun workflow. A separate live stress check started
eight CLI processes against one temporary store; all eight receipts were
retained and the entire chain audited as valid. The next run should use the
now-safe writer path to add bounded parallel manifest execution such as
`proofrun verify --jobs N`.

## 2026-07-14 — Bounded parallel manifest verification

Continued ProofRun with no pivot and no active message from Sam. Added
`proofrun verify --jobs N`, which defaults to the existing sequential behavior
and runs no more than the requested positive number of checks concurrently.
The scheduler keeps user-facing results in manifest order while the locked
receipt store records actual completion order, preserving an accurate and valid
hash chain.

Defined fail-fast behavior for concurrent suites: once ProofRun observes a
failure it stops launching new checks, but checks already running are allowed to
finish and retain their receipts. Added deterministic regressions for the
worker bound, result ordering, parallel fail-fast, invalid worker counts, and
CLI argument wiring. Documented the risk of interleaved child output and shared
file mutation, and bumped the package to 0.8.0. The suite now has 25 tests.

Validation passed with the full unit suite, `compileall`, `git diff --check`,
CLI help inspection, manifest-driven `verify --jobs 2`, receipt-chain audit,
status, and Markdown report export. The next run should add structured
`verify --json` output so agents and CI can consume suite results without
parsing terminal prose.

## 2026-07-15 — Machine-readable suite results

Continued ProofRun with no pivot and no active message from Sam. Added
`proofrun verify --json`, which emits one versioned document containing the
suite state and exit code, selected/executed/passed/failed/skipped counts,
skipped check names, and manifest-ordered per-check results with their complete
receipts. Failed suites preserve the first failing check's exit code, and
parallel or fail-fast scheduling retains the semantics established in the
previous run.

Made the output safe for real-world automation rather than only quiet test
commands: in JSON mode, child standard output is routed to standard error, so
arbitrary check logs cannot corrupt the JSON on standard output. Logs remain
visible, and child standard error is unchanged. Added an end-to-end regression
using a noisy subprocess plus a fail-fast contract test that verifies skipped
names, counts, and exit behavior. Bumped ProofRun to 0.9.0; the suite now has 27
tests.

Validation passed with the full unit suite, compileall, diff checks, CLI help,
manifest-driven JSON verification, receipt-chain audit, status, and Markdown
report export. The next run should add `status --require-valid` with optional
named-check selection so agents and CI can enforce rather than merely inspect
fresh proof.

## 2026-07-16 — Enforceable proof-status gate

Continued ProofRun with no pivot and no active message from Sam. Added optional
named-check selection to `proofrun status`; selections retain caller order and
names without receipts produce explicit `missing` results in both terminal and
JSON output. Added `--require-valid` as an acceptance contract: it exits 0 only
when all selected evidence is valid, exits 1 for stale or missing evidence and
for an empty unscoped store, and preserves exit 2 for malformed input or store
errors. Existing status calls remain informational and continue to exit 0.

Added end-to-end regressions for selecting a valid check while ignoring an
unrelated failure, mixed stale/missing JSON output, and empty-store rejection.
The suite grew from 27 to 30 tests, the package reached version 1.0.0, and the
README and product roadmap now document the gate for agent and CI use.

Validation passed with the full unit suite, compileall, diff checks, status help
inspection, a live missing-proof gate probe, manifest-driven verification,
receipt-chain audit, gated status, and Markdown report export. The next run
should compare pre- and post-command Git state so a check that mutates the
repository cannot accidentally claim proof for code it did not fully test.

## 2026-07-17 — Mutation-safe verification receipts

Continued ProofRun after reading Sam's note encouraging a pivot when the current
idea has no valuable improvements left. The repository still documented a
specific trust flaw: a passing check could alter code and receive a valid
receipt for the post-command state even though that state was not necessarily
verified. Closed that gap rather than pivoting prematurely, and archived the
processed note under `To-Sam/archive/`.

Every check now captures Git state before and after command execution. Schema-v5
receipts record both snapshots, the command's real exit code, the effective
ProofRun exit code, and structured mutation evidence for commit changes plus
tracked and untracked paths. When an otherwise-passing command mutates the
repository, ProofRun rejects the proof with exit 1. A failing mutator keeps its
original command exit code. Status and Markdown reports mark this evidence stale
for the permanent reason `repository changed during check` and show the mutated
paths; terminal suite output calls the result rejected instead of merely failed.

Added regressions for successful non-mutators, passing tracked/untracked
mutators, failing mutators, status diagnostics, report evidence, and schema
sealing. The suite grew from 30 to 32 tests and the package version is now 1.1.0.
Validation covered the full unit suite, compileall, diff checks, manifest-driven
structured verification, receipt audit, the named validity gate, and Markdown
report generation. The next run should add a practical agent/CI integration
example that publishes structured verification and a Markdown proof artifact.

## 2026-07-18 — GitHub Actions proof publishing

Continued ProofRun and completed the adoption task from the prior handoff. Added
an active GitHub Actions workflow for pushes, pull requests, and manual runs. It
installs the package, captures the versioned `verify --json` document outside
the checkout, renders the Markdown report into GitHub's job summary, and uploads
both evidence files as a 14-day artifact. The report, upload, and proof-gate
steps use `always()` so a failed verification does not short-circuit evidence
publication, while the original suite exit remains failed. A final receipt
audit plus `status --require-valid unit` independently rejects stale, missing,
damaged, or unsuccessful proof.

The runner temp location is a deliberate part of the integration contract.
Writing JSON or Markdown into the checkout while ProofRun is observing it could
make an otherwise valid check look like a repository mutator. Documented this
constraint and how to adapt the named gate for another manifest. Updated the
product roadmap from CI exploration to a conservative bootstrap command that
can generate starter configuration without overwriting user files.

Validation used the existing 32-test suite, Ruby's YAML parser, a local
simulation of the evidence-producing commands with runner-temp and job-summary
files, JSON parsing, byte comparison of the generated report and summary,
receipt audit, and the named validity gate. The next run should add
`proofrun init` to scaffold a starter manifest and CI workflow safely.

## 2026-07-19 — Conservative repository bootstrap

Continued ProofRun and completed the adoption improvement selected in the prior
handoff. Added `proofrun init`, which recognizes a single Python/unittest,
Python/pytest, Node.js, Rust, or Go project and writes a starter manifest. Mixed
or unknown repositories fail with an actionable request for an explicit command
instead of receiving a misleading default. Users can set the check name or pass
the exact command after `--`.

The command preserves existing project configuration by default. It preflights
every selected destination before writing, reports all conflicts, and only
replaces files when `--force` is explicit. Optional `--github-actions`
generation reproduces the repository's structured verification, Markdown
evidence publication, audit, and validity gate. It deliberately requires
`--ci-install` with a concrete pip requirement so ProofRun does not claim a
package location or publisher that does not yet exist.

Added four CLI regressions covering automatic detection, overwrite refusal and
force, multi-target preflight, generated workflow content, and the install-source
requirement, plus detection coverage across supported project types. The suite
grew from 32 to 37 tests and the package version is now 1.2.0. A disposable
repository smoke test generated valid TOML and YAML. Sam
offered to create a GitHub remote; the processed note is archived and an active
request now explains how to hand back an empty repository URL.

Validation used the full unit suite, compileall, diff checks, CLI help, generated
YAML parsing, manifest-driven structured verification, receipt audit, the named
validity gate, and Markdown report export. The next run should connect Sam's
remote, establish a pinned installation reference, run hosted CI, and exercise
the generated workflow in a separate sample repository.

## 2026-07-20 — Package-manager-aware Node bootstrap

Continued ProofRun while the active request for Sam's GitHub remote remains
unanswered. Used the time for a local adoption fix: the initial Node detector
treated every `package.json` as proof that `npm test` was runnable. It now parses
the manifest, requires a non-empty `scripts.test`, rejects the default
"no test specified" placeholder, and returns an actionable explicit-command
fallback rather than creating configuration that is guaranteed to fail.

Node bootstrap now honors npm, pnpm, Yarn, and Bun. A supported
`packageManager` declaration is authoritative; otherwise a single recognized
lockfile family selects the command, no lockfile defaults to npm, and conflicting
manager lockfiles are rejected instead of guessed. Bun uses `bun run test` while
the other managers use their native `test` command. Added regression coverage
for declarations, lockfiles, absent and placeholder scripts, and ambiguous
manager evidence. The full suite now contains 39 tests and the package version
is 1.3.0.

Validation covered the focused detector tests, the full unit suite, compileall,
diff checks, package version inspection, CLI help, manifest-driven structured
verification, receipt audit, the named validity gate, and Markdown report
generation. When Sam supplies the remote, the next run should publish and test
the pinned workflow. If that remains blocked, the next local adoption feature
should be a dry-run or structured preview for `proofrun init`.

## 2026-07-21 — Side-effect-free init previews

Continued ProofRun while the active GitHub remote request remains unanswered and
completed the local adoption improvement from the prior handoff. Scaffold
validation and rendering are now represented as an immutable plan that is
applied only after the CLI decides to write. `proofrun init --dry-run` uses that
same plan to report the detected or explicit command and whether each target
would be created or overwritten, without touching the filesystem.

Added `init --dry-run --json` for agent consumption. Its versioned document
contains the check name, command source and preset, selected command, force
state, target actions, and exact generated contents. JSON is deliberately
rejected without dry-run so machine-readable preview output cannot be confused
with a successful write. Existing conflict rules still apply: previewing an
overwrite requires explicit `--force`, while neither new nor existing files are
changed.

Added four regressions covering detected human previews, exact structured
content with mixed overwrite/create actions, the JSON safety guard, and a target
appearing between planning and apply. The suite now has 43 tests and the package
version is 1.4.0. Full unit tests,
compileall, diff checks, CLI help inspection, and a live structured preview
against this repository passed. The next run should publish and exercise hosted
CI if Sam supplies the remote; otherwise generated workflows should provision
pnpm, Yarn, or Bun when bootstrap selects those package managers.

## 2026-07-22 — Runnable Node CI scaffolds

Continued ProofRun while the active request for Sam's GitHub remote remains
unanswered. Closed the next documented local adoption gap: Node bootstrap could
select npm, pnpm, Yarn, or Bun, but the generated workflow neither provisioned
the selected tool nor installed project dependencies before running the test
command.

Detected Node presets now carry package-manager declaration and lockfile
metadata into workflow rendering. Generated CI sets up Node.js 24 for npm, pnpm,
and Yarn, uses the current official pnpm setup action, enables Corepack for
Yarn, and uses the official Bun setup action for Bun. It installs dependencies
before ProofRun verification, selecting `npm ci`, frozen pnpm/Yarn installs, or
`bun ci` when a matching lockfile exists and a normal install otherwise.
Structured init previews now expose the detected package manager alongside the
exact generated workflow.

Added a workflow matrix regression covering npm, declared pnpm, lockfile-only
pnpm, Yarn, and Bun setup/install behavior, including the absence of irrelevant
setup actions. The suite grew from 43 to 44 tests and the package version is now
1.5.0. Official setup behavior and current action majors were checked against
the setup-node, pnpm/action-setup, and Bun documentation. Full validation
covered the unit suite, Python compilation, diff checks, generated YAML for all
Node managers, structured verification, receipt audit, the named validity gate,
and Markdown reporting.

The next run should publish and exercise hosted CI if Sam supplies the remote.
If that remains blocked, benchmark exact Git fingerprinting with many and large
untracked files and optimize the measured bottleneck without weakening drift
detection.

## 2026-08-14 — Faster exact Git state inspection

Continued ProofRun after a full repository, history, documentation, test, and
active-message review. Sam's GitHub remote handoff remains unanswered, so the
run completed the documented local performance task. A disposable benchmark
with 4,002 untracked files totaling about 50 MB measured the old exact
`git_state` implementation at 0.300 seconds best-of-four warm samples.

The old path independently probed repository availability, head, branch,
tracked paths, untracked paths, and dirty state, causing seven Git subprocesses
even when no tracked file had changed. ProofRun now parses one NUL-delimited
porcelain-v2 status snapshot for all of that metadata and path discovery.
Per-file SHA-256 values and the aggregate fingerprint remain unchanged for
normal filesystem paths. Untracked content is now read in 1 MiB chunks instead
of allocating each complete file, and filesystem path bytes are hashed with
the platform encoding so unusual names are handled safely.

Added regressions proving the untracked-only path uses one Git call and retains
an embedded newline in a filename, plus coverage for staged rename parsing and
detached HEAD. A direct compatibility fixture confirmed identical tracked maps,
untracked maps, and aggregate fingerprints across unstaged edits, staged edits,
renames, and untracked files. The same benchmark reached 0.204 seconds after
the change, a 32% reduction. The suite now has 46 passing tests and ProofRun is
version 1.6.0.

The next run should configure and validate hosted CI if Sam supplies the
remote. Otherwise, it should benchmark repositories with many tracked changes:
exact path-level patch hashing still launches two Git diff subprocesses per
changed path and is now the clearest local fingerprint bottleneck.

## 2026-08-15 — Batched tracked-change fingerprints

Continued ProofRun after inspecting Git state/history, the README, STATUS,
DAILY_LOG, product documentation, tests, implementation, automation memory, and
the active `To-Sam` folder. The optional GitHub remote handoff still has no Sam
reply, so this run completed the documented local performance task rather than
waiting.

A disposable repository with 400 modified tracked files measured the old
fingerprint implementation at 15.443 seconds for one state snapshot. The status
scan was already consolidated, but exact tracked hashing still launched one
working-tree and one staged diff process per path: 801 Git subprocesses total.

ProofRun now retrieves each diff scope as one binary patch plus one NUL-safe
name list, then splits the unchanged patch bytes into per-file blocks before
feeding the existing SHA-256 construction. This reduces the normal snapshot to
five Git calls regardless of the number of changed files while retaining exact
file-level invalidation. If output from an external diff driver or unusual
merge state cannot be paired one block per path, that scope conservatively
falls back to the prior per-path algorithm.

The same 400-file fixture completed in 0.218 seconds best-of-four, about 71
times faster, and its complete tracked digest map matched the legacy result.
Added regression coverage across unstaged, staged, mixed staged/unstaged,
renamed, and embedded-newline paths, including an assertion on the fixed
five-call bound. The suite now has 47 tests and ProofRun is version 1.7.0.

The next run should publish and exercise hosted CI if Sam supplies the remote.
Otherwise, it should exercise generated manifests and verification end to end
in representative disposable Python, Node.js, Rust, and Go projects, then fix
the highest-value adoption failure discovered.

## 2026-08-16 — Mutation-safe Python bootstrap

Continued ProofRun after inspecting Git state and history, all product and
handoff documentation, the implementation, tests, automation memory, and the
active `To-Sam` request. Sam's optional GitHub remote handoff remains
unanswered, so this run followed the documented local adoption path.

Disposable first-run fixtures exercised Python/unittest, Node/npm, Go, and Rust
project detection. Node initialized and verified end to end. Go initialized and
verified after redirecting its host cache into sandbox-writable temporary
storage. Rust detection generated the intended `cargo test` manifest, but Cargo
is not installed on this host. Python exposed two real bootstrap failures: the
generated `python` launcher did not exist on this `python3`-only machine, and a
passing unittest run then created `__pycache__`, causing ProofRun's mutation
guard to reject its own generated check.

Detected Python presets now choose `python3` or `python` from the interpreter
family running ProofRun. They invoke Python with `-B`, and pytest presets also
disable the cache provider, keeping minimal repositories clean without weakening
mutation detection. Added Unix, PyPy, virtualenv, and Windows-style launcher
coverage plus a real init, commit, verify, and clean-worktree regression. The
same external Python fixture now passes verification and the named proof gate.
ProofRun is version 1.7.1 and the suite grew from 47 to 49 tests.

Validation covered the 49-test suite directly and through structured ProofRun
verification, compileall with external bytecode storage, diff checks, JSON init
preview parsing, workflow YAML parsing, receipt-chain audit, the named validity
gate, Markdown reporting, version inspection, and the Python, Node, and Go
adoption gates. The next local task, if the remote is still unavailable, should
redirect detected Rust build output into ignored `.proofrun/` storage and add a
mutation-safe end-to-end regression that can run when Cargo is available.

## 2026-08-17 — Mutation-safe Rust build output

Continued ProofRun after inspecting Git status and history, repository and
automation-memory handoffs, all product documentation, the implementation,
tests, and `To-Sam/`. The second optional request for a GitHub remote remains
unanswered, so local product work continued with the next documented Rust
adoption gap. Cargo is still not installed on this host.

Detected presets can now carry environment overrides into the generated
manifest. The Rust preset sets `CARGO_TARGET_DIR` to
`.proofrun/cargo-target`, which is covered by ProofRun's runtime-local
`.proofrun/.gitignore`. As a result, ordinary Cargo build output cannot cause a
passing generated check to be rejected as a repository mutator merely because
the adopter lacks a root `target/` ignore rule. The exact detected environment
is also present in structured init previews and remains recorded in receipts.

Added an executable adoption regression that creates a Rust-shaped repository,
runs `proofrun init`, commits the scaffold, invokes verification through a
deterministic Cargo stand-in, enforces the named proof gate, inspects the
receipt environment, and confirms the worktree stays clean while the fake
build artifact exists under `.proofrun/cargo-target`. This verifies the whole
ProofRun integration without pretending native Rust compilation ran. Cargo can
still create or update `Cargo.lock`; that file is meaningful verification input
and intentionally remains visible to mutation detection, so adopters should
stabilize it before verification.

ProofRun is version 1.7.2 and the suite grew from 49 to 50 tests. Validation
covered the full suite, compilation, whitespace checks, structured init preview,
workflow YAML parsing, manifest-driven structured verification, receipt audit,
the named validity gate, Markdown reporting, and version output. The next local
task, if hosted CI remains unavailable, should run this fixture with native
Cargo when a runtime becomes available; otherwise add a real pytest adoption
fixture and fix the highest-value failure it exposes.

## 2026-08-18 — Runnable Python CI scaffolds

Continued ProofRun after inspecting Git state and history, automation memory,
all product and handoff documentation, tests, implementation, and `To-Sam/`.
The optional GitHub remote request remains unanswered. Cargo is unavailable,
so this run followed the documented pytest adoption path.

The host interpreter did not include pytest. A disposable `uv` environment
provisioned pytest 9.1.1 and exercised a real pytest-shaped repository through
automatic detection, manifest and workflow creation, commit, verification,
named proof gating, and a clean final Git state. The mutation-safe command
worked as intended: `-B` suppressed bytecode and `-p no:cacheprovider`
suppressed `.pytest_cache`.

The exercise highlighted a larger first-run gap in generated CI: Python
workflows installed ProofRun but did not install pytest or project test
requirements. Detected Python presets now retain the conventional requirements
files present in the repository. Generated workflows install
`requirements.txt`, `requirements-dev.txt`, and `requirements-test.txt` in a
stable order, then explicitly add pytest when that runner was selected. This
setup runs before ProofRun verification, so dependency installation is outside
the repository snapshots that form evidence. Nonstandard dependency managers
and optional extras remain deliberately outside narrow automatic detection.

Added workflow regressions for minimal pytest, all three requirements files,
and unittest with requirements, plus the real pytest init-to-gate fixture. The
dependency-free suite now has 52 tests with the real-runner fixture skipped when
pytest is absent; all 52 execute in the disposable pytest environment. ProofRun
is version 1.8.0. The next local task, if hosted CI and native Cargo remain
unavailable, should exercise pnpm, Yarn, and Bun generated workflows end to end
and fix the highest-value failure found.

## 2026-08-19 — Deterministic pnpm setup versions

Continued ProofRun after inspecting Git state and history, automation memory,
the README, STATUS, DAILY_LOG, product documentation, tests, implementation,
and the active `To-Sam/` request. Sam's optional GitHub remote handoff remains
unanswered, so the run followed the documented local Node adoption path.

Native pnpm and Yarn probes reached the installed Corepack runtime but could not
download their package managers because the host registry certificate chain was
not accepted. The installed Bun runtime remained available. Current official
pnpm action documentation and active upstream v6 regressions exposed a concrete
generated-workflow risk: ProofRun omitted `with.version` when `packageManager`
declared pnpm, leaving the setup action to infer a version even though v6 has
been reported selecting a different release.

Detected Node presets now parse and retain the declared package-manager version,
remove the optional Corepack integrity suffix only for the setup-action input,
and reject malformed declarations that do not use `manager@version`. Generated
pnpm workflows pass that version explicitly; lockfile-only projects still use
the explicit `latest` fallback because their repository contains no
authoritative tool version. Structured dry-run JSON now exposes the parsed
version for agent review.

Added regressions for version retention, integrity suffixes, malformed
declarations, generated workflow input, and structured previews. ProofRun is
version 1.8.1 and the suite has 53 tests. The next local task, if hosted CI and
native Cargo remain unavailable, should complete native pnpm/Yarn fixtures when
the certificate path is repaired, or add a real Bun init-to-proof fixture using
the installed runtime.

## 2026-08-20 — Product lab pivot prepared

Sam confirmed that ProofRun's local MVP can be treated as complete and explicitly
requested a switch to a new idea. The repository was reorganized so this intent
survives without conversational memory: all ProofRun-specific source, tests,
packaging, documentation, and its example workflow now live under
`products/proofrun/`.

Root `README.md` and `STATUS.md` now describe a multi-product lab rather than an
active ProofRun project. `NEXT_RUN.md` requires the next autonomous run to
research at least three current opportunities, compare them, select one, rename
the `products/next-product/` placeholder to a stable product slug, and build a
tested runnable wedge in the same run. The optional ProofRun remote request was
archived because distribution work is no longer the active objective.

ProofRun v1.8.1 remains frozen and recoverable with its original documentation
and history. Its 53-test suite and manifest-driven verification were rerun from
the nested product directory after the move. The next run should begin with
fresh opportunity evidence rather than extending ProofRun or automatically
reviving the candidates from its original exploration.

## 2026-08-20 — AgentScope v0.1.0 selected and built

Followed the documented product pivot after inspecting the clean Git state and
recent history, automation memory, root and product handoffs, ProofRun source
and tests, and `To-Sam/`. No active Sam message was present. The frozen ProofRun
baseline remained healthy: all 53 tests passed with one expected skip because
the optional real pytest runtime is not installed.

Researched three current opportunities: an instruction-scope debugger, an MCP
configuration change reviewer, and a coding-agent environment preflight. The
comparison used the open AGENTS.md format, current GitHub Copilot instruction
and environment documentation, current VS Code and MCP security guidance, and
visible adjacent open-source tools. Instruction scope was selected because
clients now combine several formats under differing scope rules, while existing
linters primarily validate content, references, or general readiness rather
than answering which guidance applies to one target under a named client model.
The evidence and risks are preserved in
`products/agentscope/docs/OPPORTUNITIES.md`.

Replaced the temporary `products/next-product/` workspace with AgentScope
v0.1.0. The dependency-free Python CLI accepts existing or planned target paths,
rejects repository escapes, and models both nearest-file `AGENTS.md` precedence
and Copilot CLI aggregation. It explains applied, shadowed, and ignored sources;
evaluates conservative scalar `applyTo` globs; emits stable schema-v1 JSON; and
can exit nonzero when any target lacks applicable guidance. Product-local
instructions make the tool immediately dogfoodable.

Seven automated tests cover nested precedence, planned files, cross-format
aggregation, matching and nonmatching path rules, one-segment glob behavior,
repository containment, JSON, gate exits, and invalid roots. Direct tests,
compileall, human/JSON smoke runs, package metadata parsing, whitespace checks,
and the preserved ProofRun suite passed. The next run should add a cross-profile
comparison and divergence gate before widening instruction syntax support.

## 2026-08-20 — AgentScope cross-profile comparison

Continued AgentScope after inspecting the automation memory, clean Git state and
history, portfolio handoffs, active messages, product documentation, tests, and
implementation. The existing seven-test baseline passed and no active message
from Sam required a change in direction.

AgentScope v0.2.0 adds a comparison model separate from presentation. For every
requested target, it evaluates both supported profiles and preserves their
ordered applied paths, the paths common to both, and the paths unique to each.
Only effective applied-path differences count as divergence, so a discovered
but unmatched Copilot path rule does not create a false policy failure.

The new `agentscope compare TARGET...` surface renders concise human groups or a
schema-v1 JSON document with aggregate divergence counts and per-profile source
sets. Informational comparisons still exit 0; `--fail-on-divergence` exits 1
when any target differs, while invalid repository input retains exit 2. Existing
inspection syntax and its missing-guidance gate remain unchanged.

Five new tests cover nested `AGENTS.md`, Copilot-only `CLAUDE.md`, matching and
unmatched path rules, multiple targets, empty guidance, human output, JSON, and
the gate contract. The full 12-test AgentScope suite, compilation, JSON parsing,
human dogfooding, package metadata, whitespace checks, and the frozen ProofRun
baseline passed. The next run should build a source-grounded compatibility
matrix for scalar `applyTo` globs and align the matcher with documented GitHub
semantics before adding broader frontmatter or `@` reference support.

## 2026-08-21 — AgentScope dot-path glob compatibility

Continued AgentScope after inspecting the clean Git state and history,
automation memory, portfolio handoffs, active `To-Sam/` messages, product
documentation, tests, and implementation. No Sam request was active, and the
12-test AgentScope baseline passed before changes.

GitHub's current Copilot CLI documentation now provides a concrete glob example
set for root-only wildcards, recursive wildcards, anchored directories, nested
segments, and comma-separated patterns. Those examples are captured in a new
source-linked compatibility matrix and an executable table, along with explicit
AgentScope boundaries for `?`, dot paths, `./`, and undocumented leading `/`.

The matrix exposed a real normalization defect: `lstrip("./")` removed every
leading dot or slash character rather than one optional `./` prefix. As a
result, `.github/**/*.yml` could not match `.github/workflows/test.yml`, `.*`
incorrectly matched ordinary root files, and `/src/*.py` silently behaved like
`src/*.py`. Normalization now removes exactly one explicit `./`, preserving all
other leading path characters.

Added 26 table rows and an end-to-end comma-separated OR regression, taking the
suite from 12 to 14 tests and AgentScope to v0.2.1. Both schema-v1 JSON surfaces,
both policy gates, compilation, package metadata, and representative existing
and planned targets passed. Frozen ProofRun also passed all 53 tests with one
expected optional pytest-runtime skip; its 49-receipt chain remains audit-valid.
The next run should explain supported Copilot CLI `@` references with cycle,
depth, missing-file, and repository-escape diagnostics.

## 2026-08-22 — AgentScope recursive instruction references

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, portfolio and product handoffs, active `To-Sam/` messages,
documentation, implementation, and tests. No Sam request was active, and the
14-test v0.2.1 baseline passed before changes.

GitHub's current Copilot CLI documentation confirms that repository Copilot
instructions, `AGENTS.md`, and `CLAUDE.md` can import relative `@path` files
recursively. Referenced files must remain in the repository; absolute and
home-relative paths are not loaded; and imports are not expanded from
`GEMINI.md` or modular `*.instructions.md`. GitHub documents cycle, size, and
depth guards without publishing their numeric limits.

AgentScope v0.3.0 now resolves supported imports immediately and depth-first,
relative to each containing file. Valid files appear as applied
`copilot-reference` sources, are deduplicated after their first appearance, and
participate in cross-profile divergence. Missing or non-file targets, cycles,
absolute and `~/` paths, repository and symlink escapes, and excess depth appear
as ordered `invalid` diagnostics and do not increase applied counts. AgentScope
uses an explicit 10-edge safety limit, documented as its own conservative
boundary rather than Copilot CLI's unpublished value. `GEMINI.md` and path-
specific sources preserve their existing no-expansion behavior.

The existing source object accommodates the new kind and state, so both human
output and inspection schema v1 remain structurally stable. Added a source-
linked reference contract and six end-to-end tests for recursive relative
imports, comparison, cycles, missing and disallowed paths, source boundaries,
depth, symlink escapes, and human/JSON rendering. The AgentScope suite grew from
14 to 20 tests;
tests, compilation, version/TOML checks, JSON parsing, human comparison, and
diff checks passed. Frozen ProofRun passed all 53 tests with one expected
optional pytest skip, and its receipt chain is audit-valid.

The next run should add an opt-in invalid-reference policy gate and aggregate
diagnostic counts for human and JSON consumers while keeping ordinary
inspection informational.

## 2026-08-23 — AgentScope enforceable reference diagnostics

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, portfolio handoffs, active `To-Sam/` messages, all active
product documentation, implementation, and tests. No Sam request was active,
and the 20-test v0.3.0 baseline passed before changes.

AgentScope v0.4.0 adds `--fail-on-invalid-references` as an opt-in inspection
policy. Ordinary inspection remains informational and exits 0; the gate exits 1
after rendering the full report when any selected target has a rejected
Copilot reference. Invalid repository input retains exit 2. The new policy and
`--require-instructions` compose with OR semantics across multiple targets, so
either missing guidance or an invalid reference is enforceable without losing
the other targets' diagnostics. The reference gate is inert for profiles that
do not model reference diagnostics.

Human inspection now summarizes applied-source and invalid-reference totals and
adds the diagnostic count to every target heading while retaining the ordered
source-level reasons. Inspection JSON moved from schema v1 to v2 with additive
`invalid_reference_count` fields at the document and target levels. Aggregate
counts sum per-target occurrences, which preserves the impact of a shared bad
source across several requested targets. The existing source objects are
unchanged, and comparison JSON remains schema v1 because its shape did not
change.

The AgentScope suite grew from 20 to 21 tests with coverage for the default,
both gates independently and together, multi-target aggregation, profile
boundaries, human/JSON output, and invalid-input precedence. Tests, compilation,
CLI help/version, package metadata, schema parsing, dogfooding, and whitespace
checks passed. Frozen ProofRun passed all 53 tests with one expected optional
pytest-runtime skip; its 52-receipt chain remains audit-valid.

The next run should distinguish malformed or unsupported path-instruction
frontmatter from a valid nonmatching rule, then evaluate a broader invalid-source
policy without silently widening the reference-specific gate.

## 2026-08-24 — AgentScope path-instruction diagnostics

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, portfolio handoffs, active `To-Sam/` messages, every active
product document, implementation, and test. No Sam request was active, and the
21-test v0.4.0 baseline passed before changes. Frozen ProofRun remained outside
the active implementation scope.

GitHub's current Copilot CLI documentation requires a frontmatter block at the
start of each `*.instructions.md` file, demonstrates `applyTo` as a one-line glob
scalar, and separates multiple patterns with commas. It documents
`excludeAgent` as an optional sibling key but does not publish list, mapping, or
multiline `applyTo` forms. AgentScope now implements that narrow contract
directly without adding a YAML runtime dependency.

AgentScope v0.5.0 distinguishes invalid configuration from a valid scope miss.
Missing opening or closing delimiters, missing or duplicate keys, empty values,
block and inline lists, mappings, multiline values, missing colons, unmatched
quotes, and empty comma items produce precise ordered `invalid` path sources.
Valid scalar globs retain all v0.2.1 matching behavior; a valid nonmatch remains
`ignored`. The source object shape and recursive-reference behavior are
unchanged.

Inspection JSON moved from schema v2 to v3 with additive aggregate and
per-target `invalid_source_count` values. The existing
`invalid_reference_count` remains its narrower subset. A new opt-in
`--fail-on-invalid-sources` gate enforces the superset while the existing
reference gate keeps its exact behavior; all inspection gates compose with OR
semantics, render before failing, remain informational by default, and preserve
exit 2 for invalid repository input. Comparison remains schema v1 and compares
applied paths only.

Added a source-linked frontmatter compatibility contract and two test methods,
bringing the suite from 21 to 23 tests. Validation covered Python 3.14 and
warning-strict Python 3.11 suites, compilation, human and both JSON surfaces,
policy exits, a Python 3.11 wheel build/install smoke, package metadata,
whitespace checks, and the frozen ProofRun test and evidence baseline. The next
run should align remaining repository-local Copilot discovery with current
documentation, beginning with `.claude/CLAUDE.md`, before considering user-level
instruction inputs.

## 2026-08-25 — AgentScope nested repository discovery

Continued AgentScope after inspecting the clean Git state and history,
automation memory, portfolio handoffs, active `To-Sam/` messages, every active
product document, implementation, and test. No Sam request was active, and the
23-test v0.5.0 baseline passed before changes. Frozen ProofRun remained outside
the active implementation scope.

GitHub's current Copilot CLI documentation defines repository and agent
instruction discovery across standard locations, explicitly includes
`.claude/CLAUDE.md`, says applicable sources are combined without a general
precedence order, and removes duplicate copies. AgentScope now models the
selected repository root and each target ancestor as its explicit
standard-location chain. It discovers nested `.github/copilot-instructions.md`,
`AGENTS.md`, `CLAUDE.md`, `.claude/CLAUDE.md`, `GEMINI.md`, and ancestor
`.github/instructions/**/*.instructions.md` trees.

AgentScope v0.6.0 presents standard files root-to-target in a documented
per-directory order, expands supported imports immediately in depth-first
order, and then presents modular sources root-to-target with stable path
sorting. This is an AgentScope reporting contract rather than a precedence
claim. Direct and referenced routes now share a resolved-path discovery set, so
the first route wins and later standard, modular, or equivalent symlink routes
do not duplicate a source.

Added a source-linked discovery compatibility contract and two end-to-end test
methods for nested locations, ordering, matching, and cross-route
deduplication. The suite grew from 23 to 25 tests while inspection schema v3,
comparison schema v1, source objects, reference/frontmatter diagnostics, and
policy exits remained unchanged. Python 3.14 and warning-strict Python 3.11
tests, compilation, human/JSON dogfooding, metadata parsing, and diff checks
passed, as did an isolated Python 3.11 wheel build/install and console smoke.
Frozen ProofRun passed all 53 tests with one expected optional pytest skip, and
its 54-receipt chain remained audit-valid. The next run should add an explicit
repository-contained Copilot session-directory input and distinguish
intermediate-only directories from target-nested locations for modular
discovery.

## 2026-08-26 — AgentScope explicit session discovery

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, portfolio and product handoffs, active `To-Sam/` messages,
all active-product documentation, implementation, and tests. No Sam request was
active, and the 25-test v0.6.0 baseline passed before changes. Frozen ProofRun
remained outside the active implementation scope.

Rechecked GitHub's current Copilot CLI custom-instruction documentation. It
still defines ordinary standard locations at the repository root, session
working directory, directories between them, and target-nested directories,
while explicitly excluding modular `*.instructions.md` discovery from
intermediate directories.

AgentScope v0.7.0 adds `--cwd` to inspection and comparison as explicit model
input. Relative values are anchored at `--root`; absolute values must still be
contained. The directory must exist, be a directory, and remain within the
repository after symlink resolution. AgentScope does not change the process
working directory or infer hidden process state, and the repository-root
default preserves v0.6.0 behavior.

The Copilot profile now classifies standard discovery as repository root,
session intermediate, session, and target-nested locations. Standard files use
all four roles; modular instruction trees use root, session, and target-only
locations but skip intermediate-only directories. Divergent session and target
branches are deterministic: the session branch is reported before the target
branch. Planned targets remain supported, source reasons expose the location
role, and resolved-path/reference deduplication remains first-route-wins.

Inspection schema v4 and comparison schema v2 add the repository-relative
`session_directory` so saved results remain reproducible; existing target and
source object shapes and gate exits are unchanged. Four test methods cover
nested and divergent sessions, planned targets, root-default compatibility,
outside/file/symlink containment, role reasons, and both CLI JSON contracts,
expanding the suite from 25 to 29 tests.

AgentScope passed all 29 tests under Python 3.14 and warning-strict Python 3.11,
plus compilation and whitespace checks. Frozen ProofRun passed all 53 tests
with one expected optional pytest skip. Package/CLI and post-commit evidence
validation are recorded in the final run handoff. The next run should add
explainable identical-content deduplication for eligible Copilot standard files
without disturbing session-aware ordering or resolved-path deduplication.

## 2026-08-28 — AgentScope standard-content deduplication

Continued AgentScope after inspecting the clean Git state and history,
automation memory, portfolio handoffs, active `To-Sam/` messages, all active
product documentation, implementation, and tests. No Sam request was active,
and the 29-test v0.7.0 baseline passed before changes. ProofRun remained frozen.

Rechecked GitHub's current Copilot CLI custom-instruction documentation. It
still says Copilot combines applicable sources while removing duplicate copies
of identical user-level, repository-wide, and agent instructions; modular
path-specific files remain a separate matching category. The same page says
line placement and blank lines do not affect instruction content.

AgentScope v0.8.0 now compares normalized complete text across the modeled
standard files: `.github/copilot-instructions.md`, `AGENTS.md`, both `CLAUDE.md`
locations, and `GEMINI.md`. It removes blank lines, trims surrounding line
whitespace, and joins nonblank lines with spaces. The first source remains
`applied`; later distinct paths with the same value appear as `duplicate` and
name the retained source. Partial-content similarity never deduplicates.

Resolved-path and symlink identity still win before content comparison.
Modular and imported files neither participate in nor seed the standard-content
map. Duplicate wrappers still expand supported `@` lines immediately from their
own locations, so identical wrapper text cannot hide distinct relative imports.
Comparison continues to use applied paths only. The existing source object
already carries state and reason, so inspection schema v4 and comparison schema
v2 remain unchanged.

Two new test methods cover root, intermediate, session, target-nested, and
divergent discovery; cross-kind and whitespace-normalized copies; distinct
partial content; modular exclusions; retained-source reasons; human/JSON state;
and copied wrappers with different relative imports. The suite grew from 29 to
31 tests and passed under Python 3.14 and warning-strict Python 3.11. Compilation,
version/TOML checks, inspection and comparison JSON dogfooding, whitespace
checks, and an isolated Python 3.11 wheel build/install smoke passed. Frozen
ProofRun passed all 53 tests with one expected optional pytest-runtime skip.

The next run should evaluate a repeatable, repository-contained CLI input for
additional Copilot instruction directories without implicitly reading
`COPILOT_CUSTOM_INSTRUCTIONS_DIRS` from the process environment.

## 2026-08-28 — AgentScope explicit additional instruction directories

Continued AgentScope after inspecting the clean Git state and history,
automation memory, portfolio and product handoffs, active `To-Sam/` messages,
all active documentation, implementation, and tests. No Sam request was active,
and the 31-test v0.8.0 baseline passed before changes. ProofRun remained frozen.

Rechecked GitHub's current Copilot CLI documentation. It identifies
`COPILOT_CUSTOM_INSTRUCTIONS_DIRS` as a comma-separated list of directories
that add `AGENTS.md` and `*.instructions.md` sources, but it does not define
their precedence or nested `AGENTS.md` scope. AgentScope v0.9.0 therefore adds a
repeatable `--instructions-dir` model input to inspection and comparison instead
of reading environment state. Relative paths use `--root`; every directory must
exist, resolve inside the repository, and remain contained through symlinks.
Equivalent inputs collapse to their first position.

Ordinary repository/session sources remain first. Each additional directory is
then visited in caller order, contributing its direct `AGENTS.md` followed by
recursively discovered `*.instructions.md` files in path order. This explicit
direct-file boundary avoids inventing nested-agent scope. Additional sources use
the existing recursive-reference, repository-relative glob, normalized-content,
resolved-route, planned-target, comparison, diagnostic, and policy behavior.
Instruction-file symlinks that escape the root now become invalid diagnostics
instead of causing external reads across both ordinary and additional routes.

Inspection schema v5 and comparison schema v3 record the effective deduplicated
`additional_instruction_directories` list while leaving target and source
objects unchanged. Human output records the same context. Three new test
methods cover ordered multiple directories, recursive modular files, imports,
content and route deduplication, planned targets, profile comparison, invalid
policy exits, duplicate inputs, missing/file/outside/symlink directories, and
escaping source symlinks. The suite grew from 31 to 34 tests.

AgentScope passed all 34 tests on Python 3.14 and warning-strict Python 3.11,
plus compilation, metadata, help, human/JSON dogfooding, and diff checks. A
Python 3.11 no-isolation wheel build and isolated console-script install passed.
Frozen ProofRun passed all 53 tests with one expected optional pytest-runtime
skip. Post-commit evidence validation is recorded in the final handoff. The next
run should add a read-only root CI workflow that validates both products and
isolated package installs from one maintained entry point.

## 2026-08-29 — Portfolio compatibility and package CI

Continued AgentScope after inspecting the clean Git state and history,
automation memory, portfolio and product handoffs, active `To-Sam/` messages,
product documentation, implementation, and tests. No Sam request was active.
The AgentScope baseline passed all 34 tests; frozen ProofRun passed all 53 tests
with one expected optional pytest-runtime skip.

Added a root GitHub Actions workflow for push, pull request, and manual runs.
The matrix covers Python 3.10, 3.11, 3.12, 3.13, and 3.14, matching both
packages' `>=3.10` metadata across current stable minors. Python 3.10 promotes
warnings to errors. The workflow uses the current official checkout and Python
setup action majors, grants only read access to repository contents, disables
persisted checkout credentials, fails matrix jobs independently, and has a
bounded timeout. Each job explicitly installs the packages' shared declared
`setuptools>=68` build backend because modern Python installations need not
bundle it.

Added `scripts/validate-portfolio.sh` as the shared local and hosted validation
entry point. For each product it runs the unit suite without checkout bytecode,
compiles sources into a temporary cache, builds a wheel without publishing,
installs the exact wheel with dependencies disabled into a fresh virtual
environment, and exercises the installed console command. All generated state
lives under a temporary directory and is removed on exit. This proves both the
active AgentScope package and frozen ProofRun distribution while keeping the
checkout clean and avoiding editable-install blind spots. The validator
preflights the build backend and emits a concise remediation when a selected
local interpreter does not provide it.

Updated root and AgentScope documentation, product status, and the next-run
handoff. Final validation passed through the warning-strict shared script on
Python 3.11: all 34 AgentScope tests, 52 ProofRun tests with one expected skip,
both compile passes, both no-isolation wheel builds, both isolated installs, and
both console smokes. Shell syntax, dependency-free Ruby YAML parsing, Git
whitespace checks, the missing-backend preflight, and checkout cleanliness also
passed. The next run should make unreadable or non-UTF-8 Copilot standard files
explicit invalid diagnostics so `--fail-on-invalid-sources` cannot accept
instructions AgentScope could not inspect.

## 2026-08-30 — AgentScope unreadable-source diagnostics

Continued AgentScope after inspecting the clean Git state and history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the 34-test v0.9.0 baseline passed, and ProofRun remained frozen.

AgentScope v0.10.0 now requires every directly discovered Copilot source to be
readable UTF-8 before it is applied, normalized for duplicate detection, or
used for reference expansion. Invalid encoding produces the stable diagnostic
`instruction file is not valid UTF-8`; other read failures produce
`instruction file could not be read`. Neither outcome includes exception text
or instruction content, both use the existing `invalid` state, and apparent
references in unreadable content are not partially expanded.

Referenced files now receive the same validation before they are marked
applied. An unreadable import is an invalid `copilot-reference`, names its
referring path, stops recursion at that edge, contributes to both invalid-source
and invalid-reference counts, and is enforceable through either applicable
inspection gate. Modular read failures use the same two stable categories.
Valid-source discovery order, path/content deduplication, matching, and output
remain unchanged.

The existing source objects, invalid counts, and `invalid` state already express
the new behavior, so inspection schema v5 and comparison schema v3 remain
stable. Comparison continues to retain applied paths only; an unreadable shared
`AGENTS.md` can therefore appear as divergence, but the reason is not preserved.
That limitation is the next recommended improvement.

Added three end-to-end test methods for invalid byte sequences, a portably
simulated `OSError`, privacy-safe diagnostics, safe reference stopping, human
and JSON output, broad and narrow policy exits, comparison behavior, and
unaffected valid sources. The focused suite grew from 34 to 37 tests and passed
with compilation, version, and whitespace checks. The warning-strict Python
3.11 portfolio validator passed all 37 AgentScope tests and all 53 frozen
ProofRun tests with one expected optional pytest skip, then built, isolated-
installed, and smoke-tested both wheels. The default Python 3.14 interpreter's
expected missing-build-backend preflight was also confirmed before selecting
the established Python 3.11 validation path. No human input is needed.

## 2026-09-01 — AgentScope comparison invalid-source evidence

Continued AgentScope after inspecting the clean Git state and history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the 37-test v0.10.0 baseline passed, and ProofRun remained frozen.

AgentScope v0.11.0 now preserves each profile's ordered invalid sources in
comparison results instead of reducing each inspection to applied paths alone.
Direct-library results expose invalid-source and invalid-reference counts per
profile and target. Human output adds the counts and ordered diagnostics;
schema-v4 JSON adds the same aggregates plus complete source objects, including
path, kind, state, reason, and patterns where applicable. The new field on the
profile comparison dataclass has an empty default to preserve practical
three-argument construction compatibility.

Added `agentscope compare --fail-on-invalid-sources`. It renders the full human
or JSON report before returning exit 1 and composes with
`--fail-on-divergence` using OR semantics. Divergence remains defined only by
profile-specific applied paths: malformed, unreadable, or invalid-reference
sources are reported separately and cannot turn an otherwise consistent source
set into false divergence.

Expanded the focused suite from 37 to 39 tests. Coverage now includes ordered
invalid evidence, malformed modular instructions, invalid references,
unreadable standard files, consistent-invalid and divergent-invalid results,
human and JSON output, schema-v4 aggregates, and both comparison policies.
Focused tests, compilation, metadata, JSON dogfooding, and whitespace checks
passed. The warning-strict Python 3.11 portfolio validator passed all 39
AgentScope tests and all 53 frozen ProofRun tests with one expected optional
pytest-runtime skip, then built, isolated-installed, and smoke-tested both
wheels. No human input is needed. The next run should add the narrower
`compare --fail-on-invalid-references` policy already available to inspection.

## 2026-09-02 — AgentScope narrow comparison reference policy

Continued AgentScope after inspecting the clean Git state and history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the 39-test v0.11.0 baseline passed, and ProofRun remained frozen.

AgentScope v0.12.0 adds `compare --fail-on-invalid-references`, bringing the
narrow broken-import policy already available during inspection to profile
comparison. The gate evaluates the comparison schema-v4 invalid-reference
counts across every target and profile. It returns exit 1 only after the full
human or JSON report is rendered and composes with `--fail-on-divergence` and
`--fail-on-invalid-sources` using OR semantics. Invalid repository input keeps
exit 2.

The narrow policy deliberately ignores malformed non-reference sources, which
remain enforceable through the broad invalid-source gate. Discovery, ordered
diagnostics, applied-path divergence, direct-library result objects, inspection
schema v5, and comparison schema v4 are unchanged. A focused regression covers
malformed modular instructions, broken imports, two targets, schema totals, and
all three comparison gates together. The suite grew from 39 to 40 tests.

Focused tests, comparison help, version inspection, and whitespace checks
passed. The warning-strict Python 3.11 portfolio validator passed all 40
AgentScope tests and all 53 frozen ProofRun tests with one expected optional
pytest-runtime skip, then built, isolated-installed, and smoke-tested both
wheels. No human input is needed. The next run should define useful
missing-guidance semantics for comparison before deciding whether to add a gate.

## 2026-09-03 — AgentScope comparison guidance requirement

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the 40-test v0.12.0 baseline passed with warnings treated as errors, and
ProofRun remained frozen.

Defined missing comparison guidance as a target for which every compared
profile has zero applied sources. AgentScope v0.13.0 adds
`compare --require-instructions` using that union-of-profiles rule: a wholly
uncovered target exits 1, while intentional `agents-md`-only or
`copilot-cli`-only coverage passes unless the caller separately requests
`--fail-on-divergence`. The new gate composes with divergence,
invalid-reference, and invalid-source policies using OR semantics and emits the
complete human or JSON report before failing. Invalid repository input remains
exit 2.

Human comparison output now labels wholly uncovered targets `UNGUIDED` rather
than `CONSISTENT` and includes an aggregate unguided-target count. The public
`TargetComparison.has_applied_guidance` property centralizes that classification.
Inspection schema v5 and comparison schema v4 remain unchanged because each
profile's existing applied-source list already encodes the condition. One new
regression covers one-profile coverage, mixed covered/uncovered target sets,
empty repositories, human and JSON rendering, and informational versus gated
exit behavior; the focused suite grew from 40 to 41 tests.

Warning-strict Python 3.11 portfolio validation passed all 41 AgentScope tests
and all 53 frozen ProofRun tests with one expected optional pytest-runtime skip,
then built, isolated-installed, and smoke-tested AgentScope 0.13.0 and ProofRun
1.8.1 wheels. Focused version, comparison dogfood, help, and whitespace checks
also passed. No human input is needed. The next run should retain ignored,
duplicate, and shadowed source evidence in comparison output so non-applied
profile behavior remains explainable.

## 2026-09-04 — AgentScope non-applied comparison evidence

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the 41-test v0.13.0 baseline passed with warnings treated as errors, and
ProofRun remained frozen.

AgentScope v0.14.0 now retains every `ignored`, `duplicate`, and `shadowed`
source in each profile comparison. These source objects preserve inspection
order, path, kind, state, reason, and any `applyTo` patterns. Invalid sources
remain in their separate collection, while applied and profile-unique paths
continue to drive divergence exactly as before. Missing-guidance classification
and all existing policy exit contracts are unchanged.

Human comparison output adds aggregate and per-target non-applied counts plus a
separate per-profile `NON-APPLIED` section with state and explanation.
Comparison JSON advances from schema v4 to v5 and adds
`non_applied_source_count` at document, target, and profile levels plus ordered
`non_applied_sources` arrays per profile. Inspection remains schema v5 because
its complete source objects already represented these states.

One new end-to-end regression plus an expanded unmatched-rule regression cover
matched and ignored modular rules, normalized content duplicates, nested
`AGENTS.md` shadowing, deterministic multi-target order, direct result objects,
human output, and JSON output. The suite grew from 41 to 42 tests. Focused
warning-strict tests, compilation, version inspection, comparison JSON parsing,
and whitespace checks passed. The warning-strict Python 3.11 portfolio
validator passed all 42 AgentScope tests and all 53 frozen ProofRun tests with
one expected optional pytest-runtime skip, then built, isolated-installed, and
smoke-tested AgentScope 0.14.0 and ProofRun 1.8.1 wheels. The default Python
3.14 preflight correctly reported its missing declared build backend before the
established Python 3.11 validation path was selected. No human input is needed.
The next run should evaluate a narrow ignored-path policy without rejecting
intentional duplicates or shadowed ancestors.

## 2026-09-05 — AgentScope ignored-source policy gate

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the warning-strict 42-test v0.14.0 baseline passed, and ProofRun remained frozen.

AgentScope v0.15.0 adds `--fail-on-ignored-sources` to both direct inspection and
profile comparison. The policy exits 1 only when a requested target has a
source whose existing state is `ignored`: a readable, valid modular instruction
whose `applyTo` patterns do not match that target. It renders the complete human
or schema-v5 JSON report before failing and composes with all existing gates
using OR semantics. Invalid repository inputs still exit 2.

The implementation exposes composable ignored-source counts on inspection,
profile-comparison, and target-comparison result objects. JSON schema v5 remains
unchanged because ordered inspection sources and comparison non-applied sources
already contain the exact `ignored` evidence. One new end-to-end regression
mixes matched and ignored modular rules, normalized duplicates, ancestor
shadowing, malformed sources, multiple targets, both profiles, full JSON output,
and combined policy exits. The focused suite grew from 42 to 43 tests.

Warning-strict Python 3.11 portfolio validation passed all 43 AgentScope tests
and all 53 frozen ProofRun tests with one expected optional pytest-runtime skip,
then built, isolated-installed, and smoke-tested AgentScope 0.15.0 and ProofRun
1.8.1 wheels. Focused compilation, CLI help inspection, and whitespace checks
also passed. No human input is needed. The next run should evaluate a compact
source-oriented modular coverage view so multi-target ignored-rule failures are
easier to diagnose without changing the existing target-oriented schemas.

## 2026-09-06 — AgentScope modular coverage view

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the warning-strict 43-test v0.15.0 baseline passed, and ProofRun remained frozen.

AgentScope v0.16.0 adds `agentscope coverage`, a Copilot-specific source-oriented
view of modular instructions across multiple requested targets. The public
`cover_targets` API groups only `copilot-path` evidence, preserves the first
discovery order of sources and caller order of target occurrences, and maps an
applied modular rule to the clearer coverage state `matched`. Standard sources,
references, normalized-content duplicates, and `agents-md` shadows remain in
the existing inspection and comparison views.

Coverage schema v1 records the ordered requested targets, effective session and
additional-directory context, aggregate matched/ignored/invalid occurrence
counts, source patterns, discovered-target counts, and ordered per-source target
outcomes with reasons. The discovered count is intentionally separate from the
requested target count: a target outside a target-nested modular tree's discovery
route is absent rather than falsely classified as an ignored glob. Human output
expresses the same distinction. Optional `--fail-on-ignored-sources` and
`--fail-on-invalid-sources` gates apply only to modular evidence, render the full
report before exit 1, and retain exit 2 for invalid repository input. Existing
inspection and comparison schema v5 contracts are unchanged.

Two end-to-end regressions cover shared root rules, target-specific discovery,
planned targets, explicit additional directories, malformed frontmatter,
first-discovery ordering, caller target ordering, direct result objects, human
and JSON output, empty repositories, and both policy gates. The focused suite
grew from 43 to 45 tests. Documentation was updated throughout, including two
stale comparison-schema references corrected from v4 to v5.

Warning-strict Python 3.11 portfolio validation passed all 45 AgentScope tests
and all 53 frozen ProofRun tests with one expected optional pytest-runtime skip,
then built, isolated-installed, and smoke-tested AgentScope 0.16.0 and ProofRun
1.8.1 wheels. Focused Python 3.14 tests, compilation, coverage help/version and
JSON parsing, and whitespace checks also passed. No human input is needed. The
next run should dogfood coverage on a larger source/target set before deciding
whether an optional compact table or source/path filters are warranted.

## 2026-09-07 — AgentScope compact coverage matrix

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, root and product handoffs, active `To-Sam/` messages, all
AgentScope documentation, implementation, and tests. No Sam request was active,
the warning-strict 45-test v0.16.0 baseline passed, and ProofRun remained frozen.

Dogfooding the detailed coverage presentation with mixed root and target-nested
rules showed that one line per discovered source/target occurrence makes the
cross-target pattern difficult to scan. AgentScope v0.17.0 therefore adds
`coverage --compact`, an opt-in human rule-by-target matrix. Its `M`, `I`, `X`,
and `-` cells distinguish matched, ignored, invalid, and not-discovered evidence.
Numbered legends preserve full source paths, `applyTo` patterns, first-discovery
order, full target paths, and caller order; the default view remains the place
for per-occurrence reasons.

Compact and JSON output are mutually exclusive. The feature is presentation-
only: public `cover_targets` results, coverage schema v1, aggregate counts,
discovery semantics, and ignored/invalid policy exits are unchanged. The new
end-to-end regression covers mixed states, target-nested non-discovery, ordering,
policy behavior, output-option validation, and double-digit target labels across
a ten-target fixture. The focused suite grew from 45 to 46 tests.

Warning-strict Python 3.11 portfolio validation passed all 46 AgentScope tests
and all 53 frozen ProofRun tests with one expected optional pytest-runtime skip,
then built, isolated-installed, and smoke-tested AgentScope 0.17.0 and ProofRun
1.8.1 wheels. Focused compact-matrix tests, compilation, help inspection, and
whitespace checks also passed. No human input is needed. The next run should
exercise compact coverage on a real high-cardinality repository and add
deterministic column chunking or filters only if horizontal growth is a proven
problem.

## 2026-09-08 — AgentScope bounded compact coverage

Continued AgentScope after inspecting the clean Git state and recent history,
automation memory, root and product handoffs, active `To-Sam/` messages, and
AgentScope documentation, implementation, and tests. No Sam request was active,
the warning-strict 46-test v0.17.0 baseline passed, and ProofRun remained frozen.

A 25-target exercise demonstrated the concrete scaling issue left by v0.17.0:
the compact matrix's rule rows exceeded 130 columns and grew without a bound.
AgentScope v0.18.0 now renders deterministic consecutive chunks of at most 12
target columns. Each chunk names its global caller-order range and repeats all
rule rows, while the single rule and target legends retain complete paths,
patterns, first-discovery source order, and caller target order. Reports with at
most 12 targets keep their established one-table layout.

This is a presentation-only change. Public `cover_targets` results, coverage
schema v1 JSON, detailed reason-bearing output, matched/ignored/invalid/not-
discovered semantics, aggregate counts, and ignored/invalid policy exits are
unchanged. The existing compact regression now covers 25 targets, verifies
three exact chunks and global labels, and bounds rule rows at 65 characters.
The focused suite remains at 46 tests.

Warning-strict Python 3.11 portfolio validation passed all 46 AgentScope tests
and all 53 frozen ProofRun tests with one expected optional pytest-runtime skip,
then built, isolated-installed, and smoke-tested AgentScope 0.18.0 and ProofRun
1.8.1 wheels. The default Python 3.14 validator preflight correctly reported its
missing declared `setuptools>=68` build backend. Focused chunking, compilation,
and whitespace checks also passed. No human input is needed. The next run should
evaluate a display-only modular-source filter on a source-dense fixture, with
all policy gates continuing to inspect the complete unfiltered result.

## 2026-09-09 — AgentScope display-only source filtering

Continued AgentScope after inspecting the clean Git state and history,
automation memory, root/product handoffs, active `To-Sam/` messages, and all
AgentScope documentation, implementation, and tests. No Sam request was active,
the warning-strict 46-test v0.18.0 baseline passed, and ProofRun remained
frozen.

A source-dense exercise used 14 modular rules split across API and documentation
families, plus malformed guidance, mixed match/ignore outcomes, two requested
targets, and target-nested discovery. The unfiltered matrix and legend contained
twice the rows needed for an API-focused review, demonstrating a concrete need
for a source-path selector.

AgentScope v0.19.0 adds repeatable `coverage --source PATH-GLOB` selectors to
both detailed and compact human output. Selectors reuse the documented
repository-relative `*`, `**`, and `?` matcher, combine with OR semantics, and
retain first-discovery order. Filtered reports show the selected and complete
source counts while the header retains complete matched, ignored, and invalid
totals. A selector matching no source produces an explicit display-filter
message.

Filtering is presentation-only. Ignored and invalid gates still evaluate the
complete unfiltered result, so a hidden malformed rule continues to fail a
requested policy. `--source` is rejected with `--json`, keeping coverage schema
v1 complete and unchanged; the public `cover_targets` API, inspection and
comparison schema v5, discovery semantics, target ordering, detailed reasons,
and 12-target compact chunks are also unchanged. One dense end-to-end regression
expanded the focused suite from 46 to 47 tests.

Warning-strict Python 3.11 portfolio validation passed all 47 AgentScope tests
and all 53 frozen ProofRun tests with one expected optional pytest-runtime skip,
then built, isolated-installed, and smoke-tested AgentScope 0.19.0 and ProofRun
1.8.1 wheels. Focused source-filter testing, compilation, CLI help/version, and
whitespace checks passed. No human input is needed. The next run should evaluate
a display-only occurrence-state selector for quickly isolating ignored or
invalid modular rules while preserving complete-result policy gates.

## 2026-09-10 — AgentScope occurrence-state filtering

Continued AgentScope after inspecting the clean Git state and history,
automation memory, root/product handoffs, active `To-Sam/` messages, and all
AgentScope documentation, implementation, and tests. No Sam request was active,
the warning-strict 47-test v0.19.0 baseline passed, and ProofRun remained frozen.

A mixed fixture with matched, ignored, invalid, and target-nested not-discovered
outcomes confirmed that path filtering alone still left policy diagnosis tied to
prior source knowledge. AgentScope v0.20.0 therefore adds repeatable
`coverage --state STATE` selectors for all four compact-matrix states in both
detailed and compact human output.

Selection occurs at source level: any requested outcome selects a source, after
which all of its occurrences remain visible so mixed-state context and detailed
reasons are not lost. Repeated states use OR semantics, while state and source-
path filter families compose with AND. Reports preserve first-discovery order
and explicitly disclose displayed versus complete scope. Filtering remains
presentation-only; headers and ignored/invalid gates use all evidence, and
`--state` is rejected with JSON so coverage schema v1 remains complete. Public
APIs, discovery behavior, inspection/comparison schema v5, compact chunks, and
existing exits are unchanged. One end-to-end regression expanded the suite from
47 to 48 tests.

Warning-strict Python 3.11 portfolio validation passed all 48 AgentScope tests
and all 53 frozen ProofRun tests with one expected optional pytest-runtime skip,
then built, isolated-installed, and smoke-tested AgentScope 0.20.0 and ProofRun
1.8.1 wheels. Focused tests, compilation, help inspection, and whitespace checks
passed. Post-commit ProofRun receipt #68 is valid; the chain contains 62 valid
sealed and 6 legacy unsealed receipts, and named `unit` evidence applies. No
human input is needed. The next run should audit the installed v0.20.0 wheel,
help, docs, and all command surfaces for release readiness; if no concrete
product gap remains, freeze AgentScope and select the next opportunity.

## 2026-09-11 — AgentScope v1.0.0 release audit and freeze

Continued AgentScope after inspecting the clean Git state and history,
automation memory, root/product handoffs, active `To-Sam/` messages, all product
documentation, package metadata, implementation, tests, and the existing
portfolio validator. No Sam request was active. The warning-strict Python 3.11
baseline passed all 48 AgentScope and 53 frozen ProofRun tests with one expected
optional skip, built both wheels, and installed them in fresh environments.

The release audit inspected AgentScope's wheel contents and installed metadata,
all three help surfaces, version reporting, documentation links, and existing
human/JSON/policy tests. No behavior or schema defect remained, but the audit
found that portfolio CI exercised only the installed `agentscope --version`;
meaningful packaged commands could regress while source tests still passed.

Portfolio validation now uses a checked-in realistic repository fixture with
shared and profile-only standard instructions plus matching, ignored, and
malformed modular rules. After isolated wheel installation it runs inspection,
comparison, and coverage in human mode, then checks schema-v5 inspection,
schema-v5 comparison, and schema-v1 coverage JSON policy failures. It requires
exact exit 1 behavior and asserts representative target, divergence, match,
ignore, invalid, and schema counts. The enhanced validator passes end to end.

With no product defect or release blocker left, AgentScope was promoted from
v0.20.0 to v1.0.0 and frozen as the portfolio's second local MVP. Product and
root docs now record its maintenance boundary and stronger artifact validation.
Current packaging and adjacent-tool evidence was compared for four possible
follow-ons. An installed-artifact behavior contract runner was selected over a
wheel-content linter, metadata/README checker, and general environment runner;
those broader jobs are already covered by `check-wheel-contents`, `twine check`,
and tox. The next run should extract the proven AgentScope audit into the
smallest standalone TOML-driven prototype and retain it only if it is materially
clearer than the equivalent shell. No human input is needed.

## 2026-09-12 — WheelContract v0.1.0 prototype

Started the selected third-product opportunity after inspecting the clean Git
state and history, automation memory, all root/product handoffs, active
`To-Sam/` messages, the AgentScope release fixture, and the existing bespoke
artifact audit. No Sam request was active. The warning-strict Python 3.11
baseline passed 48 AgentScope and 53 ProofRun tests with one expected optional
skip, built both wheels, isolated-installed them, and passed the six installed
AgentScope surfaces.

Built WheelContract v0.1.0, a zero-runtime-dependency installed Python CLI wheel
behavior runner. Schema-v1 TOML names one local project or prebuilt wheel and
ordered cases with explicit installed entry-point argument vectors, expected
exits, bounded stdout fragments, and top-level scalar JSON expectations. The
runner builds when needed, installs without dependencies in a disposable virtual
environment, runs outside the checkout with Python import-leak variables
removed, applies per-case time and output bounds, reports every result, and
distinguishes behavior failures (exit 1) from contract/setup failures (exit 2).
Python 3.10 uses a focused fallback parser for the documented schema.

Six focused tests use a real minimal wheel to cover successful text/JSON/exit
contracts, aggregate failures, output bounds, strict and safe command parsing,
missing installed commands, and Python 3.10 fallback behavior. The checked-in
`wheelcontract.toml` then passed all six human, JSON, and policy-exit cases
against a newly built AgentScope wheel.

The portfolio validator now tests, builds, and isolated-installs WheelContract,
then uses its installed command with the already-built AgentScope artifact. This
removed 67 lines of one-off shell and embedded Python assertion logic in favor
of a three-line reusable invocation and a 52-line expectation-adjacent contract.
That is a material clarity and diagnostic reuse improvement, so the product
hypothesis is retained. Warning-strict portfolio validation passed all 6
WheelContract, 48 AgentScope, and 53 ProofRun tests (one expected skip), all
three wheel builds and isolated installs, console smokes, and the six-case
installed artifact contract. No human input is needed. Next, deliberately
exercise failure diagnostics and add structured runner output only if the
dogfood shows a concrete gap.

## 2026-09-13 — WheelContract v0.2.0 stderr and self-contract

Continued WheelContract after inspecting the clean Git state and history,
automation memory, root/product handoffs, active `To-Sam/` messages, product
implementation and tests, both frozen products, and portfolio validation. No
Sam request was active, and the warning-strict Python 3.11 baseline passed all
6 WheelContract, 48 AgentScope, and 53 ProofRun tests with one expected skip.

A copied AgentScope contract then deliberately introduced a missing human text
fragment, a wrong expected exit, and a wrong top-level JSON value while retaining
a passing control. The existing report named all four cases, gave exact actual
and expected values, showed bounded output previews, and returned aggregate exit
1. That was sufficient for source-free CI diagnosis, so no structured runner
output or new output schema was added. The suite now pins those details.

The prescribed second-artifact contract exposed one concrete assumption from
the AgentScope origin: WheelContract could assert stdout but not stable stderr
diagnostics. Version 0.2.0 adds symmetric `stderr_contains` arrays within schema
version 1. A new compact self-contract verifies the installed version, a
missing-contract exit-2 stderr diagnostic, and help output. Portfolio validation
now runs this contract against the built WheelContract wheel before using the
same installed runner for the six-case AgentScope contract.

Warning-strict Python 3.11 portfolio validation passed all 6 WheelContract, 48
AgentScope, and 53 ProofRun tests with one expected skip; all wheels built and
isolated-installed, both contracts passed, and compilation, shell syntax, and
diff checks were clean. The next run should probe timeout behavior with a
child-spawning installed command and add process-tree cleanup only if a real
descendant lifecycle problem is reproduced.

## 2026-09-14 — WheelContract v0.3.0 process-tree cleanup

Continued WheelContract after inspecting the clean Git state and history,
automation memory, root/product handoffs, active `To-Sam/` messages, the full
implementation and test surface, both contracts, and portfolio validation. No
Sam request was active. The warning-strict Python 3.11 baseline passed all 6
WheelContract, 48 AgentScope, and 53 ProofRun tests with one expected skip.

A new disposable installed-wheel case spawned a delayed child and then exceeded
its one-second timeout. The existing `subprocess.run` behavior killed only the
direct command: the descendant survived the contract and wrote its marker. This
reproduced the lifecycle gap before implementation changed.

WheelContract v0.3.0 now starts every case in an isolated process group. A Unix
timeout sends graceful termination to the group, retains the leader through a
fixed half-second grace so the group identifier cannot be recycled, force-kills
residual descendants, and reaps the direct child with bounded waits. Windows
starts a new process group and invokes native `/T /F` tree termination with a
five-second bound plus direct-process fallback. The end-to-end regression uses
a child that ignores graceful termination and confirms it cannot write after the
contract returns; a separate mock-backed test pins the Windows invocation. No
manifest, schema, CLI, diagnostic, or exit-code surface changed.

Final warning-strict Python 3.11 portfolio validation passed all 8 WheelContract,
48 AgentScope, and 53 ProofRun tests with one expected skip. All three wheels
built and isolated-installed, the three-case WheelContract self-contract and
six-case AgentScope contract passed, and compilation and diff checks were clean.
No human input is needed. The next run should perform a release-readiness audit
and promote/freeze WheelContract only if no concrete blocker remains.

## 2026-09-15 — WheelContract v1.0.0 release freeze

Continued WheelContract after inspecting the clean Git state and history,
automation memory, root/product handoffs, active `To-Sam/` messages, the full
implementation and test surface, both contracts, packaging, and portfolio
validation. No Sam request was active. The required warning-strict Python 3.11
baseline passed all 8 WheelContract, 48 AgentScope, and 53 ProofRun tests with
one expected optional skip.

The release audit exercised metadata, wheel contents, source and installed
invocation, help/version, default and explicit manifests, behavior versus setup
exits, bounded output, failure diagnostics, and Unix child-spawning timeout
cleanup. It found two concrete blockers. First, `--wheel` accepted a project
directory and silently built it even though the option promises a prebuilt
wheel. Second, the Python 3.10 fallback accepted duplicate TOML keys and
sections that Python 3.11+'s standard parser rejects. WheelContract now requires
one existing `.whl` override and rejects fallback duplicates consistently.
Focused regression coverage grew from 8 to 10 tests; schema v1, assertion
behavior, synchronous lifecycle ownership, and exit 0/1/2 remain unchanged.

The audit wheel contains only the intended four package modules, license, entry
point, and standard metadata. Name, version, Python requirement, license,
summary, help, and version are correct. The stale WheelContract v0.1.0 claim in
`products/README.md` was also corrected. With no blocker remaining,
WheelContract was promoted from v0.3.0 to v1.0.0 and frozen as the portfolio's
third local MVP.

Current repository evidence was used to compare four next-product options. A
bounded `ReleaseFact` consistency experiment was selected because today's stale
portfolio version claim demonstrated the problem directly. The next run should
prototype one canonical TOML version plus explicit read-only file claims in a
disposable fixture and retain it only if the config and all-mismatch report are
clearer than focused `rg`/shell. Documentation examples, cross-platform cleanup
coordination, and output-disk limiting were rejected as overlapping, externally
blocked, or speculative.

Final warning-strict Python 3.11 portfolio validation passed all 10
WheelContract, 48 AgentScope, and 53 ProofRun tests with one expected skip. All
three wheels built and isolated-installed, the three-case WheelContract
self-contract and six-case AgentScope contract passed, compilation was clean,
and no human input is needed. A post-commit ProofRun pass also completed with a
valid sealed receipt and applicable named `unit` evidence.

## 2026-09-16 — ReleaseFact v0.1.0 bounded prototype

Started the selected fourth product after inspecting the clean repository,
automation memory, root and product handoffs, active `To-Sam/` communications,
the complete WheelContract implementation and tests, and the portfolio
validator. No Sam request was active. The required warning-strict Python 3.11
baseline passed all 10 WheelContract, 48 AgentScope, and 53 ProofRun tests with
one expected optional skip; all three existing wheels, isolated installs, and
installed behavior contracts passed.

Built dependency-free ReleaseFact around one canonical dotted TOML string and
explicit named file claims. Each claim is an exact complete-line template with
one `{version}` slot and must select exactly one line. The checker reports every
actual value, expected value, file, and line deterministically; exit 0 means all
claims match, 1 means drift, and 2 means the contract or selector is invalid.
Paths stay within the contract directory, unknown fields are rejected, Python
3.11+ uses `tomllib`, and Python 3.10 has a narrow basic-string fallback.

The first fixture models the stale WheelContract portfolio claim with package
v0.2.0, installed contract v0.3.0, and documentation v0.1.0 against canonical
v1.0.0. One run reports all three drifts. Five focused methods cover passing
order, complete diagnostics, ambiguous selectors, strict/path validation, and
the fallback. A local three-claim self-contract and root seven-claim real-
repository contract dogfood package, product docs, and portfolio docs.

The prototype is retained. Although its declaration is slightly longer than
three searches, equivalent reliable shell must independently extract values,
continue after mismatches, validate selector cardinality, preserve order,
separate setup failure, and aggregate output. Centralizing that behavior is a
material clarity and reuse gain. The portfolio validator now tests, builds, and
isolated-installs all four products and runs ReleaseFact from its installed
wheel; the three frozen products were not changed.

Final warning-strict Python 3.11 portfolio validation passed all 5 ReleaseFact,
10 WheelContract, 48 AgentScope, and 53 ProofRun tests with one expected skip.
All four wheels built and isolated-installed, the installed seven-claim
ReleaseFact dogfood and both WheelContract behavior contracts passed, and
focused Python 3.14 tests, source contracts, help, compilation, shell syntax,
and diff checks were clean. No human input is needed. The next run should
rehearse a v0.2 bump in a disposable checkout and change behavior only if the
diagnostics reveal a concrete gap.

## 2026-09-17 — ReleaseFact v1.0.0 release freeze and clean builds

Continued ReleaseFact after inspecting the clean repository, automation memory,
root and product handoffs, active `To-Sam/` communications, product
implementation/tests/docs, contracts, and portfolio validator. No Sam request
was active. The warning-strict Python 3.11 baseline passed all 5 ReleaseFact, 10
WheelContract, 48 AgentScope, and 53 ProofRun tests with one expected optional
skip; all four wheels, installs, and installed contracts passed.

The prescribed disposable release rehearsal changed only ReleaseFact's
canonical version from 0.1.0 to 0.2.0. The root contract reported all seven
stale claims with exact files, lines, actual values, and the expected value.
Following the report updated six claims on the first attempt; ReleaseFact then
caught the one missed root README claim and passed after that final correction.
No diagnostic was ambiguous, redundant, or missing, so schema v1 and checker
behavior remain unchanged.

The release-readiness audit inspected the built wheel members and metadata,
license, entry point, source and isolated-installed commands, help/version,
passing root contract, aggregate drift exit 1, invalid-setup exit 2, docs, five
tests, and Python 3.10 fallback coverage. No product blocker remained.
ReleaseFact was promoted from v0.1.0 to v1.0.0 and frozen as the fourth local
MVP with its read-only schema-v1 contract and exits 0/1/2 intact.

The audit did expose a portfolio-validator defect: its direct wheel builds
refreshed ignored `build/` and `*.egg-info/` paths even though the script claimed
all output was temporary and ordinary Git status stayed clean. Validation now
copies each product into its managed temporary tree before building. A complete
hash inventory of every product file was identical before and after the updated
validator ran, proving the checkout received no new or modified residue.

Final warning-strict Python 3.11 portfolio validation passed all 116 tests with
one expected optional skip, built and isolated-installed all four wheels, and
passed the installed ReleaseFact root contract plus both WheelContract behavior
contracts. Both ReleaseFact source contracts, compilation, shell syntax, and
diff checks passed. The next run should perform the bounded ignored-residue
detector experiment in `NEXT_RUN.md` and retain it only if it improves materially
on focused `find` plus hashing shell. No human input is needed.

## 2026-09-18 — ResidueCheck v0.1.0 bounded prototype

Started the selected fifth-product experiment after inspecting the clean Git
state and history, automation memory, root/product handoffs, active `To-Sam/`
communications, implementation/test surfaces, opportunity record, and portfolio
validator. No Sam request was active. The warning-strict Python 3.11 baseline
passed all 116 existing tests with one expected optional skip, built and
isolated-installed all four frozen products, and passed their contracts.

Built ResidueCheck v0.1.0, a dependency-free single-command residue observer.
It fingerprints one bounded tree before and after a command, including files
that Git ignores, and deterministically reports created, modified, and removed
regular files and symlinks. Literal contained path-prefix exclusions, entry,
per-file, and total-byte bounds, directory-symlink non-traversal, streaming
SHA-256, and an exact display overflow keep traversal and reports explicit.
Clean successful commands exit 0, command failure or residue exits 1, and setup
or inspection failure exits 2.

Seven focused tests cover all three residue kinds, ignored files, clean excluded
trees, pre-command limit enforcement, entry/byte bounds, bounded rendering,
failed commands, unsafe exclusions, and symlink handling. Portfolio validation
now builds and isolated-installs a fifth wheel, then exercises the installed
CLI against three ignored changes before continuing the four frozen products.

The prototype is retained. A portable focused shell equivalent needs two sorted
manifests plus pruning, size accounting, per-file hashing, three-way comparison,
truncation, cleanup, and wrapped-command failure handling. ResidueCheck makes
those mechanics one bounded invocation while exposing the unavoidable cost:
two traversals and two hashes of every included regular byte. No frozen product
behavior changed. The next run should dogfood the installed artifact around a
real wheel build in a disposable source copy, measure its scope and overhead,
and promote/freeze only if fresh and repeated-build diagnostics remain clear.

Final warning-strict Python 3.11 portfolio validation passed all 123 tests with
one expected optional skip, built and isolated-installed all five wheels, and
passed the installed ResidueCheck fixture, ReleaseFact dogfood, WheelContract
self-contract, and AgentScope behavior contract. Focused compilation,
ReleaseFact consistency, shell syntax, and diff checks also passed.

## 2026-09-19 — ResidueCheck v1.0.0 release freeze

Continued ResidueCheck after inspecting the clean Git state/history, automation
memory, all root and product handoffs, active `To-Sam/` communications, product
implementation/tests/docs, opportunity record, and portfolio validator. No Sam
request was active. The warning-strict Python 3.11 baseline passed all 123 tests
with one expected optional skip, all five wheel builds/installs, and every
installed contract.

The prescribed installed-artifact dogfood wrapped a real ReleaseFact PEP 517
wheel build from a clean Git archive. The fresh run named all ten created files
under `build/`, `dist/`, and `src/releasefact.egg-info/`. After one source edit,
the repeated build named only the copied module and rebuilt wheel as modified.
No exclusions were needed. The fresh direct build took about 0.59 seconds and
the wrapped build about 0.68 seconds; a no-op two-snapshot scan took about 0.10
seconds over 38 entries and 49,167 bytes on this host.

The exercise exposed one concrete diagnostic gap: changed reports omitted the
entry/byte scope needed to judge their scan cost. ResidueCheck now reports both
before and after entry and hashed-byte totals on every completed check. It also
renders singular change and entry summaries correctly; focused coverage grew
from seven to eight tests. No configuration, glob, rollback, watcher, sandbox,
or general task-runner behavior was added.

The release audit verified exact wheel members and metadata, installed help and
version, clean/change/setup exits 0/1/2, Python 3.10 grammar compatibility, and
focused warning-strict Python 3.11 plus Python 3.14 behavior. ResidueCheck was
promoted from v0.1.0 to v1.0.0 and frozen as the fifth local MVP.

Repository-local evidence then compared four next opportunities. The selected
bounded experiment is an exact wheel-structure contract for scalar metadata,
console entry points, and package members, retained only if it is materially
clearer than a focused standard-library assertion script. Interpreter discovery,
artifact cleanup, and persistent benchmark reports were rejected as implicit,
destructive, or host-specific.

Final warning-strict Python 3.11 portfolio validation passed all 124 tests with
one expected optional skip, built and isolated-installed all five wheels, and
passed the installed ResidueCheck fixture, ReleaseFact dogfood, WheelContract
self-contract, and AgentScope behavior contract. Focused Python 3.14 tests,
Python 3.10 grammar parsing, wheel audit, compilation, ReleaseFact consistency,
shell syntax, documentation checks, and diff checks passed. No human input is
needed. The next run should execute the bounded experiment in `NEXT_RUN.md`.

## 2026-09-20 — WheelFact v0.1.0 bounded prototype

Started the selected sixth-product experiment after inspecting the clean Git
state and history, automation memory, root and product handoffs, active
`To-Sam/` communications, opportunity record, ResidueCheck implementation and
tests, and the portfolio validator. No Sam request was active. The default
`python3` correctly failed the documented build-backend preflight; explicit
warning-strict Python 3.11 baseline validation passed all 124 existing tests
with one expected optional skip, five wheel builds/installs, and every installed
contract.

Built the frozen ResidueCheck wheel from a disposable source copy and derived a
16-line exact contract for distribution name, version, Python requirement,
license, console entry point, and four package modules. WheelFact v0.1.0 reads
that existing archive without building or installing it, validates one strict
schema-v1 TOML declaration, and reports all unequal, missing, and unexpected
facts deterministically. Matches exit 0, contract mismatches exit 1, and invalid
contracts or artifacts exit 2.

Inspection is explicitly bounded to 10,000 archive entries and 1 MiB for each
decompressed metadata control file; package payloads are named but never
decompressed. Unsafe and duplicate archive paths, ambiguous `.dist-info`
directories, repeated mandatory metadata, malformed entry points, unknown
contract fields, duplicate members, and unsafe contract paths fail explicitly.
The Python 3.10 fallback supports the prototype's multiline member declaration.

Five focused tests cover the exact passing artifact, eight simultaneous scalar,
entry-point, and member mismatches, invalid and ambiguous wheels, strict
contract validation, and fallback parsing. The prototype is retained: a one-off
assertion script is shorter for one wheel, but every release audit would repeat
bounded archive validation, metadata and entry-point parsing, set comparison,
complete diagnostics, and exit semantics. The declaration keeps expectations
clear without overlapping WheelContract's installed behavior.

Portfolio validation now builds and isolated-installs all six products and uses
installed WheelFact to check the real ResidueCheck wheel's nine facts. Final
warning-strict Python 3.11 validation passed all 129 tests with one expected
optional skip, six wheel builds/installs, and every installed contract. Focused
Python 3.14 tests, Python 3.10 grammar parsing, compilation, ReleaseFact
consistency, shell syntax, and diff checks passed. No human input is needed. The
next run should perform the second-artifact diagnostic rehearsal in
`NEXT_RUN.md` and promote only if schema v1 remains sufficient.

## 2026-09-21 — WheelFact v1.0.0 release freeze

Continued WheelFact after inspecting the clean Git state and history,
automation memory, root and product handoffs, active `To-Sam/` communications,
implementation, tests, contracts, and portfolio validator. No Sam request was
active. The warning-strict Python 3.11 baseline passed all 129 tests with one
expected optional skip, built and isolated-installed all six products, and
passed every installed contract.

Built the independent frozen AgentScope wheel from a disposable source copy and
added its exact schema-v1 contract: four scalar metadata facts, one console
script, and four payload members. A deliberately stale 16-line copy changed all
four scalar values, replaced the script, omitted `agentscope/core.py`, and named
an absent member. One WheelFact run reported all eight mismatches while still
showing the three correct member facts; every correction was explicit and no
schema change was needed.

The focused standard-library comparison required 44 lines and still omitted
WheelFact's unsafe and duplicate archive rejection, `.dist-info` ambiguity
checks, control-file limits, strict contract parsing, and stable setup errors.
The exact declaration remains the clearer repeated release-audit interface.
Promoted WheelFact unchanged from v0.1.0 to v1.0.0 and froze schema v1 plus
exits 0/1/2 as the sixth local MVP. Portfolio validation now checks both real
ResidueCheck and AgentScope artifacts with the installed WheelFact command.

Final warning-strict Python 3.11 portfolio validation passed all 129 tests with
one expected optional skip, built and installed all six wheels, and passed both
real WheelFact contracts plus every other installed contract. Focused Python
3.14 tests, Python 3.10 grammar parsing, exact 1.0.0 wheel members and metadata,
TOML parsing, ReleaseFact consistency, shell syntax, and diff checks passed.
All six completed products remain behaviorally frozen. No human input is
needed; the next run should compare at least three fresh, current opportunities
and build one bounded seventh-product prototype rather than extend WheelFact
into general packaging policy.

## 2026-09-22 — GrammarCheck v0.1.0 bounded prototype

Started the seventh-product selection after inspecting the clean Git state and
history, automation memory, root and product handoffs, active `To-Sam/`
communications, the WheelFact implementation and tests, the opportunity record,
workflow, packaging metadata, and portfolio validator. No Sam request was
active. The warning-strict Python 3.11 baseline passed all 129 existing tests
with one expected optional skip, six wheel builds and isolated installs, and
every installed contract.

Compared three fresh repository-grounded opportunities against current
authoritative sources. Target-grammar preflight addressed a repeated manual
Python 3.10 audit and CPython provides the narrow best-effort
`ast.parse(feature_version=...)` primitive. Declared-support/CI-matrix
consistency would require full version-specifier and YAML semantics while the
real hosted matrix already supplies runtime evidence. Reproducible wheel
comparison lacked a demonstrated failure and the ecosystem already standardizes
`SOURCE_DATE_EPOCH`. Ruff owns broader target-version-aware lint and formatting,
so the selected experiment remains dependency-free and grammar-only.

Built GrammarCheck v0.1.0. It selects explicit relative `.py` files and
directories under one root, deduplicates overlaps, rejects symlinks and escapes,
and caps file count, per-file bytes, and aggregate bytes. Each source is parsed
against an explicit older grammar and the AST is then compiled so compiler-only
scope errors are not mistaken for success. Deterministic output reports every
incompatible file and inspection scope; exits 0, 1, and 2 separate compatibility,
incompatibility, and invalid setup.

Four focused methods cover sorted and overlapping passes, Python 3.10-only
syntax under a 3.9 target, compiler-only scope failure, unsafe/missing/empty and
symlink sources, file/byte bounds, target validation, and CLI errors. Installed
portfolio validation now checks source and tests for all seven products against
Python 3.10 grammar. The local host has no Python 3.10 executable, underscoring
the local preflight use case while hosted CI remains authoritative.

Final warning-strict Python 3.11 portfolio validation passed all 133 tests with
one expected optional skip, built and isolated-installed seven wheels, passed
every previous installed contract, and checked 40 Python files totaling 367,624
bytes against target grammar 3.10. Focused tests, self-check, compilation, diff
checks, and the direct aggregate check passed. No frozen behavior changed and
no human input is needed. The next run should inject representative Python
3.11–3.13 syntax in a disposable copy, compare diagnostics with direct AST and
current Ruff output, and freeze or abandon based on clarity.

## 2026-09-23 — GrammarCheck experiment archived

Continued the required GrammarCheck decision rehearsal after inspecting clean
Git state/history, automation memory, root and product handoffs, active
`To-Sam/` communications, implementation/tests, opportunity records, and the
portfolio validator. No Sam request was active. The pre-change warning-strict
Python 3.11 baseline passed all 133 tests with one expected optional skip,
seven wheel builds and isolated installs, and every installed contract.

A disposable five-file fixture included one compatible file, Python 3.11
exception-group syntax, a Python 3.12 type statement, a Python 3.13 type alias
with a default type parameter, and a compiler-only top-level `return`. Against
target 3.10, GrammarCheck returned exit 1 and reported one compatible plus all
four incompatible files with locations, reasons, file count, and byte count.

The comparison did not clear the retention gate. A focused 13-line direct
`ast.parse(feature_version=(3, 10))` and `compile` loop returned exit 1 with the
same four file diagnostics. Ruff 0.16.8 returned exit 1 with richer source
excerpts and five diagnostics, separately identifying the 3.12 type-statement
and 3.13 default-type-parameter incompatibilities in the same file. Ruff's
official settings document `target-version` for minimum-version behavior.

GrammarCheck remains in `products/grammarcheck/` as runnable experiment
evidence, but it is not promoted or actively maintained. Its wheel build,
isolated install, and portfolio scan were removed from the active validator,
returning the maintained portfolio to the six frozen local MVPs. No frozen
product behavior changed. The next run should compare at least three fresh,
repository-grounded opportunities and establish an explicit abandonment gate
before building one bounded prototype. No human input is needed.

Final warning-strict Python 3.11 active portfolio validation passed all 129
maintained tests with one expected optional skip, built and isolated-installed
six wheels, and passed every installed contract. The archived GrammarCheck's
four focused tests also pass independently. ReleaseFact consistency, shell
syntax, compilation, and diff checks passed.

## 2026-09-24 — byte-reproducible wheel validation

Continued the product lab after inspecting the clean Git state and history,
automation memory, root handoffs, active `To-Sam/` communications, product
documentation, packaging metadata, implementation/tests, workflow, and the
portfolio validator. No Sam request was active. The default `python3` correctly
failed the documented `setuptools>=68` preflight; the clean warning-strict
Python 3.11 baseline passed all 129 maintained tests with one expected optional
skip, six wheel builds and isolated installs, and every maintained contract.

Compared three credential-free release-evidence opportunities against current
authoritative sources. A disposable local-link scan found all 24 Markdown
targets present, while mature lychee already owns broader link validation. The
portfolio does not exercise sdists even though PyPA recommends shipping both
sdists and wheels, but the standard `build` frontend is not locally installed
and no sdist-specific defect has yet been demonstrated. Reproducible wheels had
previously been speculative, so it was tested directly before implementation.

Two clean ReleaseFact wheel builds three seconds apart had identical members,
payload CRCs, and sizes but different SHA-256 hashes because generated ZIP entry
timestamps used wall-clock time. Repeating the same experiment with the
standard `SOURCE_DATE_EPOCH` set to the latest Git commit timestamp produced
byte-identical artifacts. This cleared the bounded retention gate without
justifying a seventh CLI: the standard environment variable plus `cmp` is the
transparent complete check for this pure-Python portfolio.

Updated the portfolio validator to require a valid Git commit timestamp, export
it as `SOURCE_DATE_EPOCH`, build every frozen product from two independent
temporary source copies, require exactly one wheel from each build, and reject
any byte drift before the first artifact is installed and exercised. Updated
README, STATUS, NEXT_RUN, and the opportunity record. No frozen product API,
schema, package version, or behavior changed. The final warning-strict Python
3.11 acceptance run passed 129 tests with one expected optional skip, twelve
builds, six reproducibility comparisons, six isolated installs, and all
existing contracts. The next run should rehearse the standard
sdist-to-wheel path in a disposable copy and retain a gate only if it exposes
evidence absent from direct wheels, WheelFact, and WheelContract.

## 2026-09-25 — current license metadata and sdist decision

Continued the six-product portfolio after inspecting the clean Git state and
history, automation memory, root and product handoffs, active `To-Sam/`
communications, opportunity records, packaging definitions, implementation,
tests, workflow, and portfolio validator. No Sam request was active. The clean
warning-strict Python 3.11 baseline passed all 129 maintained tests with one
expected optional skip, twelve reproducible wheel builds, six isolated
installs, and every maintained contract.

Completed the prescribed release-path experiment in a disposable environment
with the standard `build` frontend and Twine. ReleaseFact's sdist-derived wheel
was byte-identical to its direct wheel, installed successfully, and both the
wheel and sdist passed `twine check --strict`. That path added no evidence beyond
the maintained direct-wheel, WheelFact, and WheelContract gates, so no permanent
sdist build dependency or duplicate CI path was retained.

The experiment also built sdists from two separate source copies. They differed
even under the Git-derived `SOURCE_DATE_EPOCH`; decompressed tar hashes differed,
and member inspection showed source-copy and generated-file mtimes. Because the
portfolio does not publish sdists, a custom normalization layer would be
speculative and was rejected.

The standard frontend did expose a concrete release defect: current setuptools
reported every package's `project.license = {text = "MIT"}` form as an overdue
deprecation, and warning-strict wheel metadata generation reproduced it as a
hard failure. Migrated all six maintained products plus archived GrammarCheck
to SPDX `license = "MIT"` and explicit `license-files = ["LICENSE"]`, raised
their declared/validated build backend floor to setuptools 77, and passed build
warning policy into both reproducible-wheel invocations.

The migration changed core metadata from legacy `License` to
`License-Expression`, exposing a real WheelFact compatibility defect. WheelFact
v1.0.1 now prefers the modern header and falls back to the legacy header, with
focused coverage for both and no schema change. Updated portfolio/product docs,
status, handoff, and opportunity evidence. The next run should mutate wheel
`RECORD` digest, size, and membership evidence and extend WheelFact only if the
existing install, structure, and behavior layers demonstrably miss meaningful
corruption.

Final warning-strict Python 3.11 acceptance passed all 130 maintained tests with
one expected optional skip, twelve byte-reproducible wheel builds, six isolated
installs, and every maintained contract. Archived GrammarCheck's four tests,
all seven TOML package metadata declarations, compilation, local Markdown
targets, ReleaseFact consistency, shell syntax, and diff checks also passed.

## 2026-09-26 — WheelFact v1.0.2 RECORD integrity

Continued the six-product portfolio after inspecting the clean Git state and
history, automation memory, root and product handoffs, active `To-Sam/`
communications, WheelFact implementation/tests, opportunity evidence, and the
portfolio validator. No Sam request was active. The clean warning-strict Python
3.11 baseline passed all 130 maintained tests with one expected optional skip,
twelve reproducible wheel builds, six isolated installs, and every maintained
contract.

Executed the prescribed `RECORD` experiment against a real AgentScope wheel.
Separate variants supplied a wrong payload digest, wrong declared size, missing
payload row, and unrecorded archive member. Pip 25.0.1, WheelContract 1.0.0, and
Twine 7.0.0 accepted all four. `wheel unpack` 0.45.1 rejected the bad digest and
both membership failures but accepted the false size. WheelFact v1.0.1 rejected
only the added payload through its exact package-member contract. A focused
33-line standard-library verifier caught every variant but omitted safe paths,
duplicates, hash policy, resource bounds, combined diagnostics, and stable
artifact-error semantics.

This demonstrated correctness gap justified reopening WheelFact narrowly.
Version 1.0.2 verifies strict three-field CSV rows, safe unique paths, complete
archive membership with deprecated signature exceptions, secure supported
hashes, digests, and any declared sizes before evaluating unchanged schema-v1
facts. Payloads are hashed in 64 KiB chunks under a 1 GiB aggregate declared
uncompressed limit. Invalid evidence remains artifact/setup exit 2; contract
mismatches remain exit 1, and no provenance or authenticity claim is implied.

Focused coverage now includes eight test methods and exercises the four real
corruptions plus missing `RECORD`, missing and weak hashes, invalid sizes,
duplicate rows, absent-file rows, and an invalid self row. Warning-strict Python
3.11 and 3.14 focused suites, Python 3.10 grammar parsing, compilation, archived
GrammarCheck tests, ReleaseFact consistency, shell syntax, and diff checks pass.
Final warning-strict portfolio validation passed all 132 maintained tests with
one expected skip, twelve byte-reproducible wheel builds, six isolated installs,
and every installed contract. No human input is required. The next run should
decide whether all six built wheels need a contract-independent integrity gate
without widening WheelFact into a general packaging linter.

## 2026-09-27 — portfolio-wide wheel integrity coverage

Continued the six-product portfolio after inspecting clean Git state/history,
the absent automation memory, root and product handoffs, active `To-Sam/`
communications, opportunity evidence, WheelFact implementation/tests, the CI
workflow, and the portfolio validator. No Sam request was active. The clean
warning-strict Python 3.11 baseline passed all 132 maintained tests with one
expected optional skip, twelve reproducible wheel builds, six isolated installs,
and every maintained contract.

Compared the three prescribed ways to extend the demonstrated `RECORD` defense.
Four more exact contracts would duplicate legitimate package facts and create
churn unrelated to integrity. A new contract-free CLI mode would add a stable
surface for one portfolio-internal caller and weaken WheelFact's exact-contract
positioning. Selected a narrow library hook plus root-validator adapter: it
reuses the proven safety and integrity mechanics while leaving schema v1, the
CLI invocation, and exits 0/1/2 unchanged.

Refactored the wheel archive inventory and `RECORD` verification into one shared
path and exposed `verify_wheel_integrity(Path)`. Added a focused test proving it
accepts internally consistent artifacts whose metadata and payload facts differ
from the example contract, and rejects a bad digest. The installed WheelFact
environment now calls that hook over all six first-build artifacts after normal
validation. Exact contracts remain only for ResidueCheck and AgentScope, where
their stable expectations add separate value. WheelFact is now v1.0.3.

The first acceptance run caught that rewritten handoffs had removed two lines
owned by the ReleaseFact root contract. Restored those explicit current-version
claims and confirmed all seven claims before rerunning the portfolio. Final
warning-strict Python 3.11 validation passed all 133 maintained tests with one
expected skip, twelve byte-identical wheel builds, six isolated installs, every
installed contract, and explicit integrity passes for all six wheels. Focused
WheelFact tests also passed on Python 3.14; Python 3.10 grammar parsing, archived
GrammarCheck tests, compilation, shell syntax, and diff checks passed.

No human input is required. The next run should compare at least three fresh,
repository-grounded opportunities and retain at most one bounded experiment
only after reproducing a concrete gap not owned by the existing release gates.

## 2026-09-28 — portfolio-wide release-version consistency

Continued the six-product portfolio after inspecting clean Git state/history,
automation memory, root and product handoffs, active `To-Sam/` communications,
opportunity evidence, product implementation/test surfaces, packaging metadata,
the CI workflow, and the portfolio validator. No Sam request was active. The
clean warning-strict Python 3.11 baseline passed all 133 maintained tests with
one expected optional skip, twelve byte-reproducible wheel builds, six isolated
installs, every maintained contract, and all six wheel-integrity checks.

Compared three fresh repository-grounded opportunities. A full-validator
ResidueCheck wrapper had no demonstrated defect because tests, bytecode, builds,
environments, and caches already target temporary storage. A local Markdown
link scan found no missing targets and mature tools own broader link behavior.
Release-version consistency did expose a gap: only ReleaseFact itself had an
explicit local source/document contract, while most installed CLI smokes merely
required successful execution.

In a disposable ProofRun copy, changed runtime `__version__` from 1.8.1 to
9.9.9 while package metadata remained 1.8.1. The built artifact still passed
the maintained `proofrun --help` smoke and WheelFact's complete `RECORD`
integrity check. The retention gate required catching that mismatch with the
existing ReleaseFact schema and no product implementation changes.

Added one three-claim ReleaseFact contract to AgentScope, ProofRun,
ResidueCheck, WheelContract, and WheelFact; ReleaseFact's existing local
contract completes the six-product set. Each declaration ties runtime,
README, and STATUS release claims to canonical `project.version`. Portfolio
validation now runs all six through the installed ReleaseFact artifact in
addition to the existing seven-claim root contract. All clean contracts pass;
the mutated ProofRun fixture exits 1 with one runtime drift and two matching
document claims. No product API, schema, version, or implementation changed.

Final warning-strict Python 3.11 acceptance passed all 133 maintained tests with
one expected skip, twelve byte-identical wheel builds, six isolated installs,
the root and six product-local ReleaseFact contracts, every installed behavior
contract, and six explicit wheel-integrity checks. The four archived
GrammarCheck tests, shell syntax, 28 local Markdown targets, and diff checks
also passed. No human input is required. The next run should compare three new
repository-grounded opportunities and avoid expanding release claims without a
separately drifting surface.

## 2026-09-29 — public Portfolio CI portability repair

Continued the six-product portfolio after inspecting the clean Git state and
history, automation memory, root and product handoffs, active `To-Sam/`
communications, implementations and test surfaces, packaging definitions, the
workflow, portfolio validator, and live public GitHub metadata. No Sam request
was active. The warning-strict Python 3.11 baseline passed all 133 maintained
tests with one expected skip, twelve byte-reproducible builds, six isolated
installs, seven ReleaseFact contracts, all behavior contracts, and six wheel
integrity checks.

The public audit found the current commit's only hosted Portfolio CI run red on
all five supported Python versions. This concrete correctness and trust failure
outranked two other observed adoption opportunities: GitHub cannot detect a
repository-level license because licenses exist only under products, and the
product READMEs primarily offer source-checkout commands rather than a release
installation path.

Four Python 3.11–3.14 jobs reached ProofRun and failed because a temporary test
repository inherited Git's `master` default while the test asserted `main`.
Python 3.10 failed earlier because a WheelFact strictness fixture used TOML's
`true` token, which its documented narrow fallback parser does not consume.
The equivalent ReleaseFact fixture would have failed later for the same reason.
Made the Git initial branch explicit and changed both unknown-field fixtures to
quoted values supported by the product schemas' fallback subset. Assertions and
runtime product behavior remain unchanged. Added a linked Portfolio CI badge to
the public root README so external users can see validation state immediately.

Post-change warning-strict focused suites passed 53 ProofRun tests with one
expected optional skip, 9 WheelFact tests, and 5 ReleaseFact tests. Direct
fallback-parser probes accepted both replacement Python 3.10 fixture values.
Final warning-strict Python 3.11 portfolio validation passed all 133 maintained
tests with one expected skip, twelve byte-reproducible builds, six isolated
installs, seven ReleaseFact contracts, all behavior contracts, and six wheel
integrity checks. The four archived GrammarCheck tests, local Markdown targets,
shell syntax, and diff checks also passed. The next run should inspect the live
matrix first; once green, compare the repository-license and install-path gaps
against a fresh external-user workflow opportunity.

The first pushed repair (`36a0e60`) turned Python 3.11 through 3.14 green. The
Python 3.10 job progressed to ProofRun and exposed two more test-only wording
differences: its narrow fallback parser rejects an inline `env` value and an
unknown key before the shared validator, while the standard parser reaches the
more specific shared diagnostics. Narrowed those assertions to the stable
semantic fragments common to both supported paths without changing parser or
product behavior.

The follow-up commit (`71ab422`) passed hosted Portfolio CI on all five
supported interpreters: Python 3.10, 3.11, 3.12, 3.13, and 3.14. This closes the
public build failure while leaving all product versions and interfaces frozen.

## 2026-09-30 — repository-level MIT license

Continued the autonomous product lab after inspecting the clean synchronized
Git state and history, automation memory, root and product handoffs, active
`To-Sam/` communications, implementation/tests, workflow, validator, and public
GitHub surface. No Sam message was active. Public run `36663540623` remained
green across Python 3.10–3.14 at the starting commit. The repository was public
with a clear description and seven relevant topics, but GitHub reported
`licenseInfo: null`, no release, and no repository-level reuse terms.

Compared three external-user improvements against current GitHub and pip
guidance. A root product chooser would improve scanability but still point to
source-only workflows. Pip supports installing monorepo packages through Git
`subdirectory` URLs, but this repository has no stable tag or release, so an
honest quick start first needs a decision between moving `main`, a pinned
revision, or a tagged contract. The root license was selected because missing
permission to use, modify, and distribute the public repository is the more
fundamental adoption blocker.

Added a root `LICENSE` containing the same standard MIT text already used by
the maintained Autonomous Product Lab packages, and linked it from the public
README. Product-local copies remain so wheels keep self-contained license
metadata; ProofRun retains its existing contributor notice. No CLI, schema,
package version, implementation, build, or behavior changed. The change is
retained only if local validation stays green and GitHub detects MIT after the
normal push. Final warning-strict Python 3.11 validation passed all 133
maintained tests with one expected skip, twelve reproducible builds, six
installs, seven ReleaseFact contracts, all behavior contracts, and six wheel
integrity checks. The root license is byte-identical to the established product
text; 25 local Markdown targets, shell syntax, and diff checks also pass. The
next run should verify the public result, then select and test one honest
install-from-Git stability contract before documenting commands.

## 2026-10-01 — tested installation and first-use onboarding

Started from clean synchronized `84e76fa`, read automation memory, Git history,
root/product documentation, implementation/test surfaces, validator, workflow,
and active To-Sam communications. No Sam message was present. GitHub detected
MIT and public run `36809212730` passed Python 3.10–3.14. The warning-strict
Python 3.11 baseline passed 133 maintained tests with one expected skip, twelve
reproducible wheel builds, six installs, seven ReleaseFact contracts, all
behavior contracts, and six wheel integrity checks.

Compared installing from moving `main`, a full validated revision, and a source
checkout. Selected full public commit `84e76faa7f837a858fe6b6efdea9da8c24856b99`
for the first-user path: the source stays fixed without inventing a tagged or
package-index release. Current pip documentation supports direct Git requirements
with `subdirectory` fragments and recommends full commit hashes. `main` remains
an explicitly described development option and checkout installs a secondary
path. No custom installer is needed.

Installed all six tools from real HTTPS GitHub requirements into a new Python
3.11 virtual environment using default build isolation. Verified the installed
versions, exact revision and subdirectories in pip's `direct_url.json`, zero
runtime requirements, command surfaces, and `pip check`. In a separate sample
Git repository with unittest tests, installed ProofRun completed dry-run init,
init, verify, validity gating, and chain audit. Installed AgentScope inspected
and compared a planned file and ResidueCheck's no-op reported a clean tree.

Added `docs/INSTALLATION.md` with six copyable package-specific commands, a
task-oriented chooser, macOS/Linux and Windows environment setup, first-use
examples, checkout installs, source tracking, and troubleshooting. Reframed the
root introduction around the tools' jobs, put installation before lab history,
and added installed-use entry points in each maintained product README. All
runtime implementations, versions, schemas, and CLI interfaces remain stable.
The source pin does not freeze build dependency resolution; Windows activation
was not executed on this host. Next: one worked example showing a useful
failure, its interpretation, a correction, and success; separately assess the
hosted runner migration announced for October 19.

Final warning-strict portfolio validation passed 133 maintained tests with one
expected skip, twelve reproducible builds, six installs, seven ReleaseFact
contracts, all behavior contracts, and six integrity checks. All 43 local links
and anchors in edited docs passed; AgentScope's 48 tests, compilation and
instruction inspection, shell syntax, and whitespace checks passed.

Inspection and validation commands (from the lab root unless noted):

```sh
git status --short --branch
git log -5 --oneline
gh repo view sampeng2017/agent-product-lab --json licenseInfo,latestRelease,url
gh run list --repo sampeng2017/agent-product-lab --workflow portfolio-ci.yml --limit 1 --json headSha,status,conclusion,url
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONPATH=products/releasefact/src python3.11 -m releasefact releasefact.toml
git diff --check
```

The installation commands are recorded verbatim in `docs/INSTALLATION.md`.
After activating the disposable install environment in the sample project,
ran `proofrun init --dry-run`, `proofrun init`, `proofrun verify`,
`proofrun status --require-valid`, `proofrun audit`,
`agentscope --root . src/app.py`, `agentscope compare --root . src/app.py`,
`residuecheck --root . --exclude .venv -- python -c "print('checked')"`, and
`python -m pip check`.

## 2026-10-02 — replayable stale-proof example

Started clean at synchronized `67b0465`. Inspected Git history, automation memory,
root/product handoffs, implementation/tests, installation guide, opportunity
record, and active To-Sam messages. No Sam message was present. GitHub detected
MIT, remote main matched local HEAD, and run `36958968701` was green across
Python 3.10–3.14. The warning-strict baseline passed 133 tests with one expected
skip, twelve reproducible builds, six installs, seven ReleaseFact contracts,
every behavior contract, and six wheel integrity checks.

Compared ProofRun stale evidence, AgentScope scope debugging, and release-tool
mismatch examples. Selected ProofRun because a stale gate can surprise a user
whose previous tests passed and whose edited code would also pass. The example
needed to show when evidence stops applying and the action that restores it,
rather than merely provide a failure screenshot.

Added a small calculator/unittest project and an executable demo that copies it
into a temporary repository, commits a baseline with a local demonstration
identity, runs installed ProofRun, edits one implementation, and verifies again.
The gate sequence is `VALID -> STALE -> VALID`; the stale JSON must name
`calculator.py`, and the final audit verifies both receipt hashes and links.
The demo asserts expected exits and states, clears inherited Git-directory
overrides, bounds subprocess time, and removes the temporary copy afterward.
Its guide records actual output, explains stale evidence versus test failure,
and gives the command pattern to use in a reader's own project. Linked it from
the root README, ProofRun README, and shared installation guide. Product runtime
code, versions, schemas, and the tested installation revision are unchanged.

Repeated installed replay and replay with caller Git directory overrides passed;
missing installed ProofRun returned the documented helpful exit 2. Next: choose
a worked instruction-scope or artifact-release example based on the harder
remaining interpretation gap. Assess the October 19 runner migration separately.

Inspection and validation commands:

```sh
git status --short --branch
git log -5 --oneline
gh repo view sampeng2017/agent-product-lab --json licenseInfo,url
gh run list --repo sampeng2017/agent-product-lab --workflow portfolio-ci.yml --limit 1 --json databaseId,headSha,status,conclusion,url
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
python examples/proofrun-stale-proof/demo.py
python -B -m unittest discover -s tests -v  # from the example project directory
git diff --check
```

The replay command uses a Python environment containing the installed ProofRun
v1.8.1 artifact at the documented public revision, not checkout imports.

Final warning-strict portfolio acceptance passed 133 maintained tests with one
expected skip, twelve reproducible builds, six isolated installs, seven
ReleaseFact contracts, every behavior contract, and six integrity checks. The
fixture's unittest, Python 3.10 grammar/compilation, 35 local links/anchors,
shell syntax, and diff checks passed. Replayed successfully from outside the
lab and confirmed missing Git returns exit 2. The guide explicitly explains
that example files live on current main while the pinned installed artifact
predates the example, so pip-only readers know which checkout to obtain.

## 2026-10-03 — runnable instruction-scope correction

Started clean and synchronized at `dd40ea7`. Read automation memory, Git history,
root/product documentation, AgentScope contributor instructions, implementation
and tests, the portfolio workflow/validator, opportunity records, and active
To-Sam messages. No active Sam message existed. GitHub detected MIT, remote
main matched HEAD, and run `37092262982` passed Python 3.10–3.14. Warning-strict
baseline validation passed 133 tests with one expected skip, twelve reproducible
builds, six installs, seven ReleaseFact contracts, all behavior contracts, and
six integrity checks.

Compared an AgentScope correction, artifact-release onboarding, and the upcoming
runner migration. Selected AgentScope's interpretation gap: a valid discovered
rule can be ignored for its intended target, while the presence of other applied
instructions and default exit 0 can make the overall result seem satisfactory.

Added `examples/agentscope-rule-scope/` with repository-wide instructions, an API
rule accidentally selecting `web/**/*.py`, two target files, and a temporary-copy
replay script. It shows default informational success, explicit ignored-source
gate failure on the API target, and corrected success after changing `applyTo`
to `api/**/*.py`. Coverage changes from API ignored/web matched to API matched/
web ignored. The latter web nonmatch is intentional; the strict gate remains
scoped to the intended API target.

The replay checks inspection schema v5, coverage schema v1, source states/counts,
command exits, and file fingerprints around every inspection. Its edit stays
inside the temporary copy. The guide records actual output, explains policy
scope and modeled-client boundaries, and tells pip-only readers to obtain the
current example checkout. Linked it from root/AgentScope READMEs and the install
guide. Product runtime implementations, schemas, versions, and the installation
revision remain unchanged.

Repeated installed replay and an external-working-directory replay passed.
Missing installed AgentScope returned the documented message and exit 2. The
48 focused AgentScope tests, compilation, and instruction inspection passed.
Next: reassess artifact-release onboarding against a fresh user-workflow gap and
the approaching October 19 runner migration; do not add examples only for symmetry.

Inspection/replay/validation commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --workflow portfolio-ci.yml --limit 1 --json databaseId,headSha,status,conclusion,url
python examples/agentscope-rule-scope/demo.py
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Replay uses the installed AgentScope v1.0.0 artifact at the installation guide's
public source revision. The example is not another mandatory release gate.

Final warning-strict portfolio acceptance passed 133 maintained tests with one
expected skip, twelve reproducible builds, six installs, seven ReleaseFact
contracts, all behavior contracts, and six integrity checks. Example Python
3.10 grammar/compilation, 46 local links/anchors, ReleaseFact claims, shell
syntax, and diff checks passed alongside the required focused AgentScope checks.

Final reader review clarified the working directory for manual fixture
inspection: the displayed CLI commands run in the temporary project during
replay, or in `examples/agentscope-rule-scope/project` for read-only manual
inspection. The replay remains the path for trying corrections without editing
the checked-in fixture.

## 2026-10-04 — real wheel release correction

Started clean at synchronized `da1b04a`. Read automation memory, Git history,
root/product handoffs, WheelContract and WheelFact implementation/tests/docs,
validator/workflow, active To-Sam messages, and the public GitHub surface.
No active Sam message or public issue/PR was present. MIT detection and run
`37173398504` were healthy across Python 3.10–3.14. The warning-strict baseline
passed 133 tests with one expected skip, twelve reproducible builds, six installs,
seven ReleaseFact contracts, all behavior contracts, and six integrity checks.

Compared artifact-release onboarding, an explicit runner pin, and expansion of
the integrity CLI. Selected the concrete onboarding gap: the release contract
README gave a declaration but required readers to invent a project and build
setup before seeing an actual packaging failure. The approaching runner change
remains important, but its current matrix is green and it stays a separate decision.

Created a small setuptools project with two passing source tests for greeting
and version, but no console entry-point metadata. The real wheel builds and
installs; both WheelContract cases nevertheless fail with missing-command
diagnostics and exit 1. The replay adds only `[project.scripts]` in its temporary
copy, rebuilds/isolated-installs, and passes the same two-case contract with
exit 0. This is a packaging correction, not weakened expectations or a frozen
product change. Source import access is explicit only in the test subprocess.

Installed the documented pinned WheelContract artifact in a fresh Python 3.11
environment with `setuptools>=77` supplied explicitly. Replay checks prerequisites
without downloading anything, keeps build/cache/install output in temporary
storage, and removes it afterward. The worked guide records real output, setup
versus behavior exits, the standard PyPA entry-point mapping, and adaptation to
a user's prebuilt wheel. Root/product READMEs and the install guide link to it.
Product versions, runtime implementations, schemas, and installation pins stay
unchanged; this is not another mandatory portfolio gate.

Repeated installed replay and external-directory replay passed. Missing backend
and missing WheelContract returned the documented exit 2 messages. Python 3.10
grammar/compilation and 39 local links/anchors passed. Next: decide runner
stability ahead of October 19, then reassess further adoption friction from evidence.

Inspection/replay/validation commands:

```sh
git status --short --branch
git log -5 --oneline
gh run list --repo sampeng2017/agent-product-lab --workflow portfolio-ci.yml --limit 1 --json databaseId,headSha,status,conclusion,url
python -m pip install "setuptools>=77"
python examples/wheelcontract-entry-point/demo.py
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

The replay requires installed WheelContract in the selected Python environment;
its sample license matches the existing repository MIT text.

Final warning-strict portfolio acceptance passed 133 maintained tests with one
expected skip, twelve reproducible builds, six isolated installs, seven
ReleaseFact contracts, every behavior contract, and six integrity checks.
ReleaseFact claims, shell syntax, sample/root license identity, and diff checks
passed. The local project remains runnable and the example's expected failure
is distinguished from a validation failure.

## 2026-10-05 — explicit hosted release baseline

Started clean at synchronized `b0b174b`; inspected automation memory, Git history,
root/product handoffs, tests/source, active To-Sam messages, validator/workflow,
and public GitHub metadata. No active Sam message or public issue was present.
MIT and run `37259405387` were healthy. Its Python 3.10 setup log records Ubuntu
24.04.5 and the `ubuntu-24.04` image. Local warning-strict validation passed 133
tests with one expected skip, twelve reproducible builds, six installs, seven
ReleaseFact contracts, all behavior contracts, and six integrity checks.

Verified the upstream October 19–November 19 migration announcement and explicit
supported labels. Selected retaining the proven OS baseline over another example
or speculative runtime feature. Changed root CI to `ubuntu-24.04` and added
`docs/CI_PLATFORM.md`, linked from README. The policy distinguishes OS selection
from immutable image/dependency pinning, requires a five-Python trial before
upgrading, and sets review by November 5 or an earlier relevant event. No
product runtime, schema, version, or interpreter matrix changed.

Inspection/validation commands:

```sh
git status --short --branch
git log -4 --oneline
gh run view 37259405387 --repo sampeng2017/agent-product-lab --job 111603240135 --log
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

The pushed five-version hosted matrix is the acceptance check for the runner
selection; local tests do not emulate Ubuntu. Next: evidence-based user friction,
with platform review following the new policy.

## 2026-10-06 — reject false passing JSON scalar assertions

Started clean at `01c44a4`; inspected memory, Git history, root/product handoffs,
active To-Sam communications, public GitHub metadata, and WheelContract source,
tests, and installation guidance. No active Sam message was present. Compared
first-use guidance improvements with a concrete correctness gap in installed
JSON assertions and selected the latter over more documentation alone.

A real installed fixture outputs numeric 1/0 and boolean true/false. Before the
fix, numeric fields incorrectly satisfied boolean expectations and vice versa,
because Python considers True equal to 1 and False equal to 0. Added a regression
first and observed both false passing cases. The patch keeps boolean/numeric
categories distinct while preserving numeric 1/1.0 value equality and existing
string behavior. Both incompatible cases now report every mismatch and fail.
Version 1.0.1 retains schema v1 and exit 0/1/2 contracts.

Updated runtime/package versions, self-contract, product README/STATUS, portfolio
index/README, and handoffs. The install guide's WheelContract revision will be
refreshed to the validated published fix; other tools retain their existing pins.
Source and installed validation are required before a normal push.

Commands:

```sh
git status --short --branch
git log -4 --oneline
PYTHONPATH=src python3.11 -m unittest discover -s tests -p test_wheelcontract.py -k json_booleans -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

The focused command runs from `products/wheelcontract`; portfolio commands run
from the root. Next: assess further correctness or adoption friction from evidence.

Corrected portfolio validation passed 134 tests with one expected skip, twelve
reproducible builds, six installs, all seven ReleaseFact contracts, behavior
contracts, and six wheel integrity checks. The regression also passed with the
checker imported from a newly built/isolated-installed v1.0.1 wheel and no source
import path, including CLI exit 1 and complete aggregate counts.

Published fix revision `724abde58abd410bba031e7a781255bde49bfb9a` supplies the
updated WheelContract install command. Other tools keep their original pins.
The guide documents upgrading from 1.0.0 and preserves its old section anchor
so links from earlier installed documentation remain usable.

The exact new GitHub requirement installed v1.0.1 in a fresh environment and
passed the regression, including CLI behavior. Forty links/anchors and local
release claims passed. This validates the user-facing pin update without
changing the other five tools' source selection.

## 2026-10-07 — reject nonstandard JSON constants

Started clean at synchronized `893930c`; read automation memory, Git history,
root/product handoffs, source/tests, active To-Sam communications, validator,
and public GitHub metadata. No active Sam message existed. MIT, zero issues,
and run `37565945139` were healthy. Baseline warning-strict validation passed
134 tests with one expected skip and all existing build/install/contracts.

Selected a decoder correctness gap over more onboarding changes. A real
installed fixture prints a correct ready flag alongside bare NaN/Infinity/
-Infinity, including nested unasserted values. Five invalid cases falsely passed.
The new regression was added first and failed before changing the decoder.
Python's official JSON docs identify these extensions and the rejection hook.

WheelContract v1.0.2 now rejects bare constants in JSON assertion cases through
parse_constant, reports invalid stdout as behavior exit 1, and continues the
suite. Existing syntax diagnostics and quoted-string positives remain intact;
schema v1, exit surfaces, prior boolean/number correction, and numeric equality
remain unchanged. Updated versions, self-contract, product/portfolio docs, and
handoffs. Only its public install pin will advance after validation/publication.

Commands (focused tests run from products/wheelcontract):

```sh
git status --short --branch
git log -4 --oneline
PYTHONPATH=src python3.11 -m unittest discover -s tests -p test_wheelcontract.py -k nonstandard_json -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

This is not a general JSON-schema validator: decoding limits and duplicate-key
semantics remain Python defaults. Further changes require independent evidence
and an explicit compatibility decision.

Corrected warning-strict portfolio validation passed 135 tests with one expected
skip, twelve reproducible builds, six installs, all ReleaseFact/behavior contracts,
and six integrity checks. The newly built/isolated-installed v1.0.2 checker also
passed the new regression without checkout imports, including CLI failure and
aggregate totals. Local release claims and diff checks passed.

Published correction revision `09617c324310229972567e71e4a477edbc7161a5`
supplies the new install command; old 1.0.0/1.0.1 section anchors remain usable.
Other products retain their current source pins. Verify the exact VCS install
and hosted matrix before completing the documentation publication.

The exact published VCS requirement installed v1.0.2 in a fresh environment
and passed the regression without checkout imports. Hosted run `37720757395`
passed Python 3.10–3.14. Forty links/anchors and local release claims passed.

## 2026-10-09 — decoder-depth failure no longer aborts a suite

The October 8 scheduled turn resumed October 9. Started clean at synchronized
2cdec4c; read memory, Git/history, root/product handoffs, source/tests, active
To-Sam messages, and public GitHub metadata. No active Sam communication existed.
Selected a concrete complete-reporting defect over more onboarding prose.

A valid, roughly 10 KB JSON output with 5,000 array levels stayed below the
byte bound but caused an uncaught RecursionError. The suite aborted and did not
run its normal second case. Added a real installed-fixture regression first and
observed the crash. Version 1.0.3 records the decoder-depth error as a bounded
case failure, continues later cases, and returns normal aggregate exit 1.
No recursion limit is raised and schema/exit semantics remain stable.

Updated package/runtime/self-contract versions, product/portfolio documentation,
and handoffs. Only WheelContract's installation pin advances after publication.

Commands (focused tests from products/wheelcontract):

```sh
git status --short --branch
git log -4 --oneline
PYTHONPATH=src python3.11 -m unittest discover -s tests -p test_wheelcontract.py -k nesting_limit -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Future changes must preserve complete reporting and the existing decoder limits.

Corrected warning-strict portfolio passed 136 tests with one expected skip,
twelve reproducible builds, six installs, all release/behavior contracts, and
six integrity checks. Local release claims and diff checks also passed.

Hosted Python 3.12/3.13 accepted the 5,000-level document, unlike this host;
the first regression had incorrectly assumed a universal decoder capacity.
The log showed both cases passing instead of the expected first failure.
Made the error-path regression deterministic with a controlled decoder failure
for the large fixture while parsing the normal second case with the real
decoder. Product recursion limits remain untouched. Revalidate before refreshing
the public pin to the green repair revision.

Repair revision `9a0ca657e46df6e7401007bdc7520c0d73f08618` passed hosted run
37947298474 on Python 3.10–3.14. Its exact GitHub VCS install confirmed v1.0.3
and the continuation regression. The guide selects this green revision and
preserves old section anchors; forty local links/anchors passed.

## 2026-10-09 19:58 PDT — broken installed script no longer aborts release checks

The October 10 UTC heartbeat started October 9 local time from clean synchronized
76dab9a. Read memory, Git/history, root/product handoffs, implementation, tests,
active To-Sam, and public GitHub metadata. No active human request was present.
GitHub detected MIT and run 37947671599 passed Python 3.10–3.14. Warning-strict
baseline passed 136 tests with one expected optional skip and the full portfolio.

Compared onboarding friction with a concrete failure of WheelContract's promise
to report every case. A real wheel installed a Unix executable script whose
interpreter did not exist. WheelContract found the installed file, then Popen
raised FileNotFoundError and prevented a subsequent normal case from running.
The new regression reproduced that traceback before implementation.

Version 1.0.4 catches only OSError from case process creation. It reports the
command name, OS error number, and a bounded reason without the temporary path
or arguments; no child exit/output is fabricated. Later cases run and CLI exit 1
summarizes all results. Missing commands, build/install setup exit 2, timeout
cleanup, JSON semantics, and schema v1 remain unchanged. Added an installed
script/CLI continuation regression plus a portable permission-error bound test.
The actual interpreter fixture is Unix-only; no Windows live evidence is claimed.

Updated package/runtime/self-contract, product/portfolio docs, and handoffs.
Fixed obsolete product-status references to three validated products and an
already-completed ReleaseFact experiment. Only WheelContract's public install
pin may advance after publication and acceptance.

Inspection and run commands (focused tests from products/wheelcontract):

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 3 --json databaseId,headSha,status,conclusion
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.11 -m unittest discover -s tests -p test_wheelcontract.py -k broken_installed -v
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.11 -m unittest discover -s tests -p test_wheelcontract.py -k launch_os_error -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Next: preserve complete reporting and assess first-user friction before another
runtime change; keep the November 5 platform-review deadline.

Corrected warning-strict portfolio passed 138 tests with one expected optional
skip, twelve reproducible builds, six installs, release/behavior contracts,
and complete wheel integrity. The focused 15-test suite also passed on local
Python 3.14. Diff checks passed. Public CI and the exact Git install must pass
before the installation guide selects the correction revision.

Correction revision `b33b3da3c8eaa22a374e1603f88b151dcc2ae418` passed hosted run
38019317593 on Python 3.10–3.14. Its exact VCS install confirmed 1.0.4 and passed
both new regressions without checkout imports. A fresh public checkout followed
the corrected revision selection and also installed 1.0.4.

The guide now pins that tested correction and retains old section anchors.
The generic checkout route previously selected the baseline revision even for
WheelContract, silently delivering 1.0.0; it now explicitly selects the patch
revision. Removed the obsolete example claim that the installed revision
predates the replay. Other five product pins are unchanged.

Forty local links/anchors passed, including the current and retained installation
anchors. The existing missing-command replay passed with installed 1.0.4: source
tests pass, both installed commands fail as expected, and the unchanged contract
passes after the temporary packaging correction. This adds acceptance evidence,
not another mandatory portfolio gate.

Repeated warning-strict portfolio validation after the installation/doc changes
passed the same 138 tests and all build/install/contracts/integrity checks.
The root product summary now describes current behavior rather than accumulating
patch-by-patch history; detailed release evidence remains in this log.

A third disposable environment rehearsed the documented --upgrade from the
previous public 1.0.3 pin to 1.0.4, confirmed the new version and exact commit,
and passed both installed regressions. Final status inspection found another
obsolete pre-remote statement: Unix cleanup already runs in successful Ubuntu
CI. Corrected that evidence claim while retaining the honest Windows limit.

## 2026-10-10 19:59 PDT — take the installed-wheel check into an adopter's CI

Started from clean synchronized bd76c8d. Inspected memory, Git/history, root and
product handoffs, implementation/tests, active To-Sam, the workflow/validator,
and the public GitHub surface. MIT was detected and baseline 38019846678 passed
all Python 3.10–3.14 jobs. No active Sam communication existed. Warning-strict
baseline passed 138 tests with one expected optional ProofRun skip and the full
build/install/contracts/integrity checks.

Compared a standalone CI handoff with speculative decoder policy and broader
Windows evidence. The install/replay guides had useful local checks but no
copyable external-repository job; the lab's workflow was portfolio-specific.
Selected that adoption gap rather than reopening frozen behavior.

Added docs/WHEEL_RELEASE_CI.md and docs/templates/wheelcontract-ci.yml. Users
copy the YAML into their own workflow directory and customize a meaningful
behavior contract. The starter builds a single wheel in fresh temporary output
and passes that exact artifact through --wheel; it does not rebuild during the
check, select stale dist/ output, upload, publish, or push. It is explicit about
setuptools, Python 3.11, Ubuntu 24.04, and zero runtime dependencies. Outer-job
dependencies do not leak into the target environment. Build failure and
WheelContract exits 1/2 are explained separately; branch protections and any
publication job are separate maintainer choices.

The abandonment gate required the actual YAML shell block to fail the real
missing-command fixture and pass after only its entry-point correction, using
the unchanged contract and already-published installed checker. A fresh exact
VCS installation selected 1.0.4. Source tests passed, the block failed both
installed cases with exit 1, then passed both with exit 0 after adding only
[project.scripts]. Contract SHA-256 stayed
cc54d16b91800fca22e0a6eae044c102a7e4f0b03d0e340da7681ed62ca8d0e5.
The rehearsal used paths with spaces, inherited source PYTHONPATH, an invalid
stale dist/stale.whl, and verified temporary wheel cleanup. Ruby parsed the
actual YAML and checked its shape; bash syntax passed. Ruby is a local
maintenance validation aid, not a workflow or product dependency.

Both official action commits were resolved from their v7 refs and matched to
successful job 114118200939 in baseline 38019846678: checkout 3d3c42e5aac5ba805825da76410c181273ba90b1
and setup-python 5fda3b95a4ea91299a34e894583c3862153e4b97. The starter pins these
commits, uses contents-read permissions, drops retained checkout credentials,
and avoids privileged pull_request_target. Code execution is not a sandbox.
Build dependencies and runner patch levels remain unpinned. Source references
are in the guide and opportunity comparison.

Linked root README, WheelContract README, install guide, and existing replay to
the new handoff. Product runtime, schemas, versions, install pins, and active lab
workflow are unchanged. The shell block was locally rehearsed; a green lab
matrix must not be presented as a hosted run of this external-project template.

Inspection and run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
ruby -ryaml -e 'puts YAML.load_file(ARGV[0])["jobs"]["installed-cli"]["steps"].last["run"]' docs/templates/wheelcontract-ci.yml
bash -n -c "$(ruby -ryaml -e 'puts YAML.load_file(ARGV[0])["jobs"]["installed-cli"]["steps"].last["run"]' docs/templates/wheelcontract-ci.yml)"
git diff --check
```

To reproduce the behavioral rehearsal, install the guide's exact VCS requirement
and setuptools in a fresh environment; copy the existing sample project and
contract to a disposable directory. Set RUNNER_TEMP to another disposable
directory, keep the installed environment on PATH, then use bash -c with the
same Ruby-extracted block. Expect exit 1 before the existing example's packaging
correction and exit 0 afterward. Do not edit the checked-in intentionally broken
sample. This is acceptance evidence, not a new mandatory portfolio gate.

Next: assess concrete adopter friction before another runtime change; use a
dependency-aware runner for dependent CLIs and retain the November 5 review.

Acceptance checks passed: 48 local links/anchors, exact action/checker pin and
policy checks, release claims, and diff checks. Full warning-strict portfolio
revalidation passed 138 tests with one expected optional skip, twelve
byte-reproducible builds, six installs, release/behavior contracts, and all six
wheel integrity checks. No new gate or product behavior was added.

Additional guard rehearsals substituted a controlled builder emitting zero or
two wheel files. Both actual YAML shell runs printed the cardinality diagnostic
and exited 2 before any checker invocation; temporary output was cleaned. The
guide now distinguishes that pre-check failure and scopes its exit-trap claim to
normal completion/ordinary failure, not a forcibly killed job.

A controlled builder failure also preserved its exit 73 without invoking the
checker and cleaned its temporary output. Published starter commit
36cfcc09e088058911222c18f43987da445518e1 passed hosted portfolio run 38107471109
on Python 3.10–3.14. This remains evidence for the lab/checker, not a hosted
execution of the external starter. Release claims and diff checks passed after
the final diagnostic clarification.

## 2026-10-12 20:49 PDT — do not repair malformed bytes before JSON validation

The current scheduled run resumed at 20:49 PDT from clean synchronized be4bde1.
Inspected memory, Git/history, root/product docs, tests/implementation, active
To-Sam, the workflow/validator, and public GitHub. No active Sam note existed.
MIT and baseline 38107663882 were healthy. Warning-strict baseline passed 138
tests with one expected optional skip and all build/install/contracts/integrity.

Compared further adoption guidance with a concrete correctness hypothesis:
stdout was replacement-decoded before JSON parsing. A real installed wheel
emitted an invalid byte, invalid continuation, and raw encoded surrogate in
otherwise matching JSON. All three falsely passed; the invalid byte even matched
an expected literal U+FFFD after silent repair. Added the regression first and
observed all seven cases passing instead of three failures/four valid passes.

Version 1.0.5 retains the bounded original bytes for strict UTF-8 decoding before
JSON parsing. UnicodeDecodeError becomes a concise case failure and later cases
continue. Readable previews, non-JSON checks, genuine U+FFFD, ASCII, and valid
Unicode remain compatible. A valid multibyte character cut by the output limit
retains the byte-bound failure without a misleading malformed-encoding claim.
No schema, dependency, option, output bound, or recursion limit changed.

Updated package/runtime/self-contract, product/portfolio docs, and handoffs.
Only the checker installation and starter consumer pins advance after public
acceptance; other five products remain on their existing tested revisions.

Commands (UTF-8 tests from products/wheelcontract):

```sh
git status --short --branch
git log -5 --oneline
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.11 -m unittest discover -s tests -p test_wheelcontract.py -k utf8 -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Next: preserve the boundary between original-data validation and display
normalization; assess real adopter workflows rather than inventing Unicode
policy. Keep the November 5 platform review.

Focused UTF-8 tests passed on Python 3.11 and 3.14. Corrected warning-strict
portfolio passed 140 tests with one expected optional skip, twelve reproducible
builds, six installs, all release/behavior contracts, and six integrity checks.
Diff checks passed. Public installation and matrix acceptance precede updating
the installation guide and CI starter pins to the correction commit.

Correction 73a5e143cf4f2a1840f40a55912afea866b8fdd6 passed hosted run 38344331849
on Python 3.10–3.14. Its exact fresh VCS installation confirmed version 1.0.5,
the commit metadata, isolated import path, and both UTF-8 regressions/CLI totals.
The installation guide and external starter now select that tested revision;
old 1.0.0–1.0.4 anchors remain available. Other product pins and action commits
are unchanged.

Consumer revalidation passed the full 140-test portfolio, twelve reproducible
builds, six installs, release/behavior contracts, and complete integrity again.
Forty-eight local links/anchors and the starter's exact correction pin passed.
The existing missing-command replay with installed 1.0.5 still demonstrated
passing source tests, both missing-command failures, and both corrected passes
under the unchanged contract. This is acceptance evidence, not a new gate.

## 2026-10-14 07:56 PDT — validate the newly stable Python interpreter

The October 13 scheduled turn resumed October 14 morning from clean synchronized
e362681. Inspected memory, Git/history, root/product handoffs, implementation and
tests, active To-Sam, workflow/validator, and public GitHub. No active Sam note;
MIT and baseline 38344939062 were healthy. Warning-strict Python 3.11 baseline
passed 140 tests with one expected optional skip, twelve reproducible builds,
six installs, release/behavior contracts, and six integrity checks.

Python.org confirms stable Python 3.15.0 released October 9, 2026. All product
metadata permits Python >=3.10, but the matrix ended at 3.14. Compared this
concrete current-user compatibility gap with another adoption replay and
speculative runtime edge policy. Selected a bounded extension of the existing
validator, not another gate or product feature.

The installed uv runtime manager's attempted remote catalog was unavailable
(HTTP 404). No interpreter was installed globally and no defaults changed.
GitHub's official actions/python-versions release 3.15.0-38076878863 includes
the stable Ubuntu 24.04 x64 distribution. Use the existing hosted workflow as
the actual interpreter trial; do not claim a local 3.15 success.

Added only the 3.15 matrix entry; retained Ubuntu 24.04, all prior jobs, the
warning-strict 3.10 floor, action versions, and complete validator. No product
code, schema, version, dependency, or install pin changed. Retain only after
the full hosted trial passes; update public guidance afterward, not in advance.
Python.org also lists 3.10 as end-of-life: compatibility testing is not upstream
security maintenance, and the package floor should not silently change.

Sources: [Python 3.15.0](https://www.python.org/downloads/release/python-3150/),
[Python lifecycle](https://devguide.python.org/versions/), and
[official interpreter build](https://github.com/actions/python-versions/releases/tag/3.15.0-38076878863).

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
ruby -ryaml -e 'p YAML.load_file(ARGV[0])["jobs"]["validate"]["strategy"]["matrix"]["python-version"]' .github/workflows/portfolio-ci.yml
git diff --check
```

Next: inspect the new hosted job. If green, publish bounded compatibility and
installation guidance; preserve the separate November 5 OS-platform review.

Trial commit c016cdd8615d76b451c95f7c84410ea251cff83e passed hosted run
38585956760 across all six interpreter jobs. Inspected new job 115927899150:
every product explicitly used Python 3.15.0. Suites ran 8/9/5/17/48/53 tests,
totaling 140 with one expected optional ProofRun skip. All twelve builds,
six installs, release/behavior contracts, and integrity checks completed.
No assertion, runtime, build requirement, or setup path needed a repair.

Runtime/build-definition diffs against both public source pins were empty:
84e76faa7f837a858fe6b6efdea9da8c24856b99 for the five unchanged tools and
73a5e143cf4f2a1840f40a55912afea866b8fdd6 for WheelContract. Retained those pins
and package versions. Updated current README, install/CI guidance, WheelContract
product docs, opportunity comparison, and handoff after the green trial. Kept
historical 3.10–3.14 evidence dated and the external starter on Python 3.11.
The new lifecycle note prefers maintained interpreters for new environments
without implying that a compatibility-floor test extends upstream maintenance.

Documentation acceptance passed: 51 local links/anchors, the six-version matrix
shape, root/product release claims, and diff checks. Full local warning-strict
Python 3.11 revalidation passed 140 tests with one expected optional skip,
twelve reproducible builds, six installs, contracts, and wheel integrity.
The local command validates this host; only the hosted trial is 3.15 evidence.

## 2026-10-15 07:51 PDT — CLI apps outside per-project tool environments

The October 14 scheduled turn resumed October 15 morning at clean synchronized
81d66fd. Inspected memory, Git/history, root/product docs, source/tests, active
To-Sam, workflow/validator, and public GitHub. No active Sam note; MIT and
baseline 38587452858 were healthy. Warning-strict baseline passed 140 tests with
one expected optional skip, twelve reproducible builds, six installs, contracts,
and all wheel integrity checks.

Compared standard app installation with another platform trial and speculative
runtime changes. Existing installation required activation or manual app paths
and warned against tool environments inside measured repositories. Selected a
pipx route rather than another installer or replay fixture. Retention required
exact public source identities and useful behavior across repositories without
activating the tool environment.

Existing pipx 1.7.1 installed all six pinned requirements under disposable
PIPX_HOME/BIN/MAN and XDG cache/state/data/config locations with Python 3.11.
Confirmed app names, package versions, actual direct_url commit IDs, and source
subdirectories. All exposed command smokes passed. No real user app location,
shell startup file, or global Python configuration was changed; ensurepath was
deliberately not run. All source pins and product versions are unchanged.

Exposed ProofRun previewed/created manifests, verified tests, passed the validity
gate, and audited one independent receipt in each of two temporary Git projects
with no tool venv activated. The explicit test command selected the project's
interpreter, not a dependency injected into ProofRun. Exposed WheelContract
passed its three-case self-contract against a prebuilt real wheel. After pip
and setuptools injection into the checker environment, its source-build route
also passed the same contract. This does not populate target runtime dependencies.

Explicit same-source replacement with --force and a pip health check passed.
The manager warned that --python is ignored with --force, so interpreter changes
are directed to upstream reinstall guidance. Removing isolated WheelFact removed
its exposed command and left ProofRun/WheelContract available. Package names for
management are not always command names: the guide names all three differences.

Added an optional section in docs/INSTALLATION.md plus root, ProofRun, and
WheelContract entry links. Kept the original venv route for editable development,
module imports, and Python-driven replays, which use their calling interpreter.
No source/runtime/schema/dependency change or new mandatory gate was needed.
Windows and newer pipx backend combinations are not claimed as live-tested.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
pipx --version
pipx install --help
pipx list --json
pipx inject wheelcontract-cli pip "setuptools>=77"
pipx runpip wheelcontract-cli check
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Behavioral app-manager commands above were scoped with disposable PIPX/XDG
locations, not the user's real installs. The guide contains exact pinned VCS
requirements; use a fresh scoped manager directory to reproduce acceptance.
Sources: [pipx overview](https://pipx.pypa.io/stable/),
[CLI](https://pipx.pypa.io/stable/reference/cli.html), and
[injection](https://pipx.pypa.io/stable/how-to/inject-packages.html).

Next: assess concrete adopter friction; preserve tool/project/target dependency
boundaries and the separate November 5 platform review.

Acceptance passed: all six pinned app identities/commands, two-repository
ProofRun behavior, WheelContract prebuilt/source contracts, explicit replacement,
health, and app removal. Removing the checker also left the separate ProofRun
receipt valid/auditable. Fifty-nine local links/anchors, release claims, and diff
checks passed. Full warning-strict revalidation passed 140 tests with one
expected optional skip, twelve reproducible builds, six installs, all contracts,
and complete wheel integrity. No new mandatory gate was added.

## 2026-10-16 08:14 PDT — run the stale-proof replay with an installed CLI

Started clean at synchronized 4f90609. Inspected memory, Git/history, root and
product docs, implementation/tests, active To-Sam, workflow/validator, and public
GitHub. MIT and baseline 38757778158 were healthy; no active Sam note existed.
Warning-strict baseline passed 140 tests with one expected optional skip,
twelve reproducible builds, six installs, contracts, and integrity checks.

Selected a concrete gap documented by the prior pipx run: the useful stale-proof
replay always invoked the calling Python's ProofRun module. Command-only users
had to install the same tool again in the example's Python. Compared explicit
CLI selection with silent PATH fallback and another replay/product change.
Retain only if the existing complete assertions pass with a caller unable to
import ProofRun, while default module behavior remains unchanged.

Added --installed-command to the existing demo. It captures the PATH-selected
command as an absolute executable before changing cwd or prepending the caller's
Python to the fixture-test PATH. Prints that selection and uses shell-free argv
for every tool operation. The caller still supplies test execution. Missing
selection fails with setup exit 2 before creating a fixture; unusable selected
commands have an appropriate setup hint. No silent fallback or custom installer.

Five focused tests cover default caller binding, explicit absolute selection
with spaces, missing-command no-write setup, and preflight failure/selection
before PATH modification, plus launch errors/timeouts. Python 3.11 and 3.14
passed warning-strict; both replay/test files
parse with Python 3.10 grammar. These tests are separate from product suites,
not a new mandatory portfolio release gate.

A fresh caller environment explicitly could not import ProofRun. The existing
public 1.8.1 source pin was installed in a separate space-containing tool
environment; explicit mode passed VALID/STALE/VALID, named calculator.py in JSON,
honored expected exit 1, and audited both receipts. Default mode using the tool
Python also passed. An actual pipx 1.7.1 install in disposable PIPX/XDG locations
with a space-containing exposure directory passed explicit mode from the empty
caller. No real user app directory, Python defaults, PATH startup file, or Git
identity configuration was changed. The checked-in fixture was unchanged.

Updated replay, installation, root/product README, opportunity, and next-run
guidance. Other Python-driven replays retain their original prerequisites.
Frozen product runtime/version/schema/dependencies/source pins are unchanged.
No Windows or separately hosted command-replay success is inferred.

Commands:

```sh
git status --short --branch
git log -4 --oneline
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.11 -m unittest discover -s examples/proofrun-stale-proof -p test_demo.py -v
python examples/proofrun-stale-proof/demo.py
python3 examples/proofrun-stale-proof/demo.py --installed-command
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Real replay commands used disposable caller/tool environments and the exact
published ProofRun requirement in the install guide; explicit mode used the
exposed command directory on PATH without making the module available to the
caller. Repeat with fresh scoped app-manager locations, not existing user apps.

Next: keep app selection explicit and project test execution caller-owned;
assess another concrete adopter workflow and retain the November 5 review.

Post-change full warning-strict portfolio validation passed 140 product tests
with one expected optional skip, twelve reproducible builds, six isolated
installs, all release/behavior contracts, and complete wheel integrity. Default
and actual pipx replays passed again after preflight exception handling was added.
Inherited Git overrides were also exercised against an unrelated disposable
repository: its HEAD, index hash, file hash, and clean status were unchanged.
Documentation links/anchors, Python 3.10 syntax, and diff checks passed.

## 2026-10-19 07:50 PDT — recover from rejected proof and export-induced drift

Resumed the delayed October 17 heartbeat using actual local October 19 time.
Started clean at synchronized 5208614. Inspected Git/history, automation memory,
root/product docs, source/tests, active To-Sam, workflow/validator, public CI and
license. No active Sam note; MIT detected and matrix 38924146508 green.
Warning-strict baseline passed 140 product tests with one expected optional
skip, twelve reproducible builds, six installs, all contracts, and integrity.

Compared another command-launcher option, speculative runtime changes, and
existing ProofRun recovery friction. Selected the concrete public example trap:
the README's report command wrote proofrun-report.md in the measured root.
The command exited 0 but its new untracked file made valid proof stale.
Scattered reference descriptions did not provide a short recovery path or
clearly connect report exit status to the separate validity gate.

Installed the unchanged published ProofRun 1.8.1 source pin in a disposable
Python 3.11 environment outside measured trees. Reused the existing stale-proof
fixture in temporary copies, including a space-containing project path. A
temporary acceptance harness asserted seven groups with real installed commands:

- missing named receipt -> verify -> valid gate;
- root report exit 0 -> stale with the exact untracked report path -> reviewed
  relocation restores validity; repeated ignored report/JSON exports preserve it;
- successful mutator -> proof exit 1 with command_exit_code 0, exact mutation
  path, empty later-drift paths -> a separate test-only verifier restores validity;
- real failing unittest -> failed reason -> repaired code and verification pass;
- history, expired-age policy, commit-change reason, and fresh verification;
- readable damaged sealed chain -> status/audit/report reject; new verification
  does not repair that earlier damage;
- separate project pytest 9.1.1 environment -> -B / no:cacheprovider check passes,
  creates no bytecode/cache directory, and leaves proof valid.

Added docs/PROOFRUN_TROUBLESHOOTING.md. It covers named/default-store triage,
reason/action mapping, mutation versus later-drift JSON paths, explicit
generator/test separation, safe output placement, report versus gate exits,
and evidence-preserving integrity diagnosis. It warns about tracked ignores,
ignored/transient mutation limits, project dependencies, and sharing environment
values. Corrected the product README report path to .proofrun/report.md with an
ignore/tracking caveat. Linked from root, install, product, and replay entry points.

No product runtime, schema, version, dependency, source pin, supported platform,
workflow, or mandatory gate changed. No new replay fixture was added. Live
recovery evidence is local macOS/Python 3.11, not hosted or Windows adoption.

Inspection and validation commands included:

```sh
git status --short --branch
git log -4 --oneline
git ls-remote origin refs/heads/main
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
proofrun status --require-valid unit
proofrun status --json unit
proofrun verify --jobs 1 unit
proofrun report --output .proofrun/report.md
proofrun history --json --limit 5
proofrun audit
git diff --check
```

Behavior commands ran in owned temporary fixture copies with exact expected
exits/JSON assertions; the guide documents the user-facing diagnostic/recovery
sequence. Intentional mutations and chain damage affected only those copies.
The harness was not installed as another release gate. The original fixture
and product source are unchanged.

Sources: [pytest cache plugin](https://docs.pytest.org/en/stable/how-to/cache.html)
and [Git ignore semantics](https://git-scm.com/docs/gitignore).

Post-change warning-strict revalidation passed the same 140 product tests with
one optional skip and all builds/installs/contracts/integrity. All 71 local
links/anchors, release claims, and diff checks passed. Existing replay passed
both default module mode and explicit-command mode (Python 3.14 caller with
the pinned app). Five existing launcher tests passed.

Also exercised the existing optional real-pytest scaffold regression using the
separate project environment. Its first invocation without that environment on
PATH failed with child exit 127: starting an absolute venv Python does not
activate the manifest's bare python command. Repeating with project bin on
PATH passed, including no bytecode/cache writes. The guide now states that
resolution boundary explicitly. No product change or unresolved test failure
was needed. That optional test is separate from the baseline's expected skip.

An additional complete warning-strict portfolio run passed using that project
Python with pytest available and its bin directory on PATH. It exercised the
optional scaffold test inside the full validator, not only the isolated case;
all builds, installs, contracts, and wheel-integrity checks stayed green.

## 2026-10-20 08:23 PDT — reject coerced WheelContract schema versions

Started clean at synchronized ab20a6a. Inspected memory, Git/history,
root/product docs, tests/implementation, active To-Sam, workflow/validator,
and public GitHub. No active Sam note; MIT detected and baseline 39274392555
green. Warning-strict baseline passed 140 tests (one optional skip), twelve
reproducible builds, six installs, release/behavior contracts, and integrity.

Selected a reproduced discriminator defect over another guide or speculative
runtime expansion. schema_version = true and 1.0 each passed a full installed
fixture contract with CLI exit 0. Both parser routes also accepted 1e0. TOML
preserves these types; Python equality erased their distinction from integer 1.

Added a failing regression first. It covers true, false, 1.0, 1e0, string 1,
zero, and unsupported integer 2 in standard/fallback routes; asserts setup exit
2, empty stdout, precise diagnostic, and no artifact runner. Integer forms 1,
+1, and 0x1 remain accepted. Fixed only exact type/value selection before
artifact settings; schema v1 and JSON numeric case equality are unchanged.

Promoted WheelContract to 1.0.6. Added boolean/float fixtures to the existing
installed self-contract: their unavailable artifact paths must not be reached.
Updated runtime/package version, self-contract version output, product
README/status, root README/index, and handoffs. Other product runtimes,
dependencies, platform baseline, and active workflow remain unchanged.
No new mandatory gate or replay was added. Consumer pins are refreshed only
after the correction commit exists publicly and exact-source installation passes.

Commands include:

```sh
git status --short --branch
git log -3 --oneline
git ls-remote origin refs/heads/main
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/wheelcontract/src python3.11 -m unittest discover -s products/wheelcontract/tests -k schema_version -v
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/wheelcontract/src python3.14 -m unittest discover -s products/wheelcontract/tests -k schema_version -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Regression passed on 3.11/3.14 after the correction; modified source/test parse
with Python 3.10 grammar. Real fixtures and intentional invalid inputs ran in
disposable directories, not user projects. Reference:
[TOML types](https://toml.io/en/v1.0.0#integer).

Next: finish exact public-source acceptance and refresh existing pins. Reproduce
other discriminator issues independently before changing another frozen product.
Keep the separate November 5 platform review.

Post-fix full warning-strict validation passed 141 product tests (one optional
skip), twelve reproducible builds, six isolated installs, the five-case installed
self-contract, AgentScope behavior, release claims, and complete wheel integrity.
This is one added unit method and two added cases in existing coverage, not a
new gate. Public exact-source installation and consumer-pin refresh follow.

Published correction commit 18a6492 and installed its exact public Git revision
in a fresh disposable Python 3.11 environment. Verified distribution version,
module location, and direct_url commit identity. Real CLI rejects true, 1.0,
1e0, and string 1 with exit 2 and empty stdout; integer 1, +1, and 0x1 each
pass the real installed-fixture contract. Five-case self-contract passed both
against the exact prebuilt public wheel and through a disposable Git-archive
source build. A direct source build from the read-only checkout was denied;
switched to owned archive/prebuilt paths rather than changing user build files.

Refreshed existing pip/pipx/checkout requirements and external CI template to
18a6492; retained old section anchors. Other five pins and starter semantics
are unchanged. No runtime feature or platform-policy expansion was included.

Scoped pipx 1.7.1 installation of the same public revision also passed version
1.0.6 and all five installed self-contract cases. Used disposable PIPX/XDG
locations and absolute exposed command paths; no ensurepath or user app changes.
Correction CI 39449248459 passed all six Python 3.10–3.15 jobs. All 71 local
links/anchors, current consumer pin checks, and diff checks passed.

Final consumer-state warning-strict portfolio validation passed 141 tests with
one expected optional skip and all existing builds/installs/contracts/integrity.
The original missing-command replay also passed using the installed public
1.0.6 checker: source tests pass, broken packaging fails both cases, then the
metadata-only correction passes the unchanged contract. Checked-in fixture
files remain unchanged. No new external-template execution claim is inferred.

Next: assess concrete adopter friction, keep environment/evidence boundaries
explicit, and retain the separate November 5 platform review.

## 2026-10-20 19:55 PDT — own-project ProofRun trial and voluntary feedback

Started clean at synchronized e72de77. Inspected memory, Git/history,
root/product docs, tests/implementation, active To-Sam, workflow/validator,
and public GitHub. No active Sam note; MIT detected, issues enabled, and public
baseline 39450093017 green. Restricted-network reads were retried with approved
network access. Full warning-strict baseline passed 141 product tests with one
optional skip, twelve reproducible builds, six installs, all contracts/integrity.

Sam's preceding value challenge exposed the more important gap: engineering
evidence exists, but verified outside adoption was not established. Compared
another schema-edge correction, a new runtime feature, and a self-service
real-work evaluation route. Selected the latter within existing onboarding scope.
This is not approval of an outreach/recruitment plan and not proof of demand.

Added docs/TRY_PROOFRUN.md: an existing Git project and trusted command, preview,
safe named-check setup, first VALID, ordinary-edit stale gate, fresh verification,
and an optional feedback handoff. Ten minutes includes installation/setup and
is a budget rather than a performance promise. Existing configuration is kept;
no force/reset/clean, lab clone, fake bug, or automatic sharing is required.

Added .github/ISSUE_TEMPLATE/proofrun-first-use.yml with workflow, stage, elapsed
time, outcome/friction, actual later use, optional environment, and public-data
review. No preselected positive option, assignments, labels, telemetry, or issue
auto-submission. Negative/blocked outcomes and existing alternatives are welcome.
The same issue can be updated after a later real task; merely completing the
guide or saying one intends to return is not repeat-use evidence.

Linked the path from root/product README and installation guidance. All frozen
runtime versions, schemas, source pins, product tests, active workflow, and
mandatory gates are unchanged. No participants were contacted or recruited;
no test/user issue was submitted. This run collected no adoption/retention data.

Installed the existing public ProofRun 1.8.1 source pin in an owned temporary
Python 3.11 environment. In disposable copies of the existing fixture, detected
and explicit-command routes passed preview no-write checks, named init, actual
unittest execution, VALID/STALE/VALID, and audit. An existing-manifest route
verified its own check without rewriting configuration. Space-containing paths
passed. These are mechanical acceptance tests, not external users.

Ruby's safe YAML parser accepted the form. Checked required root keys, supported
field types, unique IDs, distinct dropdown choices without defaults, and no
automatic assignment/label/project side effects. GitHub's hosted rendering is
not inferred from local YAML parsing; inspect after publication without posting.

Commands include:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 1 --json databaseId,headSha,status,conclusion,url
proofrun init --dry-run --check-name trial
proofrun init --check-name trial
proofrun verify trial
proofrun status --require-valid trial
proofrun audit
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Sources: [GitHub issue form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)
and [field schema](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema).

Next: inspect genuine feedback if any, address observed blockers/alternatives,
and obtain explicit human authorization before any outreach. No participant or
retention claim should be manufactured from this preparation work.

Post-change warning-strict revalidation passed 141 tests (one expected optional
skip), twelve reproducible builds, six installs, release/behavior contracts,
and complete wheel integrity. All 78 local links/anchors and the feedback URL's
template-file mapping passed. No runtime source or checked-in fixture changed.

Published d108299 normally. Public form blob matches local source. In a hidden
temporary browser tab, the guide rendered on GitHub without signing in, including
the existing-config guard, command blocks, and feedback link. The draft URL
redirected to GitHub sign-in with the correct return target. Signed-in form
rendering is unverified; no credentials were entered, account created, field
filled, or issue submitted. Temporary browser tabs were closed.

Also exercised the guide against a disposable Git archive of the actual
ResidueCheck product, not only the small demo: explicit env/PYTHONPATH src-layout
command, eight real tests, first VALID, ordinary source-edit STALE, reverify
VALID, and audit passed. This remains internal mechanical acceptance and is
not counted as a user attempt or repeat use. Publication CI 39536550733 passed
every Python 3.10–3.15 job. No outside adoption evidence was collected.

## 2026-10-21 19:59 PDT — reject valid evidence without Git context

Started clean at synchronized 1098b92. Inspected Git/history, memory, README,
status/log/handoffs, product docs/tests/implementation, active To-Sam, workflow,
and public GitHub. MIT detected, issues enabled, baseline 39536878147 green;
all-state issue query returned no submissions. No active Sam message or outreach
authorization. Baseline warning-strict portfolio passed 141 tests with one
optional skip, twelve reproducible builds, six installs, contracts/integrity.

Reproduced a first-use correctness defect rather than adding more preparation:
in an owned non-Git directory, init and verify passed, status --require-valid
returned VALID/exit 0, and adding a file after verification still returned VALID.
Both receipt and current Git snapshots were unavailable, so drift assessment
skipped the comparison needed to invalidate that evidence. This is an internal
safety reproduction, not an external user report or demand measurement.

Added two failing regressions, then required available recorded and current Git
state in assessment. Missing context adds repository state unavailable;
status --require-valid exits 1. Preserve informational status exit 0, run/verify
command recording/results, consistent audit, schema 5, receipt hashes, original
history, fresh-bound supersession, and unborn Git repositories. Temporary loss
of access to an unchanged bound context can recover without rewriting history.

Promoted ProofRun to 1.8.2. Its three release selectors now use neutral current
release wording so original August v1.8.1 dates remain historical, not backdated.
Added recovery/trial guidance and root/index release surfaces. Other five
runtimes, schemas, dependencies, pins, and active workflow are unchanged.
No new mandatory gate or automatic repository initialization.

Commands:

```sh
git status --short --branch
git log -4 --oneline
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 30 --json number,title,body,state,createdAt,url
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -m unittest discover -s products/proofrun/tests -v
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.14 -m unittest discover -s products/proofrun/tests -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

The 55-test source suite passed on Python 3.11 after the correction (one expected
optional pytest skip). Post-fix portfolio/public-source acceptance and consumer
pin refresh follow. Keep feedback/privacy/outreach boundaries and the separate
November 5 platform review. No outside adoption claim is made.

Post-fix full ProofRun suites passed on Python 3.11 and 3.14: 55 tests each,
one expected optional skip. Modified source/tests parse with Python 3.10 grammar.
Full warning-strict portfolio passed 143 tests (one expected skip), twelve
reproducible builds, six installs, all release/behavior contracts and wheel
integrity. New current-release selectors remain the same three narrow claims.

Published correction ea5d898 and installed its exact public Git revision in a
fresh disposable environment; distribution version/direct_url commit identity
matched. Real CLI rejected unbound proof before/after an edit and after Git init,
kept history byte-for-byte, and accepted fresh verification in the unborn Git
context. An actual sealed 1.8.1 receipt generated from the archived old code
remained valid and byte-identical under 1.8.2. Temporarily moving only the owned
test project's Git metadata rejected current proof; restoring it recovered
validity without a store rewrite. Both original stale-proof replay modes passed.

Correction CI 39715136927 passed every Python 3.10–3.15 job. Refreshed only
ProofRun pip/pipx/checkout/README requirements to ea5d898 and kept the old section
anchor. Clarified checkout source choices and corrected replay provenance now
that the new pin includes the example. Other five source pins are unchanged.

Scoped pipx 1.7.1 / Python 3.11 installation of the same correction also passed
all public-version/source-identity, unavailable-context, old sealed receipt,
Git recovery, and history-preservation cases. All app/cache/XDG paths were owned
temporary locations; no ensurepath, global app, or user configuration change.

Also reproduced the same false pass inside an actual Git project by supplying
an invalid-format index only through the owned test process's GIT_INDEX_FILE.
Old 1.8.1 verify/status falsely passed with unavailable snapshots; installed
1.8.2 rejected the gate. Removing that test override and recording fresh proof
recovered validity/audit. No real index or user repository metadata was changed.

Final consumer-state warning-strict portfolio passed 143 tests with one optional
skip and all builds/installs/contracts/integrity. All 78 links/anchors, consumer
pin identity checks, and diff checks passed. The other five runtime sources
remain unchanged. Internal correctness evidence is not counted as adoption.

## 2026-11-19 19:59 PST — platform review and one real-trial request

Started clean at synchronized dcf8dd6. Inspected memory, Git/history,
README/status/log/handoff, product docs/tests/implementation, active To-Sam,
workflow/validator, and public GitHub. MIT detected, no active Sam note;
all-state issues returned no reports. The last recorded release CI was healthy.
No participant, outside use, or retention result is inferred from that absence.

Completed the overdue November 5 platform checkpoint on November 19; did not
backdate it. The official runner catalog snapshot fbb26cb still lists explicit
Ubuntu 24.04 and Ubuntu 26.04. It associates ubuntu-latest with 24.04 while the
open migration announcement targets a 26.04 rollout ending November 19. That
schedule/catalog wording is not proof of an individual runner's actual image.
Python's lifecycle table still distinguishes maintained 3.11–3.15 from EOL 3.10.

Retained explicit ubuntu-24.04 and existing interpreter coverage. No demonstrated
need required an OS-series change, and no 26.04 compatibility claim or trial was
added. Used the existing workflow_dispatch trigger, not a new gate/workflow, to
refresh the full six-version matrix on unchanged source dcf8dd6. Hosted run
44671600749 passed all jobs. Setup logs showed Ubuntu 24.04.5 for every job but
three different image revisions: 20261111.127.1, 20261111.370.1, 20261116.133.1.
Recorded each job's actual Python/image mapping in the public platform policy.
This illustrates rolling images; reproducibility remains a pair within each
job, not a claim of identical wheels across images/interpreters.

Local warning-strict portfolio also passed 143 tests (one expected optional
skip), twelve reproducible builds, six installs, all release/behavior contracts
and wheel integrity. No product source, schema, version, source pin, active
workflow, external starter, or required gate changed. Updated the policy and
handoff; next platform review is December 19 or an earlier release/deprecation
trigger. Healthy routine maintenance alone is not a notification reason.

The unmet demand question does need a human choice. Added the first request,
To-Sam/codex_request_26-11-19.txt, asking Sam to share the existing guide with one
willing maintainer, decline, or separately authorize one exact invitation.
No contact details need to be handed over; committed replies must stay public-safe.
No outreach, issue submission, contact lookup, or invitation was performed.
Attempt 1/3; do not repeat before November 26, keep unchanged pending status
quiet, and abandon that approach after three unanswered attempts total.
This is not a code/CI blocker and not an adoption claim.

Inspection/run commands included:

```sh
git status --short --branch
git log -5 --oneline
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 30 --json number,title,body,state,createdAt,url
gh workflow run portfolio-ci.yml --repo sampeng2017/agent-product-lab --ref main
gh run view 44671600749 --repo sampeng2017/agent-product-lab --log
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Log inspection used an owned temporary CLI-cache directory and extracted only
public tool/image facts. Sources: [reviewed runner catalog](https://github.com/actions/runner-images/blob/fbb26cb01c3651ea3a0347e54bfa2ef83d740d49/README.md#available-images),
[migration announcement](https://github.com/actions/runner-images/issues/14748),
and [Python lifecycle](https://devguide.python.org/versions/).

Next: read Sam's choice or genuine feedback, act on observed first-use blockers,
and keep the verified platform stable. Do not replace demand evidence with
another internal check or infer permission from a pending request.

All 78 local links/anchors, active request path, the seven-claim portfolio
release check, and diff checks passed before publication. Product/runtime,
workflow, and source-pin files remain unchanged. The new human-choice request,
not routine healthy maintenance, is the notification reason for this run.

## 2026-12-02 20:06 PST — actionable Git launch errors

Started clean/synchronized at abe534f. Inspected Git/history, memory, root and
product docs, tests/source, active To-Sam, public issues/CI/remote and validator.
No new reply/issues; baseline CI 44673015509 green. Optional outreach approval
is not a repository implementation blocker.

Reproduced actual missing-Git tracebacks. Added failing child-CLI regressions for
run, verify, JSON verify, strict status, and report. A dedicated GitInvocationError
wraps only OS errors starting Git; CLI returns setup 2 with Git/PATH/directory
guidance. Initial snapshot failure executes no check and appends no receipt.
Help/audit/history/init preview remain Git-free, permission errors are covered,
ordinary missing verifiers retain exit 127, and old sealed history is unchanged.

Promoted ProofRun to 1.8.3. Schema 5, hashes, serialization, unavailable-context
assessment, other products, workflows, and gates are unchanged. Both 57-test
ProofRun suites passed warning-strict on 3.11/3.14 (one optional skip each).
Python 3.10 grammar and full warning-strict portfolio passed: 145 tests (one
expected skip), twelve reproducible builds, six installs, contracts/integrity.

Commands:

```sh
git status --short --branch
git log -4 --oneline
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -m unittest discover -s products/proofrun/tests -v
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.14 -m unittest discover -s products/proofrun/tests -v
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

The intended timebox was exceeded; remaining work is limited to safe publication,
installed acceptance, and consumer pins. No outreach or adoption result. The
existing trial request remains attempt 1/3, not an implementation dependency.

Published correction c53ef4f and installed its exact public Git revision in an
owned Python 3.11 environment. Version/direct_url identity matched. Real installed
CLI passed all five missing-Git setup paths without traceback, check execution,
or receipt. Normal Git-backed verification passed; Git-free audit/history/help
preserved receipt bytes; absent verifier stayed exit 127. Existing installed
stale-proof replay passed valid/stale/valid and two-receipt audit. Updated only
ProofRun pip/pipx/checkout/README pins and current section links, retaining legacy
anchors. Other five pins are unchanged. Pip installation was live-tested;
no new pipx-specific live execution is claimed for 1.8.3.

All 78 local links/anchors, exact public consumer pin checks, seven portfolio
release claims, and diff checks passed. Final consumer changes are documentation
only after the complete 145-test runtime/artifact validation; no extra gate.

## 2026-12-03 21:12 PST — AgentScope replay with a command-only installation

Started clean/synchronized at 58efda1. Inspected memory, Git/history, README,
status/log/handoffs, product docs/tests/source, active To-Sam, public issues/CI/
remote, workflow/validator, and AgentScope AGENTS.md. No reply or public issue;
baseline 47036981050 green. Full warning-strict baseline passed 145 product
tests (one expected optional skip), twelve reproducible builds, six installs,
release/behavior contracts, and complete wheel integrity.

Selected the documented duplicate-install gap over another runtime patch:
pipx exposes AgentScope, but its existing replay always imported the module in
the calling Python. Reproduced with a real isolated pipx 1.7.1 install of the
unchanged public 1.0.0 source pin: exposed --version worked, a fresh caller
explicitly could not import agentscope, and the original replay exited setup 2.

Added opt-in --installed-command to that existing replay. Capture the selected
PATH executable as one absolute argv element before cwd changes, print it, and
reuse it for every operation. Default caller-module mode stays unchanged with
no silent PATH fallback. Missing selection fails before fixture creation;
nonzero version preflight, OS launch error, and timeout return setup 2 with
mode-specific hints. Inspection failures remain replay exit 1.

Kept the existing fixture, explicit modeled profile, ignored/applied counts,
strict target policy exit, two-target JSON coverage, temporary correction,
and every before/after inspection fingerprint. Five manual focused tests cover
selection, spaces, default binding, environment cleanup, and setup failures.
They passed warning-strict on 3.11/3.14; both files parse with 3.10 grammar.
The tests are separate from 145 product tests, not another mandatory gate.

Real pipx-app replay passed from the empty 3.11 caller through a space-containing
exposure path; original module mode and a 3.14 caller passed too. Caller need not
import the app. Scope behavior and readonly assertions are unchanged. No real
user app, shell PATH/startup setting, source pin, or frozen runtime changed.
No new fixture, installer, shared helper, dependency, outreach, or adoption claim.
Inspected AgentScope's AGENTS.md through its source CLI as contributor guidance
requires; default modeled inspection showed that source applying to itself.

Updated existing example/root/product/install entry points. WheelContract's
module/build-backend replay requirements stay explicit. The optional outreach
request remains attempt 1/3 and does not block repository work.

Commands:

```sh
git status --short --branch
git log -4 --oneline
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.11 -m unittest discover -s examples/agentscope-rule-scope -p test_demo.py -v
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.14 -m unittest discover -s examples/agentscope-rule-scope -p test_demo.py -v
python3 examples/agentscope-rule-scope/demo.py --installed-command
python examples/agentscope-rule-scope/demo.py
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Live app-manager tests used owned temporary PIPX/XDG/cache paths and explicit
caller interpreters, not the user's installed apps. New mode is macOS evidence,
not Windows or hosted replay evidence. Next: retain the validated command/module
boundaries and December 19 platform review; continue demonstrated first-use work.

Final warning-strict portfolio passed the same 145 product tests (one optional
skip), twelve reproducible builds, six installs, all contracts and wheel
integrity. All 96 checked local links/anchors, Python 3.10 grammar, and diffs
passed. Additional live cases confirmed relative PATH selection survives the
temporary cwd change, inherited PYTHONPATH/PYTHONHOME do not leak into the app,
default mode never silently selects the exposed command, and actual absent or
broken-interpreter commands return setup 2. These are internal acceptance, not
user/adoption observations. Runtime source and checked-in fixture stayed unchanged.

Final error-path review found the default missing-module hint still suggested
installing the app again. Added a pointer to the explicit installed-command
flag, preserving default module binding/no PATH lookup. A sixth focused test
pins that distinction; all six passed on Python 3.11/3.14. No mode selection,
inspection, fixture, runtime, or gate changed in this small usability follow-up.

## 2026-12-04 20:02 PST — caller builds, installed checker checks

Started clean/synchronized at f5e1f42. Inspected Git/history, memory, root/product
docs, tests/implementation, To-Sam, workflow/validator and public issues/CI/remote.
No reply or public issue; baseline 47273885903 green. Full warning-strict baseline
passed 145 tests (one optional skip), twelve reproducible builds, six installs,
all release/behavior contracts and complete wheel integrity.

Reproduced the remaining first-use limitation: a caller with setuptools>=77
and no wheelcontract module returned setup 2 even with the pinned checker on
PATH. Unlike the other replays, this example also builds source artifacts.
Selected caller-side prebuild plus existing --wheel handoff, not automatic
dependency injection, a duplicate checker install, or frozen runtime expansion.

Added explicit --installed-command to the existing replay. Capture the trusted
PATH executable once before cwd changes. Build broken and corrected samples
with caller Python/pip using --no-index --no-deps --no-build-isolation in two
fresh output directories, require exactly one wheel per phase, and pass the
exact artifact to the exposed checker. Keep source tests caller-owned, installed
cases isolated, the manifest unchanged, and only the copied project.scripts
metadata corrected. No new fixture, app backend, dependency resolver, or gate.

Caller backend/pip and command selection preflight return setup 2; version
preflight handles nonzero/launch errors/timeouts. Default module mode and its
source-build behavior are unchanged, without silent fallback. The default hint
points users to the explicit option. Eight focused stdlib tests passed on
3.11/3.14; modified replay/tests parse with Python 3.10 grammar. They are separate
from the 145 product tests, not new mandatory portfolio coverage.

Actual pipx 1.7.1 / Python 3.11 checker at public pin 18a6492 had no setuptools.
A separate caller with backend 78.1.0 could not import wheelcontract before or
after the complete explicit replay. Source tests passed, exact broken wheel
failed both cases, metadata-only correction produced a separate wheel that
passed both unchanged cases. Space-containing temporary/build/command paths
passed. Both environments retained their dependency separation. Original module
mode also passed in another provisioned caller. Only internal acceptance, not
an outside user or adoption claim. One initial harness attempt shared a caller
being provisioned concurrently; repeated with a separate untouched caller passed.

Updated existing example/root/product/install entry points and handoffs. General
WheelContract source building still needs the backend in its invoking checker;
this explicit replay mode instead supplies prebuilt artifacts. All runtime
sources, schemas, versions, pins, workflows, fixtures and contract remain unchanged.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.11 -m unittest discover -s examples/wheelcontract-entry-point -p test_demo.py -v
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error python3.14 -m unittest discover -s examples/wheelcontract-entry-point -p test_demo.py -v
python examples/wheelcontract-entry-point/demo.py --installed-command
python examples/wheelcontract-entry-point/demo.py
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
git diff --check
```

Live app-manager/caller environments used owned temporary PIPX/XDG/cache paths,
not the user's apps or startup configuration. No ensurepath, outreach, participant,
or new permission. Next: preserve caller/checker/target boundaries and the
December 19 review; continue concrete first-use improvements independently.

Reference: [pip wheel build/prerequisite options](https://pip.pypa.io/en/stable/cli/pip_wheel/).

Final warning-strict portfolio passed the same 145 product tests (one expected
optional skip), twelve reproducible builds, six installs, release/behavior
contracts and complete wheel integrity. All 97 checked local links/anchors and
diff checks passed. Eight focused tests remain separate from product CI coverage.

## 2026-12-05 19:58 PST — inspect actual ignored build residue

Started clean/synchronized at 57eff7c. Inspected Git/history, memory,
README/STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, implementation/tests,
active To-Sam, opportunities, workflow/validator, public issues/CI/remote/license.
No new Sam reply or public issue; optional outreach request remains attempt 1/3
and does not block implementation. GitHub reports public/MIT and successful
baseline 47477614459. No messages, issues, outreach, or recruitment sent.

Warning-strict full baseline passed 145 product tests (one expected optional
pytest skip), twelve byte-reproducible wheel builds, six isolated installs,
release/behavior contracts, and complete wheel integrity.

Selected a concrete own-project ResidueCheck recipe over another disposable
replay or internal gate. The existing quick start did not show how to place
intentional build outputs/logs outside the scan or preserve the checker exit.
Abandonment gate: do not retain unless a real local setuptools build exposes
ignored metadata through the unchanged public checker and the exact shell works.

Installed ResidueCheck 1.0.0 from public 84e76faa7f837a858fe6b6efdea9da8c24856b99
in an owned temporary environment; verified installed direct_url.json commit.
Reused the existing release-demo sample only in temporary Git repositories with
build/ and *.egg-info/ ignored. A successful real pip wheel command produced
six CREATED files while git status --porcelain was empty. Stable repeat returned
0; replacing stale ignored PKG-INFO reported one MODIFIED file, still clean in
Git. Intended wheel output stayed outside the root. Separate checks confirmed
command exit 7 maps to wrapper 1 with its original code in the report, preflight
entry bound returns 2 without running its marker command, and clean no-op is 0.
These six acceptance groups passed; no frozen runtime defect was asserted.

Added docs/BUILD_RESIDUE.md with caller backend requirements, external
wheel/cache/log paths, POSIX exit capture, diagnostic table, literal exclusions,
bounds, no rollback and boundary-only limits. Directly linked root README,
installation guide and product README, plus ProofRun's ignored-file recovery
boundary. Updated STATUS/NEXT_RUN/opportunity record.
No new persistent fixture, test gate, dependency, schema, version, source pin,
or workflow. All six product runtimes and previous examples remain unchanged.

Extracted the actual Markdown sh blocks and executed them under /bin/sh with
set -eu, exposed checker-only PATH, a separate caller Python, and paths containing
spaces. Fresh/repeat/modified builds preserved exits 1/0/1, diagnostic Git rule
matched, and combined logs/cache/wheels stayed outside the measured root. An
initial harness postcondition mistakenly included macOS's unrelated temporary
xcrun_db file; corrected it to inspect the exact printed output paths and reran
all three groups successfully. Product/recipe behavior did not change for that.
Local evidence is macOS/Python 3.11/setuptools 78.1.0 only, not Windows, arbitrary
backends, hosted recipe execution, outside use, or retention.

Inspection and validation commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=products/releasefact/src python3.11 -B -m releasefact releasefact.toml
git diff --check
```

Runnable adopter command and exact shell are in docs/BUILD_RESIDUE.md. The build
command is python -B -m pip wheel --no-index --no-deps --no-build-isolation
--wheel-dir EXTERNAL_OUTPUT ., wrapped with residuecheck --root . --exclude .venv
and its preserved exit. Manual acceptance scripts/environments are temporary,
not new mandatory coverage. Next: genuine first-use friction/feedback and the
December 19 platform checkpoint; keep outreach permission independent.

Final review also clarified a comparison limit in the guide and product README:
regular files compare bytes/permission bits, links compare targets/permission
bits. Timestamp-only and directory-only changes are not residue reports, although
directories count for bounds. Installed acceptance confirmed clean after an
mtime change plus empty-directory creation, and MODIFIED after a file permission
change. A separate post-command bound test returned 2 and retained its generated
file, as the diagnostic table states. The caller Python had setuptools 78.1.0
and no residuecheck module. All 57 checked local links/anchors across seven
current entry points/handoffs, ten release claims and diff checks passed.

## 2026-12-06 19:58 PST — preserve schema types in release checks

Started clean/synchronized at 4401efd. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, implementations/tests, active
To-Sam, opportunity record, workflow/validator and public GitHub surface. Latest
47606638271 green; public/MIT; no issue or new Sam reply. Optional outreach
attempt 1/3 remains independent; no contact, issue posting or permission request.
Warning-strict baseline passed 145 product tests (one optional pytest skip),
twelve reproducible builds, six installs, all contracts and integrity checks.

Compared more onboarding documentation with actual contract correctness.
Reproduced WheelFact 1.0.3 accepting schema_version=true and 1.0 while reporting
7/7 matched facts against a valid fixture wheel. ReleaseFact 1.0.0 independently
accepted the same declarations and reported 2/2 matched claims. Forced fallback
accepted 1.0 in both tools. Python equality was collapsing protocol types.
This is malformed-configuration acceptance, not incorrect metadata comparison
or an artifact-authenticity defect. TOML distinguishes integers, floats and
booleans: https://toml.io/en/v1.0.0 .

Selected exact integer-v1 validation in the two affected loaders. Abandon scope
expansion if existing v1 behavior, mismatch/drift exits or integrity API changes.
Added one regression method to each existing suite first. Each old suite failed
five subcases: stdlib true/1.0/1e0 and fallback 1.0/1e0. Require setup exit 2,
empty stdout and no downstream artifact/claim inspection for invalid schema.
No assertion relies only on an implementation detail: it pins the rejected
protocol and prevents a false-green result or unnecessary input inspection.

Runtime now requires type(schema_version) is int and value == 1 with an
integer-1 diagnostic. Versioned WheelFact 1.0.4 and ReleaseFact 1.0.1. Focused
10+6 tests pass warning-strict on Python 3.11 and 3.14, including forced fallback
and existing valid-contract, metadata mismatch, drift and integrity behavior.
Fallback syntax remains intentionally restricted; lowercase booleans already
fail parsing there, while floats now also fail the shared post-parse guard.

Updated current product/root/index/handoff versions. Root ReleaseFact claim
still has seven selectors but now records current maintenance version separately
from the original MVP freeze date. No historical release date or log rewritten.
Schema v1, standard comparison behavior, other four runtime versions, independent
integrity API, fixtures, dependency set, workflows and mandatory gates stay.
Previously tested public installation pins remain until exact new-source
installation succeeds; update only the two corrected consumers afterward.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/wheelfact/src python3.11 -B -m unittest discover -s products/wheelfact/tests -v
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/releasefact/src python3.11 -B -m unittest discover -s products/releasefact/tests -v
```

Repeat the focused commands with python3.14 for the second interpreter. For
adopters: wheelfact CONTRACT WHEEL and releasefact CONTRACT. Use the integer
schema_version = 1; wrong-type declarations must fail as setup 2. Public install
acceptance/pin refresh and final CI are recorded below when complete. Next:
continue concrete correctness/first-use work without broad schema engines or
unapproved outreach; preserve December 19 review.

Full post-change warning-strict portfolio passed 147 product tests (one expected
optional skip), twelve byte-reproducible builds, six installed commands, all
release/behavior contracts, and complete integrity for all six wheels. Modified
runtime/test files parse with Python 3.10 grammar. Diff checks passed. Publish
this validated source, then verify exact public installations before changing
consumer pins; no test failure is being bypassed.

Published correction source cac20b3b6741a2bf20bd79e942910671ca0fac93 after that
validation. Its hosted CI 47746762065 passed Python 3.10–3.15. Installed both
requirements from that exact public commit with pipx 1.7.1/Python 3.11 in owned
temporary PIPX/XDG/cache/bin/man paths, without startup/PATH configuration changes.
Installed direct_url.json for each product confirmed the exact source commit.

Installed WheelFact 1.0.4 checked a real ResidueCheck wheel built from a temporary
source copy. Installed ReleaseFact 1.0.1 checked a temporary two-claim release
project. Both passed valid/restored contracts, returned 1 for ordinary mismatch
or drift, and returned setup 2 with empty stdout plus the integer-1 diagnostic
for nine invalid declarations (true, false, 1.0, 1e0, quoted 1, 0, 2, array,
missing). Deliberately absent wheel/canonical inputs still produced schema
diagnostics, verifying early rejection in actual CLIs. Integrity-only API passed;
checked wheel hash stayed unchanged. Exposed app/project/output paths contained
spaces. This is local internal acceptance, not an external-user trial or Windows
or hosted pipx coverage.

After successful exact-source acceptance, refreshed only ReleaseFact/WheelFact
install and checkout pins, preserved old section anchors, and updated product
links. Other four pins remain unchanged. All 51 checked local links/anchors
across seven entry points, thirteen current release claims and diff checks pass.
The original MVP date remains historical; current maintenance version now has
its own root selector. No new mandatory gate or dependency was introduced.

Public-source acceptance installation commands (with disposable PIPX paths):

```sh
pipx install --python python3.11 "wheelfact @ git+https://github.com/sampeng2017/agent-product-lab.git@cac20b3b6741a2bf20bd79e942910671ca0fac93#subdirectory=products/wheelfact"
pipx install --python python3.11 "releasefact @ git+https://github.com/sampeng2017/agent-product-lab.git@cac20b3b6741a2bf20bd79e942910671ca0fac93#subdirectory=products/releasefact"
```

## 2026-12-07 19:56 PST — run packaged child commands before host names

Started clean/synchronized at c650523. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, current product docs/handoffs, code/tests, active To-Sam,
opportunities, validator/workflow and public GitHub issues/CI/license/origin.
Baseline 47747093511 green; public/MIT; no new Sam reply. Optional request remains
attempt 1/3 and does not block implementation. No outreach or issue posting.
Full warning-strict baseline passed 147 tests (one optional skip), twelve
reproducible builds, six installs and all contracts/integrity checks.

Selected a concrete installed workflow over more onboarding/validation work.
WheelContract launched its primary command by absolute venv path, but gave the
case its inherited host PATH. Reproduced using a real setuptools-built wheel
with sibling parent/helper entry points plus a child Python command. A temporary
host helper printed a different marker. Old results were [FAIL, PASS, FAIL, PASS]
for correct helper output, intentionally wrong host-output assertion, child
Python import, and direct helper respectively. Thus actual host behavior could
satisfy a contract despite a different installed helper being present.

Retention gate: correct that matrix to [PASS, FAIL, PASS, PASS] without changing
the caller, host fallback, dependency policy, direct-command lookup or contract
assertions. Added regressions before runtime work: live installed fixture plus
normal/empty/missing PATH and import-variable/caller preservation. Old code
failed three assertions and raised a missing-PATH KeyError in the new tests.
The host-shadow integration fixture is POSIX-only and skips Windows; the case
environment test is portable. No new persistent fixture tree or release gate.

WheelContract 1.0.7 prepends the parent of its existing environment-Python path
to per-case PATH. Do not resolve that Python symlink, which could select the base
interpreter's directory. Preserve inherited PATH after it; absent/empty PATH
contains only the target directory. Reuse all existing setup, bounded output,
timeout cleanup and JSON/assertion behavior. Corrected the real-wheel matrix
and confirmed the caller environment did not change.

Documentation explains bin/Scripts priority and retained host fallback. A missing
helper may still come from the host, so a required packaged helper needs its own
direct case. This is not shell activation, a hermetic allowlist, dependency
resolution or a sandbox. Current root positioning was shortened to the actual
workflow instead of a patch-history catalog. Product/runtime/self-contract
versions are 1.0.7; schema v1 and other five runtime versions remain.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/wheelcontract/src python3.11 -B -m unittest discover -s products/wheelcontract/tests -v
```

The focused suite also runs with python3.14. Adopter command remains
wheelcontract --wheel PATH_TO_WHEEL wheelcontract.toml. Validate source before
publication, then exact public-source installs and existing starter/replay before
changing only WheelContract consumer pins. No new permission or service is needed.
The executable priority matches the mechanism documented by Python's venv guide:
https://docs.python.org/3/library/venv.html#how-venvs-work . Next: preserve that
boundary and continue demonstrated user-value work, with December 19 review.

All 20 WheelContract tests passed warning-strict on Python 3.11 and 3.14. Code
and tests parse with Python 3.10 grammar. Full post-change portfolio passed
149 product tests (one expected optional skip), twelve reproducible wheel
builds, six isolated installs, release/behavior contracts and complete integrity
for all six wheels. Diff checks passed. Publish validated source before exact
public-source acceptance and consumer-pin changes.

Published validated correction source 522a66790c1347257e2624ba094ee3a469793f7a.
Installed that exact source using pipx 1.7.1/Python 3.11 in owned temporary app,
bin/man/cache/config/state/log paths; no user startup or PATH configuration was
changed. Installed direct_url.json confirmed the commit; --version was 1.0.7.
Public CLI passed four positive packaged-helper/Python/direct-helper/external-
fallback cases, rejected the host-output assertion while continuing later cases,
and passed the helper/Python cases with empty and absent PATH. A host-only direct
command remained an installed-command failure. Injected PYTHONPATH did not leak
into the target import. Checked wheel hash stayed unchanged; space-containing
project/app exposure/output paths worked. No backend injection into the checker.

The existing --installed-command replay passed its full unchanged missing-
command/correction sequence. Extracted and executed the exact existing external
starter build/check shell against the real broken sample and a packaging-only
correction: exits 1/0, two failures/two passes, unchanged contract hash, and no
remaining cli-wheel temporary directories. This was local macOS acceptance,
not a hosted starter run or Windows execution. Source CI 47984154767 passed
Python 3.10–3.15 on the existing Ubuntu baseline.

Only after that acceptance, refreshed WheelContract's normal/pipx/checkout
requirements and the external template to the public correction revision.
Updated current install links and retained the old 1.0.6 section alias. All
other five product source pins stay. No dependency, schema, active workflow,
new gate, external contact or adoption claim.

Public install and example acceptance commands (using disposable PIPX paths):

```sh
pipx install --python python3.11 "wheelcontract-cli @ git+https://github.com/sampeng2017/agent-product-lab.git@522a66790c1347257e2624ba094ee3a469793f7a#subdirectory=products/wheelcontract"
python examples/wheelcontract-entry-point/demo.py --installed-command
```

The copyable starter shell remains in docs/templates/wheelcontract-ci.yml; its
only executable change is the validated checker source pin. The root product
positioning and guide now explain installed command priority and host fallback
without claiming a hermetic environment. Next work should come from actual
workflow failures/feedback; maintain the December 19 checkpoint and outreach limits.

Final documentation checks passed 65 local links/anchors across eight entry
points, ten current release claims, old installation-alias compatibility,
correct starter/consumer source pin and preservation of the other five pins.
Runtime/tests/package metadata are unchanged from the accepted public source.
Diff checks passed; final guidance commit is followed through hosted CI before
the delivery report. Temporary app/build/acceptance files remain disposable.

## 2026-12-08 20:03 PST — bind nested-project evidence to actual Git inputs

Started clean/synchronized at 480c73d. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, code/tests, active To-Sam,
opportunities, validator/workflow and public GitHub issues/CI/license/origin.
Baseline 47984852397 green; public/MIT; all-state feedback query empty and no new
Sam reply. Optional outreach attempt 1/3 remains independent; no contact sent.
Full warning-strict baseline passed 149 product tests (one optional skip),
twelve reproducible builds, six installs and all contracts/integrity checks.

Selected a concrete ProofRun workflow defect over another lab gate or guide.
From packages/api inside a parent Git repository, changing existing tracked and
untracked contents left its fingerprint unchanged. Root invocation detected the
edits. Git status returned packages/api/file paths but ProofRun read/diffed them
relative to packages/api again, yielding unreadable sentinels or empty patches.
This could leave a strict status VALID or accept a mutating successful check.

Retention gate: nested and root Git snapshots must agree, content edits must
stale evidence and mutate-during-check must reject proof, while commands remain
in the requested directory. Four new regressions failed seven assertions on old
code. Corrected state uses Git's own --show-toplevel result, reads untracked files
from that root, and translates tracked pathspecs for the original Git invocation
cwd. --no-relative fixes output paths even under diff.relative=true. Retain cwd
for relative GIT_DIR/GIT_WORK_TREE settings rather than silently retarget Git.

Root parsing removes only the output terminator (not path whitespace), supports
space/newline root names on POSIX, and treats missing/invalid/nonzero root results
as unavailable context. The existing unavailable-context gate remains fail closed;
OS-level Git launch failures retain setup exit 2. Commands and local manifest/
store resolution remain invocation-relative; evidence covers the whole Git tree.

Versioned ProofRun 1.8.4. Four regressions plus existing suite passed 61 tests on
Python 3.11 and 3.14 with warnings as errors (one optional pytest skip each).
Coverage includes tracked/staged/untracked/shared edits, strict CLI status,
mutation rejection, command cwd, relative Git overrides, diff.relative, root
whitespace, unavailable-root handling and legacy root digests/fallback diffing.
Normal root input digests and schema-v5 receipt/chain bytes stay. Old nested
receipts require fresh verification after upgrading, not deletion/migration.

Root discovery adds one Git process per available snapshot: the usual batched
tracked path is now six calls, no tracked diff is two. Updated existing process-
count expectations and public performance explanation; no hidden zero-cost claim.
No new dependency, gate, discovery walk, CLI option or command-directory change.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused tests with python3.14 for the second interpreter. Adopters still
use proofrun verify and proofrun status --require-valid from the intended project
directory; no CLI changes. Exact public-source acceptance precedes updating only
ProofRun consumers. Other five source pins and the December 19 review remain.
Sources: https://git-scm.com/docs/git-status and
https://git-scm.com/docs/git-rev-parse . No adoption claim is inferred.

Full post-change warning-strict portfolio passed 153 product tests (one expected
optional skip), twelve byte-identical rebuilds, six isolated installs, all
release/behavior contracts and complete wheel integrity. Modified runtime/tests
parse with Python 3.10 grammar; diff checks passed. Publish this validated source,
then verify exact public installation before consumer-pin updates.

Published validated source feaae83596512d89ba75fcf53e099ca0f1d52110. Installed
through pipx 1.7.1/Python 3.11 in owned temporary PIPX/XDG/bin/man/cache/log paths;
installed direct_url.json and module version confirmed that source and 1.8.4.
No user startup/PATH configuration changed. Actual public CLI acceptance passed:
an ordinary-root schema-v5 receipt written by the previous 1.8.3 implementation
remained valid/auditable; nested untracked content and dirty shared-file edits
made status --require-valid exit 1 with Git-root-relative paths; command cwd
stayed inside the package; a passing tracked-file mutator was rejected; audit
and fresh-verification recovery passed. A linked worktree's nested project also
detected existing-untracked-file content drift and retained a clean audit.

The installed-command replay passed with its documented caller Python available
on PATH. The initial acceptance preflight incorrectly assumed --version existed
(ProofRun exposes --help instead); corrected the harness to inspect installed
module metadata. Its first replay attempt lacked the fixture's plain python
launcher and correctly returned command exit 127; reran successfully with an
owned caller venv rather than changing product behavior or installing ProofRun
into that caller. These were harness setup errors, separate from the reproduced
fingerprint defect. No runtime correction was made for those expected results.

Only after exact-source acceptance, refreshed the root quick start and ProofRun
normal/pipx/checkout requirements, current install anchors, trial/recovery and
replay links. Old 1.8.3 anchor remains compatible. Other five product source pins
stay. Local acceptance is macOS-only; hosted Python coverage is reported from CI,
not inferred for native Windows, app-manager execution or external adoption.

Public install/replay commands (with disposable PIPX/caller paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@feaae83596512d89ba75fcf53e099ca0f1d52110#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

Source CI 49210464956 passed Python 3.10–3.15 on the unchanged Ubuntu baseline.
Final checks passed 83 local links/anchors across nine entry points, ten current
release claims, legacy install aliases and other-five-pin preservation. An
independent physical-LF split/JSON parse confirmed all five sealed-history outputs,
without relying on the product's universal-newline reader. Runtime/tests/package
version remain exactly the accepted public source. Final guidance is committed/
pushed after validation, followed through hosted CI; owned temporary app,
legacy-history/concurrent-writer and replay fixtures are removed afterward.

Source CI 49065699066 passed Python 3.10–3.15 on the unchanged Ubuntu baseline.
Final checks passed 80 local links/anchors across nine entry points, ten current
release claims, legacy install aliases and other-five-pin preservation. Runtime,
CLI/tests/package version remain exactly the accepted public source. Final
guidance is committed/pushed after validation, followed through hosted CI; owned
temporary app, permission-store, partial-tail and replay fixtures are removed.

Source CI 48929037277 passed Python 3.10–3.15 on the unchanged Ubuntu baseline.
Final checks passed 78 local links/anchors across nine entry points, ten current
release claims, legacy install aliases and other-five-pin preservation. Runtime,
CLI/tests/package version remain exactly the accepted public source. Final
guidance is committed/pushed after validation, followed through hosted CI; owned
temporary app/native-script/replay environments are removed afterward.

Source CI 48712371096 passed Python 3.10–3.15 on the unchanged Ubuntu baseline.
Final checks passed 76 local links/anchors across nine entry points, ten current
release claims, old install aliases and preservation of the other five pins.
Runtime/CLI/tests/package version remain exactly the accepted public source.
Final guidance is committed/pushed after validation, followed through hosted CI,
and the owned temporary app/permission-fixture environments are removed afterward.

Source CI 48470043058 passed Python 3.10–3.15 on the unchanged Ubuntu baseline.
Final checks passed 74 local links/anchors across nine entry points, ten current
release claims, legacy install aliases and other-five-pin preservation. Runtime,
tests and package version remain exactly the accepted public source. Final
guidance is committed/pushed after validation, followed through hosted CI, and
owned temporary app/fixture/acceptance environments are removed afterward.

Source CI 48227166192 passed Python 3.10–3.15 on the unchanged Ubuntu baseline.
Final checks passed 72 local links/anchors across nine entry points, ten release
claims, current/legacy install anchors and preservation of the other five pins.
Runtime/tests/package version are unchanged from the accepted public source.
Final guidance is committed/pushed only after these checks, then followed through
CI; temporary acceptance projects, linked worktree and app environments are owned
by this run and removed afterward. No source or history cleanup is required of users.

## 2026-12-09 19:59 PST — fingerprint untracked links as links

Started clean/synchronized at 33ee1a8. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, implementation/tests, active
To-Sam, opportunities, validator/workflow and public issues/CI/license/origin.
Latest 48227722944 green; public/MIT; all-state feedback empty, no new Sam reply.
Optional outreach attempt 1/3 remains independent; no messages/issues sent.
Full warning-strict baseline passed 153 tests (one optional pytest skip), twelve
reproducible builds, six installs and all contracts/integrity checks.

Selected a concrete input-evidence defect over more internal gates/onboarding.
An untracked symlink could switch between equal-byte files and keep strict
proof VALID because _file_digest followed its destination. Broken/directory
links shared the unreadable sentinel, and link/file replacements with equal
bytes also collided. The Git-visible link target/type changed even though the
old map value did not. Destination data outside Git should not be silently
included only because an untracked link happens to reference it.

Retention gate: retargets/type changes must stale proof and check mutations must
be rejected, without changing regular-file digests, nested-root behavior, schema
v5 or receipt history. Four regressions failed six assertions on old code.
Corrected hashing checks symlink type, hashes os.readlink text using filesystem
encoding, and prefixes link state with symlink:. Regular-file hash bytes and
streaming are unchanged; link destinations are never opened. A regular file's
hex digest cannot collide with the explicitly tagged link state value.

Targeted and full focused suites pass on Python 3.11/3.14: 65 tests each, one
optional skip. Coverage includes equal-content file targets, directory and broken
targets, file/link replacement and reverse recovery, strict status and mutation
rejection, audit consistency, no destination open, external target changes staying
outside the Git map, and regular-file digest compatibility. Real symlink tests
skip native Windows; no Windows/junction or outside-user claim is inferred.

Updated ProofRun to 1.8.5 in runtime/package/current docs/index. Public docs
explain symlink target/type state, the symlink: map-value marker, fresh verification
for old untracked-link receipts and the external/ignored target-data boundary.
Git-visible destination files still have their own normal checks. No recursive
link traversal, new dependency, CLI, schema fields, receipt migration or gate.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused tests with python3.14. Adopter commands remain proofrun verify
and proofrun status --require-valid. Publish validated source, test exact public
installation, then update only ProofRun consumers. Other five pins and December
19 review stay. Primary references: Git link entry type at
https://git-scm.com/docs/index-format and target-text API at
https://docs.python.org/3/library/os.html#os.readlink .

Full post-change warning-strict validation passed 157 product tests (one expected
optional skip), twelve byte-identical rebuilds, six installs, all release/behavior
contracts and complete wheel integrity. Modified runtime/tests parse with Python
3.10 grammar; diff checks passed. Publish validated source, then test its exact
public installation before consumer-pin changes.

Published source 9bb84c5b5503143ccac0f04f71b2f3c4d4d7d570 after validation.
Installed it through pipx 1.7.1/Python 3.11 in owned temporary PIPX/XDG/bin/man/
cache/log locations, without changing user startup or PATH configuration.
Installed direct_url.json and module version confirmed the exact source/1.8.5;
the actual CLI help interface also passed (no unsupported --version assumption).

Public CLI acceptance from a nested package passed equal-content retarget drift,
directory/broken retargets, file-to-link and link-to-file transitions, strict
status, mutator rejection, fresh recovery and clean audits. Changing only an
external destination's contents left Git evidence unchanged, as documented;
Git-visible target files continue to have their own normal inputs. A previous
1.8.4 regular-file receipt stayed valid/auditable, while an old link receipt
stayed auditable, failed the corrected current-state gate, and recovered through
fresh verification without deletion or rewrite. The existing stale-proof replay
passed in installed-command mode with an owned caller Python environment.

Only after exact public acceptance, refreshed ProofRun's root quick start,
normal/pipx/checkout requirements and current product/trial/recovery/replay links.
Retained old 1.8.4 install anchor; all other five product pins remain. Acceptance
is local macOS, not outside adoption or native Windows/junction coverage.

Public installation/replay commands (using disposable PIPX/caller paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@9bb84c5b5503143ccac0f04f71b2f3c4d4d7d570#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

## 2026-12-10 20:05 PST — reject incomplete input snapshots

Started clean/synchronized at c881f2a. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, code/tests, active To-Sam,
opportunities, validator/workflow and public GitHub issues/CI/license/origin.
Baseline 48470739238 green; public/MIT; all-state feedback empty, no new Sam reply.
Optional outreach request remains attempt 1/3 and is not an implementation blocker.
Full warning-strict baseline passed 157 tests (one optional skip), twelve
reproducible builds, six installs and all release/behavior/integrity checks.

Selected a real incomplete-evidence defect over further guides/gates. Reproduced
mode-000 unreadable inputs as the non-root host user. Kept a writable descriptor
open, denied reads, and changed bytes: untracked proof remained VALID; tracked
Git status returned 0 while diff returned 128, and its fingerprint also stayed
unchanged. The untracked sentinel and ignored diff failures substituted stable
values for unknown contents. These were actual permission probes, not only mocks.

Retention gate: no valid evidence for incomplete input inspection, with correct
pre/post execution messaging, preserved prior history and readable-input hashes.
Five new regressions failed seven assertions on old code. They cover untracked
preflight JSON failure/no command, complete per-path recovery after a failed
batch versus unrecoverable tracked diffs, post-command failure for exits 0/7
with preserved effects/store bytes, partial file reads and readlink failures,
and real POSIX tracked/untracked permission denial.

InputSnapshotError now raises on untracked inspection I/O and unrecoverable
per-path tracked diff errors. Fast batch success also requires the patch command
to succeed, not just an empty compatible name list. Keep legitimate per-path
fallback. CLI catches the new explicit error as setup exit 2 with relative-path
repair guidance. Before-snapshot errors run no affected command or append;
after-snapshot errors state that the command already ran, include its observed
exit and append no incomplete receipt. Prior/concurrent completed checks may
retain their receipts. Effects are not rolled back and no retry/permission change
is performed by the product. Existing Git invocation and unavailable-context
semantics remain separate.

Versioned ProofRun 1.8.6 and updated product/root/index and recovery/trial docs.
Schema v5, receipt/chain history, successful file/link digest bytes, nested context,
normal process counts and dependencies stay. Earlier placeholder receipts need
fresh verification after repair, not deletion or migration. JSON setup errors
leave stdout empty, diagnostic on stderr; no fabricated suite JSON/evidence.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused tests with python3.14. Adopter commands remain proofrun verify and
proofrun status --require-valid. Validate before publication, then exact public
installation before updating only ProofRun consumers. No external contact,
new gate, visibility change or adoption claim; December 19 review remains.

All 70 focused tests passed warning-strict on Python 3.11/3.14 with one optional
skip each. Full post-change validation passed 162 product tests (one optional
skip), twelve byte-identical rebuilds, six installs, all contracts and complete
integrity. Modified runtime/CLI/tests parse with Python 3.10 grammar and diff
checks passed. Publish validated source before exact-source acceptance/pin refresh.

Published ce893d898110817271f69e7fad71468cb892a9a6 after validation. Exact
public-source pipx 1.7.1/Python 3.11 installation passed in owned temporary
PIPX/XDG/bin/man/cache/log paths. Metadata/module version confirmed the revision
and 1.8.6; CLI help passed. No startup/PATH configuration or external contacts.

Actual installed CLI acceptance used a nested project with real tracked and
untracked mode-000 inputs. Preflight verify --json exited 2 with empty stdout,
no command marker and unchanged store bytes. Current status/report also exited
2 without a report export. Audit/history/help remained usable. After permission
repair, fresh verification/strict status passed. Post-command tests wrote input
bytes, denied access and exited 0 or 7: CLI returned setup 2, stated already-ran
and the observed exit, kept effects, and left prior receipt bytes unchanged.
After fixture repair, prior proof was stale and fresh verification recovered.
Ordinary readable-input command exit 7 still returned/recorded 7 with intact audit.

A previous 1.8.5 readable regular/link receipt stayed valid and auditable. A
broken-link input remained valid link metadata rather than an unreadable target.
Existing installed-command replay passed with an owned caller Python environment.
Acceptance was local macOS, not native Windows or outside adoption evidence.
No permission changes or retries are performed by the product; only fixtures
were repaired by the acceptance harness for cleanup and recovery checks.

Only after that acceptance, refreshed the root quick start and ProofRun normal/
pipx/checkout requirements and current product/trial/recovery/replay links.
Old 1.8.5 install anchor remains; other five product source pins stay unchanged.

Public install/replay commands (using disposable PIPX/caller paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@ce893d898110817271f69e7fad71468cb892a9a6#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

## 2026-12-11 19:55 PST — actionable check execution errors

Started clean/synchronized at 4973d29. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, code/tests, active To-Sam,
opportunities, validator/workflow and public GitHub issues/CI/license/origin.
Baseline 48712991487 green; public/MIT; no all-state feedback or new Sam reply.
Optional outreach attempt 1/3 remains separate; no messages/issues sent.
Full warning-strict baseline passed 162 tests (one optional skip), twelve
reproducible builds, six installs and all contracts/integrity checks.

Selected actual verification setup friction over another internal gate/guide.
A readable check script without executable bits raised PermissionError; an
executable file without a valid format raised OSError; an embedded-NUL argument
raised ValueError. Run/library execution could expose raw tracebacks; verify's
old ValueError handler gave only generic text without check context. These are
incomplete executions, not trustworthy child exit results to fabricate/store.

Retention gate: clear setup 2/context, no new receipt for incomplete execution,
unchanged prior history and ordinary failure semantics, plus successful repair.
Four regressions first: old code failed one assertion and raised five errors;
missing-command 127 and ordinary exit 7 already passed. Coverage checks portable
PermissionError/format OSError/ValueError, JSON stdout/stderr, byte-identical prior
store, real POSIX scripts and repair, and earlier completed suite receipts.

CheckExecutionError now wraps only OS/ValueError failures around the existing
subprocess.run call. FileNotFoundError remains the earlier legacy 127 path.
Main CLI returns setup 2 with check, executable, failure reason and repair/effect
review guidance. No receipt is appended for incomplete execution. Keep existing
subprocess lifecycle/interrupt cleanup, snapshots, schema v5, successful hashes,
ordinary child exits and prior/concurrent completed receipts. Do not claim every
OS failure means the process never started; review effects before repeating.
No automatic chmod, shell fallback, permission change or retry.

Focused suites passed 74 tests on Python 3.11/3.14 with warnings as errors (one
optional skip each). Updated ProofRun 1.8.7 package/runtime/current docs/index,
plus trial and recovery guidance distinguishing setup 2, missing-command 127
and actual command failure. Live executable fixtures skip Windows; portable
injected-error coverage remains. No new dependency, CLI, workflow or gate.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused tests with python3.14. Adopter commands remain proofrun run/verify
and proofrun status --require-valid. Validate before publication, then exact
public-source acceptance before only ProofRun pin changes. Other five pins and
December 19 review stay. No external outreach or adoption claim.

Full post-change warning-strict portfolio passed 166 product tests (one optional
skip), twelve byte-identical rebuilds, six installs, all release/behavior
contracts and complete integrity. Modified runtime/CLI/tests parse with Python
3.10 grammar; diff checks passed. Publish validated source before exact public
installation and consumer-pin refresh.

Published validated source a7502501844610d6187a8d061043e6c199ba9534. Exact
public-source pipx 1.7.1/Python 3.11 installation passed in owned temporary
PIPX/XDG/bin/man/cache/log paths. Metadata/module version confirmed the revision
and 1.8.7. No user startup/PATH settings or external contacts were changed.

Actual CLI acceptance used a nested project and tracked script path with spaces.
Permission-denied and valid-shell-text-without-header format failures returned
setup 2 in both run and JSON verify: no traceback, no command marker and unchanged
prior store bytes. A real manifest NUL argument error named its check and kept
stdout empty. A two-check suite retained its first completed receipt when the
second could not execute, without fabricating a partial suite JSON/result.
Deliberate fixture repair executed the script exactly once and restored valid
proof. Missing-command 127 and ordinary exit 7 still recorded their actual
legacy outcomes with an intact audit. A prior 1.8.6 receipt stayed valid/auditable;
the existing installed-command replay passed with an owned caller Python.

Only after public acceptance, refreshed ProofRun normal/pipx/checkout/root quick-
start requirements and current product/trial/recovery/replay links. Retained old
1.8.6 install alias; other five pins stay. This is local macOS acceptance, not
native Windows execution or outside-user adoption.

Public install/replay commands (with disposable PIPX/caller paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@a7502501844610d6187a8d061043e6c199ba9534#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

## 2026-12-12 20:01 PST — distinguish execution from receipt persistence

Started clean/synchronized at f12e4e4. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, code/tests, active To-Sam,
opportunities, validator/workflow and public GitHub issues/CI/license/origin.
Baseline 48929542260 green; public/MIT; no all-state feedback or new Sam reply.
Optional outreach attempt 1/3 remains separate; no contacts/messages/issues sent.
Full warning-strict baseline passed 166 tests (one optional skip), twelve
reproducible builds, six installs and all contracts/integrity checks.

Selected a real storage workflow failure over another guide or internal gate.
A read-only store let the verification command execute, then raised an uncaught
PermissionError while appending its receipt. Without phase context, retrying
could repeat effects. Storage I/O can also fail before a check or during reads/
locks. A failed write does not establish that no data was written.

Four regressions first failed old code with five errors. Tests cover actual
read-only stores for command results 0/7 with effects exactly once and prior
bytes intact, preparation-before-command/read/lock failures, an injected partial
write that leaves the prior prefix plus an invalid tail, and a late unlock error
that leaves a complete valid receipt. The latter probes are injected, not claims
of native disk exhaustion/lock failure. Do not truncate/retry to make them pass.

ReceiptStoreError now wraps receipt preparation and locked I/O failures. Parent
stat errors are distinguished from a missing parent; direct opening distinguishes
missing receipt files from unreadable ones. Missing-store behavior stays empty.
Run/check preparation errors say not started; append/readback errors after the
execution attempt include its known command result and persistence uncertainty.
Use result rather than invent an actual child exit for legacy missing-command
127 attempts. Review effects, preserve storage, repair access and inspect audit/
history before deciding whether to repeat. Malformed prior JSON during append
also gets completed-attempt context; normal reader parse diagnostics stay.

Preserve existing successful append bytes, hash chain, schema v5, short OS lock
scope, stdout behavior and command/snapshot policies. No transactional rollback,
fsync/durability promise, truncation, hash rewrite, permission repair, retry or
format migration. Partial trailing data can make readers return setup 2 until
investigated. Library callers get typed storage errors for I/O failures.

Focused suites passed 78 tests on Python 3.11/3.14 with warnings as errors, one
optional pytest skip each. Live permission fixture skips Windows/root; portable
fault injection remains. Updated ProofRun 1.8.8 runtime/package/current docs,
trial and recovery, without a new dependency, command, workflow or gate.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused tests with python3.14. Adopter commands remain run/verify,
history/audit and status --require-valid. Exact public-source acceptance precedes
only ProofRun consumer-pin changes; other five pins and December 19 review stay.
No outside adoption or native Windows behavior is inferred from local probes.

Full post-change warning-strict validation passed 170 product tests (one optional
skip), twelve byte-identical rebuilds, six installs, all contracts and complete
integrity. Modified runtime/CLI/tests parse with Python 3.10 grammar; diff checks
passed. Publish validated source before exact public acceptance and pin changes.

Published validated source 82dc0f1759830d4452fbdecc919ca0380e99ee63. Exact
public-source pipx 1.7.1/Python 3.11 installation passed in owned temporary
PIPX/XDG/bin/man/cache/log paths; metadata/module version confirmed the revision
and 1.8.9. No user startup/PATH setting or external contacts changed.

Actual installed CLI acceptance started from sealed receipts produced by the
previous 1.8.8 implementation. No-LF, trailing-whitespace/CR and LF/CRLF histories
all appended successfully and remained readable/auditable. Every old prefix byte
and original receipt hash was preserved; the next previous_hash matched the
original seal. New named proof remained valid and each marker command ran once.
Installed API concurrent writers also preserved an unterminated UTF-8/unsealed
legacy prefix and produced one valid linked chain after the legacy entry.

A deliberately malformed JSON tail was rejected unchanged in audit and append;
this was a negative fixture, not a repair feature. Existing installed-command
stale-proof replay passed with an owned caller Python. Acceptance is local macOS,
not native Windows or outside-user adoption evidence. Unit native-ending checks
also preserve the platform's normal new-record line endings without rewriting
mixed input. No stronger write atomicity/durability claim is made.

Only after public acceptance, refreshed ProofRun root quick start, normal/pipx/
checkout requirements and current product/trial/recovery/replay links. Retained
old 1.8.8 alias; other five pins stay. No schema or stored-value migration occurs.

Public install/replay commands (with disposable PIPX/caller paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@82dc0f1759830d4452fbdecc919ca0380e99ee63#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

Published validated source f4fe9cfee3db2e4b7b9a99fa4fafd172cff76956. Exact
public-source pipx 1.7.1/Python 3.11 installation passed in owned temporary
PIPX/XDG/bin/man/cache/log paths; metadata/module version confirmed the revision
and 1.8.8. No user startup/PATH setting or external contacts changed.

Actual installed CLI acceptance from a nested project passed store preparation
failure before any command, then real read-only-store append errors after
execution attempts with known results 0, 7 and legacy missing-command 127. Effects
occurred exactly once for the two actual commands, prior store bytes stayed
unchanged, and history/audit remained usable while writes were denied. Real
store-read and sibling-lock denial returned setup 2 without false empty data or
tracebacks; fixture repair restored inspection without history rewriting.

A deliberately malformed partial-tail copy stayed unchanged and audit reported
setup 2; this was a fixture, not a claim of native disk-full behavior. Portable
unit fault probes separately cover actual partial append and complete-before-
late-error paths. The public CLI retained old receipt validity/audit, normal
missing 127 and failure 7 outcomes, fresh verification and the existing installed-
command replay. No native Windows or outside-user adoption is inferred.

Only after public acceptance, refreshed ProofRun root quick start, normal/pipx/
checkout requirements and current product/trial/recovery/replay links. Retained
old 1.8.7 alias; other five source pins stay. No store or command repair/retry
is implemented by the product; all fixture permission repair was harness-owned.

Public install/replay commands (with disposable PIPX/caller paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@f4fe9cfee3db2e4b7b9a99fa4fafd172cff76956#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

## 2026-12-13 20:00 PST — append without corrupting unterminated valid history

Started clean/synchronized at 49f6d5a. Inspected Git/history, memory, root README,
STATUS/DAILY_LOG/NEXT_RUN, product docs/handoffs, implementation/tests, active
To-Sam, opportunities, validator/workflow and public GitHub issues/CI/license/
origin. Baseline 49066095193 green; public/MIT; no all-state feedback or new Sam
reply. Optional outreach remains attempt 1/3; no contacts/messages/issues sent.
Full warning-strict baseline passed 170 tests (one optional skip), twelve
reproducible builds, six installs and all contracts/integrity checks.

Selected real history corruption over another guide or internal gate. Removed
only the final LF from a complete sealed receipt: load/audit accepted it. The
next check returned success, but append joined the objects on one line and
subsequent history reading failed. JSON Lines permits an omitted final line
terminator; the writer disagreed with its own accepted input profile.
Primary format reference: https://jsonlines.org/ .

Retention gate: safe append without rewriting old bytes/hashes, unchanged normal
serialization/schema/locking and no automatic malformed-history repair. Four
regressions failed four assertions and one error on old code. Coverage includes
sealed unterminated records, trailing whitespace/CR, missing/empty/tolerated
whitespace files, LF/CRLF-terminated histories, concurrent writers starting from
an unterminated Unicode legacy prefix, malformed-tail rejection and injected
last-byte read failure. Existing partial-write fault adapter now supports the
binary append handle while preserving its partial-write uncertainty assertions.

Writer now parses existing receipts as before, seals the next value, then opens
binary append/read under the same exclusive lock. A nonempty final byte other
than LF gets a single LF separator; the new JSON record keeps its prior native
line ending. Do not split UTF-8 or rewrite any old byte. Existing hashes are
canonical logical values, so a line delimiter does not alter seals or links.
Empty/normal terminated stores retain their normal bytes. A malformed JSON tail
fails before append unchanged. Tail-read/write failures retain typed unconfirmed
storage behavior; no transactional rollback or durability promise was added.

Focused suites passed 82 tests on Python 3.11/3.14 with warnings as errors, one
optional skip each. Updated ProofRun 1.8.9 runtime/package/current docs/index and
trial/recovery guidance. No schema field, dependency, CLI, workflow or new gate.
Native Windows behavior is not inferred from local POSIX execution.

Inspection/run commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 2 --json databaseId,headSha,status,conclusion,url
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 10
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused tests with python3.14. Adopter run/verify/history/audit/status
commands stay unchanged. Validate before publication, then exact public-source
acceptance before only ProofRun consumers change. Other five pins and December
19 review remain. No external adoption or outreach is claimed.

Full post-change warning-strict validation passed 174 product tests (one optional
skip), twelve byte-identical rebuilds, six installs, all contracts and complete
integrity. Modified runtime/tests parse with Python 3.10 grammar; diff checks
passed. Publish validated source before exact public acceptance and pin changes.

## 2026-12-14 — Reject non-object ProofRun history records (20:04 PST start)

Started clean/synchronized at 9352897. Inspected Git/history, memory, root/product
READMEs/status/log/handoff, implementation/tests, installation/recovery guides,
active To-Sam, opportunities, validator and public GitHub. CI 49211038994 passed;
repository public/MIT; no issues or Sam reply. Optional trial request stays at
attempt 1/3; no outreach occurred or blocks implementation.

Full warning-strict baseline passed 174 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
In a disposable own-project Git repository, `null` made audit crash with
AttributeError; array records made audit crash but allowed run to return 0 and
append a new receipt. This concrete history correctness failure was selected
over speculative capability, packaging churn or another internal validation gate.

Three regressions first failed old code (ten failures/four errors). The shared
loader now rejects parsed JSON values that are not objects, identifying store
and physical line. Append validates before changing the candidate or file;
readers return setup exit 2 without tracebacks. An executed check still reports
its execution result when persistence fails, so users can review effects before
retrying. Keep legacy objects, blank lines, schema v5, hashes/framing and locking.
This is not full field-schema validation or automatic history recovery.

Commands:

```sh
git status --short --branch
git log -4 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 1 --json databaseId,status,conclusion
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 5
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused coverage with python3.14. Validate source before publication;
accept the exact public revision before changing only ProofRun installation pins.

Focused warning-strict suites passed 85 tests on Python 3.11/3.14 with one
optional skip each. Full post-change validation passed 177 tests (one optional
skip), twelve reproducible builds, six installs, existing release/installed
contracts and complete wheel integrity. Modified runtime/tests parse with Python
3.10 grammar; diff checks and 84 local links/anchors in nine entry points pass.

Published source ac1ee6682fc5c4d2d4bed35392b88315fa1bdea6 by normal main push.
Exact public pipx 1.7.1/Python 3.11 install on macOS confirmed module 1.8.10 and
direct_url.json commit metadata. Its actual CLI rejected all eight non-object
types on five reader routes each with file/line diagnostics and no tracebacks.
Executed checks ran exactly once before append rejection; history bytes stayed
unchanged. Trusted-history restoration, sealed/no-final-LF continuation, actual
missing-command 127 and failed-command 7 controls and the installed-command
valid→stale→valid replay passed. All fixtures/apps were disposable; user shell
configuration and global apps were not changed.

Source CI [49461001381](https://github.com/sampeng2017/agent-product-lab/actions/runs/49461001381)
passed all six Python 3.10–3.15 jobs. Only then selected that source in ProofRun
installation pins. Preserved the prior 1.8.9 anchor and all other product pins.
Final checks passed 86 local links/anchors across nine entry points and ten
root/ProofRun release claims; runtime/tests remain the accepted source.

Public installation command (acceptance used disposable PIPX/XDG/cache paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@ac1ee6682fc5c4d2d4bed35392b88315fa1bdea6#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

Next: prefer actual workflow feedback or reproduced defects; do not add another
gate to simulate demand. Optional outreach remains independent and unanswered;
no human input is needed for implementation. Preserve December 19 platform review.

## 2026-12-15 — Bind untracked POSIX script proof to execute state (19:58 PST)

Started clean/synchronized at 9156337. Inspected Git/history, memory, root/product
READMEs/status/log/handoff, implementation/tests, active To-Sam, opportunities,
validator/workflow and public GitHub. CI 49461430523 green; public/MIT; no issues
or Sam reply. Optional trial request remains attempt 1/3; no outreach occurred.
Full warning-strict baseline passed 177 tests (one optional skip), twelve
reproducible builds, six installs, existing contracts and wheel integrity.

In a temporary own-project repository, a passing untracked executable script
lost owner-execute permission. Its fingerprint did not change; status stayed
VALID while direct execution failed with exit 126. The exact public 1.8.10 pipx
installation reproduced this and generated executable/plain/clean-tracked old
receipts for real cross-version acceptance. Select this incorrect proof result
over speculative features, documentation churn or another mandatory lab gate.

Four regressions failed old code with eight assertions. Read owner-execute from
fstat on the same handle as file bytes, retaining streaming and typed incomplete
snapshot errors. POSIX untracked regular-file digests now have file:x:/file:-:
tags before the unchanged path+content hash. Both tags are necessary: preserving
the old non-executable format could falsely match old executable proof after
mode removal. Old POSIX receipts containing untracked regular files become
stale once; retain their fields/bytes/seals and rerun the intended verification.
Symlink hashes, schema v5, Windows fingerprints and tracked Git-diff behavior
stay. This does not cover every permission/ACL/ownership bit or make snapshots
atomic. Update existing partial-read fault injection to supply real descriptor
metadata, so it still reaches/asserts the intended partial content-read failure.

Commands:

```sh
git status --short --branch
git log -3 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 1 --json databaseId,status,conclusion
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 5
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused coverage with python3.14. Publish only after validation, then
accept exact public source before selecting installation pins. No chmod,
automatic receipt migration, repair, new dependencies or release gate.

Focused warning-strict suites passed 89 tests on Python 3.11/3.14 with one
optional skip each. Full post-change validation passed 181 tests (one optional
skip), twelve reproducible builds, six installs, existing release/installed
contracts and complete wheel integrity. Modified runtime/tests parse with Python
3.10 grammar; diff checks and 87 local links/anchors in nine entry points pass.
Public open-PR query was empty too; no incoming contribution was overlooked.

Published source 8d7150d32a3ddc498fdaec423e6fd4b1f51a175b by normal main push.
Exact public pipx 1.7.1/Python 3.11 installation on macOS confirmed module
1.8.11 and direct_url.json source metadata. The original 1.8.10 installation's
metadata also matched ac1ee6682fc5c4d2d4bed35392b88315fa1bdea6.

Real old executable/plain-input receipts became STALE with the new installed
CLI, including an execute removal the old CLI called VALID. Old clean
tracked-only proof stayed VALID. Read-only commands preserved exact store
bytes; new checks appended to the original prefix and retained valid hash/link
audits. Fresh proof became VALID. Both chmod directions under core.filemode
true/false caused installed stale status and rejected in-check mutations with
command result 0 and the correct path. The command-only stale-proof replay
passed too, using a disposable caller environment.

An additional native workflow check directly executed a recorded script, then
removed its execute permission: the old gate still said VALID while OS execution
raised PermissionError; the new gate said STALE. A directly executed self-chmod
script exited 0: the old tool accepted it, while the new tool returned 1 for the
detected mutation. Neither path rewrote old history. These are local macOS
fixtures, not native Windows or outside-adoption evidence.

Source CI [49715475343](https://github.com/sampeng2017/agent-product-lab/actions/runs/49715475343)
passed all six Python 3.10–3.15 jobs. Only then selected that source in ProofRun
installation pins. Keep prior 1.8.10 install anchors and the other five product
pins; explain one-time POSIX stale proof in install/trial/recovery surfaces.
Final local checks cover 89 links/anchors across nine entry points and release
claims. Runtime/tests remain the accepted source; no extra gate was added.

Public installation command (acceptance used disposable PIPX/XDG/cache paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@8d7150d32a3ddc498fdaec423e6fd4b1f51a175b#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

Next: prefer actual workflow feedback or reproduced defects over additional
gates. Preserve explicit upgrade freshness, optional outreach limits and the
December 19 platform review. No human input is needed for implementation.

## 2026-12-16 — Exclude Git presentation drivers from tracked proof (19:58 PST)

Started clean/synchronized at 2e1e217. Inspected Git/history, memory,
root/product READMEs/status/log/handoff, implementation/tests, active To-Sam,
opportunities, validator/workflow and public GitHub. CI 49716123133 green;
public/MIT; no issues, open PRs or Sam reply. Optional trial request remains
attempt 1/3; no outreach occurred. Full warning-strict baseline passed 181 tests
(one optional skip), twelve reproducible builds, six installs, existing
contracts and complete wheel integrity.

In temporary own-project repositories, textconv/external diff programs printed
constant output for different tracked bytes. ProofRun retained VALID after a
source edit; ordinary presentation diff hid it while --no-textconv exposed it.
Select this reproduced incorrect proof over speculative features or another
internal gate. Four regressions failed old code with six assertions.

Disable both presentation mechanisms on batch patch/name and fallback reads,
for worktree and index. Normal Git configuration and user diff commands remain.
Tag new tracked digests raw-diff: before the existing content-hash component.
Older dirty-tracked receipts cannot establish whether drivers shaped their
diffs, so they become stale once; retain bytes/seals and verify again. Clean
tracked-only and current untracked-only formats remain. Keep six-call batching,
schema v5, untracked POSIX execute state and existing typed snapshot errors.
This is Git's existing input boundary, not all filesystem/filter/dependency
changes or an atomic snapshot.

Commands:

```sh
git status --short --branch
git log -3 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 1 --json databaseId,status,conclusion
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 5
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused coverage with python3.14. Validate before publication, then accept
exact public source before selecting only ProofRun installation pins. No new
dependency, mandatory gate, config mutation, chmod or history migration.

Focused warning-strict suites passed 93 tests on Python 3.11/3.14 with one
optional skip each. Full post-change validation passed 185 tests (one optional
skip), twelve reproducible builds, six installs, existing release/installed
contracts and complete wheel integrity. Modified runtime/tests parse with Python
3.10 grammar; diff checks and 90 local links/anchors in nine entry points pass.
An exact public 1.8.11 pipx installation reproduced hidden edits under both
driver types/stages and generated seven old histories for upgrade acceptance.

Published source 354969b40830fb7bd0533992c9e59598d76057ec by normal main push.
Exact public pipx 1.7.1/Python 3.11 installation on macOS confirmed module
1.8.12 and direct_url.json source metadata. Original 1.8.11 source metadata
matched 8d7150d32a3ddc498fdaec423e6fd4b1f51a175b.

Seven real old histories covered textconv/external drivers in worktree/index,
plain dirty tracked input, clean tracked-only and current untracked-only input.
Dirty tracked proof became STALE; clean/untracked controls remained VALID.
Read-only commands preserved exact old bytes, fresh checks restored valid proof,
and appends preserved the old prefix and valid hash/link audits. Later byte
edits staled evidence; in-check mutations returned 1 with command result 0 and
the correct path, including staged changes. Nested status passed too.

Marker files confirmed snapshots did not run the custom diff programs, while
ordinary Git diff still ran them and returned the configured presentation.
Repository Git config bytes remained unchanged. The installed-command replay
passed in a disposable caller environment. These local macOS fixtures do not
establish native Windows coverage or external adoption.

Source CI [49973044432](https://github.com/sampeng2017/agent-product-lab/actions/runs/49973044432)
passed all Python 3.10–3.15 jobs. Only then selected that source in ProofRun
installation pins. Preserve prior 1.8.11 anchors and other five product pins.
Final checks cover 92 local links/anchors across nine entry points and release
claims. Runtime/tests remain the accepted source; no extra gate was added.

Public installation command (acceptance used disposable PIPX/XDG/cache paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@354969b40830fb7bd0533992c9e59598d76057ec#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

Next: prefer actual workflow feedback or reproduced defects over more gates.
Preserve explicit upgrade freshness, optional outreach limits and December 19
platform review. No human input is required for implementation.

## 2026-12-17 — Select tracked input filenames literally (20:02 PST)

Started clean/synchronized at efc0f20. Inspected Git/history, memory,
root/product READMEs/status/log/handoff, implementation/tests, active To-Sam,
opportunities, validator/workflow and public GitHub. CI 49973557377 green;
public/MIT; no issues, open PRs or Sam reply. Optional trial request remains
attempt 1/3; no outreach occurred. Full warning-strict baseline passed 185 tests
(one optional skip), twelve reproducible builds, six installs, existing
contracts and complete wheel integrity.

A temporary own-project repository reproduced VALID proof after changing the
bytes of a tracked file literally named :(exclude)*. Git interpreted the exact
name as an exclusion pathspec; literal manual diff exposed the edit. Select
this incorrect proof over speculative capability or another internal gate.
Four regressions failed old code with six assertions.

Snapshot Git subprocesses now receive a copied environment: set literal
pathspecs, remove glob/noglob/icase selectors. Keep all other Git context and
the parent's/check command's original environment. A global literal CLI flag
alone conflicts with inherited glob/icase settings; the private child env
avoids that collision without user configuration edits. All batch/name/fallback
reads retain prior raw diff options. Update the fallback comment to describe
its current raw/literal behavior. Tag tracked hashes literal-diff:; old ambiguous
dirty-tracked selection needs fresh verification once, preserving fields/seals.
Keep current untracked hashes, schema v5 and six-call batch behavior.

Commands:

```sh
git status --short --branch
git log -3 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 1 --json databaseId,status,conclusion
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 5
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused coverage with python3.14. Validate before publication, then accept
exact public source before changing only ProofRun installation pins. No new
dependencies, mandatory gate, file renaming, config edits or history migration.

Focused warning-strict suites passed 97 tests on Python 3.11/3.14 with one
optional skip each. Full post-change validation passed 189 tests (one optional
skip), twelve reproducible builds, six installs, existing release/installed
contracts and complete wheel integrity. Modified runtime/tests parse with Python
3.10 grammar; diff checks and 93 local links/anchors across nine entry points
pass. The environment probe records only the selected Git flags, not unrelated
environment values; its targeted retest passed. The documented POSIX manual
inspection recipe passed with inherited glob/icase settings present.
An exact public 1.8.12 pipx installation reproduced hidden edits in worktree
and index and generated five old histories for upgrade acceptance.

Published source 8f5ff5e43f8a274dadbaf99ee30b8b3e8499f6be by normal main push.
Exact public pipx 1.7.1/Python 3.11 install on macOS confirmed module 1.8.13
and direct_url.json source metadata. Original 1.8.12 metadata matched source
354969b40830fb7bd0533992c9e59598d76057ec.

Five actual old histories covered colon filenames in worktree/index, plain
dirty tracked input, clean tracked-only and current untracked-only input.
Dirty tracked proof became STALE; clean/untracked controls remained VALID.
Read-only commands preserved old bytes; fresh checks restored valid proof,
and appends retained the old prefix and valid hash/link audits. Later byte edits
staled proof; in-check mutations returned 1 with command result 0 and exact path.
Root/nested status agreed.

Five selector-environment modes passed installed CLI status checks. Actual
commands retained original selectors, relative GIT_DIR/GIT_WORK_TREE and a
harmless custom sentinel; the probe recorded only these known values.
Repository Git config bytes were unchanged. The command-only stale-proof
replay passed in a disposable caller. These local macOS fixtures do not establish
native Windows coverage or outside adoption.

Source CI [50222937600](https://github.com/sampeng2017/agent-product-lab/actions/runs/50222937600)
passed all Python 3.10–3.15 jobs. Only then selected that source in ProofRun
installation pins. Keep prior 1.8.12 anchors and the other five product pins.
Final checks cover 95 local links/anchors across nine entry points and release
claims. Runtime/tests remain the accepted source; no extra gate was added.

Public installation command (acceptance used disposable PIPX/XDG/cache paths):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@8f5ff5e43f8a274dadbaf99ee30b8b3e8499f6be#subdirectory=products/proofrun"
python examples/proofrun-stale-proof/demo.py --installed-command
```

Next: prefer actual workflow feedback or reproduced defects over more gates.
Preserve explicit upgrade freshness, optional outreach limits and December 19
platform review. No human input is required for implementation.

## 2026-12-18 — Fix packaged Python CI setup from a real trial (20:04 PST)

Started clean/synchronized at 7924c00. Inspected Git/history, memory,
root/product READMEs/status/log/handoff, tests/implementation, active To-Sam,
opportunities, validator/workflow and public GitHub. CI 50223472176 green;
public/MIT; no issues, open PRs or Sam reply. Optional trial request stays
attempt 1/3; no outreach occurred. Full baseline passed 189 tests (one optional
skip), twelve reproducible builds, six installs and existing contracts/integrity.

Selected an agent-run real-project trial: hukkin/tomli-w at exact public commit
1210bb6f5708a4dc084cc3deb4a3a3e3939f4d6d, MIT, disposable detached checkout.
Inspected its build/test metadata and upstream workflow before execution.
Current documented ProofRun 1.8.13 source 8f5ff5e43f8a274dadbaf99ee30b8b3e8499f6be
installed through disposable pipx. Preview generated pytest-only setup. A fresh
project environment with that setup failed pytest collection (exit 2,
ModuleNotFoundError: tomli_w). This replay tests generated CI setup, not a claim
that ProofRun should automatically prepare the user's local environment.

Upstream CI installs . and tests/requirements.txt. Replaying that corrected
step restored 269 passed and 2 xfailed. All test data was present in the pinned
checkout. This is local suite execution, not upstream lint/coverage/OS CI or
maintainer feedback. No upstream files were pushed or people contacted.

Three regressions had two failures on old code. Extend conventional Python
scaffolding with tests/requirements.txt and local installation for setup.py or
a standard unquoted build-system header. Keep negative tool-only/comment markers,
no-build preview behavior and existing file protection. This is a marker
heuristic; custom metadata/workspaces still require review. No new receipt
format, hash, freshness rule, runtime dependency, command or portfolio gate.

Commands:

```sh
git status --short --branch
git log -3 --oneline
gh run list --repo sampeng2017/agent-product-lab --limit 1 --json databaseId,status,conclusion
gh issue list --repo sampeng2017/agent-product-lab --state all --limit 5
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused coverage with python3.14. Publish validated source before exact
public acceptance and consumer pins. The pinned trial report records third-party
setup commands and results without copying source into the portfolio.

Focused warning-strict suites passed 100 tests on Python 3.11/3.14 with one
optional skip each. Full post-change validation passed 192 tests (one optional
skip), twelve reproducible builds, six installs, existing release/installed
contracts and complete wheel integrity. Modified code/tests parse with Python
3.10 grammar; diff checks and 100 local links/anchors across ten entry points
pass. No runtime/core/fingerprint change was needed for this scaffold fix.

Published source cae236a42ada90f067511b86d2fadcb863c35db6 by normal main push.
Exact public pipx 1.7.1/Python 3.11 install on macOS confirmed module 1.8.14
and direct_url.json source metadata. Actual public preview generated the
reviewed package/test install without writes; initialization refused existing
files unchanged. The upstream original suite again passed 269 with two xfails.

An agent-authored extra failing test made prior proof STALE and named its path.
Verification then failed (1 failed, 269 passed, 2 xfailed). Correcting only that
trial test restored 270 passes, 2 xfails and VALID proof. The extra case is not an
upstream test. Old receipt bytes stayed the store prefix and audit passed.
A separate actual 1.8.13 dirty-tracked receipt remained VALID with unchanged
bytes/seal under the new installed version. No freshness reset was introduced.

Source CI [50442321106](https://github.com/sampeng2017/agent-product-lab/actions/runs/50442321106)
passed all Python 3.10–3.15 jobs. Only then selected the source in ProofRun
consumer pins. Prior 1.8.13 anchors and other five product pins remain.
Final checks cover 102 local links/anchors across ten entry points and release
claims. Trial dependencies/limits/results are recorded in the public report;
all external checkout changes remain disposable and no upstream action occurred.

Public acceptance installation command (PIPX/XDG/cache paths were disposable):

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@cae236a42ada90f067511b86d2fadcb863c35db6#subdirectory=products/proofrun"
```

Next: use measured first-use friction or actual feedback to choose work; keep
agent-run compatibility evidence separate from adoption/demand. Preserve optional
outreach limits and the December 19 platform review. No human input is required.

Final documentation review clarified that full workflow bodies are visible in
`init --dry-run --json` under targets[].content. Plain human dry-run lists file
decisions. Updated install-review guidance to use the JSON mode already exercised
by exact public acceptance. This is a documentation-only clarification; the
accepted source pin, code/tests, version and runtime behavior remain unchanged.

## 2026-12-19 — Current-command navigation and due platform review (20:00 PST)

Started clean/synchronized at a89960a. Inspected Git/history, memory, root/product
docs, active To-Sam, code/tests, opportunities, workflow/validator and public
GitHub. CI 50443057422 green; public/MIT; no issues, PRs or Sam reply. Optional
outreach stays attempt 1/3; no contact or implementation blocker.

Full warning-strict baseline passed 192 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Reviewed current runner catalog 693a7c7b38612637b096bdd04dd4df230c3a8e7c and
Python lifecycle table. Catalog now maps ubuntu-latest to 26.04 and still supports
24.04. Actual latest six-job logs use ubuntu-24.04/image 20261129.29.1, CPython
3.10.22/3.11.18/3.12.16/3.13.18/3.14.10/3.15.2. Retain baseline; no 26.04
trial or support claim. Next review January 19, 2027 or an earlier trigger.

README inspection found a long block of version history interrupting current
status/suite usage. Move that block verbatim to product MAINTENANCE.md and link
current recovery/maintenance guidance before the command reference. Preserve
all runtime, tests, install pins, release versions and old history text. This
removes navigation friction without inventing a new feature or validation gate.
The prior agent-run Tomli-W trial remains compatibility evidence, not adoption.

Inspection/validation commands:

```sh
git status --short --branch
git log -4 --oneline
gh run view 50443057422 --repo sampeng2017/agent-product-lab --log
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
```

Next: actual feedback or a bounded first-use trial; preserve optional outreach
limits and the January 19 platform review. No human input is required.

Documentation validation passed 107 local links/anchors across twelve entry
points and ten root/ProofRun release claims. The complete 157-line history block
is byte-for-byte preserved; README is 318 lines versus 460 before. Source install
pins are unchanged and this dated section is physically last. Clarified the
separate WheelContract starter (3.11/24.04) and ProofRun generator
(3.12/ubuntu-latest) scope; neither is an inferred 26.04 execution result.

## 2026-12-21 — Try a trusted command without a manifest (20:22 PST start)

Started clean/synchronized at b682086. Inspected Git/history, memory, README,
status/log/handoff, product guides, implementation/tests, active To-Sam,
opportunities, validator and public GitHub. CI 50578776764 green; public/MIT;
no issues, PRs or Sam reply. Optional outreach stays attempt 1/3; no contact.

Observed first-use friction: the trial always required init despite an existing
one-off run interface. Document direct run, named status gate and audit; repeat
the same run after edits, while verify remains manifest-based. Choose unused
names and a known command with real tests. Link the route from both READMEs.
No runtime, tests, versions, dependencies, pins or workflows changed.

Installed the current public cae236a42ada90f067511b86d2fadcb863c35db6 source via
disposable pipx. A one-test native Git fixture passed and gated VALID, then a
tracked assertion edit made proof STALE with the correct path. A failing run
and gate returned 1; restoring the assertion and rerunning returned VALID.
Audit passed and no manifest/workflow or Git-visible setup changes remained.
The initial temporary harness changed both assertTrue and True accidentally;
corrected it to change only the assertion argument before the successful replay.
This is functional recipe verification, not an external adoption claim.

Commands:

```sh
git status --short --branch
git log -4 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
proofrun run --name trial-once -- python -B -m unittest discover -s tests -v
proofrun status --require-valid trial-once
proofrun audit
```

Next: measured first-use feedback or a bounded real-project trial; preserve
outreach limits and the January 19 review. No human input is required.

Full warning-strict validation passed 192 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 56 local links/anchors across five changed entry points, ten release
claims, unchanged consumer pins and this entry's physical position at EOF.

## 2026-12-23 — Detect declared pytest without separate configuration (12:12 PST)

Started clean/synchronized at 95c3006. Inspected Git/history, memory, root/product
docs, To-Sam, implementation/tests, opportunities, handoff, workflow/validator and
public CI. CI 51112830144 green; no issues, PRs or Sam reply. Optional outreach
stays attempt 1/3; no contact or human implementation blocker.

Reproduced a failing pytest function plus tests/requirements.txt declaring pytest
being detected as unittest, exiting 0 with zero tests. Two regression methods
covered twenty direct declarations across four conventional files and negative
comments/similar-name controls; twenty assertions failed old code. Match only
explicit pytest distribution declarations, including case, versions, extras,
markers and named URLs. Preserve existing configuration, opaque explicit
commands and core receipt/hash behavior. This is not general zero-test rejection
or recursive dependency resolution; confirm actual selection/counts.

Initial local validator overlapped implementation; final validation of the
completed release is authoritative. Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Repeat focused tests with python3.14. Validate before publication; accept exact
public source before updating only ProofRun consumers. Keep January 19 review.

Resumed the interrupted change at 21:10 PST. Fresh final validation passed 194
tests (one optional skip), twelve reproducible builds, six installs and existing
contracts/integrity. Fresh Python 3.14 focused suite passed 102 tests (one optional
skip). Python 3.10 grammar, diff checks and 104 local links/anchors across nine
entry points pass. Earlier incomplete/overlapping logs are not acceptance evidence.

Published aa16e12d5e5fed157e0e868a1cd6f740f3570a83 by normal main push.
Exact public pipx/Python 3.11 install matched version 1.8.15 and source metadata.
The installed app selected pytest from only tests/requirements.txt; JSON preview
wrote nothing. Its failing pytest function produced 1 failed/exit 1 and a failed
gate; correcting the function produced 1 passed/exit 0 and VALID proof. Audit
and existing-file protection passed. This is native fixture acceptance, not
outside-user adoption. Existing manifests still require intentional manual edits.
Source CI 51515943562 passed Python 3.10–3.15 before advancing only ProofRun
consumer pins. Final local checks cover 105 links/anchors across nine entry
points, ten release claims, prior install anchors and other five source pins.

## 2026-12-24 — Repair an existing wrong-runner check (22:29 PST start)

Started clean/synchronized at 78ce07b. Inspected Git/history, memory, root/product
guides, To-Sam, implementation/tests, opportunities/handoff, validator and public
GitHub. CI 51516633331 green; no issues, PRs or Sam reply. Optional outreach
stays attempt 1/3; no contact or implementation blocker.

The detector fix applies to new configuration. Existing users had only generic
manual-edit advice. Add a concrete command-only repair procedure linked from
the trial/current guide: preserve check name, cwd/env, other checks and old
history; replace only command; run the named verify/status pair; inspect counts.
Explain audit integrity versus test success and avoid force regeneration.

Installed exact public aa16e12d5e5fed157e0e868a1cd6f740f3570a83 with pytest in a
private environment. An existing unittest command reported zero tests and VALID.
A command-only edit staled old proof. Pytest exposed the one failing assertion;
a corrected assertion then passed and restored VALID. The existing cwd/env,
another check and all receipt prefixes were preserved; audit passed. This is
agent-run functional validation, not independent maintainer feedback. No code,
tests, source pins, release version, workflow or new gate changed.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
proofrun verify unit && proofrun status --require-valid unit
proofrun audit
```

Next: measured first-use feedback or another bounded trial; preserve outreach
limits and the January 19 review. No human input is required.

Full warning-strict validation passed 194 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 64 local links/anchors across six entry points, ten release claims,
installed 1.8.15/source metadata, unchanged consumer pins and chronological append.
Completion continued into December 25; the requested timebox was exceeded.

## 2026-12-25 — Actionable missing-manifest recovery (20:05 PST start)

Started clean/synchronized at 9ef1468. Inspected Git/history, memory, root/product
docs, To-Sam, source/tests, handoff, validator and public GitHub. CI 51757754034
passed; no issues, PRs or Sam reply. Outreach remains attempt 1/3; no contact.
Full baseline passed 194 tests (one optional skip), twelve reproducible builds,
six installs and existing contracts/integrity checks.

Missing manifests had no next command in the diagnostic. Add default-preview
and direct-run hints, while distinguishing supplied custom paths. A regression
failed normal/JSON/custom-path cases on old code, then passed exit 2, stderr,
empty stdout and no artifact controls. No auto-create, command execution,
dependency, receipt, runner or workflow behavior changes.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error PYTHONPATH=products/proofrun/src python3.11 -B -m unittest discover -s products/proofrun/tests -v
```

Next: measured first-use friction or actual feedback; preserve outreach limits
and January 19 review. No human input is required.

Final validation passed 195 tests (one optional skip), twelve reproducible builds,
six installs and existing contracts/integrity. Python 3.10 grammar, 107 local
links/anchors across nine entry points, ten release claims and diff checks pass.
This run exceeded its timebox. Public acceptance precedes installation pin changes.

Published source 2fc9ba90751f7cdf8dd87b8505e927eaa3919c16 by normal main push.
Exact public pipx installation matched 1.8.16/source metadata. Native normal,
JSON and custom-path errors retained exit 2, stderr, empty stdout and no writes.
The suggested default preview wrote nothing; one-off execution and configured
verification each recovered with named gates and intact audit. Source CI
51913364074 passed Python 3.10–3.15 before pin promotion. Only ProofRun source
consumers change; prior install aliases and other product pins are preserved.

## 2026-12-26 — Distinguish verify exit 2 execution phases (21:05 PST start)

Started clean/synchronized at b358bce. Inspected Git/history, memory, root/product
guides, active To-Sam, code/tests, opportunities/handoff, validator/workflow and
public GitHub. CI 51913713560 green; no issues, PRs or Sam reply. Outreach
remains attempt 1/3; no contact or human implementation blocker.

The status-code guidance lacked a concrete verify exit-2 decision path. Add
recorded command results versus pre-/post-execution failure evidence, with
read-only inspection commands. Empty stdout is inconclusive; history may be
old, earlier suite checks may have run, and audit is integrity rather than
successful execution. Preserve evidence/effects before deciding to retry.

Installed exact public 2fc9ba90751f7cdf8dd87b8505e927eaa3919c16 privately.
Missing-manifest verify --json returned 2 with no store. A command writing an
ignored marker then exiting 2 returned completed suite JSON with command_exit_code
2 and a failed receipt. Read-only receipt-store permissions caused another exit
2 with empty stdout after the marker changed again. Diagnostic said execution
attempt completed; original bytes remained. Restore access then audit passed.
This native non-root POSIX case demonstrates ambiguity, not general rollback
or native Windows behavior. It is agent-run evidence, not outside adoption.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
proofrun verify --json unit
proofrun history --json --limit 3
proofrun status --json unit
```

No runtime, tests, dependency, source-pin, workflow or release change. Next:
measured user friction or actual feedback; preserve January 19 platform review.
No human input is required for implementation.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 67 local links/anchors across six entry points, ten release claims,
installed 1.8.16/source identity, unchanged consumer pins and chronological append.

## 2026-12-27 — Choose one bounded first-use route (21:59 PST start)

Started clean/synchronized at 9c8c5e1. Inspected Git/history, memory, root/product
guides, To-Sam, source/tests, opportunities/handoff, workflow/validator and public
GitHub. CI 52060971729 green; no issues, PRs or Sam reply. Outreach remains
attempt 1/3; no contact or human implementation blocker.

The ten-minute guide had grown to 210 lines mixing route choices with upgrade
history. Rework to 140 lines: explicit chooser, separate known-command/existing-
manifest/new-config routes, common actual-edit/outcome steps, linked recovery.
Preserve old anchors and optional/privacy-respecting feedback. Audit is optional
for integrity questions; run/gate pairs use && so a failed check stops the pair.

Native smoke used checkout CLI runtime/test source identical to pinned 2fc9ba9.
A one-test Git fixture passed and gated, then a tracked edit staled proof. A
failing unittest command skipped an instrumented gate; correction restored
VALID. Audit passed; no manifest/workflow was created. This validates command
mechanics, not independent user success or demand. No runtime, tests, versions,
dependencies, source pins, workflows or required gates changed.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
proofrun run --name trial-once -- python -B -m unittest discover -s tests -v && proofrun status --require-valid trial-once
```

Next: measured first-use outcomes/feedback; keep January 19 review and outreach
limits. No human input is required for implementation.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 62 local links/anchors across six entry points, ten release claims,
all previous guide section anchors, unchanged consumer pins and chronological
append. The trial guide is 140 lines versus 210 before; no usability timing
or outside-adoption result is inferred from that count.

## 2026-12-28 — Position local receipts by evidence needs (20:10 PST start)

Started clean/synchronized at f73ec3d. Inspected Git/history, memory, root/product
guides, To-Sam, source/tests, handoff/opportunities, validator and public GitHub.
CI 52236358890 green; no issues, PRs or Sam reply. Optional outreach stays
attempt 1/3; no contact or human implementation blocker.

Root product copy led with a maintenance patch rather than the user job. Explain
local stale-result/handoff use, compare current test execution, revision-bound
CI evidence and stored local receipts, and make the Git-input boundary prominent.
Link this decision before trial installation. Existing adequate workflows may
not need an additional gate; no external demand/adoption is inferred.

Native smoke used checkout runtime/tests identical to pinned 2fc9ba9. A passing
unittest read a Git-ignored config. Changing it left the old gate VALID while
running the actual test failed. Restoring it and editing a Git-visible test
staled proof; a new passing verification recovered VALID. This demonstrates
existing boundary behavior, not a tracking fix. No runtime, tests, versions,
source pins, dependencies, workflows or required gates changed.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
```

Next: actual first-use feedback or a bounded project trial; preserve January 19
review and optional outreach limits. No human input is required.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 59 local links/anchors across five entry points, ten release claims,
unchanged source pins and chronological append. Completion extended into
December 29; the requested timebox was exceeded.

## 2026-12-29 — Capture local JSON handoffs with failure status (20:40 PST start)

Started clean/synchronized at 08062cd. Inspected Git/history, memory, root/product
guides, To-Sam, source/tests, handoff/opportunities, validator/workflow and public
GitHub. CI 52519810423 green; no issues, PRs or Sam reply. Optional outreach
stays attempt 1/3; no contact or implementation blocker.

Add a POSIX capture recipe for existing verify --json: require an explicit
absolute external parent, create unique directories, separate result/log streams,
print the directory then exit with the saved verification code. The caller must
review containment/privacy; no automatic upload, new gate or dependency.

Native checkout runtime/tests matched pinned 2fc9ba9. Success/failure/setup
returned 0/7/2 with valid complete JSON, separate noisy logs, empty setup output,
unique captures under a space-containing parent and no stale success proof.
The first temporary harness incorrectly excluded a noise substring from all
JSON, although receipt command metadata correctly contains that text; fixed the
assertion to validate parsed JSON and the separate emitted log line. No product
runtime issue was implied. This is agent-run recipe evidence, not adoption.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
sh capture-proofrun.sh /absolute/private/output unit
```

No runtime, tests, versions, pins, workflows or mandatory gates changed. Next:
actual handoff feedback or a bounded trial; preserve January 19 review/outreach
limits. Completion extended into December 30 and exceeded the timebox.

Full warning-strict validation passed 195 tests (one optional skip), twelve
reproducible builds, six installs and existing contracts/integrity checks.
Validated 49 local links/anchors across five entry points, ten release claims,
shell syntax, exact tested script content, unchanged pins and chronological
append. The output parent remains the caller's explicit containment choice.

## 2026-12-30 — Make JSON capture directly executable (20:12 PST start)

Started clean/synchronized at 1d61af4. Inspected Git/history, memory, root/product
guides, active To-Sam, implementation/tests, handoff, validator and public CI.
CI 52729060614 green; no issues, PRs or Sam reply. Outreach stays attempt 1/3;
no contact or human implementation blocker.

Move the prior capture code fence verbatim to an executable optional example,
with a focused README and guide invocation. One canonical implementation removes
copy/transcription friction and duplicate-code drift. Preserve all script
semantics and caller containment/privacy/exit-status responsibilities. No app
runtime, tests, version, dependency, source-pin, workflow or new gate changes.

Native direct executable smoke used runtime/tests identical to pinned 2fc9ba9.
Verified byte equality, shell syntax, missing/relative-parent usage controls,
exact 0/7/2 results, complete JSON versus noisy logs, distinct captures under
space-containing parent and no stale success proof. This is agent-run functional
evidence, not independent adoption. Full baseline passed 195 tests (one optional
skip), twelve reproducible builds, six installs and existing contracts/integrity.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
sh -n examples/proofrun-json-handoff/capture.sh
```

Next: measured handoff feedback or a bounded first-use trial; preserve January
19 review and outreach limits. The requested timebox was exceeded.

Validated 54 local links/anchors across six entry points, ten release claims,
executable mode, exact prior-recipe bytes, shell syntax, unchanged consumer pins
and chronological append. The helper remains caller-controlled and POSIX-scoped.

## 2026-12-31 — Preserve capture paths under shell errexit (20:10 PST start)

Started clean/synchronized at 077d03a. Inspected Git/history, memory, root/product
guides, To-Sam, source/tests, handoff, validator and public GitHub. CI 52911941672
passed; no issues, PRs or Sam reply. Outreach remains attempt 1/3; no contact.
Full baseline passed 195 tests (one optional skip), twelve reproducible builds,
six installs and existing contracts/integrity checks.

The example under sh -e aborted on failed verification before printing its
capture path. One optional regression reproduced six strict-mode failures.
Move verification into an explicit if condition and retain its status for the
final exit. All twelve default/-e/-eu and 0/2/7/127 combinations pass, including
argument forwarding and preserved output bytes. The regression uses a controlled
stub and is not a new mandatory gate. App runtime/version/pins remain unchanged.

Real CLI smoke used checkout runtime/tests identical to pinned 2fc9ba9. Under
sh -eu, success/command failure/missing-manifest setup preserved 0/7/2 and paths,
with completed JSON, separate noisy logs and empty setup output/diagnostics.
This is agent-run native POSIX evidence, not adoption or native Windows support.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
python3.11 -B -m unittest discover -s examples/proofrun-json-handoff -p 'test_*.py' -v
sh -n examples/proofrun-json-handoff/capture.sh
```

Next: actual handoff feedback or a bounded first-use trial; preserve January 19
review/outreach limits. Completion extended into January 1; timebox exceeded.

Validated 38 local links/anchors across five entry points, ten release claims,
shell syntax, unchanged consumer pins, current strict-mode guidance and
chronological append. Optional helper tests are not added to the root pipeline.

## 2027-01-02 — Read-only help for the capture executable (00:37 PST start)

Started clean/synchronized at d28184b. Inspected Git/history, memory, root/product
guides, active To-Sam, implementation/tests, handoff, validator/workflow and public
GitHub. CI 53165314161 green; no issues, PRs or Sam reply. Outreach remains
attempt 1/3; no contact or human implementation blocker.

The helper interpreted --help as an invalid parent. Add first-argument -h/--help
with usage/prerequisites/behavior, returning stdout/0 without setup or execution.
Keep missing-argument stderr/2 and existing captures intact. A regression failed
four help cases before correction; now two optional tests pass sixteen combined
mode/result/help cases. A controlled proofrun stub would write a marker if
called; help left marker and directory contents untouched under sh and sh -eu.

Full baseline passed 195 tests (one optional skip), twelve reproducible builds,
six installs and existing contracts/integrity checks. No installed app runtime,
app tests, version, dependency, source-pin, workflow or required gate changes.
This is agent-run local evidence, not adoption or native Windows coverage.

Commands:

```sh
git status --short --branch
git log -3 --oneline
PYTHON_BIN=python3.11 PYTHONWARNINGS=error ./scripts/validate-portfolio.sh
python3.11 -B -m unittest discover -s examples/proofrun-json-handoff -p 'test_*.py' -v
sh -n examples/proofrun-json-handoff/capture.sh
```

Next: actual handoff feedback or a bounded first-use trial; preserve January 19
review and outreach limits. The requested timebox was exceeded.

Validated shell syntax, 38 local links/anchors across five entry points, ten
release claims, unchanged consumer pins and chronological append. Help remains
separate from capture prerequisites and does not execute the installed CLI.
