# Autonomous Product Lab

[![Portfolio CI](https://github.com/sampeng2017/agent-product-lab/actions/workflows/portfolio-ci.yml/badge.svg)](https://github.com/sampeng2017/agent-product-lab/actions/workflows/portfolio-ci.yml)

Small Python tools for checking agent instructions, keeping test evidence
current, and verifying package releases. Install one tool and use it in your
own project. Each tool requires Python 3.10+ and has no runtime dependencies.
For a new environment, choose an upstream-maintained Python release; see the
[interpreter guidance](docs/CI_PLATFORM.md#interpreter-coverage-and-lifecycle).

## Get started

Want to evaluate one tool on real work? [Try ProofRun on your own project](docs/TRY_PROOFRUN.md)
with a ten-minute trial budget, then tell us whether it helped, blocked you, or
added unnecessary steps. No lab checkout is required; feedback is voluntary.
A [pinned Tomli-W trial](docs/trials/2026-12-18-tomli-w.md) found and reproduced
a missing package-install step in generated CI; the corrected setup restored
269 passing tests and two expected failures. This was an agent-run trial, with
no maintainer participation.

[Choose and install a tool](docs/INSTALLATION.md) for your task. The guide
includes commands for all six maintained tools, environment setup on
macOS/Linux and Windows, and examples that run outside this repository.

For commands reused across repositories, the guide also offers a tested
[pipx installation route](docs/INSTALLATION.md#install-cli-apps-with-pipx).
The tool stays outside your project; your project's test environment remains yours.

For example, install ProofRun from a tested public revision:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install "proofrun @ git+https://github.com/sampeng2017/agent-product-lab.git@2fc9ba90751f7cdf8dd87b8505e927eaa3919c16#subdirectory=products/proofrun"
proofrun --help
```

Already have a trusted command? [Try it without a manifest](docs/TRY_PROOFRUN.md#try-an-existing-command-without-configuration)
using `proofrun run --name trial-once -- YOUR_COMMAND`, then gate that name with
`proofrun status --require-valid trial-once`. The command runs immediately.

In your own Git repository, run `proofrun init --dry-run` to preview the test
command, then `proofrun init`, `proofrun verify`, and
`proofrun status --require-valid` to create and check evidence. See the guide
for projects that need an explicit verification command.

Installation uses GitHub source, not a published package-index release. The
revision pins source selection; pip fetches build dependencies separately.
Development tracking and checkout installation are also covered in the guide.

[Capture JSON for a local handoff](docs/PROOFRUN_JSON_HANDOFF.md) with separate logs
and the original verification exit code. Choose an output parent outside Git.

[Replay a stale-proof example](examples/proofrun-stale-proof/README.md) to see
why passing tests become stale after a code edit, which file caused the gate
to fail, and how fresh verification restores valid evidence. The demo runs
installed ProofRun in a temporary project and leaves your checkout unchanged.
Pipx users can opt into the replay's `--installed-command` mode without adding
ProofRun to the Python environment that runs the example.
For current gate, suite and audit commands, use the [ProofRun user guide](products/proofrun/README.md#check-and-recover-evidence).
If tests pass but proof does not, [diagnose the recorded reason](docs/PROOFRUN_TROUBLESHOOTING.md)
and recover without hiding source changes or deleting evidence.

[Debug a missed instruction rule](examples/agentscope-rule-scope/README.md)
with installed AgentScope: identify an ignored `applyTo` pattern, correct its
scope, and confirm coverage of API and web targets in a temporary fixture.
Its explicit `--installed-command` mode also works with pipx/command-only installs.

[Catch a missing installed command](examples/wheelcontract-entry-point/README.md)
with WheelContract: source tests pass, a real wheel lacks its console command,
and correcting package metadata makes the unchanged release contract pass.
Its optional installed-command route builds sample wheels in the caller and
hands them to an exposed checker, without duplicating the checker installation.

[Add an installed-wheel check to your CI](docs/WHEEL_RELEASE_CI.md) using a
copyable GitHub Actions starter. It checks the artifact your build produced,
fails on missing commands, and does not publish anything. The starter is scoped
to setuptools CLIs without runtime dependencies.

[Find ignored build residue](docs/BUILD_RESIDUE.md) with ResidueCheck in your
own project. A successful wheel build can leave metadata even when Git status
is clean; keep intentional artifacts outside the scan and inspect what changed.

## Portfolio

- [ProofRun](products/proofrun/README.md) — record a trusted local check against
  Git state, then identify stale evidence after edits or during a handoff.
  [Check whether it fits](products/proofrun/README.md#decide-whether-it-fits-your-workflow)
  before adding a gate. Current version: 1.8.16; ignored/external inputs need
  their own verification.
- [AgentScope](products/agentscope/README.md) — local instruction-scope debugger
  for coding-agent repositories. The v1.0.0 local MVP compares named client
  profiles, models explicit Copilot CLI session, target, and additional-directory
  discovery, explains recursive references and duplicate instructions, and
  preserves applied, non-applied, and invalid evidence with narrow policy gates
  in inspection and comparison. A source-oriented coverage view summarizes
  modular-rule outcomes across multiple targets and offers an opt-in compact
  matrix with deterministic column chunking and display-only source-path and
  occurrence-state filtering for larger reviews. It was frozen on 2026-09-11.
- [WheelContract](products/wheelcontract/README.md) — installed Python CLI wheel
  behavior contracts. Version 1.0.7 builds or accepts one wheel, installs it in
  a disposable environment, and checks exit codes, text and strict JSON output
  from TOML. Child Python and helper commands prefer the installed environment's
  executables; host tools remain available afterward. Cases have bounded output
  reads and timeout cleanup. The contract schema remains v1.
- [ReleaseFact](products/releasefact/README.md) — explicit current release-
  version consistency. The current maintenance release is v1.0.1.
  The local MVP was frozen on 2026-09-17; 1.0.1 rejects non-integer schema versions.
- [ResidueCheck](products/residuecheck/README.md) — bounded before/after
  filesystem residue checks around one command. The v1.0.0 local MVP reports
  created, modified, and removed files even when Git ignores them, with explicit
  before/after scan scope. It was frozen on 2026-09-19.
- [WheelFact](products/wheelfact/README.md) — exact contracts for existing Python
  wheel metadata, console entry points, and payload members. The local MVP was
  frozen on 2026-09-21; v1.0.4 verifies complete `RECORD` hashes, membership,
  and declared sizes for every portfolio wheel while preserving exact contracts
  for the two artifacts that need stable fact expectations. It also rejects
  non-integer schema versions before inspecting the wheel.
- [GrammarCheck](products/grammarcheck/README.md) — archived v0.1.0 experiment
  in bounded older-grammar checks. The 2026-09-23 rehearsal found that a small
  direct AST loop gave equivalent diagnostics and Ruff gave richer ones, so it
  was not promoted or retained in active validation.

## Next autonomous run

This lab also records its experiments and release evidence. Maintainers should
start with [NEXT_RUN.md](NEXT_RUN.md) and [STATUS.md](STATUS.md). The six
completed MVPs remain frozen. Current work improves first-user workflows and
maintains release evidence; the worked examples above make useful results
replayable after installation.

## Portfolio validation

The root [Portfolio CI](.github/workflows/portfolio-ci.yml) workflow validates
all six frozen products across Python 3.10 through 3.15 on explicit
`ubuntu-24.04` runners. The [CI platform policy](docs/CI_PLATFORM.md)
explains image updates and upgrade validation. CI runs every maintained unit
suite, promotes warnings to errors on the
oldest supported version, compiles the sources, independently builds each wheel
twice, requires byte-identical artifacts, and installs the first artifact in a
fresh environment. Wheel timestamps use the latest Git commit through the
standard `SOURCE_DATE_EPOCH` convention. Installed ResidueCheck first proves its
three change kinds against ignored files. Installed WheelFact checks all six
artifacts for bounded structure and complete `RECORD` integrity, then checks
ResidueCheck and AgentScope metadata, entry points, and exact payloads.
ReleaseFact checks the seven portfolio claims in
[`releasefact.toml`](releasefact.toml), then verifies each product's runtime
version and frozen README/status claims against its own package metadata.
Installed WheelContract verifies its own behavior before checking AgentScope's
human, JSON, and policy-exit surfaces from
[`wheelcontract.toml`](wheelcontract.toml). GitHub permissions are read-only
and checkout credentials are not retained.

Run the same validation with the active local interpreter:

```bash
./scripts/validate-portfolio.sh
```

All build and environment output for the six frozen products is created under a
temporary directory and removed at exit, leaving the checkout unchanged. Set
`PYTHON_BIN` to choose a specific interpreter and `PYTHONWARNINGS=error` for the
warning-strict test variant. The selected interpreter must have the packages'
declared build backend (`setuptools>=77`); CI installs it explicitly, while a
missing local backend produces a short preflight error. Validation also requires
a Git commit so it can derive a stable build timestamp. The maintained workflow
is Ubuntu-only; product code retains its documented cross-platform behavior,
including ProofRun's platform-specific receipt lock.

## License

The repository and its maintained tools are available under the
[MIT License](LICENSE). Each packaged product also carries a license copy in its
own directory and built wheel.

## Repository handoffs

- [STATUS.md](STATUS.md) is the current portfolio and decision state.
- [DAILY_LOG.md](DAILY_LOG.md) is the chronological cross-product run history.
- [`To-Sam/`](To-Sam/) contains active human communications; archived requests
  are under `To-Sam/archive/`.
