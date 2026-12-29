# Try ProofRun on your own project

Does an earlier passing check still cover the Git state in front of you?
Use one trusted command on a real task and decide whether recording its
freshness helps your work. Keep a **ten-minute budget including setup**. Stop
and note the blocker if you exceed it; this is a trial limit, not a speed claim.

Before installing, [decide whether a local receipt fills an evidence gap](../products/proofrun/README.md#decide-whether-it-fits-your-workflow).
If existing test/CI evidence already answers your question, keeping that workflow
is a useful outcome. Git-ignored or external input changes are not fully tracked;
a freshness gate can remain valid while those inputs change. Rerun the intended
check rather than relying on an old receipt for that kind of assurance.

## Before you run anything

- Choose a Git project and a command whose test selection you already trust.
  Activate its environment and prepare its dependencies. Confirm real tests run.
- [Install the pinned tool](INSTALLATION.md#proofrun-1816). The optional
  [pipx route](INSTALLATION.md#install-cli-apps-with-pipx) keeps ProofRun outside
  your project; it does not supply that project's dependencies.
- Run `git status --short` and review existing changes without resetting them.
  A nested project fingerprints the whole Git tree; see
  [nested-project guidance](PROOFRUN_TROUBLESHOOTING.md#verification-inside-a-nested-project).
- Keep private source, paths, commands, credentials and environment values out
  of public feedback. Notes can remain local.

Choose **one** route:

| Your starting point | Route |
| --- | --- |
| New trial; you already have a trusted command | [Run once without configuration](#try-an-existing-command-without-configuration) |
| Existing `proofrun.toml` | Skip initialization; [verify an existing check](#2-record-your-first-useful-result) |
| New reusable team/CI configuration | [Preview a manifest](#1-preview-one-check) |

## Try an existing command without configuration

Choose an unused receipt name such as `trial-once`. Replace the example below
with your actual command. `run` executes immediately; it is not a preview.

```sh
proofrun run --name trial-once -- python -B -m unittest discover -s tests -v && proofrun status --require-valid trial-once
```

The `&&` runs the gate only after verification succeeds and preserves a failed
verification's exit status. Check the output for the intended tests/counts.
A failed or empty/unrelated suite is not useful proof of your intended task.

This route creates the ignored `.proofrun/` store, without a manifest or workflow.
Your command can still have effects. After a normal Git-visible edit, run:

```sh
proofrun status --require-valid trial-once
```

Expect stale evidence and exit 1. Repeat the same `run --name trial-once -- ...`
command and named gate after correcting the inputs. `verify trial-once` needs
a manifest check; it cannot rerun an unconfigured receipt.

Continue to [record the outcome](#4-tell-us-what-actually-happened). You do not
need to complete the manifest route to evaluate this path.

## 1. Preview one check

For a new reusable configuration:

```sh
proofrun init --dry-run --check-name trial
```

Review the proposed command and confirm its actual test selection. Detection is
heuristic; a declared pytest dependency in conventional files is recognized,
but not every manager, recursive include or test style is inferred. If needed,
preview your explicit command instead:

```sh
proofrun init --dry-run --check-name trial -- python -B -m unittest discover -s tests -v
```

The preview writes no files or receipts. If `proofrun.toml` already exists,
**skip initialization** and select an existing check name below. Do not use
`--force` to complete a trial. For an incorrect existing runner, use the
[command-only repair procedure](PROOFRUN_TROUBLESHOOTING.md#repair-an-existing-configured-check)
to retain its working directory, environment and other checks.

For optional CI preview, add `--github-actions`, your pinned `--ci-install`
requirement and `--json`. Inspect the workflow in `targets[].content`; plain
human preview lists file decisions. Review dependency installation for your
layout before committing any workflow. Local environments remain user-managed.

## 2. Record your first useful result

For **new configuration only**, repeat the reviewed initialization without
`--dry-run`. Preserve any explicit command you supplied:

```sh
proofrun init --check-name trial
```

Then verify the chosen check and gate that same name. Substitute your existing
check name if you skipped initialization:

```sh
proofrun verify trial && proofrun status --require-valid trial
```

Review the test output and count. Initialization creates `proofrun.toml`;
verification creates receipts in the ignored store. Neither commits files.
Verification itself runs your command, including its possible effects.

## 3. Check evidence after your next normal edit

Make the edit your real task needs, then inspect the same receipt name:

```sh
proofrun status --require-valid trial
```

A Git-visible change should make proof stale (exit 1) and name changed paths.
Rerun the same verification/gate pair after the inputs are ready. For the
one-off route, use its `run` command and `trial-once` name instead.

If the result surprises you, use the [recorded-reason recovery guide](PROOFRUN_TROUBLESHOOTING.md).
[Exit 2 alone does not tell you whether a command ran](PROOFRUN_TROUBLESHOOTING.md#verify-exited-2-did-the-command-run).
Review diagnostics/effects before retrying. For record-integrity questions,
`proofrun audit` inspects history; it does not prove that tests ran or passed.
Older receipt-format and upgrade cases are covered in the recovery guide and
[maintenance history](../products/proofrun/MAINTENANCE.md).

## 4. Tell us what actually happened

Record your starting workflow, command/setup blocker, elapsed time and whether
the stale gate changed a decision. Did it catch evidence you would otherwise
have reused, or just add steps? Keeping your existing workflow is a valid outcome.
Stop within your budget; do not manufacture extra edits to complete the guide.

You can keep notes locally or [open the voluntary feedback draft](https://github.com/sampeng2017/agent-product-lab/issues/new?template=proofrun-first-use.yml).
Nothing is submitted automatically. Posting requires a GitHub account and issues
are public. A short redacted description is enough; do not attach receipt stores
or full private reports. This trial adds no telemetry or automatic reporting.

A later real task is useful repeat-use evidence; repeating this demonstration
or intending to return is not the same as returning. The
[pinned Tomli-W trial](trials/2026-12-18-tomli-w.md) is agent-run compatibility
evidence, with no maintainer participation. The optional
[disposable stale-proof replay](../examples/proofrun-stale-proof/README.md)
checks mechanics in a temporary copy, not outside demand.
