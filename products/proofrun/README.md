# ProofRun

> **Portfolio status:** ProofRun v1.8.14 is the current frozen local MVP.
> The original v1.8.1 MVP moved into this product folder on 2026-08-20.
> Development commands below should be run from this directory.

ProofRun is a local-first verification receipt tool for developers working with
AI coding agents. It runs a check, records the result together with the current
Git state, and later tells you whether that evidence still applies to the code
in front of you.

The first prototype is dependency-free and intentionally small. Receipts stay
inside the repository under `.proofrun/` and are ignored by Git.

## Quick start

ProofRun requires Python 3.10 or newer.

For a bounded evaluation rather than a lab demo,
[try ProofRun on your own project](../../docs/TRY_PROOFRUN.md).
Report a useful result, a blocker, or a reason to stay with your existing workflow.

Install it using the [tested Git installation guide](../../docs/INSTALLATION.md#proofrun-1814).
The optional [pipx route](../../docs/INSTALLATION.md#install-cli-apps-with-pipx)
keeps the tool outside your repositories; verification still uses your project's
chosen command and environment.
In your own Git repository, preview the detected verification command and then
create evidence:

```sh
proofrun init --dry-run
proofrun init
proofrun verify
proofrun status --require-valid
proofrun audit
```

If your layout is not detected, provide the test command explicitly with
`proofrun init -- YOUR_COMMAND`. Existing configuration is preserved by default.

For a complete demonstration, [replay the stale-proof example](../../examples/proofrun-stale-proof/README.md).
It shows `VALID`, then `STALE` after a source edit, then `VALID` after another
verification. The demo uses installed ProofRun in a disposable Git repository.
For a pipx/command-only installation, pass `--installed-command` to that replay;
its default still uses ProofRun from the calling Python environment.

If tests pass but proof is rejected, or an export makes proof stale, use the
[diagnosis and recovery guide](../../docs/PROOFRUN_TROUBLESHOOTING.md).

### Develop from this checkout

```bash
cat > proofrun.toml <<'EOF'
[checks.unit]
command = ["/bin/sh", "-c", "PYTHONPATH=src python3 -m unittest discover -s tests -v"]
EOF

PYTHONPATH=src python3 -m proofrun verify
PYTHONPATH=src python3 -m proofrun status
PYTHONPATH=src python3 -m proofrun audit
PYTHONPATH=src python3 -m proofrun report --output .proofrun/report.md
PYTHONPATH=src python3 -m proofrun history
```

The report path above uses the default ignored evidence directory after
verification. A Git-visible report in the project root can itself stale proof;
confirm ignore/tracking state as described in the recovery guide.

For development from this checkout, either install it in editable mode or set
`PYTHONPATH`:

```bash
PYTHONPATH=src python3 -m proofrun run --name unit-tests -- \
  python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m proofrun verify unit
PYTHONPATH=src python3 -m proofrun verify --jobs 4
PYTHONPATH=src python3 -m proofrun verify --json
PYTHONPATH=src python3 -m proofrun status --json
PYTHONPATH=src python3 -m proofrun status --path-limit 5
PYTHONPATH=src python3 -m proofrun status --require-valid unit
```

`status` marks a successful receipt as `valid` only while all of these remain
true:

- Git state is available both in the receipt and for the current directory;
- inputs for the current snapshot can be fingerprinted completely;
- the receipt is newer than the selected maximum age;
- the Git commit is unchanged;
- tracked changes, untracked regular-file contents, and untracked symbolic-link
  targets/types are unchanged;
- on POSIX, untracked regular files retain their owner-execute permission bit.

Version 1.8.2 fixes a false-valid gate outside Git repositories. When Git starts
but either snapshot is unavailable, status reports `repository state unavailable` and
`--require-valid` exits 1. `run`/`verify` can still record a command result,
but that result alone is not Git-bound evidence. Enter the intended accessible
Git project and verify again; making Git available later cannot bind an old
unbound receipt retroactively. Unborn Git repositories remain supported.
The receipt schema, hashes, audit consistency, and informational status exit
are unchanged. A successful audit does not make unavailable Git evidence valid.

Version 1.8.3 reports an OS-level Git launch failure, including Git missing from
PATH, as a setup error (exit 2) with an actionable diagnostic rather than a
traceback. A failed initial Git snapshot does not run the verification command
or append a receipt. Help, audit, history, and initialization preview still work
without Git; their read/preview behavior is unchanged. This is distinct from
Git starting successfully but reporting an unavailable repository context.

Repository metadata and changed-path discovery use one NUL-safe Git status
snapshot. Untracked regular-file contents are hashed exactly in bounded-memory
chunks. Untracked symbolic links use their target text without reading the
destination, including broken links and links to directories.
Tracked working-tree and staged patches are collected in batches and split into
their original per-path byte ranges, reducing the normal tracked-change path to
six Git subprocesses including repository-root discovery, regardless of file
count. If unusual Git output cannot be split safely, ProofRun falls back to
exact per-path diffing.

Version 1.8.4 anchors file reads and diff paths to Git's working-tree root, even
when invoked from a nested package directory. Evidence covers the whole Git
working tree; drift and mutation paths are Git-root-relative. Commands, local
manifest/store lookup, and relative check directories still use the invocation
directory. No automatic directory change or manifest search is introduced.

Earlier nested-directory receipts may have missed content-only edits. Run fresh
verification after upgrading; existing history and audits remain readable.
Receipt schema v5 and ordinary repository-root fingerprints are unchanged.

Version 1.8.5 fixes untracked symbolic-link evidence. Retargeting a link now
stales its proof even if both destinations contain identical bytes, are
directories, or do not exist. Replacing a regular file with a link also changes
its state. Link digests in `untracked_files` carry a `symlink:` type prefix so
a regular file with the same bytes cannot be mistaken for a link.

The link's destination contents are not covered through the link: Git-visible
destination files are checked under their own paths, while ignored or external
destinations remain outside this Git-state boundary. If earlier evidence
includes an untracked symlink, upgrade and run fresh verification. Schema v5,
receipt history/audits and regular-file fingerprints are preserved.

Version 1.8.6 reports incomplete input snapshots as setup exit 2. Unreadable
untracked files/link text and unrecoverable tracked-file diff failures no longer
produce stable placeholder digests that can hide content changes. A batch diff
failure can still recover through complete per-path diffs.

If the initial snapshot fails, the affected check does not run or append a
receipt. If its final snapshot fails, the diagnostic says the command already
ran and includes its exit code; effects remain and no incomplete receipt is
appended. Earlier/concurrent checks may retain their own completed receipts.
Status/report also exit 2 when current inputs cannot be inspected, instead of
reporting valid evidence. History and audit remain usable without a snapshot.
Library callers receive `InputSnapshotError` for these input failures.

Restore input access or repair Git diff configuration, review any command
effects, then verify again. Keep existing history. Earlier receipts that used
unreadable placeholders need fresh verification after repair. Schema v5 and
successfully read file/link digests are unchanged.

Version 1.8.7 reports check execution setup failures without a traceback.
Permission-denied executables, invalid executable formats, invalid arguments
such as embedded NULs, and other OS execution errors return setup exit 2 with
the check name, executable and repair guidance. The affected check appends no
receipt, and earlier completed receipts remain intact. Library callers receive
`CheckExecutionError` for these failures.

Review the intended permissions, interpreter, arguments and directory access,
then verify again. Review any command effects before repeating work; no automatic
repair, shell fallback or retry is performed. JSON setup errors leave stdout
empty and report the diagnostic on stderr. Missing-command errors retain the
existing recorded exit 127; ordinary command exits, receipt schema v5, input
fingerprints and audit/history behavior remain unchanged.

Version 1.8.8 reports receipt-store preparation, read, lock and persistence I/O
failures as setup exit 2, without a traceback. A preparation failure before the
check is identified as not started. A storage failure after the execution attempt
includes its known command result and says receipt persistence is unconfirmed.
Library callers receive `ReceiptStoreError` for storage access failures.

The command may already have changed files or other systems. A failed append
can leave no new data, a partial record, or even a complete receipt before a late
error. Preserve the store, review effects, restore access and inspect history/
audit before deciding whether to repeat the check. ProofRun does not retry,
truncate, repair permissions or rewrite history automatically. A partial tail
can prevent normal history/audit parsing until investigated.

Successful receipt bytes, hash chains, schema v5, locking scope and input hashes
are unchanged. Read-only inspection also needs access to the sibling lock file.

Version 1.8.14 fixes generated Python CI setup for packaged projects and nested
test requirements. An [agent-run Tomli-W trial](../../docs/trials/2026-12-18-tomli-w.md)
reproduced import failures with the old pytest-only setup; installing the package
and declared test dependencies restored 269 passing tests and two expected
failures. Local project environments remain user-managed. Receipt schema and
fingerprints are unchanged; this release adds no upgrade staleness rule.

Version 1.8.13 treats Git-reported input paths literally. A tracked filename such
as `:(exclude)*` can no longer act as a Git selection pattern and hide its own
edits. Snapshot Git processes use their own literal-path environment; your
verification command still inherits the original Git path-selection settings.
Root/nested snapshots and the per-path fallback use the same selection rules.

Older receipts with dirty tracked paths become stale once after this upgrade:
they cannot establish that the recorded paths were selected literally. Preserve
the store and verify again; history/audit and old seals remain intact. Clean
tracked-only and current untracked-only comparisons remain compatible. See
[literal path and upgrade recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#a-tracked-filename-was-treated-as-a-git-pattern).

Version 1.8.12 fingerprints tracked changes with Git text converters and external
diff drivers disabled. A presentation program cannot hide a later edit or
in-check mutation, and ProofRun snapshots do not run those diff programs.
Normal Git commands and repository configuration remain yours.

Older receipts containing dirty tracked paths become stale once after this
upgrade, because their fingerprints may have come from a presentation driver.
Run fresh verification. Old history and seals remain intact; clean tracked-only
and current untracked-only fingerprints keep their comparison format. This is
still Git's input boundary, not every filesystem or dependency change. See
[diff and upgrade recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#git-diff-presentation-hid-a-tracked-edit).

Version 1.8.11 includes the POSIX owner-execute bit in untracked regular-file
fingerprints. Removing or adding that bit makes earlier proof stale; a change
during a check rejects its result. Other permission bits are outside this check.
It reads metadata from the same open file used for content hashing.

After upgrading on POSIX, older receipts containing untracked regular files
become stale once, because their content-only fingerprints cannot prove either
execute state. Run fresh verification; old records remain readable/auditable and
are not rewritten. Receipts without those inputs retain their comparison format.
Windows fingerprint behavior is unchanged; no native Windows mode coverage is
claimed. See [permission and upgrade recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#an-untracked-files-execute-permission-changed).

Version 1.8.10 rejects non-object JSON receipt records with their file and physical
line number. Read commands exit 2 without a traceback; append rejects the history
before modifying it. If a check already ran before persistence failed, review its
effects before retrying. Legacy object records remain accepted; this does not
validate every field or automatically repair a damaged store. See
[history recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#a-history-record-is-not-a-json-object).

Version 1.8.9 safely appends to valid receipt histories whose final JSON value
has no newline. The reader already accepts such files; the writer now adds the
missing line boundary before the next receipt while holding the exclusive lock.
All existing bytes, values and receipt hashes remain untouched. Empty files and
already-terminated LF/CRLF histories keep their normal append behavior.

This is append framing, not corrupt-history repair. A malformed JSON tail is still
rejected without modification; preserve and investigate it as described in the
[recovery guide](../../docs/PROOFRUN_TROUBLESHOOTING.md). Receipt schema v5,
hash-chain rules, native new-record line endings and verification behavior stay.

Use `--max-age-hours 0` to disable the age limit and `--json` for
machine-readable output. When a receipt goes stale because the working tree
drifted, `status` names up to 10 tracked and untracked paths that changed, then
reports how many more were omitted. Set `--path-limit N` to change that display
limit or `--path-limit 0` to show only the overflow count. JSON output always
contains the complete path lists regardless of the display limit.

Use `status --require-valid [NAME...]` as an acceptance gate for an agent or CI
job. With names, ProofRun assesses only those checks in the requested order and
reports `missing` when a name has no receipt. Without names, it requires every
latest receipt to be valid and rejects an empty store. The command exits 0 only
when every selected proof is valid, 1 when any proof is stale or missing, and 2
for malformed input or an unreadable store. Without `--require-valid`, status
remains informational and exits 0. The same contract applies with `--json`.

`verify` runs checks from `proofrun.toml` and records one receipt per check. It
runs sequentially by default; use `--jobs N` to run at most `N` checks at once.
Results are summarized in manifest order even when checks finish in a different
order, while receipts are appended in their actual completion order. With
`--fail-fast`, ProofRun stops launching checks after it observes a failure;
checks already running finish and still record receipts. A check can set a
repository-relative working directory and explicit environment overrides in
addition to its command:

```toml
[checks.api]
command = ["python3", "-m", "unittest", "discover", "-s", "tests"]
cwd = "packages/api"

[checks.api.env]
APP_MODE = "test"
PYTHONPATH = "src"
```

Use `verify --json` for agent and CI consumption. Standard output contains one
versioned JSON document with the suite state and exit code, selected, executed,
passed, failed, and skipped counts, skipped check names, and manifest-ordered
per-check results with their complete receipts. Check output is routed to
standard error in this mode so it cannot corrupt the JSON document. A failed
suite still exits with the first failing check's nonzero exit code.

`command` must be a non-empty string array, `cwd` cannot be absolute or escape
the repository, and every environment value must be a string. ProofRun validates
all selected check directories before it starts the suite. Commands inherit the
process environment, then apply these overrides. New receipts and Markdown
reports record the configured working directory and override values so the
execution context remains inspectable. Do not put secrets in the manifest: the
values are stored verbatim in local receipts and reports.

ProofRun snapshots Git immediately before and after every check. If a command
exits successfully but leaves the commit, tracked changes, or untracked files
changed, ProofRun rejects that proof with exit code 1. The schema-v5 receipt records
the command's real exit code, both Git snapshots, and the changed paths, so
`status`, JSON output, and Markdown reports can explain the rejection. A command
that already failed keeps its original nonzero exit code while retaining the
same mutation evidence. Run generators, formatters, and other intentional
mutators before a separate verification check; this ensures the receipt covers
code the verifier actually saw. In a parallel suite, one check can observe
another check's mutation, so use `--jobs 1` whenever commands may change shared
repository state. Mutations to ignored files and transient changes that are
fully restored before the command exits are outside this Git snapshot boundary.

Every new receipt is sealed with a SHA-256 digest and links to the digest of the
previous entry. `proofrun audit` verifies those hashes and links, reports older
unsealed receipts without rejecting them, and exits nonzero if it finds a
broken chain. `status` also marks proof downstream of a chain failure as stale.
This makes accidental or undisclosed edits evident; it is not a digital
signature and does not protect against an attacker who can rewrite the entire
local store.

Receipt writers are serialized with an OS-managed sibling lock file (for the
default store, `.proofrun/receipts.jsonl.lock`). The lock covers only the short
load, link, and append operation—not command execution—so simultaneous ProofRun
writers cannot fork the chain or interleave final-record writes. The operating
system releases the lock if a writer exits unexpectedly; the persistent lock
file is ignored alongside the local receipt store. Readers coordinate through
the same lock so they never parse a partially appended final record.

`proofrun report` exports the current assessment as Markdown for a code review
or agent handoff. It includes the repository state, evidence-age policy,
receipt-chain audit counts, and each check's latest result, command, execution
context, receipt, covered commit, and invalidating paths. The report is printed
to standard output by default; use `--output PATH` to write it to a file and
`--max-age-hours 0` to disable expiry. A damaged receipt chain is still
rendered, but the command exits nonzero so automation cannot silently publish
it as trusted evidence. Reports use the same 10-path default per check and
accept `--path-limit N`; omitted paths are counted explicitly. This limit is
presentation-only and never changes stored receipts or status JSON.

## GitHub Actions

The repository includes a working CI integration in
[`proofrun.yml`](.github/workflows/proofrun.yml). It installs ProofRun, saves
the versioned `verify --json` result, adds the Markdown report to the workflow
job summary, uploads both files as a 14-day `proofrun-evidence` artifact, and
then enforces the named `unit` proof with `status --require-valid`.

Because ProofRun is now nested inside a multi-product repository, GitHub will
not activate this workflow in the portfolio checkout. It remains a validated
template and becomes active when this directory is used as a repository root.

The report, artifact, and proof-gate steps use `always()` so they still run
after unsuccessful verification; the original failure remains part of the job
result. Both generated files live under GitHub's runner temp directory rather
than the checkout, because writing them into the repository during a check
could invalidate mutation-safe evidence. Use `proofrun init --github-actions`
to generate the same integration in another repository with an explicit
ProofRun install source.

## Why this exists

AI agents can generate code quickly, but a claim like "tests passed" becomes
stale as soon as the working tree changes. ProofRun turns that claim into a
small, inspectable receipt tied to a concrete repository state. See
[`docs/PRODUCT.md`](docs/PRODUCT.md) for the product exploration and roadmap.

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m proofrun verify
```

The project uses only the Python standard library.

## Bootstrap another repository

`proofrun init` detects a single Python, Node.js, Rust, or Go project and writes
a starter `proofrun.toml`. Python projects with pytest configuration use
pytest; other repositories with a `tests/` directory use unittest. The generated
command matches the launcher family running ProofRun (`python3` or `python`),
disables bytecode writes, and disables pytest's cache provider so a minimal
project does not invalidate its own proof with interpreter-created files. A
generated workflow installs each conventional requirements file it finds
(`requirements.txt`, `requirements-dev.txt`, `requirements-test.txt`, and
`tests/requirements.txt`) and ensures pytest is installed for detected pytest
projects before verification. For a conventional packaged Python project,
`setup.py` or a standard `[build-system]` header in `pyproject.toml` also adds
`pip install .` to the generated dependency step. Initialization previews/writes
configuration; it does not run the build or install anything locally. Add
`--dry-run --json` to initialization to review the workflow in `targets[].content`
before writing files; the human preview lists paths. Detection uses file markers, not a full packaging
metadata parser; customize workspace, dependency-group or nonstandard layouts.
For Node.js, ProofRun first requires a non-placeholder `scripts.test` entry,
then honors the `packageManager` declaration or a single npm, pnpm, Yarn, or Bun
lockfile. It defaults to npm only when no manager is declared or locked, and
rejects conflicting lockfiles instead of guessing. A declaration must use the
standard `manager@version` form. Rust scaffolds set
`CARGO_TARGET_DIR = ".proofrun/cargo-target"`, keeping Cargo build output in
ProofRun's ignored local storage instead of requiring an existing `target/`
ignore rule. Commit or otherwise stabilize `Cargo.lock` before verification if
Cargo would create or update it; lockfile changes remain intentionally visible
to mutation detection. Mixed, ambiguous, or unrecognized repositories must
provide the intended command explicitly:

```bash
proofrun init --check-name unit -- python -m pytest -q
```

Existing targets are never overwritten unless `--force` is explicit. When CI
adoption is wanted, `--github-actions` also creates the proven evidence
workflow. It requires a real pip install requirement rather than guessing that
ProofRun is published at a particular location:

```bash
proofrun init \
  --github-actions \
  --ci-install "proofrun @ git+https://github.com/YOUR_ORG/proofrun.git@YOUR_TESTED_REVISION"
```

ProofRun validates the command choice and every selected destination before it
writes anything, so an existing manifest or workflow prevents a partial
scaffold. The generated workflow publishes structured JSON and a Markdown job
summary/artifact, audits the receipt chain, and requires all latest proofs to be
valid. For an automatically detected Python project, it installs conventional
requirements files in base/development/test order, including `tests/requirements.txt`,
adds pytest for that runner, and installs conventionally marked local packages. For an automatically detected Node project, it provisions the
selected runtime/package manager and installs project dependencies before
verification: Node.js 24 for npm, pnpm, and Yarn; the official pnpm setup action;
Corepack for Yarn; or the official Bun setup action. Existing lockfiles select
strict install modes such as `npm ci`, `pnpm install --frozen-lockfile`,
`yarn install --frozen-lockfile`, and `bun ci`.

For declared pnpm projects, the workflow passes the declared version directly
to the setup action instead of relying on action-side inference. Lockfile-only
pnpm projects continue to request the current release explicitly.

Review the detected command and pin the ProofRun install requirement to a tag or
commit before committing the generated files. Commit dependency constraints to
make Python CI reproducible; a minimal pytest project without requirements will
use the current pytest release. A `packageManager` declaration
also pins pnpm, Yarn, or Bun for their setup tool; lockfile-only projects use the
setup tool's current default, so add a declaration when exact package-manager
reproducibility matters. Explicit custom commands remain opaque and do not
receive inferred project setup.

Preview the same validation and file decisions without writing anything:

```bash
proofrun init --dry-run
proofrun init --dry-run --json -- python -m pytest -q
```

The human preview reports the detected or explicit command and whether each
target would be created or overwritten. The versioned JSON preview also includes
the detected package-manager version, execution environment, and exact generated
content, making it
suitable for agent review. `--force` still controls whether existing targets
may be previewed as overwrites, and `--json` is accepted only with `--dry-run`,
so structured preview cannot be mistaken for an applied scaffold.
