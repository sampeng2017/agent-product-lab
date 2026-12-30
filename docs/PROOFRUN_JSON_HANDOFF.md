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

Save this as a script, for example `capture-proofrun.sh`. Execute it with `sh`;
do not source it into an interactive console, because it exits with the result.

```sh
#!/bin/sh
# Run as: sh capture.sh /existing/output/parent [verify arguments...]
if [ "$#" -lt 1 ]; then
    printf '%s\n' 'usage: capture.sh ABSOLUTE_OUTPUT_PARENT [verify arguments...]' >&2
    exit 2
fi
case "$1" in
    /*) output_parent=$1 ;;
    *) printf '%s\n' 'Choose an existing absolute output parent outside Git.' >&2; exit 2 ;;
esac
shift
capture_dir=$(mktemp -d "$output_parent/proofrun-json.XXXXXX") || exit 2
proofrun verify --json "$@" > "$capture_dir/result.json" 2> "$capture_dir/check.log"
verify_exit=$?
printf '%s\n' "$capture_dir"
exit "$verify_exit"

```

Example: `sh capture-proofrun.sh /absolute/private/output unit`. Arguments after
the output parent are forwarded to `verify`, so use your actual check name(s)
and normal verify options. For a custom global store option, adapt the command
to put `--store PATH` before `verify`.

The script prints the capture directory and returns verification's exact code.
Printing a path does not turn a failed check into success. Preserve this status
in the caller too; a later `cat`, parser or report command must not replace it
when deciding whether verification passed. Do not add `set -e` before the
verification line: the following assignment must capture a nonzero result.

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
