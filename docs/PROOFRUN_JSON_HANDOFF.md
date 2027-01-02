# Capture a local JSON handoff without masking verification failure

Use this POSIX recipe when a local script or agent needs a saved suite result
and separate check logs. It wraps the existing `verify --json` command; it adds
no new receipt or exit-code protocol. Install the [pinned CLI](INSTALLATION.md)
and prepare your project's test environment first.

## Choose the output location

Select an **existing absolute directory outside the Git working tree** as the
output parent. Check the project boundary with `git rev-parse --show-toplevel`.
The recipe does not validate Git containment: choosing an output parent inside
a working tree can change Git inputs and stale evidence. Use a private location
with space for both files. The output parent is not created automatically.

Each invocation creates a unique child directory, so earlier captures are not
overwritten. A path containing spaces is supported. This recipe requires POSIX
`sh` and `mktemp`; it is not a native PowerShell recipe.

## Save and execute the wrapper

Use the checked-in [capture script](../examples/proofrun-json-handoff/capture.sh),
or copy that single reviewed file locally. See the [executable example](../examples/proofrun-json-handoff/README.md)
for invocation and tested scope. The guide and implementation now share one
canonical script instead of maintaining a second code-fence copy.

Use `sh /path/to/capture.sh --help` (or `-h`) to review invocation requirements
without running checks or creating captures. Help exits 0; actual capture still
requires the installed CLI and a suitable output parent.

Run from **your project's directory**, passing the helper's path and an existing
absolute output parent outside Git:

```sh
sh /path/to/agent-product-lab/examples/proofrun-json-handoff/capture.sh /absolute/private/output unit
```

Arguments after the output parent are forwarded to `verify`. For a custom global
store option, adapt the command to put `--store PATH` before `verify`. Do not
source the helper into an interactive console: it exits with verification's code.
A copy placed in your project is a Git-visible input; put it in place before
verification or invoke the external file directly.

The script prints the capture directory and returns verification's exact code.
Printing a path does not turn a failed check into success. Preserve this status
in the caller too; a later `cat`, parser or report command must not replace it
when deciding whether verification passed. The helper handles verification in
an explicit conditional, so `sh -e` and `sh -eu` still print the capture path
and return the saved nonzero result. A strict caller can still stop after the
helper returns; this does not turn failure into success.

## Read the result before using it

- `result.json` contains completed suite output, including check/receipt metadata.
- `check.log` contains check output and diagnostics emitted on stderr.
- A setup failure can leave an empty or incomplete result file. Treat JSON parse
  failure as missing structured evidence, never as an empty successful suite.

A completed failed suite can still have valid JSON. Inspect both the captured
exit code and the suite state/results. A numeric 2 or empty stdout alone cannot
establish whether commands ran; use the [execution-phase recovery guide](PROOFRUN_TROUBLESHOOTING.md#verify-exited-2-did-the-command-run)
before deciding to repeat possible effects.

Capturing output is not itself a freshness gate. When accepting current proof,
run `proofrun status --require-valid` for the intended check names in the
intended Git context. Retain the verification result if that invocation failed;
older receipts do not establish its success.

Captures may contain private commands, paths and explicit environment overrides.
Review/redact before sharing; this recipe does not upload anything or make a
signed attestation. Keep private files private or remove only the capture
directories you own when no longer needed. Preserve the receipt store for audit.

## Verified scope

A native POSIX fixture used checkout runtime/test code identical to pinned
public 2fc9ba9. Success, command failure and missing-manifest setup returned
0, 7 and 2 respectively, despite printing capture paths. Completed results parsed
as JSON while noisy check output was in the log. Missing-manifest output stayed
empty with its diagnostic in the log. Three invocations produced distinct
captures under a parent with spaces, and exporting outside the tree did not
stale the successful proof. This is agent-run recipe evidence, not adoption or
native Windows coverage.
