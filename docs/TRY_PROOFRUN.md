# Try ProofRun on your own project

Does yesterday's passing test result still cover the code in front of you?
ProofRun records a check against Git state and tells you when that evidence
stops applying. This trial asks whether that distinction helps your real work.
It does not ask you to replace your test runner or CI.

Set a **ten-minute budget**, including installation and setup. That is a trial
limit, not a claim about setup speed. Stop and report where you got stuck if
the tool takes longer. No lab checkout is needed.

A [pinned trial on Tomli-W](trials/2026-12-18-tomli-w.md) records a real package
setup failure and its correction. It is an agent-run example of finding friction,
not a report from an outside user. Your own project and command remain the test.

## Before you run anything

- Choose an existing Git project and a test/check command you already trust.
- Use the [pinned installation guide](INSTALLATION.md#proofrun-1816).
  The [pipx route](INSTALLATION.md#install-cli-apps-with-pipx) keeps the tool
  outside your project; it does not supply project test dependencies.
- Activate your project's test environment if its command uses `python`,
  `pytest`, or another executable on PATH. Review any command before running it.
- Note your current workflow and start time. Keep private repository names,
  source code, credentials, and local paths out of public feedback.

## Try an existing command without configuration

For a new ProofRun trial with a command you already trust, you can skip
initialization. Choose an unused receipt name such as `trial-once`. Replace the
example command below with your actual test command and confirm it runs real
tests. `run` executes immediately; it is not a preview.

```sh
proofrun run --name trial-once -- python -B -m unittest discover -s tests -v
proofrun status --require-valid trial-once
proofrun audit
```

This creates the default ignored `.proofrun/` evidence store without creating
`proofrun.toml` or a workflow. Your command still needs its own dependencies and
can have effects. If you already use ProofRun, prefer an existing configured
check with `verify` and keep its name; avoid shadowing existing receipt names.

After an intentional Git-visible edit, check the same name again. A stale gate
exits 1 and identifies changed paths. Repeat the **same** `run --name trial-once -- ...`
command to collect fresh evidence; `verify trial-once` requires a configured
manifest check and cannot rerun an unconfigured receipt. A failing check stays
failed until corrected and rerun. Keep the store and inspect `audit` as needed.

For repeated team/CI checks, continue with the manifest workflow below. For a
one-off trial, skip to [recording the outcome](#4-tell-us-what-actually-happened) after
trying your actual task. Record whether the gate changed a decision, not just
whether the commands executed successfully.

## 1. Preview one check

From your project's root, review existing changes; do not reset or clean them:

If the project is nested in a larger Git working tree, use ProofRun 1.8.4 or
newer. Commands run in your project directory, while evidence covers the whole
Git tree. See [nested-project recovery](PROOFRUN_TROUBLESHOOTING.md#verification-inside-a-nested-project)
if you already recorded evidence with an older version.

If an existing check selected the wrong Python runner, use the
[command-only repair procedure](PROOFRUN_TROUBLESHOOTING.md#repair-an-existing-configured-check)
to preserve its working directory, environment and other checks.

If `proofrun.toml` already exists, **do not overwrite it**. Skip initialization
and substitute an existing check name for `trial` in step 2 onward. Do not use
`--force` just to complete this trial.

```sh
git status --short
proofrun init --dry-run --check-name trial
```

Version 1.8.15 also recognizes a direct pytest dependency in conventional root
or `tests/requirements.txt` files, even without pytest configuration. Detection
is heuristic: included files and every possible test style are not resolved.

Read the proposed command. Confirm it selects the tests you intend to run,
not an empty or unrelated suite. The preview creates no files or receipts.
If detection fails, give your actual command explicitly. For a project whose
tests use unittest, for example:

```sh
proofrun init --dry-run --check-name trial -- python -B -m unittest discover -s tests -v
```

For an optional generated Python GitHub workflow, add `--dry-run --json` to its
initialization options and review the workflow's `targets[].content` dependency step.
Version 1.8.14 includes `tests/requirements.txt` and installs conventionally marked
local packages. This prepares the generated CI environment; activate and prepare
your own local test environment before `verify`. Customize nonstandard layouts.

## 2. Record your first useful result

For a **new configuration only**, repeat your reviewed initialization without
`--dry-run`. For the detected route:

```sh
proofrun init --check-name trial
```

For an explicit command, keep that same command when creating the manifest.
Then run your named check (or the existing check you selected):

```sh
proofrun verify trial
proofrun status --require-valid trial
proofrun audit
```

Initialization creates `proofrun.toml`; verification runs your command and
creates the default ignored `.proofrun/` evidence directory. It does not commit
your files. Your verification command can itself write files or have other
effects, so review it first.

Record elapsed minutes to your first `VALID`, or to the point where you stopped.
Existing uncommitted changes are allowed: evidence covers that current state.
`VALID` does not establish test completeness, code correctness, or a signature.
ProofRun 1.8.2 rejects a validity claim when recorded or current Git state is
unavailable. A passing command outside Git is not evidence for your project.
If tests fail or proof is rejected, use the
[recovery guide](PROOFRUN_TROUBLESHOOTING.md); a blocked result is useful feedback.

Version 1.8.6 reports an unreadable input or incomplete Git diff as setup exit 2,
instead of creating unverifiable proof. Check whether the diagnostic says the
command already ran, review its effects, repair access and verify again. See
[input-read recovery](PROOFRUN_TROUBLESHOOTING.md#an-input-could-not-be-fingerprinted).

If the command itself cannot execute, 1.8.7 names the check/executable and returns
setup exit 2. Review its launcher, permissions, arguments and any effects before
retrying; see [command recovery](PROOFRUN_TROUBLESHOOTING.md#a-check-command-could-not-execute).

If storing the result fails, 1.8.8 says whether execution was attempted. The
result may already be partly or fully saved. Review effects and inspect the
store after repair before repeating work; see
[storage recovery](PROOFRUN_TROUBLESHOOTING.md#receipt-storage-failed).

After upgrading to 1.8.13, older dirty-tracked receipts become stale once because
they cannot establish literal filename selection. Keep old history and verify
again; see [literal path/upgrade recovery](PROOFRUN_TROUBLESHOOTING.md#a-tracked-filename-was-treated-as-a-git-pattern).

After upgrading to 1.8.12, older receipts with dirty tracked paths become stale
once. Run fresh verification and keep the old history; see
[diff/upgrade recovery](PROOFRUN_TROUBLESHOOTING.md#git-diff-presentation-hid-a-tracked-edit).

On POSIX, owner-execute changes to untracked regular files also stale proof.
After upgrading to 1.8.11, older receipts with those inputs become stale once;
run fresh verification and retain the old store. See
[permission/upgrade recovery](PROOFRUN_TROUBLESHOOTING.md#an-untracked-files-execute-permission-changed).

If history contains a non-object JSON record, 1.8.10 names the file and line.
Preserve the history and review command effects before retrying after a
post-execution persistence error; see [record recovery](PROOFRUN_TROUBLESHOOTING.md#a-history-record-is-not-a-json-object).

For a copied/restored valid history without a final newline, use 1.8.9 or newer
before appending; see [history framing](PROOFRUN_TROUBLESHOOTING.md#a-valid-restored-history-has-no-final-newline).

If verification exits 2, use the [execution-phase recovery guide](PROOFRUN_TROUBLESHOOTING.md#verify-exited-2-did-the-command-run)
before repeating it. The check may have run and returned 2, or storage may have
failed after execution. Inspect its diagnostic and matching recent receipts.

## 3. Check evidence after your next normal edit

Do not create a fake bug or discard real work for the trial. After an ordinary
source edit in this project, ask whether the earlier evidence still applies:

```sh
proofrun status --require-valid trial
```

`STALE` and exit 1 are expected after a Git-visible edit. Status did not run your
tests. Review the change and run fresh verification when appropriate:

```sh
proofrun verify trial
proofrun status --require-valid trial
```

Ignored-file changes and edits fully restored before a check finishes are
outside this Git-state boundary. Audit checks receipt consistency, not whether
old proof is current. Keep these limits in mind when deciding whether it helps.

For untracked symbolic links, use 1.8.5 or newer. Evidence covers the link target
text/type, with Git-visible destination files checked under their own paths.
Ignored/external destination bytes are not covered through the link. See
[symlink recovery](PROOFRUN_TROUBLESHOOTING.md#an-untracked-symbolic-link-changed).

## 4. Tell us what actually happened

[Open the voluntary first-use feedback form](https://github.com/sampeng2017/agent-product-lab/issues/new?template=proofrun-first-use.yml).
It opens a draft; nothing is submitted automatically. Posting requires a GitHub
account, and submitted issues are public. Do not attach receipt stores, full
reports, private commands, or environment values. A short redacted description
is enough. You can also keep the notes locally without posting.

Tell us your existing workflow, result or blocker, elapsed time, and whether
ProofRun added value or just steps. **“I would rather use my existing workflow”
is a useful answer.** This trial adds no telemetry or automatic reporting.

If you use ProofRun again during a later real task, update the same issue with
the task and result. Finishing this guide or repeating its demonstration is not
repeat-use evidence. Intent to return is not the same as returning.

Prefer a disposable demonstration before trying your project? Use the existing
[stale-proof replay](../examples/proofrun-stale-proof/README.md), which changes
only a temporary copy. That checks the mechanics; it does not validate demand.
