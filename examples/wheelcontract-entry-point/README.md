# Passing source tests, missing installed command

A Python CLI's source tests pass, but its package metadata does not register
the console command. The wheel builds and installs successfully. Users then
cannot run the command promised by the project.

This example reproduces that release gap with real wheel builds. WheelContract
finds the missing command, then passes the same contract after the packaging
metadata is corrected. No assertion is weakened to make the result pass.

## Replay the example

[Install WheelContract](../../docs/INSTALLATION.md#wheelcontract-107) in a
Python 3.10+ environment and keep it active. This example builds a setuptools
project, so also install its declared build backend into that environment:

```sh
python -m pip install "setuptools>=77"
```

WheelContract disables build isolation when building a project. Its own
installation's isolated build environment does not guarantee the backend is
available when you later run it. The replay checks this prerequisite and never
installs or downloads dependencies itself.

From a current lab checkout:

```sh
python examples/wheelcontract-entry-point/demo.py
```

### Use a checker installed by pipx

If WheelContract is exposed on PATH but not importable in the Python running
the replay, use the explicit installed-command route:

```sh
python examples/wheelcontract-entry-point/demo.py --installed-command
```

Use the same caller environment in which you installed `setuptools>=77` above;
it also needs pip. The caller does **not** need the WheelContract module. The
selected checker app does **not** need setuptools or another source-build backend
for this route. Do not inject the example backend into that app just for this replay.

This mode builds each sample wheel with the calling Python, then passes that
exact artifact to the installed checker with `--wheel`. Broken and corrected
builds use separate fresh output directories, and each must contain exactly
one regular wheel file. The caller's [pip wheel](https://pip.pypa.io/en/stable/cli/pip_wheel/)
uses `--no-index --no-deps --no-build-isolation`: the backend must already be
installed, and the replay does not provision it or resolve target dependencies.
Source tests still run in the caller; installed behavior stays isolated.

The trusted PATH selection is resolved once before entering the temporary
project and printed. Default module/source-build mode remains unchanged, with
no silent fallback. Missing selection, unusable checker, or missing caller
prerequisites return setup 2; unexpected build/replay outcomes return 1.
The same source tests, two missing-command diagnoses, metadata-only fix, and
unchanged contract must all pass. Local live evidence is macOS / Python 3.11 /
pipx 1.7.1, not Windows or a hosted replay claim.

### Get the example files

Pip-only users can obtain the example files while keeping their environment
active:

```sh
git clone https://github.com/sampeng2017/agent-product-lab.git
cd agent-product-lab
python examples/wheelcontract-entry-point/demo.py
```

The replay lives in the lab checkout, not the installed package. Keep the
pinned WheelContract environment active. It copies the project and contract to
a temporary directory, builds and tests there, changes only that copy, and
removes its wheels, build metadata, caches, and environments afterward.

Successful replay exits 0, including its expected installed-command failure.
Missing WheelContract or a suitable backend exits 2 with an installation hint.
Unexpected results exit 1. The fixture is intentionally broken at the start;
do not publish it as your own package.

Maintainers can run eight focused launcher/prerequisite/artifact-selection tests
from the lab root, separately from installed end-to-end replay:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s examples/wheelcontract-entry-point -p test_demo.py -v
```

These tests do not add a mandatory portfolio release gate.

## Why source tests pass

[`project/src/release_demo/cli.py`](project/src/release_demo/cli.py) implements
a greeting and `--version`. The two source tests call that function directly
and validate both behaviors. Source access is explicit through `PYTHONPATH=src`
for that test subprocess only; it does not prove an installed console command
exists.

The fixture's [`pyproject.toml`](project/pyproject.toml) has name, version,
source discovery, and build metadata, but no `[project.scripts]` entry.
The package therefore builds without providing `release-demo` as a command.

## Check what users install

The checked-in [`wheelcontract.toml`](wheelcontract.toml) declares two cases:

```toml
[[case]]
name = "greeting"
argv = ["release-demo"]
stdout_contains = ["hello from the installed wheel"]

[[case]]
name = "version"
argv = ["release-demo", "--version"]
stdout_contains = ["release-demo 1.0.0"]
```

WheelContract builds the project, installs the wheel in a new environment, and
resolves commands only from that environment. Its case processes have checkout
import variables removed. In the replay, this yields:

```text
$ wheelcontract wheelcontract.toml
FAIL greeting
  - installed command not found: release-demo
FAIL version
  - installed command not found: release-demo
Result: 0 passed, 2 failed, 2 total
Exit: 1
```

The build and install succeeded; the promised behavior is missing. This is
contract failure exit 1. Invalid configuration, build failure, and install
failure instead produce setup exit 2 from the WheelContract CLI.

## Correct the package metadata

The replay adds this entry to the temporary project's `pyproject.toml`:

```toml
[project.scripts]
release-demo = "release_demo.cli:main"
```

The standard mapping registers the command against the implemented function;
see the [PyPA entry-point specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/#entry-points).

The same contract then rebuilds and isolated-installs the corrected artifact:

```text
$ wheelcontract wheelcontract.toml
PASS greeting
PASS version
Result: 2 passed, 0 failed, 2 total
Exit: 0
```

The script checks both command exits and their diagnostics, including both
missing-command failures and both corrected passes. Its final line is:

```text
PASS: source tests passed -> installed command missing -> packaging corrected.
```

## Apply this release check to your CLI

Keep your own contract beside release fixtures. Name the command users install
and include a meaningful behavior case, not only `--help`. When checking an
already built artifact, run:

```sh
wheelcontract --wheel dist/your-package.whl path/to/wheelcontract.toml
```

For source builds, point `[artifact].source` at the project directory and make
the declared backend available to the invoking interpreter. Paths are relative
to the contract. The demo's displayed contract commands run in its temporary
copy; use replay to keep the checked-in intentionally broken fixture unchanged.

This sample has no runtime dependencies. WheelContract installs with `--no-deps`
and does not resolve application dependencies. See the
[WheelContract README](../../products/wheelcontract/README.md) for timeout,
output bounds, supported assertions, and the artifact's deliberate limits.

To keep checking future builds, use the
[GitHub Actions starter](../../docs/WHEEL_RELEASE_CI.md). It passes the exact
prebuilt wheel into the same checker rather than relying on source tests or
installing your project into the outer job environment.
