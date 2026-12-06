# Find files a successful wheel build leaves behind

A wheel build can pass and leave `build/` files or `*.egg-info/` metadata in
your source tree. Those paths may be ignored by Git. ResidueCheck shows which
files the command created, modified, or removed inside an explicit scan root.

Use this workflow to diagnose build side effects before deciding where builds
should run. It uses your existing project; no lab checkout is needed.

## Prepare the build environment

Install [ResidueCheck 1.0.0](INSTALLATION.md#residuecheck-100). The optional
[pipx route](INSTALLATION.md#install-cli-apps-with-pipx) keeps the checker outside
your project. Activate the Python environment that normally builds your package:
the `python` command below must have pip and your project's declared build
requirements. Installing the checker does not supply that backend.

The recipe uses a POSIX shell on macOS/Linux and a local setuptools project.
Provision its build requirements first. It disables build isolation and
package-index lookup, and does not resolve runtime dependencies. For another
backend, use your normal reviewed build command and its requirements.
[pip documents the build options](https://pip.pypa.io/en/stable/cli/pip_wheel/)
and [in-place build side effects](https://pip.pypa.io/en/stable/topics/local-project-installs/#build-artifacts).

From the project root, review your existing changes:

```sh
git status --short
python --version
residuecheck --version
```

Existing changes are allowed; the comparison is between this command's before
and after states. The command runs in `--root`, so `.` below is the project root.
Do not clean or reset your project to try this guide.

## Measure one build

Create an output directory **outside the project being inspected** for the
intentional wheel output, pip cache, and combined build/checker log. Review the
printed path before continuing; `mktemp` uses your configured temporary location.

```sh
residue_output=$(mktemp -d)
printf 'Build output and log: %s\n' "$residue_output"
```

The `.venv` exclusion is a literal relative prefix. Adapt it if your environment
has another name or is outside the root. Keep `build/` and your package's metadata
in scope to find their side effects.

```sh
if PIP_CACHE_DIR="$residue_output/pip-cache" \
   PIP_DISABLE_PIP_VERSION_CHECK=1 PYTHONDONTWRITEBYTECODE=1 \
   residuecheck --root . --exclude .venv -- \
     python -B -m pip wheel --no-index --no-deps --no-build-isolation \
       --wheel-dir "$residue_output/wheels" . \
       > "$residue_output/build.log" 2>&1
then
    residue_status=0
else
    residue_status=$?
fi
cat "$residue_output/build.log"
printf 'ResidueCheck exit: %s\n' "$residue_status"
```

This preserves the checker result for inspection, including under `set -e`.
The final `printf` does not propagate that result. In a CI step that must enforce
it, finish with `exit "$residue_status"` after displaying the log. Do not use
`|| true` to turn unexpected results into a passing check.

## Read the result

A fresh build of the lab's small setuptools package produced these lines among
its output; your package names and counts will differ:

```text
Command: passed (exit 0)
CREATED build/lib/release_demo/cli.py
CREATED src/release_demo.egg-info/PKG-INFO
Result: 6 changes (6 created, 0 modified, 0 removed)
```

The command succeeded. Exit 1 reports remaining filesystem changes. The full
report lists all six files plus before/after entry and hashed-byte counts.
The wheel and log are outside the measured root, so they are not reported.

| Checker exit | Meaning and next step |
| --- | --- |
| `0` | The command passed and the compared file/link state stayed unchanged. |
| `1`, `Command: passed (exit 0)` | Review the named residue; decide which outputs are intended. |
| `1`, `Command: failed (exit N)` | Diagnose the command failure and any residue together. The wrapper returns 1, not the original `N`. |
| `2` | Read the setup/inspection diagnostic. A preflight scan failure prevents the command; a post-command scan failure leaves its effects present. |

If Git status is empty, check whether a reported path is ignored:

```sh
git status --short
git check-ignore -v -- src/release_demo.egg-info/PKG-INFO
```

Substitute an actual reported path. Git's
[status documentation](https://git-scm.com/docs/git-status) explains why ignored
files are absent from ordinary status. `git status --short --ignored` can list
ignored paths, but does not compare their content before and after your command.

An unchanged repeat build can return 0 even when output directories already
exist. ResidueCheck measures changes, not the mere presence of old build files.
In the local rehearsal, rebuilding stale ignored `PKG-INFO` reported that file
as `MODIFIED` while ordinary Git status stayed empty.

The comparison covers regular-file contents and permission bits, and symlink
targets and permission bits. Rewriting a file with identical contents and
permissions can still be clean. Timestamp-only and directory-only changes are
not reported, although traversed directories count toward the entry bound.

## Choose the boundary deliberately

Keep source and metadata in scope while diagnosing. If an output tree is
intentionally outside your check, add its literal relative path with another
`--exclude`; exclusions are not glob patterns. Excluding `*.egg-info` will not
match every metadata directory. Prefer a temporary source copy for builds that
must leave the original checkout unchanged.

If a bound is exceeded, narrow the root or exclude known dependency directories,
then rerun. Defaults allow 10,000 entries, 16 MiB per file, and 256 MiB of hashed
content per snapshot. `--max-changes` only limits displayed changes; it does
not reduce traversal or turn residue into a pass. See the
[reference](../products/residuecheck/README.md#safety-and-scope) for bounds.

The command's effects remain for you to review. The checker does not roll them
back or inspect paths outside its root. Changes restored before the final
snapshot are invisible. The combined log contains unbounded command output;
review it before sharing. Keep the printed output directory until you have
finished inspecting the wheel and log.

The recipe was exercised locally on macOS with Python 3.11 and setuptools
78.1.0, using the pinned installed checker and paths containing spaces. It is
not a Windows, arbitrary-backend, or hosted-workflow coverage claim.
