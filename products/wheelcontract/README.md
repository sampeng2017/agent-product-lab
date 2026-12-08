# WheelContract

WheelContract verifies the behavior users receive from an installed Python CLI
wheel. It builds a local project or accepts an existing `.whl`, installs that
single artifact without dependencies in a disposable virtual environment, and
runs explicit argument vectors from a small TOML contract.

The v1.0 local MVP focuses on the release gap demonstrated by this portfolio:
source tests can pass while an installed command, JSON shape, or documented
policy exit has regressed.

## Install

Use the [tested Git installation guide](../../docs/INSTALLATION.md#wheelcontract-106)
to install this package alone. Then create a contract like the one below and run
`wheelcontract --wheel dist/example.whl wheelcontract.toml` with your wheel path.

For a CLI available across repositories, use the optional
[pipx route](../../docs/INSTALLATION.md#install-cli-apps-with-pipx). That guide
also explains source-build prerequisites inside the checker's app environment.

[Replay the missing-command release example](../../examples/wheelcontract-entry-point/README.md)
to see passing source tests, a wheel without its console entry point, and a
metadata correction that makes the same installed-behavior contract pass.
Its `--installed-command` replay mode can use a pipx checker without a backend
in that app: the caller supplies pip/setuptools, builds the sample wheels, and
hands them to the checker. The caller does not need the WheelContract module.

[Add the check to GitHub Actions](../../docs/WHEEL_RELEASE_CI.md) with a
copyable workflow that builds one wheel and checks that exact artifact. The
starter uses setuptools and no runtime dependencies; it does not publish.

Current hosted compatibility evidence covers Python 3.10–3.15 on Ubuntu.
See the [interpreter policy](../../docs/CI_PLATFORM.md#interpreter-coverage-and-lifecycle)
for tested coverage versus upstream maintenance and other-platform limits.

## Contract

`schema_version` must be the TOML integer `1`. Boolean `true`, float `1.0`,
and string `"1"` are invalid version declarations; no coercion is performed.
Version 1.0.6 rejects these as setup errors (exit 2)
before building or installing the artifact. Both Python parser routes enforce
the same type requirement; the schema itself remains v1.

```toml
schema_version = 1

[artifact]
# Local project directory or one .whl, relative to this file.
source = "."

[run]
timeout_seconds = 30
max_output_bytes = 65536

[[case]]
name = "version"
argv = ["example", "--version"]
stdout_contains = ["example 1.0"]

[[case]]
name = "usage-error"
argv = ["example", "--unknown-option"]
exit = 2
stderr_contains = ["unrecognized arguments: --unknown-option"]

[[case]]
name = "policy-json"
argv = ["example", "check", "--json", "--strict"]
exit = 1

[case.json]
schema_version = 2
failure_count = 1
```

Each command must name an installed console entry point or `python`; shell
evaluation and command paths are rejected. Arguments may include
`{manifest_dir}` to refer to checked-in fixtures without relying on the caller's
working directory. Every case runs from a clean temporary directory with common
Python import-leak variables removed. Cases default to exit 0, and repeated
`stdout_contains` and `stderr_contains` fragments plus top-level scalar JSON
fields are supported.

Starting in 1.0.7, each case's `PATH` starts with the installed environment's
`bin` directory (`Scripts` on Windows). Child commands such as `python` or a
packaged helper prefer that environment, matching executable lookup in an
activated virtual environment. The caller's environment is not modified.

The inherited host `PATH` follows it, so external tools remain available. This
is not a hermetic command allowlist: a helper absent from the wheel may still
resolve on the host. If a helper must be shipped, include a direct case such as
`argv = ["your-helper", "--version"]` as well as testing the parent command.
Direct case commands must exist in the installed environment; they never fall
back to the host. Runtime dependencies are still not installed automatically.

Each case runs in a distinct process group. On timeout, WheelContract terminates
the full group, waits for a short fixed grace period, then force-kills residual
descendants before removing the disposable environment. Unix uses session and
process-group signals; Windows uses native process-tree termination.

The runner executes every case and reports every failure. Exit 0 means all
contracts passed, 1 means behavior differed, and 2 means the manifest, build, or
installation was invalid. Output beyond `max_output_bytes` fails the case and is
truncated in diagnostics; each case also has a timeout.

An installed command that exists but cannot start (for example, its script
names a missing interpreter) fails that case with an OS error diagnostic.
Later cases still run and the suite returns exit 1. No child exit code or
stdout/stderr is invented for a process that never started. Build and
installation failures remain setup exit 2.

## Run locally

```bash
PYTHONPATH=src python3 -m wheelcontract path/to/wheelcontract.toml
PYTHONPATH=src python3 -m wheelcontract --wheel dist/example.whl wheelcontract.toml
PYTHONPATH=src python3 -m wheelcontract wheelcontract.toml
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

`--wheel` requires one existing `.whl` file; it never interprets a project
directory as an override. Python 3.11+ uses the standard TOML parser. The Python
3.10 zero-dependency fallback intentionally accepts only this documented schema
and ordinary quoted strings, integers, booleans, and string arrays. It rejects
duplicate keys and sections consistently with the standard parser.

## Deliberate limits

JSON expectations distinguish booleans from numbers: `ready = true` rejects
JSON `1`, and an expected numeric `1` rejects JSON `true`. Numeric values
retain value equality, so JSON `1.0` satisfies an expected `1`. Strings do not
coerce to numbers. Mismatches are reported per field and fail the case.

When a case declares JSON expectations, bare `NaN`, `Infinity`, and `-Infinity`
make its stdout invalid even in nested or unasserted values. Such output fails
the case with exit 1. Quoted strings containing those words remain valid.
Python's default decoder accepts these extensions, so WheelContract rejects
them explicitly; see the [Python JSON documentation](https://docs.python.org/3/library/json.html#infinite-and-nan-number-values).

Output beyond the interpreter's JSON nesting limit fails that case with a
bounded diagnostic. Later cases still run; WheelContract does not increase the
decoder's recursion limit or abort the suite with a traceback.

JSON assertion output must be valid UTF-8. Malformed byte sequences fail the
case with a bounded diagnostic rather than being replaced before parsing.
Valid Unicode, including an actual U+FFFD replacement character, still passes.
Readable stdout/stderr previews and non-JSON checks retain replacement decoding.
Output exceeding the byte limit fails that bound; a character split by the
limit is not mislabeled as malformed UTF-8. This keeps presentation separate
from validation, consistent with JSON's UTF-8 interchange encoding in
[RFC 8259 section 8.1](https://www.rfc-editor.org/rfc/rfc8259#section-8.1).

- One Python project or wheel and one disposable environment per contract.
- No dependency resolution, environment matrix, shell, hooks, or arbitrary
  working-directory configuration.
- Process-tree cleanup applies to timed-out cases; commands that intentionally
  daemonize and exit successfully are outside the contract model.
- JSON assertions address top-level scalar fields only.
- Build isolation is disabled, so the invoking interpreter must already provide
  the project's declared build backend.

These boundaries keep WheelContract an artifact behavior check rather than a
tox/nox replacement. This repository exercises both the six-case AgentScope
contract at the portfolio root and the compact five-case self-contract in this
directory.

## Maintenance status

WheelContract v1.0.7 is a frozen local MVP. Its schema-v1 contract, exit
semantics, and synchronous process-lifecycle boundary remain stable. Resume
feature work only for a reproduced installed-artifact defect; use the focused
suite and portfolio validator as the release contract.
