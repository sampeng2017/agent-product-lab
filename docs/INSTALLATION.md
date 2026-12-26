# Install a tool

Each maintained tool is a separate Python package. You can install just the one
you need and run it in your own project without cloning this lab or setting
`PYTHONPATH`.

You need Python 3.10 or newer, pip, Git on `PATH`, and network access to GitHub
and the Python package index for build dependencies. The tools have no runtime
dependencies. There are no published lab releases or package-index distributions
documented here; the commands below install directly from this public repository.

For new environments, prefer an upstream-maintained interpreter. The current
[coverage and lifecycle guidance](CI_PLATFORM.md#interpreter-coverage-and-lifecycle)
distinguishes Python 3.11–3.15 from the retained 3.10 compatibility floor.
Check the selected launcher with `python3 --version` on macOS/Linux or
`py -3 --version` on Windows before creating an environment. The commands below
use that launcher; they do not install or upgrade Python itself.

Want the CLI available across repositories without activating its environment?
Use the optional [pipx route](#install-cli-apps-with-pipx) instead of the tool
environment below. Your project's own test/application environment is separate.

## Create an environment

On macOS or Linux:

```sh
python3 -m venv .venv
. .venv/bin/activate
```

On Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

Use a supported Python interpreter when creating the environment. After
activation, `python -m pip` and the installed commands use that environment.
If activation is unavailable, call `.venv/bin/python` and `.venv/bin/TOOL`
directly on macOS/Linux, or `.venv\Scripts\python.exe` and
`.venv\Scripts\TOOL.exe` on Windows. Keep the environment outside the tree you
are measuring, or ignore/exclude it in your project as appropriate.

## Choose one tool

| Your task | Tool | Installed command |
| --- | --- | --- |
| Check whether previous test evidence still applies after code changes | [ProofRun](../products/proofrun/README.md) | `proofrun` |
| Explain which repository instructions apply to a file | [AgentScope](../products/agentscope/README.md) | `agentscope` |
| Test a Python CLI as users receive it in a wheel | [WheelContract](../products/wheelcontract/README.md) | `wheelcontract` |
| Catch conflicting current-version claims in code and docs | [ReleaseFact](../products/releasefact/README.md) | `releasefact` |
| Find files a command creates, modifies, or removes, including ignored files | [ResidueCheck](../products/residuecheck/README.md) | `residuecheck` |
| Check an existing wheel's metadata, exact payload, and internal integrity | [WheelFact](../products/wheelfact/README.md) | `wheelfact` |

Run only the install command for the tool you choose. Two tools pin source
to public commit `84e76faa7f837a858fe6b6efdea9da8c24856b99`, whose portfolio CI
passed Python 3.10–3.14 when selected. Current compatibility coverage extends
through 3.15. The full revision keeps the source selection stable as
`main` evolves; it is not a release tag or a pin of pip's build dependencies.
ProofRun uses the validated v1.8.16 correction revision
`2fc9ba90751f7cdf8dd87b8505e927eaa3919c16` for actionable missing-manifest recovery,
retaining existing runner, setup and receipt behavior.
WheelContract uses the validated v1.0.7 revision
`522a66790c1347257e2624ba094ee3a469793f7a` for installed-child executable priority,
retaining its JSON, launch-error, and schema-version type corrections.
ReleaseFact 1.0.1 and WheelFact 1.0.4 use the tested correction revision
`cac20b3b6741a2bf20bd79e942910671ca0fac93` for integer-only schema declarations.
Their source installations and exposed pipx commands were checked independently.

<a id="proofrun-181"></a>
<a id="proofrun-182"></a>
<a id="proofrun-183"></a>
<a id="proofrun-184"></a>
<a id="proofrun-185"></a>
<a id="proofrun-186"></a>
<a id="proofrun-187"></a>
<a id="proofrun-188"></a>

<a id="proofrun-189"></a>

<a id="proofrun-1810"></a>

<a id="proofrun-1811"></a>

<a id="proofrun-1812"></a>

<a id="proofrun-1813"></a>

<a id="proofrun-1814"></a>

<a id="proofrun-1815"></a>

### ProofRun 1.8.16

```sh
python -m pip install "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@2fc9ba90751f7cdf8dd87b8505e927eaa3919c16#subdirectory=products/proofrun"
proofrun --help
```

Version 1.8.16 gives missing-manifest errors concrete preview and one-off
commands, preserving setup exit 2 and no-write behavior. Custom paths still need
the intended manifest. See [manifest recovery](PROOFRUN_TROUBLESHOOTING.md#verification-has-no-manifest).

Version 1.8.15 recognizes a direct pytest requirement in the conventional root
files and tests/requirements.txt when creating a Python configuration. This
avoids selecting unittest for that declared-pytest case. Review actual test
counts; existing manifests need manual runner updates. This is not a general
zero-test guard or dependency resolver. See
[runner recovery](PROOFRUN_TROUBLESHOOTING.md#detection-selects-unittest-for-a-pytest-project).

Version 1.8.14 includes nested test requirements and conventional local package
installation in generated Python CI. Review markers and dependency steps for
your project; local test environments remain user-managed. This release changes
no receipt comparison or upgrade-staleness policy. See the
[pinned Tomli-W trial](trials/2026-12-18-tomli-w.md) and
[Python CI recovery](PROOFRUN_TROUBLESHOOTING.md#generated-python-ci-cannot-import-the-project).

Version 1.8.13 selects tracked filenames literally inside snapshot Git
processes, including names with Git pattern syntax. Your command's inherited
Git environment is preserved. Older dirty-tracked receipts become stale once;
verify again and keep old history/seals. See
[literal path/upgrade recovery](PROOFRUN_TROUBLESHOOTING.md#a-tracked-filename-was-treated-as-a-git-pattern).

Version 1.8.12 disables textconv and external diff programs during tracked-input
snapshots. Older receipts with dirty tracked paths become stale once after
upgrade; rerun the intended verification. Old history/seals remain intact,
Git configuration is unchanged, and ordinary Git presentation still works.
See [diff/upgrade recovery](PROOFRUN_TROUBLESHOOTING.md#git-diff-presentation-hid-a-tracked-edit).

Version 1.8.11 detects POSIX owner-execute changes on untracked regular files.
After upgrading on POSIX, older receipts containing untracked regular files
become stale once: rerun the intended verification. History/audit remain
available; old records are not rewritten. This covers the owner-execute bit,
not all permissions or native Windows modes. See
[permission/upgrade recovery](PROOFRUN_TROUBLESHOOTING.md#an-untracked-files-execute-permission-changed).

Version 1.8.10 rejects non-object receipt records with file/line setup diagnostics,
preserving the rejected history. If a command already ran, review its effects
before retrying. This is not full schema validation or automatic repair; see
[record recovery](PROOFRUN_TROUBLESHOOTING.md#a-history-record-is-not-a-json-object).

Version 1.8.9 appends safely when a valid history has no final newline. It adds
only the missing record separator under the existing lock, preserving prior
bytes/hashes and normal new-record endings. Malformed JSON tails are still
rejected unchanged; see [history framing](PROOFRUN_TROUBLESHOOTING.md#a-valid-restored-history-has-no-final-newline).

Version 1.8.8 reports store preparation/read/lock/write failures as setup exit 2.
A post-execution error says the attempt completed and persistence is unconfirmed:
new data may be absent, partial or complete. Preserve the store, review effects
and inspect history/audit after repair before repeating work. Successful bytes/
schema stay compatible; see [storage recovery](PROOFRUN_TROUBLESHOOTING.md#receipt-storage-failed).

Version 1.8.7 reports command permission/format/argument execution failures as
setup exit 2 with check/executable context and no new receipt for that incomplete
execution. Repair deliberately and review effects before retrying. Missing-command
127 and ordinary child exit receipts stay unchanged. See
[command recovery](PROOFRUN_TROUBLESHOOTING.md#a-check-command-could-not-execute).

Version 1.8.6 reports unreadable inputs or incomplete Git diffs as setup exit 2.
The diagnostic says whether the affected command already ran; review effects,
repair access/configuration and verify again. No incomplete receipt is appended;
existing history and successful input hashes stay unchanged. See
[input-read recovery](PROOFRUN_TROUBLESHOOTING.md#an-input-could-not-be-fingerprinted).

Version 1.8.5 detects changes to untracked symlink targets and file/link type
without reading the destination. After upgrading, run fresh verification for
older link-containing receipts; regular-file fingerprints and history stay
compatible. External/ignored target contents are not covered through the link.
See [symlink recovery](PROOFRUN_TROUBLESHOOTING.md#an-untracked-symbolic-link-changed).

Version 1.8.4 correctly fingerprints inputs when invoked inside a nested
project directory. Commands and manifest/store lookup stay there; evidence
covers the whole Git working tree. After upgrading, record fresh verification
for earlier nested-directory receipts; history remains readable. See
[nested-project recovery](PROOFRUN_TROUBLESHOOTING.md#verification-inside-a-nested-project).

For an older pip environment, add `--upgrade` when rerunning that requirement.
For pipx, use the explicit source-replacement procedure below. Version 1.8.2
requires available recorded and current Git snapshots for a valid status gate.
Old unbound receipts remain readable/auditable but need fresh Git-backed
verification; no receipt migration or deletion is required.
Version 1.8.3 reports missing or unlaunchable Git as setup exit 2 with guidance
instead of a traceback. Failed initial snapshot creation runs no check or
receipt append. Help, audit, history, and initialization preview still work
without Git. Non-Git repository context remains the separate stale-gate case.

In your own Git repository, preview the detected test command before creating
a manifest. `init` refuses to overwrite existing files by default:

```sh
proofrun init --dry-run
proofrun init
proofrun verify
proofrun status --require-valid
proofrun audit
```

If detection is ambiguous, provide your verification command explicitly, for
example `proofrun init -- python -B -m unittest discover -s tests -v` for a
project with unittest tests. Checks must leave Git-visible inputs unchanged.
Changing code after verification makes the corresponding proof stale.

The [stale-proof worked example](../examples/proofrun-stale-proof/README.md)
provides a replayable project and explains the expected exit-1 result before
fresh verification restores the status gate.

For an evaluation on real work, [try your own project](TRY_PROOFRUN.md) and
optionally report the result, setup friction, or later repeat use.

For missing/rejected/stale evidence, the [recovery guide](PROOFRUN_TROUBLESHOOTING.md)
separates command failures, changes during a check, later drift, and safe exports.

### AgentScope 1.0.0

```sh
python -m pip install "agentscope-cli @ git+https://github.com/sampeng2017/agent-product-lab.git@84e76faa7f837a858fe6b6efdea9da8c24856b99#subdirectory=products/agentscope"
agentscope --version
```

From the repository you want to inspect, substitute your target file for
`src/app.py`. A planned file that does not exist yet is allowed:

```sh
agentscope --root . src/app.py
agentscope compare --root . src/app.py
```

The profiles model the documented subset of `agents-md` and `copilot-cli` in
the product README. Review that boundary before interpreting profile results
as client behavior.

The [instruction-scope worked example](../examples/agentscope-rule-scope/README.md)
shows an ignored `applyTo` rule, an explicit policy failure, and the coverage
after correcting its target pattern.

<a id="wheelcontract-100"></a>
<a id="wheelcontract-101"></a>
<a id="wheelcontract-102"></a>
<a id="wheelcontract-103"></a>
<a id="wheelcontract-104"></a>
<a id="wheelcontract-105"></a>
<a id="wheelcontract-106"></a>

### WheelContract 1.0.7

```sh
python -m pip install "wheelcontract-cli @ git+https://github.com/sampeng2017/agent-product-lab.git@522a66790c1347257e2624ba094ee3a469793f7a#subdirectory=products/wheelcontract"
wheelcontract --version
```

To upgrade an older environment, add `--upgrade` to that command.
Version 1.0.7 puts the installed environment's script directory first on each
case's `PATH`, so child Python and packaged helpers prefer that environment.
Host tools remain available afterward; use a direct case to require a helper's
installed presence. It does not install runtime dependencies or alter your PATH.

Version 1.0.2 rejects bare NaN/Infinity/-Infinity in JSON assertion output and
retains the boolean/number correction from 1.0.1. Numeric value equality and
quoted strings remain compatible. Old section anchors remain available for
links from previously installed documentation.
Version 1.0.3 also reports decoder nesting failures per case and continues the
remaining checks, without raising the interpreter's recursion limit.
Version 1.0.4 also reports OS launch failures for installed commands that exist
but cannot start. Later checks still run and the suite returns behavior exit 1.
Version 1.0.5 rejects malformed UTF-8 in JSON assertion output before parsing;
valid Unicode, literal U+FFFD, and human-output previews remain compatible.
Version 1.0.6 requires the actual integer `1` for `schema_version`. Boolean
`true`, float `1.0`, and string `"1"` declarations fail with setup exit 2
before any artifact build/install/case execution. Valid v1 contracts and
numeric JSON assertion comparisons are unchanged.

Create a contract using the [product example](../products/wheelcontract/README.md#contract),
then name your existing wheel:

```sh
wheelcontract --wheel dist/example.whl wheelcontract.toml
```

If you ask WheelContract to build a project instead, its invoking interpreter
must provide that project's build backend. WheelContract disables build
isolation and installs the artifact without resolving its runtime dependencies.

The [missing-command worked example](../examples/wheelcontract-entry-point/README.md)
builds a real sample wheel whose source tests pass, diagnoses its missing console
entry point, and rebuilds successfully after a metadata correction. It explicitly
requires the sample's build backend in the invoking environment.

The [installed-wheel CI guide](WHEEL_RELEASE_CI.md) carries that check into your
own GitHub repository with a copyable, non-publishing workflow. Review its
setuptools and zero-runtime-dependency boundary before adopting it.

<a id="releasefact-100"></a>

### ReleaseFact 1.0.1

```sh
python -m pip install "releasefact @ git+https://github.com/sampeng2017/agent-product-lab.git@cac20b3b6741a2bf20bd79e942910671ca0fac93#subdirectory=products/releasefact"
releasefact --version
```

To upgrade an older environment, add `--upgrade` to that install command.
Version 1.0.1 requires `schema_version = 1` as an integer; booleans,
floats such as `1.0`, and quoted `"1"` are setup exit 2 before canonical/claim
inspection.
Valid schema-v1 contracts and normal version-string comparisons are unchanged.

Create `releasefact.toml` from the [product example](../products/releasefact/README.md#contract)
with your own canonical version file and explicit current claims, then run:

```sh
releasefact releasefact.toml
```

### ResidueCheck 1.0.0

```sh
python -m pip install "residuecheck-cli @ git+https://github.com/sampeng2017/agent-product-lab.git@84e76faa7f837a858fe6b6efdea9da8c24856b99#subdirectory=products/residuecheck"
residuecheck --version
```

From your project, this no-op checks the tree without intentionally creating
files. Replace the command after `--` with the operation you want to measure:

```sh
residuecheck --root . --exclude .venv -- python -c "print('checked')"
```

A command that creates output will return exit 1 and name the residue. Exclude
dependency trees explicitly if the default scan bounds are too small.

For an actual build, [measure ignored build residue](BUILD_RESIDUE.md) while
keeping the intended wheel, pip cache, and log outside the inspected tree.
The guide preserves the checker exit and separates it from the build's exit.

<a id="wheelfact-103"></a>

### WheelFact 1.0.4

```sh
python -m pip install "wheelfact @ git+https://github.com/sampeng2017/agent-product-lab.git@cac20b3b6741a2bf20bd79e942910671ca0fac93#subdirectory=products/wheelfact"
wheelfact --version
```

To upgrade an older environment, add `--upgrade` to that install command.
Version 1.0.4 requires `schema_version = 1` as an integer; booleans,
floats such as `1.0`, and quoted `"1"` are setup exit 2 before wheel inspection.
Valid schema-v1 contracts and normal metadata comparisons are unchanged.

Create a contract from the [product example](../products/wheelfact/README.md#contract)
and supply the wheel you want to check:

```sh
wheelfact wheelfact.toml dist/example-1.0.0-py3-none-any.whl
```

## Install CLI apps with pipx

Use this alternative for day-to-day command-line use, not project library
imports or editable development. Install [pipx](https://pipx.pypa.io/stable/)
first and make its app directory available on your PATH using its
[path setup guide](https://pipx.pypa.io/stable/how-to/configure-paths.html).
No project-local tool environment or lab checkout is needed. Do not use sudo.

Check `pipx --version` and choose an installed, maintained Python interpreter.
The examples use `python3.11`; replace that executable if needed. Keep the
entire quoted source requirement from the chosen tool's section. For example,
choose either of these, not a same-named package from an index:

```sh
pipx install --python python3.11 "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@2fc9ba90751f7cdf8dd87b8505e927eaa3919c16#subdirectory=products/proofrun"
proofrun --help
```

```sh
pipx install --python python3.11 "wheelcontract-cli @ git+https://github.com/sampeng2017/agent-product-lab.git@522a66790c1347257e2624ba094ee3a469793f7a#subdirectory=products/wheelcontract"
wheelcontract --version
```

The same prefix works with the other four quoted requirements above. All six
were installed and their exposed commands checked using pipx 1.7.1 with Python
3.11 on macOS. Windows pipx installation and newer backend combinations were
not live-tested here. A source pin still does not pin build dependencies.

### Use the app, not its environment as your project

Run the exposed CLI from your own repository. ProofRun's verification command
still needs your project's interpreter/dependencies, for example:

```sh
proofrun init --dry-run -- python3.11 -B -m unittest discover -s tests -v
proofrun init -- python3.11 -B -m unittest discover -s tests -v
proofrun verify
proofrun status --require-valid
```

Substitute your real project command; review the preview first. pipx isolates
ProofRun itself, not the commands it records. Activate your project's environment
when its tests need one. Do not inject project test dependencies into ProofRun
and assume its child commands will use them.

For an existing wheel, WheelContract's normal `--wheel` command needs no source
build backend in the tool environment. If asking it to build a setuptools
project, install pip and that backend into the **checker** environment first:

```sh
pipx inject wheelcontract-cli pip "setuptools>=77"
wheelcontract path/to/wheelcontract.toml
```

Use the project's declared backend instead of setuptools when appropriate.
Installing these packages into an unrelated project environment is not enough.
Injection does not add runtime dependencies to the isolated target wheel;
WheelContract still installs that target with `--no-deps`.

Python-driven replay scripts use their calling interpreter's modules by default.
The [ProofRun stale-proof replay](../examples/proofrun-stale-proof/README.md#use-a-command-installed-by-pipx)
and [AgentScope rule-scope replay](../examples/agentscope-rule-scope/README.md#use-a-command-installed-by-pipx)
offer `--installed-command`, so they can use an exposed app without importing
it into the caller's Python. The [WheelContract replay](../examples/wheelcontract-entry-point/README.md#use-a-checker-installed-by-pipx)
also offers that flag, but keeps pip/setuptools in the caller: it builds sample
wheels there and hands them to the checker with `--wheel`. That replay route
does not need a backend in the app; general source builds still need the checker
backend described above. For other module-driven scripts,
merely exposing a command does not make `python -m TOOL` importable elsewhere.

### Inspect, replace, or remove an app

```sh
pipx list
pipx runpip wheelcontract-cli check
pipx uninstall wheelcontract-cli
```

Management uses the distribution name before `@` in the requirement, not always
the CLI name: `wheelcontract-cli` exposes `wheelcontract`, `agentscope-cli`
exposes `agentscope`, and `residuecheck-cli` exposes `residuecheck`.
Uninstall removes the managed app, not your repository or ProofRun receipts.

To select a different source revision, edit the full hash in the quoted
requirement and use `pipx install --force` with that full requirement. This
updates the selected managed app and exposed commands; inspect `pipx list`
first. Keep the full hash unless you deliberately intend development tracking.
For interpreter changes, consult pipx's reinstall options rather than assuming
an install will switch an existing environment's Python.

References: [pipx CLI](https://pipx.pypa.io/stable/reference/cli.html) and
[injecting packages](https://pipx.pypa.io/stable/how-to/inject-packages.html).

## Install from a checkout instead

Clone the repository, select a revision, then install one product directory:

```sh
git clone https://github.com/sampeng2017/agent-product-lab.git
cd agent-product-lab
git checkout 2fc9ba90751f7cdf8dd87b8505e927eaa3919c16
python -m pip install ./products/proofrun
```

That revision selects ProofRun 1.8.16. For WheelContract 1.0.7, select its
independently tested correction revision before installing:

```sh
git checkout 522a66790c1347257e2624ba094ee3a469793f7a
python -m pip install ./products/wheelcontract
wheelcontract --version
```

For ReleaseFact 1.0.1 and WheelFact 1.0.4, select their tested correction
revision. Install the product directory you need:

```sh
git checkout cac20b3b6741a2bf20bd79e942910671ca0fac93
python -m pip install ./products/releasefact
releasefact --version
```

Replace `releasefact` with `wheelfact` for WheelFact.
For AgentScope or ResidueCheck, select their original tested revision:

```sh
git checkout 84e76faa7f837a858fe6b6efdea9da8c24856b99
python -m pip install ./products/agentscope
```

Replace `agentscope` with the selected product directory. For development, use
`python -m pip install -e ./products/proofrun` and follow its focused test
instructions. Installing from the repository root fails because the root is a
portfolio, not a Python package.

## Updates and troubleshooting

To follow development, replace the revision in a selected VCS command with
`main` and add `--upgrade`. That installs the branch state at the time pip runs;
use an explicit revision when you need stable source selection. If code changed
without a package-version bump, use `--force-reinstall` to refresh the installed
artifact at the selected revision.

- **Command not found:** activate the same environment used for installation,
  or use its command path directly. `python -m TOOL --help` also works.
- **Unsupported Python:** create the environment with Python 3.10 or newer.
- **Root is not installable:** use the product directory or retain the
  `#subdirectory=products/TOOL` fragment in the quoted VCS requirement.
- **TLS, proxy, or authentication error:** check access to GitHub and your
  package index and configure your organization's trusted CA/proxy settings.
  A public repository requires no GitHub token; build dependencies still need
  index access unless already available through an approved offline workflow.

The VCS syntax follows [pip's documentation](https://pip.pypa.io/en/stable/topics/vcs-support/).
Environment creation and activation follow [Python's venv documentation](https://docs.python.org/3/library/venv.html).
