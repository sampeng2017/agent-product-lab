# Executable local JSON capture example

`capture.sh` is the canonical implementation of the [JSON handoff recipe](../../docs/PROOFRUN_JSON_HANDOFF.md).
It uses the installed ProofRun CLI; it is an optional example, not another
package or a mandatory CI gate. No project files or app settings are installed.

From the project containing your intended `proofrun.toml`, execute:

```sh
sh /path/to/agent-product-lab/examples/proofrun-json-handoff/capture.sh /absolute/private/output unit
```

You may copy just this reviewed script instead of keeping a lab checkout.
Choose an existing absolute output parent **outside Git**. The script does not
validate containment; it creates a unique child directory there and prints that
path. Check output goes to `check.log`; completed suite JSON goes to `result.json`.
It forwards remaining arguments to `verify` and returns verification's exact
exit code after printing the path. It does not upload files or gate freshness.

Prerequisites are POSIX `sh`, `mktemp`, and `proofrun` on PATH, plus your actual
project test environment. This is not a native PowerShell example. Do not source
it: its `exit` is intended for a separate process. Missing arguments or a relative
parent return setup exit 2 before verification. The output parent is not created.

A setup failure can leave an empty result file. Follow the [interpretation and
privacy guidance](../../docs/PROOFRUN_JSON_HANDOFF.md#read-the-result-before-using-it)
before parsing, retrying commands or sharing captured metadata. Caller scripts
must also preserve a nonzero result rather than replacing it with a later
successful print/parser/report result. Review permissions and remove only your
own captures when they are no longer needed; retain receipt history for audit.

The executable is byte-identical to the prior documented recipe. Native smoke
with pinned-equivalent runtime confirmed exact exits 0/7/2, valid complete JSON,
separate noisy logs, unique captures with a space-containing parent, and valid
success proof after export. Usage guards were exercised. This is agent-run
functional evidence, not independent user adoption or native Windows coverage.
