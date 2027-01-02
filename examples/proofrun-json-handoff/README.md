# Executable local JSON capture example

`capture.sh` is the canonical implementation of the [JSON handoff recipe](../../docs/PROOFRUN_JSON_HANDOFF.md).
It uses the installed ProofRun CLI; it is an optional example, not another
package or a mandatory CI gate. No project files or app settings are installed.

Inspect the helper before running verification:

```sh
sh /path/to/agent-product-lab/examples/proofrun-json-handoff/capture.sh --help
```

`-h` and `--help` return 0 on stdout without creating files or invoking ProofRun.
Help works without a manifest, output directory or installed CLI. Capture itself
still needs the prerequisites below. Missing arguments remain setup exit 2.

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

The executable began as a byte-identical copy of the documented recipe. It now
handles verification's expected nonzero result inside a conditional, so strict
invocations such as `sh -eu capture.sh ...` retain the capture path and code.
A strict caller may still stop after the helper returns its nonzero status.

Optional helper-only regression checks (not a portfolio release gate):

```sh
python3 -m unittest discover -s examples/proofrun-json-handoff -p 'test_*.py' -v
```

One test exercises twelve mode/result combinations using a controlled CLI stub:
default sh, -e and -eu with exits 0/2/7/127, forwarded arguments and log/result
bytes. Before correction, six strict-mode failures lost the printed path.
Native smoke
with pinned-equivalent runtime confirmed exact exits 0/7/2, valid complete JSON,
separate noisy logs, unique captures with a space-containing parent, and valid
success proof after export. Usage guards were exercised. This is agent-run
functional evidence, not independent user adoption or native Windows coverage.
