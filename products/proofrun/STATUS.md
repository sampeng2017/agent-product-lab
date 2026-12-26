# ProofRun status

> Current frozen release: ProofRun v1.8.16.
> The original v1.8.1 MVP was frozen on 2026-08-20. Active portfolio direction
> lives in the root `STATUS.md`.

## Diagnostic correction on 2026-12-25

Missing manifests now suggest safe default preview and one-off commands. One
regression covers normal/JSON/custom-path errors, exit 2, empty stdout and no
artifacts. Receipt and runner behavior remain unchanged.

## Runner correction on 2026-12-23

A pytest-only function fixture declaring pytest in tests/requirements.txt selected
unittest and exited 0 with zero tests. Recognize direct declarations in all four
conventional requirement files. Two regressions cover twenty positive variants
and comment/name controls. Existing configs and core receipt behavior remain.

Fresh validation passed 194 portfolio tests (one optional skip); Python 3.14
passed 102 focused tests (one optional skip). Exact public source
aa16e12d5e5fed157e0e868a1cd6f740f3570a83 passed native failing/passing pytest,
gate, audit, preview and existing-file checks; CI 51515943562 passed all six
Python jobs. Installation pins select this source.

## Scaffold correction on 2026-12-18

- A pinned Tomli-W trial reproduced collection failure in a fresh environment
  using the generated pytest-only dependency step: tomli_w was not installed.
- Detect tests/requirements.txt alongside existing root requirement files, and
  include the local package when setup.py or a standard build-system header
  marks a Python project. Reviewable workflow generation executes no build.
- Three regressions cover packaged pytest, setup.py unittest without execution,
  and tool-only/commented pyproject markers. Conventional detection is heuristic;
  custom layouts/explicit commands remain the user's responsibility.
- Corrected setup restored 269 upstream tests plus two expected failures locally.
  This is an agent-run trial, not evidence of maintainer use or full upstream CI.
- Schema, hashing and existing evidence comparisons remain unchanged.
- Focused suites passed 100 tests on Python 3.11/3.14 (one optional skip);
  portfolio validation, exact public real-project acceptance and six hosted
  Python jobs passed. Pins select source cae236a42ada90f067511b86d2fadcb863c35db6.

## Correctness patch on 2026-12-17

- Reproduced false-valid tracked proof for a literal filename `:(exclude)*`:
  Git interpreted it as a selection pattern and omitted its later edits.
- Give snapshot Git subprocesses a copied environment with literal pathspecs
  enabled and conflicting glob/noglob/icase selectors removed. Keep the parent
  and verification-command environments and relative Git context unchanged.
- Tag tracked fingerprints literal-diff:. Older dirty-tracked receipts need
  fresh verification once; history, fields and seals are not rewritten.
- Four regressions cover root/nested/staged drift and mutation, wildcard path
  isolation in fallback, inherited selectors and prior raw-diff proof.
- Preserve raw-diff driver suppression, six-call batching, schema v5, current
  untracked fingerprints and existing snapshot-error behavior.
- Focused suites passed 97 tests on Python 3.11/3.14 (one optional skip);
  portfolio validation, five real old/new installed histories and six hosted
  Python jobs passed. That run selected source 8f5ff5e43f8a274dadbaf99ee30b8b3e8499f6be.

## Correctness patch on 2026-12-16

- Reproduced false-valid tracked proof under textconv and external diff drivers
  that print the same output for different file bytes.
- Disable those presentation programs for batched diff/name scans and per-path
  fallback, both worktree and index; no repository configuration changes.
- Mark tracked change digests raw-diff:. Older dirty-tracked receipts become
  stale once; preserve fields/seals/history and run fresh verification.
- Four regressions cover converter drift, driver-hidden mutation, fallback,
  legacy comparison and presentation-program non-execution. Keep six Git calls
  for normal tracked snapshots, schema v5 and current untracked fingerprints.
- Git status/normalization and non-atomic snapshot boundaries remain.
- Focused suites passed 93 tests on Python 3.11/3.14 (one optional skip);
  portfolio validation, seven real old/new installed histories and six hosted
  Python jobs passed. That run selected source 354969b40830fb7bd0533992c9e59598d76057ec.

## Correctness patch on 2026-12-15

- Reproduced false-valid evidence after removing owner-execute permission from
  a previously passing untracked script; direct execution then failed.
- Include POSIX owner-execute state in untracked regular-file fingerprints,
  reading metadata from the content handle. Retain streaming, symlink behavior,
  schema v5 and existing input-snapshot failure diagnostics.
- Tag both executable/non-executable modes. Older POSIX receipts containing
  untracked regular files become stale once; preserve their bytes/seals and
  rerun verification. Read-only history/audit remain available.
- Four regressions cover both directions under both core.filemode settings,
  in-check mutation, older fingerprint compatibility and metadata failure.
- Other permission bits and native Windows mode semantics remain outside scope.
- Focused suites passed 89 tests on Python 3.11/3.14 (one optional skip);
  portfolio validation, real old/new installed receipt acceptance and six hosted
  Python jobs passed. That run selected source 8d7150d32a3ddc498fdaec423e6fd4b1f51a175b.

## Correctness patch on 2026-12-14

- Reject JSON nulls, arrays and scalars as receipt records, naming the file and
  physical line. Old readers could crash; array tails could accept an append
  that reported success but left audit unusable.
- Share the check across history readers and append under the existing lock.
  Reject before mutating the candidate receipt or history bytes.
- Keep accepted legacy objects, blank lines, schema v5, hashes and framing.
  No full field-schema validation, automatic repair, command preflight or retry.
- Three regressions cover all non-object JSON types, read commands, preservation,
  legacy acceptance and truthful execution-before-persistence diagnostics.
- Focused suites passed 85 tests on Python 3.11/3.14 (one optional skip);
  portfolio validation, exact public pipx acceptance and six hosted Python jobs
  passed. That run selected source ac1ee6682fc5c4d2d4bed35392b88315fa1bdea6.

## Correctness patch on 2026-12-13

- Reproduced a valid, auditable final JSON record without a newline becoming
  unreadable after a successful append joined two records on one physical line.
- Add an LF separator only when a nonempty accepted history lacks a final LF,
  under the existing exclusive lock. Preserve every old byte/hash and native
  new-record line endings; empty/LF/CRLF stores keep normal behavior.
- Concurrent writers, Unicode/unsealed legacy input, trailing whitespace,
  malformed-tail rejection and tail-read errors have regression coverage.
- No truncation, value rewrite, schema migration or corruption repair. Input
  fingerprints, check execution and store-error uncertainty remain unchanged.

## Correctness patch on 2026-12-12

- Reproduced a command running before read-only receipt persistence raised an
  uncaught PermissionError. Preparation/read/lock errors could also traceback.
- ReceiptStoreError now gives CLI setup 2 with storage context and identifies
  preparation-before-execution versus persistence-after-execution-attempt.
- Persistence is explicitly unconfirmed: failures can leave partial or complete
  data. Preserve/audit after repair; never assume no receipt or blindly rerun.
- Keep successful bytes, schema v5, sealing/locking scope and prior history.
  No automatic truncation, permission repair, retry or store format migration.

## Correctness patch on 2026-12-11

- Reproduced uncaught PermissionError/executable-format OSError and missing
  command context for embedded-NUL ValueError. Run/library execution failures
  could produce tracebacks; verify's old ValueError diagnostic was generic.
- Wrap only OS/ValueError failures around command execution in CheckExecutionError;
  CLI returns setup exit 2 with check/executable context and repair guidance.
- No receipt is fabricated for incomplete execution; prior/completed suite
  receipts remain. Missing-command exit 127 and actual child exits stay recorded.
- Preserve subprocess execution/cleanup, snapshots, schema v5 and input hashes.
  No automatic permission repair, shell fallback or repeated command execution.

## Correctness patch on 2026-12-10

- Reproduced VALID evidence after unreadable tracked/untracked contents changed.
  Untracked I/O errors used a stable sentinel; failed Git diffs could leave empty
  path digests while repository metadata remained available.
- Raise InputSnapshotError and return CLI setup exit 2 instead. Require a
  successful batch or complete per-path fallback; keep recoverable fallback.
- Initial snapshot failure runs no affected check or receipt append. Final
  failure reports the command already ran and its exit, preserves effects, and
  appends no incomplete receipt. Existing history is unchanged.
- Status/report cannot claim current validity without complete input inspection.
  Audit/history/help/preview remain available. Successful digests, schema v5,
  nested/symlink behavior and normal command-failure handling remain.

## Correctness patch on 2026-12-09

- Reproduced false VALID after an untracked symlink switched between equal-byte
  destinations. Broken/directory link retargets also retained unreadable sentinels.
- Hash link target text with an explicit symlink type tag, without opening the
  destination. File/link transitions, status drift and check mutations are detected.
- Keep regular-file digests, schema v5, chain history, root/nested lookup and Git
  process counts. Earlier untracked-link receipts need fresh verification.
- Destination bytes are covered only when Git-visible under their own paths.
  Ignored/external contents are outside the Git-state boundary, as for tracked links.
- Live symlink fixtures require POSIX permissions and skip Windows; no native
  Windows or junction coverage is inferred.

## Correctness patch on 2026-12-08

- Reproduced unchanged fingerprints and valid gates after tracked/untracked
  content edits when invoked inside a package directory of a parent Git tree.
- Discover the working-tree root, read untracked bytes from it, and translate
  root-relative status paths for Git diff while retaining invocation context.
  Force root-relative diff output despite diff.relative configuration.
- Commands and local manifest/store lookup stay in the invocation directory.
  Evidence/drift paths cover the whole Git working tree. Schema v5 and ordinary
  root fingerprints stay; old nested receipts need fresh verification, not deletion.
- Normal tracked snapshots now use six Git processes including root discovery,
  still constant in file count; one status scan remains. Invalid root discovery
  yields unavailable context, preserving fail-closed status behavior.

## Correctness patch on 2026-12-02

- Reproduced a missing-Git traceback in run, verify, JSON verify, strict status,
  and report with Git absent from PATH.
- Wrap only OS process-start errors from Git in a dedicated error; the public
  CLI returns setup exit 2 and a Git/PATH/directory-access diagnostic.
- Initial snapshot failure runs no check and appends no receipt. Offline help,
  audit, history, and initialization preview remain available without Git.
- Preserve schema v5, receipt hashes/history, ordinary command failure handling,
  and the separate unavailable-repository stale gate from 1.8.2.
- Added real child-CLI missing-PATH and portable permission-error regressions.

## Correctness patch on 2026-10-21

- Reproduced run/verify followed by a false VALID gate in a non-Git directory,
  including after a file edit. Both unavailable snapshots bypassed drift checks.
- Assessment now requires available recorded and current Git state. Unbound
  or currently unavailable evidence is stale; --require-valid exits 1.
- Preserve command-result recording, default informational status exit 0,
  schema-v5 receipts and hashes, consistent audit, and unborn Git repositories.
- A fresh Git-bound receipt can supersede an unbound one without deleting
  history. Temporary loss of Git access does not rewrite a bound receipt.
- Added non-Git CLI/JSON/report/history-preservation and availability-recovery
  regressions. Promoted only this correctness patch to 1.8.2.

## Original frozen-product snapshot (2026-08-20)

The sections below preserve the original release record, including deployment
notes superseded by the root README and current installation guide.

## Current product idea

ProofRun is a local-first CLI that records verification receipts for existing
development commands and binds them to the exact Git working state they covered.

## Current product shape

The dependency-free Python CLI has seven commands: `init`, `run`, `verify`,
`status`, `audit`, `report`, and `history`. `init` detects a single Python,
Node.js, Rust, or Go project (or accepts an explicit command), writes a starter
manifest, and can generate the proven GitHub Actions integration when given a
concrete pip install source. Node detection requires a real test script and
chooses npm, pnpm, Yarn, or Bun from `packageManager` or unambiguous lockfile
evidence instead of blindly assuming npm. Generated CI for detected Node
projects now sets up Node.js, pnpm, Yarn/Corepack, or Bun as appropriate and
installs dependencies, choosing a lockfile-strict install when possible. It
preflights every target and refuses to overwrite existing configuration unless
`--force` is explicit. A dry-run mode exposes the chosen command and
create/overwrite actions without changing disk; its versioned JSON form also
includes the exact generated content for agent inspection. Detected Python
scaffolds choose `python3` or `python` from the interpreter
family running ProofRun, suppress bytecode writes, and disable pytest's cache
provider so incidental test-runner artifacts do not invalidate fresh proof.
Generated Python CI installs detected `requirements.txt`,
`requirements-dev.txt`, and `requirements-test.txt` inputs, plus pytest when
that runner is selected, before ProofRun snapshots repository state.
Detected Rust scaffolds route Cargo build output to
`.proofrun/cargo-target` through a recorded manifest environment override, so a
repository does not need to ignore `target/` before its first verification.
Receipts
stay in append-only JSON Lines under the ignored `.proofrun/` directory. Manifest
checks can run from distinct repository subdirectories with explicit
environment overrides, sequentially or with bounded `--jobs N` concurrency.
Parallel suites report results in manifest order and append receipts in
completion order. `verify --json` emits a
versioned suite document with complete receipts and explicit skip accounting;
check output moves to standard error so standard output remains valid JSON.
Schema-v5 receipts preserve the execution context, pre/post Git snapshots, the
real command exit code, file-level drift and in-command mutation details,
canonical SHA-256 hashes, and links to prior receipts. A passing check that
changes repository state is rejected with exit 1, so its post-command snapshot
cannot silently claim evidence for code the check did not fully verify.
A named `status --require-valid` selection now acts as a process gate: missing
proof is represented explicitly, while stale, missing, or empty-store
assessments return a nonzero exit code without changing normal status behavior.
A repository-local OS lock
serializes the load-link-append critical section so concurrent writers preserve
one ordered chain without serializing command execution; readers coordinate
with the lock for consistent snapshots. Status explains whether evidence still
applies, audit detects local receipt-chain damage, and report packages both
views into a Markdown handoff.
Human status and reports cap invalidating paths at 10 by default with explicit
overflow counts; structured JSON remains complete.
Git metadata, branch/head discovery, and changed-path enumeration now use one
NUL-safe porcelain-v2 snapshot instead of multiple full-tree scans. Exact
untracked content hashes are streamed in bounded-memory chunks; normal-path
fingerprints remain byte-compatible with earlier receipts.
Tracked patch fingerprints are also batched: one patch and one NUL-safe name
scan for each of the working tree and index replace two Git subprocesses per
changed path. ProofRun splits the unchanged patch bytes back into per-file
digests and retains the legacy path as a compatibility fallback when unusual
Git output cannot be framed safely.
The checked-in GitHub Actions workflow now exercises this full contract on
pushes and pull requests: it preserves structured output and a Markdown report
as run evidence, publishes the report as the job summary, and finishes with a
named validity gate.

## Completed today

- Checked Git history/status, all product and handoff documentation, tests,
  implementation, automation memory, and `To-Sam/`; the optional remote request
  remains unanswered and local work continued without blocking.
- Attempted native pnpm and Yarn workflow adoption through the installed
  Corepack runtime. Both package-manager downloads were blocked by the host's
  registry certificate chain, while the installed Bun runtime remained usable.
- Inspected the current official pnpm setup contract and active v6 regressions,
  finding that generated workflows relied on action-side inference that can
  ignore a repository's declared pnpm version.
- Parsed and retained declared Node package-manager versions, rejected malformed
  declarations without `manager@version`, and made generated pnpm setup pass the
  declared version explicitly. Structured init previews now expose the version.
- Added declared-version, integrity-suffix, malformed-declaration, workflow, and
  preview regressions. The suite grew from 52 to 53 tests and the package
  version is now 1.8.1.

## Changed since the previous run

Generated pnpm CI now deterministically honors the version already declared by
the adopter. Previously, ProofRun omitted the setup action's version input for a
declared project and trusted action-side inference; current upstream v6 issues
show that inference can select the wrong pnpm release. Lockfile-only pnpm
projects retain the documented explicit `latest` fallback.

## Known issues and incomplete work

- Hash chaining is tamper-evident, not authenticated: someone able to rewrite
  the entire local store can recompute the chain. There is no signing key or
  external checkpoint yet.
- Schema-v1/v2 receipts before the first sealed receipt remain unsealed legacy
  evidence; only the legacy tail referenced by the first sealed entry is
  directly protected from later modification.
- Exact fingerprinting still reads all untracked file contents and is linear in
  their total byte size, although reads are now streamed in bounded memory.
- Batched tracked diffing passes all changed paths as Git pathspec arguments;
  extremely large path sets may approach the operating system command-line
  length limit. The compatibility fallback also remains intentionally slower
  for diff-driver or merge output that cannot be mapped one block per path.
- Environment overrides are intentionally stored verbatim for reproducibility;
  users must not place secrets in manifests or publish reports containing them.
- Output written directly by parallel child commands can interleave on the
  terminal; ProofRun's own per-check summaries remain ordered.
- Checks that mutate shared files may race when run in parallel. `--jobs 1`
  remains the safe choice for suites whose commands are not independent; safe
  mutation detection can conservatively reject a check because another parallel
  check changed repository state during its execution window.
- Structured verification intentionally preserves check standard error as live
  terminal output; parallel checks can still interleave those diagnostics.
- Pre/post fingerprinting necessarily performs exact Git-state inspection at
  both check boundaries; the metadata scans are consolidated, but content bytes
  must still be read twice when large untracked inputs remain unchanged.
- Mutation detection compares Git-visible state at check boundaries; ignored
  files and transient changes fully restored before exit are not detected.
- The example workflow targets GitHub.com and current GitHub-hosted runners;
  its `upload-artifact` version is not compatible with GitHub Enterprise Server.
- The workflow has been syntax-checked and its ProofRun command sequence was
  executed locally, but no hosted GitHub Actions run is recorded yet.
- ProofRun does not yet have a configured remote or tagged public/private pip
  install source, so generated CI requires the adopter to pass `--ci-install`.
- Project detection is intentionally narrow and has only local fixture coverage;
  real-world monorepos and nonstandard test layouts require an explicit command.
- Native Rust adoption remains unverified on this host because Cargo is not
  installed. The generated build-output redirect has executable integration
  coverage using a deterministic Cargo stand-in. Cargo may still create or
  update `Cargo.lock`; adopters should stabilize that Git-visible input before
  verification rather than having ProofRun hide it.
- Python workflow dependency discovery intentionally recognizes only
  `requirements.txt`, `requirements-dev.txt`, and `requirements-test.txt`.
  Projects using extras, lock tools, or nonstandard files still need a manually
  tailored workflow after scaffolding. Minimal pytest workflows without a
  requirements constraint install the current pytest release.
- Lockfile-only pnpm, Yarn, and Bun projects do not provide an exact
  package-manager version. Generated CI can provision them, but the setup tool's
  current default is used; add a `packageManager` declaration to pin the tool.
- Native pnpm and Yarn end-to-end adoption remain unverified on this host because
  Corepack cannot validate the local registry certificate chain. Workflow
  rendering and package-manager selection remain covered without downloads.
- Package-manager setup is inferred only for automatically detected Node
  presets. Explicit custom commands are intentionally opaque, so adopters must
  add any required runtime/dependency setup to the generated workflow.
- A detected Node project without a lockfile uses the manager's normal install
  command, so dependency resolution is not reproducible until a lockfile is
  committed.

## Recommended next step

After Sam provides the requested remote, configure it, push the repository,
create a versioned installation reference, and validate the checked-in workflow
on hosted GitHub Actions. If the remote remains unavailable, run the Rust
adoption fixture with a native Cargo runtime when one becomes available;
otherwise complete native pnpm and Yarn fixtures when their runtimes can be
provisioned, then add a real Bun init-to-proof fixture with the installed runtime.

## Important decisions

- Local-first and zero runtime dependencies remain the initial wedge.
- Git porcelain v2 with `-z` is the single source for head, branch, dirty state,
  and changed paths. Content hashing remains exact, uses filesystem byte
  encoding for paths, and streams files rather than allocating them whole.
- Tracked state uses batched patch plus NUL-safe name output for the working tree
  and index. Patch blocks are hashed byte-for-byte in Git's matching name order;
  a framing mismatch triggers the legacy per-path algorithm for that scope.
- Bootstrap detection only succeeds for one recognized ecosystem; ambiguity or
  no match requires the user to state the verification command explicitly.
- Detected Python bootstrap mirrors the running interpreter's portable launcher
  family. `-B` prevents bytecode writes and pytest's cache provider is disabled
  because generated verification must not make its own clean proof stale.
- Generated Python workflows install conventional requirements files in stable
  base/development/test order and explicitly install pytest for a detected
  pytest preset. Setup remains outside ProofRun verification, and unfamiliar
  Python dependency conventions are not guessed.
- Detected preset environment overrides are rendered as manifest env tables and
  exposed in structured previews. Rust uses this path for `CARGO_TARGET_DIR`,
  while `Cargo.lock` stays Git-visible because it is verification input rather
  than disposable build output.
- Node bootstrap requires a real `scripts.test`; `packageManager` is
  authoritative when present, one recognized lockfile family is the fallback,
  and conflicting lockfile families require an explicit command. Declarations
  must use `manager@version`; an integrity suffix is retained in `package.json`
  but omitted from the setup action's semantic version input.
- Automatically detected Node presets carry package-manager and lockfile
  metadata into workflow rendering. Generated CI provisions the corresponding
  tool and installs dependencies before ProofRun snapshots verification state;
  explicit commands do not trigger inferred setup.
- Declared pnpm versions are sent to `pnpm/action-setup` explicitly rather than
  relying on its package metadata inference; lockfile-only projects request
  `latest` because no authoritative version is available.
- Detected Node workflows pin Node.js 24 and action majors. Lockfiles select
  strict installs; without a lockfile, normal install semantics are explicit.
- Scaffold target conflicts are checked as a group before any write. Existing
  files require explicit `--force`, and generated CI requires an explicit,
  single-line pip install requirement for ProofRun.
- Init dry runs use the exact same validated scaffold plan as real writes. Human
  output summarizes command and target actions; versioned JSON additionally
  carries exact contents, and JSON is intentionally unavailable in write mode.
- A successful command that changes Git state is a rejected proof with exit 1;
  intentional mutators should run before a separate verifier. Failed mutators
  preserve the command's original nonzero exit code.
- Check working directories are relative to the repository invocation root and
  cannot escape it, including through symlinks.
- All selected check contexts are validated before suite execution to avoid
  partial evidence caused by a manifest configuration error.
- Receipts record only configured environment overrides, not the inherited host
  environment, balancing reproducibility with machine-data exposure.
- Receipt locks are sibling files managed by the operating system and remain
  present for reuse; lock ownership, and therefore writer exclusion, is
  automatically released when the process closes or exits.
- Check execution stays outside the receipt lock to preserve concurrency; only
  chain-tail reading, sealing, and append are serialized.
- `verify --jobs N` accepts positive integers and defaults to one; at most `N`
  checks are submitted at a time.
- Parallel result summaries follow manifest order for stable output, while the
  hash chain follows actual receipt completion order.
- Structured verification uses a separately versioned schema, includes full
  receipts, and preserves the same manifest ordering and process exit code as
  human output.
- Named status selection follows the caller's order and represents unknown
  names as missing evidence rather than treating them as invalid arguments.
- `status --require-valid` uses exit 1 for an unmet evidence requirement and
  preserves exit 2 for malformed input or receipt-store errors; without the
  flag, status remains informational and exits 0.
- In JSON mode, child standard output is redirected to standard error; child
  standard error already uses that stream, leaving standard output as exactly
  one parseable JSON document.
- Parallel fail-fast is observation-based: no new work is launched after a
  failure is seen, but already-started checks complete and retain their proof.
- CI evidence files belong outside the checkout so generating JSON and Markdown
  cannot change the repository state covered by a verification receipt.
- Report, artifact, and proof-gate steps use GitHub's `always()` condition so
  diagnostics survive a failed verification; the suite exit and final audit or
  named status gate can each fail the job.
- The repository workflow grants only `contents: read` and pins the current
  supported major versions of GitHub's official checkout, Python setup, and
  artifact actions.
- Unix readers use shared locks for concurrent snapshots; Windows readers use
  the platform's short exclusive file lock because its standard library does
  not expose a shared mode.
- Path limits are presentation-only, apply across tracked paths before
  untracked paths in stable order, and never truncate receipt or JSON data.
- Evidence is invalidated by commit or working-tree changes, age, or a broken
  receipt chain, and permanently rejected when the check itself mutated the
  repository.
- Sam's suggestion to pivot once improvement ideas are exhausted is accepted;
  ProofRun continues for now because mutation safety and agent/CI adoption remain
  concrete product work, with the repository structure to be revisited at pivot.
- Receipts stay ignored by Git while product decisions and run handoffs are
  committed; schema changes remain backward-compatible at read time.
