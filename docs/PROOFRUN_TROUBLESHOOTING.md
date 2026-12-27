# Recover from rejected or stale ProofRun evidence

Tests passing and evidence still applying are different claims. ProofRun can
reject a successful command if it changes Git-visible inputs, or mark an earlier
passing result stale after an edit, commit, or age limit. Diagnose the reason
before rerunning, changing exclusions, or changing the age policy.

These commands use installed [ProofRun 1.8.16](INSTALLATION.md#proofrun-1816),
the default store, and a check named `unit`. Run them from the same project
directory as verification. Substitute your check name; `init` names its default
check `test`. For a custom store, put `--store PATH` before each subcommand.

## Start with the recorded reason

```sh
proofrun status --require-valid unit
proofrun status --json unit
git status --short --untracked-files=all
```

These inspections do not run tests or create new receipts. The first command
exits 1 for stale or missing evidence; status without `--require-valid` remains
informational and can exit 0 for the same stale result. A setup error exits 2:
check the diagnostic, working directory, store, and check name first.

| Reason | What to do next |
| --- | --- |
| `no receipt` / `MISSING` | Check the name and store. Run the intended check; status itself does not verify. |
| `cannot start Git` (1.8.3+) | Setup exit 2: check Git installation, PATH, and working-directory access. A failed initial Git snapshot runs no check and appends no receipt. |
| `cannot fingerprint ... input` (1.8.6+) | Setup exit 2: restore input access or repair Git diff configuration. The diagnostic says whether the check ran; no new receipt is appended for that incomplete check. |
| `could not complete command` (1.8.7+) | Setup exit 2: review the named check's executable permissions, interpreter, arguments and directory access. No receipt is added for incomplete execution; review effects before retrying. |
| `receipt persistence could not be confirmed` (1.8.8+) | Setup exit 2 after the execution attempt. Review effects and preserve the store; after repairing access, inspect history/audit before deciding whether to repeat the command. |
| `failed` | Read the test/command failure and `receipt.command_exit_code`. Fix it, then verify again. |
| `repository state unavailable` (1.8.2+) | Check `git status` in the intended project. Restore Git access and verify again; an old receipt with `receipt.git.available = false` cannot prove the current code. |
| `repository changed during check` | Inspect the receipt's mutation paths. Move intentional edits before verification. |
| `working tree changed` or `commit changed` | Review the edits or new commit, then verify the intended current state. A clean Git status alone does not restore old evidence. |
| `expired` | Run fresh verification. Change the age policy only if that is the policy you intend to enforce. |
| `receipt chain invalid` | Preserve the store and investigate integrity; do not delete entries or rewrite hashes to make the gate pass. |

Multiple reasons can apply at once. `proofrun audit` checks receipt hashes and
links, not whether old evidence applies to today's code. Conversely, a clean
audit does not fix a failed test or stale proof.

Starting in 1.8.2, both recorded and current Git state must be available for
valid evidence. A command may still succeed and be recorded without Git, but
its status gate fails. Use the intended Git project and verify again; do not
delete receipts or initialize a different repository to hide this reason.
An unborn Git repository is supported; a missing first commit alone does not
cause this error.

The unavailable-context result assumes Git can start. Since 1.8.3, an OS-level
Git launch error is setup exit 2 with a diagnostic, not a traceback. Help,
audit, history, and initialization preview do not require Git. A missing
verification command still records exit 127; it is not a missing-Git setup error.

## Verify exited 2: did the command run?

An exit code alone cannot answer that question. `status --require-valid` uses
2 for setup/input errors, while `run` and `verify` also propagate a check's
nonzero result. A check can itself return 2 after doing work.

| Evidence from this invocation | Interpretation and next step |
| --- | --- |
| Completed `verify --json` suite output contains a receipt with `command_exit_code: 2` | The check reported 2. Inspect its output and effects, fix that check's problem, then decide whether to rerun. |
| `manifest not found` diagnostic | Manifest loading failed before checks started. Supply the intended file or use the documented preview/one-off route. |
| `already ran` or `execution attempt completed` diagnostic | Execution happened before later snapshot/persistence failure. Review effects before retrying; preserve the store and follow the named failure's recovery section. |
| Empty JSON stdout without a conclusive phase diagnostic | Execution is not established by stdout alone. Inspect stderr and matching recent evidence; do not assume nothing ran. |

For local inspection without starting another verification:

```sh
proofrun history --json --limit 3
proofrun status --json unit
```

Use your actual check/store and compare the receipt name, ID and start time with
the invocation you are investigating. Nonempty history can contain only older
records; it does not prove a new command completed. Earlier checks in a suite
may have run before a later setup failure. If storage reads fail, preserve the
store and restore access before inspecting it; do not truncate it to retry.

An intact `audit` describes record integrity, not successful command results.
A post-execution persistence error can leave absent, partial or complete new
data, so neither a missing new receipt nor empty stdout authorizes repeating
possible effects. Follow [storage recovery](#receipt-storage-failed) when needed.

This distinction was exercised with the pinned public 1.8.16 app: missing
manifest exit 2 created no store; a command that wrote an ignored marker and
returned 2 produced a failed suite receipt; a read-only store then caused exit 2
with empty JSON stdout after the marker changed again. Restoring access kept
the original receipt auditable. This is agent-run native POSIX recipe evidence,
not an outside-user report or a transactional persistence guarantee.

## Verification has no manifest

`verify` runs configured checks. In 1.8.16, a missing-manifest error identifies
the path and suggests `proofrun init --dry-run` to preview default setup, or
`proofrun run --name NAME -- COMMAND` for a one-off command. Replace placeholders
with an unused name and your trusted command; run executes immediately.

For a custom `--manifest` path, supply the intended existing file. The default
initialization preview does not create that custom path. Errors stay on stderr
with setup exit 2, including JSON mode; no manifest or receipt is created.

## Detection selects unittest for a pytest project

If unittest reports zero tests while your project uses pytest-style functions,
inspect the proposed command before accepting its result. ProofRun 1.8.15
recognizes a direct `pytest` requirement in conventional root requirement files
and `tests/requirements.txt`, including versions, extras, markers and named URL
references. Comments and names such as `pytest-cov` alone do not select it.

Detection does not resolve recursive includes, every dependency manager or all
test styles. Use an explicit reviewed pytest command if the markers do not match
your project. Existing manifests are preserved: edit the check's command
manually instead of using force to overwrite configuration. Run the intended
suite again and confirm its collected test count before using the named gate.

### Repair an existing configured check

Installing a newer detector does not rewrite an existing `proofrun.toml` or
reinterpret its receipts. A configured unittest command can still report zero
tests for pytest-style functions. Preserve the manifest and receipt store;
change the intended command rather than regenerating configuration with force.

For example, find the existing `command` line inside `[checks.unit]` and replace
that line with:

```toml
command = ["python", "-B", "-m", "pytest", "-p", "no:cacheprovider"]
```

Use the Python launcher from your actual test environment, with the project's
pytest and dependencies installed. Keep the check name, existing `cwd`, its
`[checks.unit.env]` table and every other check. Replace the command in its
check table; do not append it underneath an environment table. Review the diff.

A Git-visible manifest edit makes older evidence stale. Run the corrected check
and require its fresh result (substitute your actual check name for `unit`):

```sh
proofrun verify unit && proofrun status --require-valid unit
```

Confirm the output names the intended tests and reports a nonzero test count.
If it fails, correct the relevant inputs and repeat the same command pair.
This verifies only the named check. Inspect record integrity separately with
`proofrun audit`; an intact audit does not establish that tests ran or passed.
Keep the old records, including any earlier zero-test result. Fresh verification
appends evidence; it does not repair or delete historical executions.

This procedure was exercised with installed public ProofRun 1.8.15 on a native
one-test fixture: old unittest command reported zero tests, the command-only edit
staled proof, pytest failed, and a corrected assertion restored valid proof.
The check's working directory/environment, another check and history were retained.
This is agent-run recipe validation, not independent user feedback.

## Generated Python CI cannot import the project

If pytest collection reports `ModuleNotFoundError` for your own package, compare
the workflow setup with the project's documented test installation. A source
layout often requires installing the package as well as pytest. The
[pinned Tomli-W trial](trials/2026-12-18-tomli-w.md) reproduced this failure.

For detected Python projects, ProofRun 1.8.14 includes conventional nested
`tests/requirements.txt` and adds local package installation when `setup.py` or
a standard `[build-system]` table header marks the project. Preview new files
with `init --dry-run --json --github-actions` and your explicit `--ci-install` source.
Review the workflow's `targets[].content` dependency step. Existing workflows are preserved; update
the relevant setup line manually rather than overwriting custom CI with `--force`.

This is conventional marker detection, not a full packaging metadata parser.
Tool-only pyproject files do not request package installation. Customize workspace,
extras, dependency groups, private indexes and opaque explicit commands yourself.
The generator does not prepare your local environment; install your actual
project/test dependencies there before verification.

## A tracked filename was treated as a Git pattern

ProofRun 1.8.13 selects Git-reported paths literally during snapshots. Names
such as `:(exclude)*` or `[ab].txt` can otherwise act as Git selection patterns;
shell quoting alone does not disable Git's interpretation. Such names could
hide tracked edits or mix other files into a per-path fallback.

On POSIX, use command-local settings for manual inspection, for example:

```sh
env -u GIT_GLOB_PATHSPECS -u GIT_NOGLOB_PATHSPECS -u GIT_ICASE_PATHSPECS git --literal-pathspecs diff --no-ext-diff --no-textconv -- ':(exclude)*'
env -u GIT_GLOB_PATHSPECS -u GIT_NOGLOB_PATHSPECS -u GIT_ICASE_PATHSPECS git --literal-pathspecs diff --cached --no-ext-diff --no-textconv -- ':(exclude)*'
```

The `env -u` options avoid conflicts with inherited Git selectors for this
manual command; they do not change the parent shell's environment.

After upgrading, older receipts with dirty tracked paths become stale once,
even without a new edit. They cannot prove literal selection. Keep the old store
and run the intended verification again, then check
`proofrun status --require-valid unit`. History/audit and old seals remain intact.

Only snapshot Git subprocesses get the internal literal-path environment.
Your parent environment, Git configuration and verification command's inherited
path-selection settings remain unchanged. Raw diff safeguards remain active.
Native colon/star filename fixtures were exercised on macOS/Ubuntu; this does
not establish native Windows filename or environment coverage.

## Git diff presentation hid a tracked edit

ProofRun 1.8.12 disables Git text converters (`textconv`) and external diff
programs while fingerprinting tracked inputs, including staged changes. These
programs can make different source bytes display identically; that display is
not sufficient verification evidence. ProofRun's snapshot does not run them.
Your Git configuration and ordinary diff commands are not changed.

After upgrading, older receipts containing dirty tracked paths become stale
once even if no file was edited. Their old fingerprint cannot establish that it
came from a raw Git diff. Preserve the store and run the intended verification
again, then `proofrun status --require-valid unit`. History and audit remain
available; new checks append without rewriting older records.

For later stale or mutation reports, inspect the named paths with
`git diff --no-ext-diff --no-textconv` and
`git diff --cached --no-ext-diff --no-textconv`. Correct the inputs before
verification. This does not disable every Git filter/configuration feature or
track ignored/external dependencies; it retains the Git-visible input boundary.

## An untracked file's execute permission changed

On POSIX, ProofRun 1.8.11 detects changes to the owner-execute bit on untracked
regular files, even if file contents did not change and `core.filemode` is false.
A later change makes evidence stale; a change during verification rejects that
check result. Inspect the named file with `ls -l` and decide whether it should be
executable. Apply the intended permissions before running fresh verification.
Do not change permissions just to make the gate pass.

After upgrading on POSIX, older receipts that include untracked regular files
become stale once, even if no file was edited. Those receipts did not capture
execute state, so they cannot prove the current state. Run the intended check
again, then `proofrun status --require-valid unit`. Keep the old store: history
and audit still work, and new verification appends normally.

This compares only the owner-execute bit, not all permissions, ACLs or ownership.
Symbolic links keep their target-string/type behavior. Windows fingerprint
behavior is unchanged; this correction does not establish native Windows mode
coverage. Git-tracked changes still use the existing Git diff path.

## A history record is not a JSON object

ProofRun 1.8.10 reports `invalid receipt at PATH:LINE: expected a JSON object`
with setup exit 2. Each nonblank receipt line must contain a JSON object; `null`,
arrays, strings, numbers and booleans are not receipt records. Even syntactically
valid JSON can be the wrong record type. The line number includes blank lines.

Preserve a copy of the store before manual recovery. Compare the named line
with a trusted backup or export. Do not blindly delete a line or wrap it in an
object: doing so can lose evidence or break receipt hashes and links. This
release does not repair history or validate every object field. Existing legacy
objects and blank lines remain readable.

If the diagnostic follows `execution attempt completed`, the command already
ran. Review its effects before deciding whether to repeat it. ProofRun leaves
the rejected history unchanged; after restoring a trusted history, inspect
`proofrun history` and `proofrun audit` before continuing verification.

## A valid restored history has no final newline

Use ProofRun 1.8.9 or newer before appending to a valid receipt file whose last
JSON value has no newline. The [JSON Lines format](https://jsonlines.org/)
permits that final value, and ProofRun already reads it. Older writers could
join the next receipt onto that line, report success and leave history unreadable.

The new writer adds a missing LF boundary while holding the existing exclusive
lock. It preserves every old byte, value and receipt hash; ordinary empty/LF/
CRLF histories keep their append behavior. There is no schema migration and
no need to rerun earlier checks just because a valid history lacked a newline.

If an older append already left malformed JSON or a partial tail, upgrading
does not split, truncate or repair it. Preserve the store and follow the storage
recovery guidance below before repeating any command that may already have run.

## Receipt storage failed

ProofRun 1.8.8 reports store preparation, read, lock and persistence I/O failures
as setup exit 2. A preparation error before the check says it was not started.
A failure after execution says the attempt completed and includes its known
command result. The command may already have changed files or other systems.

Do not infer that an error means nothing was saved. A failed write can leave no
new bytes, a partial tail, or a complete receipt followed by a late error. Keep
the store and review effects. Restore storage and sibling-lock access, then
inspect before deciding whether a new verification is safe:

```sh
proofrun history --json --limit 5
proofrun audit
```

A partial tail can make those readers return setup exit 2 instead of a normal
audit. Preserve a copy before any manual recovery or restoration from a known-
good backup. ProofRun does not truncate, rewrite hashes, change permissions or
rerun commands automatically. Successful history/schema v5 remains compatible;
there is no format migration. JSON setup errors leave stdout empty and put the
diagnostic on stderr. Completed earlier/concurrent checks can retain receipts.

## A check command could not execute

ProofRun 1.8.7 reports OS execution errors and invalid subprocess arguments as
setup exit 2 with the check name and executable. Common examples are a script
without executable permission, a file with an invalid executable format, or an
argument containing a NUL. These failures no longer expose a traceback or only
an unqualified argument error.

Review the script's intended launcher/header, executable permissions, arguments
and working directory. Repair the command deliberately, review any effects, then
verify again. ProofRun does not change permissions, infer a shell or repeat the
command. No receipt is fabricated when execution cannot complete reliably;
earlier or concurrent completed checks can retain their own receipts.

Missing-command errors keep their recorded exit 127, and ordinary child failures
keep their actual exit codes and receipts. JSON setup errors leave stdout empty
and put the diagnostic on stderr. Audit/history remain available. There is no
receipt migration or deletion required.

## An input could not be fingerprinted

ProofRun 1.8.6 stops with setup exit 2 if it cannot read an untracked input or
obtain a complete tracked diff. Earlier versions could use stable unreadable or
empty digests and incorrectly keep proof valid after content changes. A failed
batch diff can still recover if all per-path diffs succeed.

If this happens before a check starts, that check does not run. If it happens
afterward, the diagnostic includes the observed command exit code and says the
command already ran. Its effects remain; review them before repeating it. No
incomplete receipt is appended, and earlier history stays intact. Earlier or
concurrent checks may have completed and retained their own receipts.

Restore the named input's intended accessibility or repair its Git diff setup;
do not ignore source files just to get a green gate. After repair, run fresh
verification with your existing check. Audit/history remain useful while current
inputs are unreadable, but audit alone does not establish current validity.
Receipts that previously used unreadable placeholders also need fresh verification.

JSON modes leave stdout empty for these setup errors, with the diagnostic on
stderr. A command that already ran can also have produced output on stderr.
Regular successful snapshots, symlink target handling and schema v5 are unchanged.

## Verification inside a nested project

Use ProofRun 1.8.4 or newer if your project directory is inside a larger Git
working tree. Earlier versions could keep evidence valid after content edits
to already-dirty tracked files or existing untracked files in that situation.
Upgrade using the [installation guide](INSTALLATION.md), then run fresh
verification from the project directory with its existing manifest and store:

```sh
proofrun verify unit
proofrun status --require-valid unit
proofrun audit
```

Substitute your actual check name. History stays readable; do not delete receipts
or reset source changes. Commands and relative check directories still use the
directory where you invoked ProofRun. Manifest/store lookup does not walk upward.
Git evidence covers the whole working tree, so changes outside the package can
also make it stale. Drift and mutation paths are relative to Git's root, as
described by the [Git status format](https://git-scm.com/docs/git-status).

## An untracked symbolic link changed

Use ProofRun 1.8.5 or newer for untracked symbolic links. Earlier versions could
keep proof valid when a link was retargeted between equal-content files, broken
destinations, or directories. After upgrading, review the current link target
and run fresh verification with the existing check and store. Do not delete or
rewrite receipt history; earlier receipts remain readable and auditable.

Evidence covers the link's target text and its distinction from a regular file.
It does not read destination contents through the link. A destination that is
Git-visible is checked under its own path; ignored/external destination contents
are outside this Git-state boundary. A verifier that uses those contents still
needs fresh verification after they change; status cannot observe them via the
link alone.

## Tests passed, but the check changed files

For example, a formatter or generator can finish successfully while changing
`calculator.py`. Human status then includes:

```text
STALE  unit: repository changed during check: calculator.py
```

In `status --json unit`, inspect these fields in the selected item's receipt:

```text
receipt.command_exit_code                   0
receipt.exit_code                           1
receipt.repository_mutation.detected        true
receipt.repository_mutation.tracked_paths   ["calculator.py"]
```

The command passed; its proof was rejected. Mutation `tracked_paths` and
`untracked_paths` describe changes during the check. The separate top-level
`working_tree_paths` describes later drift and can be empty in this case.

Run your formatter/generator separately, review its changes, then run only the
verification check against that resulting state. Remove mutating steps from the
check's manifest command; merely rerunning an idempotent generator is not a
durable fix. For a `unit` check that now runs tests without editing inputs:

```sh
proofrun verify --jobs 1 unit
proofrun status --require-valid unit
proofrun audit
```

Use sequential checks while diagnosing shared-file changes. Parallel checks
can observe each other's writes. The manifest command still needs your project
dependencies; installing ProofRun with pipx does not install your test runner.
A command named `python` resolves on inherited PATH. Activate the intended
project environment or use its explicit executable path in the manifest.
Invoking a virtual environment's Python by absolute path does not activate
that environment for other commands.

For Python, `python -B` suppresses bytecode writes. For pytest, consider
`python -B -m pytest -p no:cacheprovider` if disabling its cache fits your tests;
the [cache plugin documentation](https://docs.pytest.org/en/stable/how-to/cache.html)
describes that tradeoff. Other plugins and tests can still write files. Inspect
the reported paths rather than assuming all generated files are harmless.

Do not ignore source files to obtain a green gate. If a cache/output is
intentionally outside the evidence boundary, review that decision explicitly.
Git ignores do not exclude already-tracked files; see the
[Git ignore rules](https://git-scm.com/docs/gitignore). ProofRun does not detect
ignored-file mutations or transient edits restored before the check finishes.

For builds that leave Git-ignored files, use the
[build-residue recipe](BUILD_RESIDUE.md) to inspect those side effects separately.
ProofRun's evidence boundary remains Git-visible inputs.

## A report or JSON export made proof stale

Creating `proofrun-report.md` in the project root adds a Git-visible input
unless it is ignored. Overwriting a tracked report changes an input too. The
report describes the state before its output file is written; a report command
exiting 0 is not a validity gate.

For terminal inspection, avoid creating a file:

```sh
proofrun report
```

For saved exports after verification, the default `.proofrun/` directory has
an ignore file. Confirm it is still ignored and not already tracked:

```sh
git check-ignore -v -- .proofrun/report.md .proofrun/status.json
git ls-files -- .proofrun
```

The first command should show applicable ignore rules; the second should print
no tracked evidence files. If those conditions do not hold, use a location
outside the project instead. Do not untrack or delete user files automatically.
With the default ignored directory, save and then check validity separately:

```sh
proofrun report --output .proofrun/report.md
proofrun status --json unit > .proofrun/status.json
proofrun status --require-valid unit
```

Review any existing root export before moving it outside the measured tree.
If it was the only drift, restoring the earlier input state can make existing
proof valid again; otherwise review remaining reasons and verify anew.
Do not delete receipts as a workaround. Reports include commands, paths, and
configured environment values; review them before sharing and never put secrets
in manifest environment overrides.

## Keep the evidence when you need more detail

```sh
proofrun history --json --limit 5
proofrun audit
```

History distinguishes the latest failed or rejected attempt from an older pass.
An unreadable store is a setup problem; a readable but damaged sealed chain
fails audit. New verification does not repair earlier chain damage. There is no
automatic repair command, and hash consistency is not authentication against
someone who can rewrite the whole store.

To see normal edit-then-reverify behavior without changing your project,
[replay the existing disposable example](../examples/proofrun-stale-proof/README.md).
See the [product reference](../products/proofrun/README.md) for manifests,
JSON output, age settings, and the full evidence boundary.
