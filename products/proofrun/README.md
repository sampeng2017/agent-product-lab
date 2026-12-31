# ProofRun

> **Portfolio status:** ProofRun v1.8.16 is the current frozen local MVP.
> The original v1.8.1 MVP moved into this product folder on 2026-08-20.
> Development commands below should be run from this directory.

ProofRun is a local-first verification receipt tool for developers working with
AI coding agents. It runs a check, records the result together with the current
Git state, and later tells you whether that evidence still applies to the code
in front of you.

The first prototype is dependency-free and intentionally small. Receipts stay
inside the repository under `.proofrun/` and are ignored by Git.

## Decide whether it fits your workflow

Use ProofRun when a local passing result will be reused after more edits or
handed to another person/agent, and you need to check which Git state it covers.
Point it at a command you already trust; it records that command's result and
later compares the recorded Git inputs and age with the current state.

| Your question | Evidence to use |
| --- | --- |
| Did my tests pass on the current environment now? | Run the intended test command and inspect its selected tests/results. |
| Did my existing CI check the commit I plan to accept? | Use that CI run's revision and job evidence; assess whether another local receipt adds value. |
| Does a stored local passing result still match this Git state? | Use the matching ProofRun receipt and named freshness gate, within its input boundary. |

If your current workflow already supplies the evidence you need, an extra
receipt/gate may only add steps. The [bounded trial](../../docs/TRY_PROOFRUN.md)
asks whether it changes an actual decision; successful installation alone does
not establish usefulness.

`VALID` is scoped to recorded command results, age and Git-visible snapshots.
Ignored files, external services, inherited environment changes and every
transient effect are not fully tracked. For example, changing an ignored local
configuration can leave old proof valid even when rerunning the tests would
fail. Do not reuse a receipt as assurance about such inputs; run the intended
check again and use your existing environment/CI controls where needed.
ProofRun does not establish test completeness or protect a store an attacker
can entirely rewrite. See [the full behavior and recovery guide](../../docs/PROOFRUN_TROUBLESHOOTING.md).

## Quick start

ProofRun requires Python 3.10 or newer.

For a bounded first evaluation on your own project,
[choose one trial route](../../docs/TRY_PROOFRUN.md#before-you-run-anything):
a trusted one-off command, an existing check, or a new reusable configuration.
Report a useful result, a blocker, or a reason to stay with your existing workflow.

Install it using the [tested Git installation guide](../../docs/INSTALLATION.md#proofrun-1816).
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

### Run an existing command once

For a first trial, [use the no-manifest route](../../docs/TRY_PROOFRUN.md#try-an-existing-command-without-configuration):
`proofrun run --name trial-once -- YOUR_COMMAND`, then
`proofrun status --require-valid trial-once`. Choose an unused receipt name and
a command whose test selection you trust. This executes immediately and records
evidence in the ignored store. Repeat the same `run` command after changes;
`verify` uses checks defined in a manifest. Use `init` when you want a reusable
configuration or CI setup.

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

## Check and recover evidence

If verification exits 2, [identify whether the command ran](../../docs/PROOFRUN_TROUBLESHOOTING.md#verify-exited-2-did-the-command-run)
before retrying: checks can return 2 themselves, and later setup/storage errors
can occur after execution. A numeric code or empty JSON output is insufficient.

If an existing Python check runs zero tests with the wrong runner, follow the
[existing-check repair procedure](../../docs/PROOFRUN_TROUBLESHOOTING.md#repair-an-existing-configured-check).
Updating the detector does not rewrite your manifest; preserve its other settings
and collect fresh evidence after changing the command.

Use `proofrun status --require-valid` to require fresh passing evidence, and
`proofrun audit` to inspect receipt integrity. A valid audit and current passing
evidence answer different questions: an intact old receipt can still be stale.

When a check or gate fails, use the [recovery guide](../../docs/PROOFRUN_TROUBLESHOOTING.md)
to distinguish command failures, changed inputs and setup/storage errors. If a
command already ran before persistence failed, review its effects before retrying.
Preserve existing history while investigating.

For version-specific changes and older receipt comparison formats, see the
[maintenance history](MAINTENANCE.md). Fresh verification can be required by an
older fingerprint format; history and audit do not rewrite those records.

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

For a ready-to-run local helper, use the [executable capture example](../../examples/proofrun-json-handoff/README.md).
For saved agent/script output, use the [JSON handoff recipe](../../docs/PROOFRUN_JSON_HANDOFF.md)
to separate logs, choose an output location and retain verification failure.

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
a starter `proofrun.toml`. Python projects with pytest configuration or a direct
`pytest` declaration in a conventional requirements file use pytest. Other
repositories with a `tests/` directory use unittest. Requirement detection reads
`requirements.txt`, `requirements-dev.txt`, `requirements-test.txt`, and
`tests/requirements.txt`; it recognizes versions, extras, markers and named URL
references. Comments and similarly named packages alone do not select pytest.
It does not resolve included requirement files or infer every test style.
Review the proposed runner and actual test counts; use an explicit command when
markers are absent or your layout differs. The generated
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
