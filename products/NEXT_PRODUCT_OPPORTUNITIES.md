# Next-product opportunity comparison — 2026-09-11

This comparison follows AgentScope's v1.0.0 release audit. It favors a frequent,
specific local workflow that can produce a useful credential-free prototype.

## Candidate 1: installed-artifact behavior contract runner — selected

- **Target user:** maintainers of Python command-line packages who test source
  thoroughly but only perform a shallow smoke after building a wheel.
- **Painful job:** prove that the artifact users install exposes every intended
  command, emits parseable output, and retains documented exit contracts.
- **Concrete evidence:** before this audit, portfolio CI built and isolated-
  installed AgentScope but exercised only `agentscope --version`. A broken
  packaged inspection, comparison, coverage, JSON, or policy path could pass.
- **Smallest useful wedge:** a dependency-free TOML contract runner that builds
  or accepts one wheel, installs it in a disposable environment, runs explicit
  argument vectors, and checks exit codes plus small stdout/JSON assertions.
- **Alternatives:** tox can build/install wheels and run arbitrary environment
  commands, but it is a broad multi-environment orchestrator. Bespoke shell is
  lightweight but repeats fragile exit and JSON checks between projects.
- **Principal risk:** the wedge is too small unless its manifest and diagnostics
  are substantially clearer than a short CI function.

## Candidate 2: wheel-content auditor

- **Painful job:** catch missing package files, accidental tests or caches, and
  malformed top-level layouts before upload.
- **Why not selected:** `check-wheel-contents` already checks common wheel file-
  tree mistakes and can compare a source package tree with wheel paths. A new
  local MVP would have little differentiated surface.

## Candidate 3: package metadata and README release checker

- **Painful job:** catch metadata defects and broken long-description rendering
  before publishing to PyPI.
- **Why not selected:** the Python Packaging User Guide already recommends
  `twine check` for built distributions. Extending that surface would require a
  narrower unmet case than this portfolio has demonstrated.

## Candidate 4: general Python environment matrix runner

- **Painful job:** build, install, and test packages across interpreter and
  dependency combinations.
- **Why not selected:** tox already owns this broader job with isolated build and
  run environments, wheel/sdist modes, and structured configuration. Competing
  at that scope would sacrifice the portfolio's small-product constraint.

## Decision and first evidence

Select the installed-artifact behavior contract runner. The enhanced portfolio
validator is its first dogfood specimen: it now exercises AgentScope's three
installed human surfaces and three JSON policy-failure paths, checks exact exit
1 semantics, and validates schema versions and key aggregates. The next run
should extract only this proven pattern into a standalone prototype and compare
its manifest/diagnostics against the equivalent shell before committing to the
product.

## Prototype result — 2026-09-12

WheelContract v0.1.0 validates the hypothesis strongly enough to continue. Its
strict 52-line contract expresses six AgentScope human, JSON, and policy-exit
cases while the portfolio validator sheds 67 lines of bespoke shell and embedded
Python parsing. The same installed runner produces ordered per-case results and
aggregated failures, applies time and output bounds, removes checkout import
variables, and can consume the already-built wheel.

This is a clarity and reuse improvement even though the contract itself is not
shorter than the command list alone: expectations are adjacent to each case,
failure semantics are shared and tested, and the CI shell no longer implements
a one-off assertion framework. Continue WheelContract narrowly, using real
contract diagnostics as the evidence for the next feature rather than expanding
into general environment orchestration.

## Next-product comparison — 2026-09-15

WheelContract's v1.0.0 audit supplied fresh repository-local evidence for the
next choice. The comparison favors a bounded, credential-free experiment over
reopening any frozen product.

### Candidate 1: release-fact consistency checker — selected

- **Demonstrated pain:** `products/README.md` still called WheelContract an
  active v0.1.0 prototype after the implementation, package metadata, contract,
  root README, and status had advanced to v0.3.0.
- **Smallest useful wedge:** read one canonical version from project TOML and
  verify explicit current-version claims in a short allowlist of source,
  contract, and documentation files; report all drift without editing.
- **Decision test:** retain it only if its declaration and complete diagnostics
  are materially clearer than focused `rg` plus shell comparisons.
- **Principal risk:** configurable text matching becomes a generic regex engine
  or adds more maintenance than the drift it prevents.

### Candidate 2: documentation command-example executor

- **Evidence:** all three products expose multiple README commands, but their
  focused suites and installed behavior contracts already cover the important
  surfaces.
- **Why not selected:** reliable example execution would need per-snippet setup,
  fixtures, and skip semantics, quickly overlapping WheelContract and general
  documentation-test tools.

### Candidate 3: cross-platform process-cleanup probe

- **Evidence:** WheelContract's Windows process-tree path is unit-pinned but not
  live-tested, while macOS is live-tested and Ubuntu CI is configured.
- **Why not selected:** the missing evidence requires a Windows runner or remote
  CI rather than a distinct local product; the repository currently has neither.

### Candidate 4: temporary-output disk limiter

- **Evidence:** WheelContract bounds reads and diagnostics but spools child
  output to temporary files before reading.
- **Why not selected:** no real contract has demonstrated problematic disk use,
  and a robust cross-platform streaming limiter would reopen a frozen product
  for speculative complexity.

### Selected experiment

Prototype `ReleaseFact` against a disposable fixture modeled on today's stale
portfolio claim. Keep the first slice read-only: one canonical TOML value,
explicit file claims, deterministic all-mismatch output, and separate drift
versus invalid-setup exits. Do not dogfood or retain it until comparison with the
equivalent shell demonstrates a clarity or diagnostic advantage.

## Prototype result — 2026-09-16

ReleaseFact v0.1.0 meets the retention threshold. Its schema-v1 contract names
one canonical TOML string and exact one-line templates with a single version
slot. A fixture modeled on the stale WheelContract portfolio claim reports three
different actual versions, expected value, file, and line in one deterministic
run. Missing or ambiguous selectors are setup exit 2 rather than misleading
drift exit 1.

The declaration is slightly longer than three focused searches. The equivalent
reliable shell, however, must also extract values, continue after failures,
validate selector cardinality, preserve order, distinguish invalid setup, and
aggregate the result. Centralizing that tested behavior is a material clarity
and reuse gain. A seven-claim root contract now dogfoods package, product docs,
and portfolio docs from the installed wheel.

Retain the product narrowly. The next run should rehearse a version bump in a
disposable checkout and change schema v1 only if that exercise demonstrates a
specific diagnosis gap.

## ReleaseFact release result — 2026-09-17

The disposable seven-claim rehearsal changed only the canonical version first.
ReleaseFact named all seven stale files and lines with their actual and expected
values. After the first claim update pass, it caught one root README claim that
had been missed; following that final diagnostic produced a clean run. No output
was ambiguous or redundant, and no claim was missing.

A release audit then verified the wheel contents and metadata, installed and
source command surfaces, help/version, passing contract, aggregate drift exit 1,
invalid-setup exit 2, docs, tests, and the Python 3.10 fallback. ReleaseFact was
promoted unchanged from v0.1.0 to v1.0.0 and frozen as the fourth local MVP.

## Next-product comparison — 2026-09-17

The release audit also exposed new repository-local evidence: the portfolio
validator claimed to leave the checkout unchanged, but direct PEP 517 builds
refreshed ignored `*.egg-info/` directories. Ordinary Git status remained clean.
The validator now builds from temporary source copies, but the detection gap is
worth one bounded experiment.

### Candidate 1: ignored command-residue detector — selected experiment

- **Demonstrated pain:** build metadata changed in every product checkout while
  the validator and Git status both appeared clean.
- **Smallest useful wedge:** compare a bounded filesystem snapshot before and
  after one command and report created, modified, and removed paths, including
  ignored files, without retaining file contents or changing the target tree.
- **Decision test:** retain it only if exclusions, bounds, and the resulting
  report are materially clearer than focused `find` plus hashing shell.
- **Principal risk:** it becomes a general runner or performs expensive,
  surprising traversal over dependencies and caches.

### Candidate 2: wheel metadata contract

- **Evidence:** today's release audit manually inspected name, version, license,
  Python requirement, entry point, and wheel members.
- **Why not selected:** the portfolio already validates installed behavior, and
  established packaging checks cover common metadata/content failures. The
  ignored-residue defect is both fresher and not covered by current gates.

### Candidate 3: documentation command executor

- **Evidence:** all four products document local commands that are partly
  repeated in validation.
- **Why not selected:** fixture/setup semantics would overlap WheelContract and
  broader documentation-test tooling without a newly demonstrated failure.

### Candidate 4: local Python-version matrix runner

- **Evidence:** hosted CI declares Python 3.10 through 3.14 while local runs
  usually exercise one or two installed interpreters.
- **Why not selected:** interpreter availability is environmental, the existing
  CI matrix already owns the contract, and no matrix-only defect was observed.

## Ignored-residue prototype result — 2026-09-18

ResidueCheck v0.1.0 meets the initial retention threshold. A disposable fixture
with `*.cache` ignored reproduces created, modified, and removed command output;
the tool names all three even though an equivalent Git status is empty.

The compact invocation is materially clearer than the focused portable shell
alternative. Reliable shell needs two sorted path manifests, explicit pruning,
per-file size checks and hashing, total limits, a three-way join/diff, bounded
rendering, cleanup, and careful failure propagation around the wrapped command.
ResidueCheck centralizes those mechanics while keeping exclusions literal and
visible. Its cost is also explicit: it traverses twice and hashes every included
regular byte twice, bounded by entry, per-file, and total-byte limits.

Retain the prototype narrowly. The next decision should wrap an actual wheel
build in a disposable product copy, measure the scan, and inspect whether normal
build exclusions become cumbersome. Do not add configuration, rollback,
watching, or sandbox behavior unless that exercise proves a concrete need.

## ResidueCheck release result — 2026-09-19

The installed v0.1.0 artifact wrapped a real ReleaseFact PEP 517 wheel build from
a clean Git archive. It reported all ten created `build/`, `dist/`, and
`*.egg-info/` files. After one source edit, a repeated build reported only the
copied module and rebuilt wheel as modified. No glob exclusions were needed.

The direct fresh build took about 0.59 seconds and the wrapped build about 0.68
seconds on this host. A no-op two-snapshot scan took about 0.10 seconds over 38
entries and 49,167 bytes. The dogfood did expose one diagnostic gap: changed
runs did not disclose that scope. Version 1.0.0 now reports before/after entry
and byte totals on every completed check and correctly renders singular counts.

Wheel contents/metadata, installed help/version, exits 0/1/2, Python 3.10 grammar
compatibility, and Python 3.11/3.14 behavior passed audit. ResidueCheck is frozen
as the fifth local MVP without adding configuration, globs, rollback, or watcher
behavior.

## Next-product comparison — 2026-09-19

ResidueCheck's release audit repeated a manual pattern already used for the
other artifacts: inspect exact wheel members, metadata, and entry points before
freezing. That provides the strongest repository-local candidate for one more
bounded experiment.

### Candidate 1: exact wheel-structure contract — selected experiment

- **Demonstrated pain:** every release audit uses a bespoke `zipfile`/metadata
  snippet to confirm name, version, Python requirement, license, entry point,
  and intended package members.
- **Smallest useful wedge:** check one existing wheel against one strict TOML
  contract with exact scalar metadata, console entry points, and package member
  lists; report every mismatch without building or installing anything.
- **Decision test:** retain it only if the declaration and complete diagnostics
  are materially clearer than a focused standard-library assertion script.
- **Principal risk:** it grows into a general packaging linter already served by
  established ecosystem tools or overlaps WheelContract's installed behavior.

### Candidate 2: portfolio interpreter selector

- **Evidence:** the default `python3` lacked the required build backend while
  local `python3.11` satisfied it, so today's first validation preflight failed.
- **Why not selected:** `PYTHON_BIN` already makes selection explicit, and silent
  interpreter discovery would weaken reproducibility for a local convenience.

### Candidate 3: ignored build-artifact cleanup

- **Evidence:** historical `build/` and `*.egg-info/` trees remain in product
  directories even though current validation uses temporary source copies.
- **Why not selected:** cleanup is destructive, ownership predates current runs,
  and residue detection—not deletion—is the reusable behavior demonstrated.

### Candidate 4: persistent ResidueCheck benchmark reports

- **Evidence:** the release dogfood measured traversal size and elapsed overhead.
- **Why not selected:** the stable CLI now exposes scan scope, while timing is
  host- and command-specific and does not justify a report schema.

The next run should prototype the exact wheel-structure contract against the
frozen ResidueCheck wheel. Abandon it if a short transparent script remains the
clearer maintenance choice.

## GrammarCheck experiment result — 2026-09-23

GrammarCheck v0.1.0 did not clear its retention threshold. A disposable fixture
combined one compatible file with Python 3.11 exception-group syntax, a Python
3.12 type statement, a Python 3.13 default type parameter, and a compiler-only
top-level `return`. Targeting Python 3.10, GrammarCheck reported all four
incompatible files, their locations and reasons, one pass, and bounded totals.

A focused 13-line `ast.parse(feature_version=(3, 10))` plus `compile` loop
reported the same four incompatible files and reasons. Current Ruff 0.16.8 also
reported all four, added source excerpts, and emitted both the type-statement
and default-type-parameter incompatibilities for the Python 3.13 file. Its
documented `target-version` setting already covers this broader maintained use
case.

The stable path selection and bounds were useful but did not outweigh a seventh
package's maintenance and build cost. Keep the prototype as archived evidence,
remove it from active portfolio validation, and select a different opportunity
next run rather than expanding its scope.

## Source-distribution rehearsal result — 2026-09-25

A disposable ReleaseFact build used the standard `build` frontend to create an
sdist and direct wheel, then pip built and installed a wheel from that sdist.
The two wheels were byte-identical, both published artifacts passed
`twine check --strict`, and installed behavior passed. This did not demonstrate
evidence beyond the existing direct-wheel, WheelFact, and WheelContract gates,
so a permanent sdist dependency and validation path were rejected.

Two sdists built from separate source copies were not byte-identical even with
the Git-derived `SOURCE_DATE_EPOCH`: both source and generated tar member mtimes
reflected their copy/build times. Because the portfolio publishes no sdists,
normalizing those archives would be speculative rather than a current product
improvement.

The frontend did expose an overdue setuptools warning for every package's
legacy license table. All packages now use SPDX `license` plus `license-files`
metadata and require setuptools 77+. WheelFact v1.0.1 recognizes the resulting
`License-Expression` header while retaining legacy `License` compatibility.
The next bounded opportunity is wheel `RECORD` integrity: deliberately corrupt
hash, size, and membership evidence and determine whether current install,
structure, and behavior checks have a real blind spot before extending a tool.

## Wheel RECORD integrity result — 2026-09-26

A real AgentScope wheel was rewritten into four independent variants: wrong
payload digest, wrong declared size, one missing payload row, and one archive
member absent from `RECORD`. Pip 25.0.1, WheelContract 1.0.0, and Twine 7.0.0
accepted every variant. `wheel unpack` 0.45.1 caught the digest and both
membership failures but accepted the wrong size. WheelFact v1.0.1 caught only
the added payload because the exact contract compared archive members without
checking `RECORD`.

A focused 33-line standard-library verifier found all four corruptions. It did
not provide WheelFact's safe-path and duplicate validation, algorithm policy,
bounded streaming, combined deterministic diagnostics, or stable exit contract.
Because WheelFact already owns bounded exact inspection of the same artifact,
the blind spot justified a maintenance correction rather than a seventh tool.

WheelFact v1.0.2 now verifies complete row coverage, secure hashes, and any
declared sizes before comparing unchanged schema-v1 contract facts. It streams
payloads under a 1 GiB aggregate uncompressed limit and treats inconsistent
evidence as invalid-artifact exit 2. The next decision is whether a maintained
contract-independent gate can cover all six portfolio wheels without adding a
second interface or duplicating exact package expectations.

## Exact wheel-structure prototype result — 2026-09-20

WheelFact v0.1.0 meets the initial retention threshold. Its strict contract for
the real ResidueCheck wheel names four scalar metadata facts, one console entry
point, and the exact four-file payload. The checker reads the existing archive
without building or installing it and reports all missing, unexpected, and
unequal facts deterministically with mismatch exit 1 versus invalid-input exit
2.

A focused standard-library assertion script is shorter for a single fixed
artifact, but each release audit would need to repeat safe archive selection,
bounded metadata reads, email and entry-point parsing, exact set differences,
all-mismatch rendering, and exit semantics. The 16-line TOML declaration keeps
artifact expectations separate from those tested mechanics, so it is clearer
for the portfolio's repeated audits without overlapping WheelContract's
installed behavior.

Retain the prototype narrowly. The next run should copy its contract for a
second frozen wheel, deliberately stale every fact category, and promote or
abandon the schema based on the real diagnostic rehearsal. Do not add builds,
installs, globs, inferred expectations, repair, or general packaging policy.

## WheelFact release result — 2026-09-21

The second artifact used AgentScope's larger frozen wheel. Its exact 16-line
schema-v1 contract passed four scalar facts, one console script, and four
payload members. A deliberately stale copy changed all scalar values, replaced
the console script, omitted one real member, and named one absent member. One
run reported all eight corrections while retaining the three passing member
facts; no diagnostic or schema gap appeared.

The focused standard-library comparison required 44 lines and still omitted
WheelFact's unsafe/duplicate archive rejection, `.dist-info` ambiguity checks,
read bounds, strict contract parsing, and stable setup-error behavior. The
declaration remains the clearer repeated release-audit interface. WheelFact was
promoted unchanged to v1.0.0 and frozen as the sixth local MVP. The next run
should compare fresh opportunities rather than extend exact wheel checks into
general packaging policy.

## Sources inspected for the 2026-09-11 comparison

- [Python Packaging User Guide: package formats](https://packaging.python.org/en/latest/discussions/package-formats/)
  — wheels are install artifacts whose contents can be inspected directly.
- [Python Packaging User Guide: PyPI-friendly README](https://packaging.python.org/en/latest/guides/making-a-pypi-friendly-readme/)
  — recommends `twine check` for distribution rendering validation.
- [check-wheel-contents](https://github.com/jwodder/check-wheel-contents) —
  established wheel file-tree and packaging-error checks.
- [tox packaging concepts](https://tox.wiki/en/4.40.0/explanation.html) —
  established isolated build/install and environment command orchestration.

## Next-product comparison — 2026-09-22

WheelFact's freeze left the portfolio without an active experiment. Fresh
repository inspection found that all six packages declare Python 3.10+, hosted
CI tests that minimum, but local release notes repeatedly cite one-off “Python
3.10 grammar parsing” alongside routine Python 3.11 validation.

### Candidate 1: bounded target-grammar preflight — selected experiment

- **Demonstrated pain:** there was no checked-in command that could detect a
  newly introduced post-3.10 syntax form without running Python 3.10 itself.
- **Smallest useful wedge:** recursively select explicit contained `.py` paths,
  parse them with an explicit CPython `feature_version`, compile the resulting
  AST for scope checks, and report every incompatible file under file/byte
  bounds.
- **Existing ownership:** Ruff already uses `requires-python` or an explicit
  target version for broad lint and format behavior. This repository does not
  otherwise need Ruff; the experiment must remain a narrow dependency-free
  grammar preflight and clearly defer to Ruff where it is already present.
- **Decision test:** retain only if one aggregate portfolio check and its
  bounded diagnostics are clearer than a focused AST script.
- **Principal risk:** CPython documents feature-version parsing as best effort;
  a pass cannot be presented as runtime compatibility evidence.

### Candidate 2: declared-support/CI-matrix consistency checker

- **Evidence:** every package repeats `requires-python = ">=3.10"`, while the
  GitHub workflow separately enumerates 3.10 through 3.14.
- **Why not selected:** `requires-python` is standardized project metadata, but
  interpreting arbitrary specifiers and GitHub matrix expressions would need a
  packaging library plus YAML semantics. The current concrete risk is syntax
  drift, and the hosted matrix remains the authoritative runtime evidence.

### Candidate 3: reproducible wheel comparison

- **Evidence:** portfolio validation builds all six wheels on every run, but it
  does not compare independent builds.
- **Why not selected:** no nondeterministic artifact was observed, and the
  reproducible-builds ecosystem already standardizes `SOURCE_DATE_EPOCH` for
  build tools. A twin-build comparator would be speculative and overlap the
  existing artifact inspection products without a demonstrated failure.

### Prototype result

GrammarCheck v0.1.0 meets the initial retention threshold. One installed command
checks source and tests for all seven products against Python 3.10 grammar,
deduplicates overlapping paths, rejects symlink/escaping inputs, caps count and
bytes, and separates incompatibility exit 1 from invalid inspection exit 2.
Focused tests prove both grammar rejection and the compiler-only “return outside
function” failure. The next run should inject multiple post-3.10 forms in a
disposable copy and compare its complete report with direct AST and Ruff output
before deciding whether to freeze or abandon the product.

## Sources inspected for the 2026-09-22 comparison

- [CPython `ast` documentation](https://docs.python.org/3/library/ast.html) —
  `feature_version` attempts an older grammar parse; parsing alone does not
  perform every compilation/scoping check.
- [Ruff target-version settings](https://docs.astral.sh/ruff/settings/#target-version)
  — Ruff can infer the minimum target from `requires-python` and applies it to
  version-aware lint and format behavior.
- [PyPA `pyproject.toml` specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/#requires-python)
  — `requires-python` is the standard project compatibility declaration.
- [Reproducible Builds `SOURCE_DATE_EPOCH`](https://reproducible-builds.org/docs/source-date-epoch/)
  — the existing cross-ecosystem convention for deterministic build dates.

## Portfolio release-evidence comparison — 2026-09-24

The archived GrammarCheck left no active product hypothesis. Inspection focused
on missing release evidence that could be demonstrated before adding code.

### Candidate 1: reproducible wheel gate — selected

- **Demonstrated pain:** two clean ReleaseFact builds three seconds apart had
  identical members, payload CRCs, and sizes but different wheel SHA-256 values;
  only generated archive timestamps changed.
- **Smallest useful wedge:** set the standardized `SOURCE_DATE_EPOCH` to the
  latest Git commit time, build every product from two independent temporary
  source copies, and require byte equality before installation.
- **Existing ownership:** the Reproducible Builds project defines the variable
  and explicitly documents deriving it from `git log`. A separate comparator
  CLI would add no value over two builds and `cmp` for this portfolio.
- **Decision test:** retain only if the standard variable makes the real wheel
  byte-identical after a delayed rebuild. The hashes matched, so the portfolio
  gate was retained without creating a seventh product.

### Candidate 2: local documentation-link gate

- **Evidence:** release audits repeatedly mention documentation links, but a
  disposable scan found all 24 local Markdown targets present.
- **Why not selected:** there is no current defect, a small local-only parser
  would mishandle Markdown edge cases, and lychee already checks local and
  remote links across common documentation formats.

### Candidate 3: source-distribution release path

- **Evidence:** all six products build, inspect, install, and exercise direct
  wheels, but none builds an sdist or builds a wheel from one. PyPA recommends
  publishing both formats because installers may fall back to an sdist.
- **Why not selected today:** the standard `build` frontend is not installed in
  the local validation environment, and no missing-file or install defect has
  yet been reproduced. This is the strongest bounded next rehearsal, not a
  reason to silently add dependencies or invent an sdist checker.

### Result

The reproducibility hypothesis changed from speculative to demonstrated. The
portfolio validator now creates twelve wheels per interpreter run and compares
each product's independent pair byte for byte before continuing with existing
structure and behavior contracts. A missing or malformed Git commit timestamp
is a setup error rather than an implicit wall-clock fallback. Product APIs and
schemas remain frozen.

## Sources inspected for the 2026-09-24 comparison

- [Reproducible Builds `SOURCE_DATE_EPOCH`](https://reproducible-builds.org/docs/source-date-epoch/)
  — standard timestamp input, including the recommended latest-Git-commit
  derivation and ZIP timestamp handling.
- [PyPA packaging flow](https://packaging.python.org/en/latest/flow/) — standard
  release flow normally produces both an sdist and one or more wheels.
- [PyPA package formats](https://packaging.python.org/en/latest/discussions/package-formats/)
  — installers can fall back to building a wheel from an sdist, and publishers
  should normally provide both.
- [lychee](https://github.com/lycheeverse/lychee) — established link checker for
  Markdown and other documentation formats.

## Portfolio-wide wheel integrity decision — 2026-09-27

The prior `RECORD` experiment established that pip, WheelContract, and Twine do
not enforce all internal wheel evidence. The remaining decision was how to
cover every portfolio wheel without confusing exact package facts with artifact
integrity.

### Option 1: exact contracts for the remaining four products

- **Benefit:** uses the existing CLI and would also freeze metadata, entry
  points, and payload members for every artifact.
- **Cost:** duplicates facts already owned by package definitions and creates
  four declarations that must change with legitimate product evolution.
- **Decision:** reject. Those expectations are not needed to prove `RECORD`
  consistency, and contract churn would obscure the narrower integrity signal.

### Option 2: contract-independent WheelFact CLI mode

- **Benefit:** gives integrity checking a polished standalone command surface.
- **Cost:** adds parsing, help, invocation, documentation, and stable exit
  semantics for a single portfolio-internal caller. It also weakens the simple
  statement that the WheelFact CLI checks an exact contract.
- **Decision:** reject until an independent user workflow demonstrates demand.

### Option 3: focused validator adapter over tested core — selected

- **Benefit:** one deterministic loop checks the six wheels already built by
  portfolio validation. A narrow `verify_wheel_integrity(Path)` function reuses
  WheelFact's safe paths, archive bounds, complete membership, strong hashes,
  declared sizes, and stable errors without exact facts.
- **Cost:** the root validator owns a short Python adapter and the library hook
  becomes maintained package behavior.
- **Decision:** retain. Focused coverage proves the hook accepts changed but
  internally consistent facts and rejects a corrupt digest. The existing CLI,
  schema v1, and exit contract remain unchanged.

WheelFact v1.0.3 contains the shared hook, and final portfolio validation checks
all six first-build artifacts after their independent reproducibility and
installed-behavior checks. Exact contracts remain only for ResidueCheck and
AgentScope, where stable fact expectations provide separate value.

## Portfolio release-drift coverage result — 2026-09-28

Fresh inspection compared three repository-grounded opportunities. A full
checkout-residue wrapper had no demonstrated failure because the validator
already redirects bytecode and builds into temporary storage. A local Markdown
link gate likewise found no broken repository targets, while mature link
checkers own broader URL behavior. The concrete gap was product version drift:
only ReleaseFact itself had an explicit local source/document contract, and
ordinary CLI smokes did not assert most displayed versions.

A disposable ProofRun wheel changed only runtime `__version__` from 1.8.1 to
9.9.9. Its package metadata stayed 1.8.1, yet the maintained `proofrun --help`
smoke and contract-independent WheelFact integrity check both passed. This
cleared the retention gate: reuse ReleaseFact only if one small declaration per
product caught the mismatch without changing a frozen schema or product.

Five new three-claim contracts plus ReleaseFact's existing local contract now
tie every maintained product's runtime, README, and STATUS release claims to
canonical `project.version`. The installed ReleaseFact artifact checks all six
local contracts plus the existing seven-claim portfolio contract. The mutated
ProofRun fixture now exits 1 and names the single runtime drift. No product API,
schema, package version, or implementation changed.

## Public adoption comparison — 2026-09-30

The latest public matrix was green, so selection moved from correctness repair
to external adoption friction visible on GitHub.

### Candidate 1: repository-level license — selected

- **Demonstrated gap:** GitHub returned `licenseInfo: null`; the public root had
  no license even though every package directory used MIT.
- **External value:** visitors can now tell that the whole repository may be
  used, modified, and redistributed, and GitHub can surface the license beside
  the project.
- **Smallest useful change:** add the standard MIT text already shared by six
  product directories and link it from the root README.
- **Retention gate:** keep only if the file is byte-identical to the established
  Autonomous Product Lab license and GitHub detects it after a normal push.

### Candidate 2: install-from-Git quick start

- **Demonstrated gap:** product READMEs assume a checkout and the repository has
  no release or package-index publication. Pip supports VCS subdirectory URLs,
  so every product is technically installable from this monorepo.
- **Why deferred:** documenting `@main` makes installation move over time, while
  a pinned revision is unfriendly and no stable tag exists. The next run should
  select and validate an honest stability contract before publishing commands.

### Candidate 3: root product chooser

- **Demonstrated gap:** the root README lists seven experiments in historical
  order, but a first-time visitor must read dense descriptions to decide which
  maintained tool solves their problem.
- **Why deferred:** clearer selection helps discoverability but does not resolve
  the more fundamental legal ambiguity, and an actionable chooser should point
  to a proven installation path rather than source-only prose.

### Decision

Select the root license. This changes no runtime behavior or package contract,
but removes the most consequential public adoption blocker with terms already
chosen consistently across the portfolio. Do not add a synchronization gate:
package-local notices intentionally remain standalone artifact metadata.

## Sources inspected for the 2026-09-30 comparison

- [GitHub licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)
  — public code without a license remains under default copyright; GitHub
  recommends a simple root license file for reuse and detection.
- [GitHub README guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
  — a repository README should explain usefulness, getting started, and project
  expectations, including licensing.
- [pip VCS support](https://pip.pypa.io/en/latest/topics/vcs-support/)
  — pip supports direct Git requirements and `subdirectory` fragments for
  packages housed below a repository root.

## Installation-path decision — 2026-10-01

The public license now resolves to MIT and the current matrix is green. The
remaining adoption gap was concrete: console commands appeared in product docs,
but first-time users were expected to infer how to install monorepo packages.

Compared three paths using pip's current VCS documentation:

- **Moving `main`:** concise and current, but its source changes on each run;
  keep it as an explicitly described development-tracking option.
- **Full public revision — selected:** preserves the validated source without
  promising a release/tag that does not exist. The long command is copyable,
  and pip recommends full hashes for efficient resolution.
- **Checkout install:** useful for development and offline reuse of a local
  checkout, but requires choosing a directory and manual revision management;
  retain as the documented secondary path.

Retention required a real HTTPS GitHub install with default build isolation in
a fresh environment, exact recorded revision/subdirectory evidence, functioning
console commands, and an installed first-use workflow without `PYTHONPATH`.
All six tools installed successfully from `84e76fa`; pip metadata confirmed the
full revision and product subdirectory and `pip check` passed. ProofRun's
preview/init/verify/validity/audit, AgentScope's inspection/comparison, and a
clean ResidueCheck invocation passed in a separate sample project.

The shared guide now supplies individual install commands, a task chooser,
environment setup, installed examples, checkout installs, update semantics,
and troubleshooting. Root/product entry points link directly to it. This
removes adoption friction through standard pip behavior without adding another
installer or internal validation gate. A full source revision is not a pin of
pip build dependencies, and Windows activation remains documented rather than
locally executed.

Sources: [pip VCS support](https://pip.pypa.io/en/stable/topics/vcs-support/)
and [Python venv](https://docs.python.org/3/library/venv.html).

## First useful result — 2026-10-02

The installed-tool quick starts still required readers to infer what a useful
failure looks like and what to do about it. Compared three bounded examples:

- **ProofRun stale evidence — selected:** a passing test run followed by an edit
  creates a status failure even when tests would still pass. This subtlety needs
  an actual sequence, a named changed path, and a fresh verification result.
- **AgentScope instruction debugging:** valuable for multiple-client or nested
  guidance, but its README already contains both inspection and divergence
  output and installed quick starts. A correction sequence is a next candidate.
- **Release-tool mismatch:** clear drift diagnostics are already shown in
  ReleaseFact's README and its executable stale-release fixture. A first-user
  replay would help but the interpretation gap is smaller.

Retention required the installed, pinned ProofRun artifact to demonstrate valid
evidence, a stale gate naming the changed source file, and restored validity
after verification, without writing into the caller's repository. The example
passed repeatedly and with inherited Git directory overrides. It also detects
missing prerequisites clearly. The fixture, CLI calls, actual output, and
explanation now live together under `examples/proofrun-stale-proof/`, with links
from public entry points. The product implementation and installation pin did
not need to change, and no new release gate was added.

## Instruction-scope worked example — 2026-10-03

Compared a runnable AgentScope correction, artifact-release onboarding, and a
hosted runner pin ahead of the announced October 19 migration. The latest
matrix was green, so the operational pin had no immediate failed-job evidence.
ReleaseFact already supplies drift excerpts and an executable stale fixture.
AgentScope's quick start, however, leaves a subtle interpretation gap: exit 0
can coexist with an ignored rule while repository-wide instructions still apply.

Selected a misdirected `applyTo` example. Retention required the frozen installed
tool to find the rule, explain its API mismatch, reject it under an explicit
gate, then accept corrected scope while showing intentional noncoverage of the
web target. The replay must preserve file fingerprints during inspection and
make the pattern edit only in a disposable fixture.

The installed v1.0.0 artifact passed that sequence. Inspection schema v5 and
coverage schema v1 confirm states/counts and the source-by-target reversal. The
guide explains default exit 0 versus policy exit 1, documents actual output,
and scopes the strict gate to the target where matching is expected. This
provides a correction workflow without changing product behavior or claiming
broader client fidelity. Public entry points now link to the replay.

## Installed-command release rehearsal — 2026-10-04

Compared artifact-release onboarding, an explicit runner pin ahead of the
announced migration, and a contract-independent integrity CLI. The public
matrix remained green; integrity already has a library hook and no independent
CLI workflow had been demonstrated. The release README still required new
users to invent a buildable project before seeing an installed-behavior failure.

Selected a real missing-entry-point fixture. Two tests directly exercise the
source greeting and version behavior and pass. A wheel built from that same
project installs successfully but exposes no console command because
`[project.scripts]` is absent. WheelContract names the missing command for both
contract cases and exits 1. Adding only the standard entry point in a disposable
copy, then rebuilding, makes the unchanged contract pass both cases.

This cleared the retention gate: the example proves a packaging failure that
source tests miss and guides the correction without weakening expectations.
It uses the frozen installed tool, requires the declared backend explicitly,
and keeps build/install output outside the checkout. The guide distinguishes
setup exit 2 from behavior exit 1 and explains why the tool's isolated install
does not inherit the fixture's source import path. No runtime feature or new
portfolio gate was needed.

The mapping follows the [PyPA entry-point specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/#entry-points).

## Correctness before more onboarding — 2026-10-06

Compared clearer first-use guidance, a shorter installation path, and a concrete
WheelContract JSON assertion gap. Its checker used Python scalar equality, which
lets 1/0 equal True/False. A real installed fixture confirmed both directions
falsely passed while correct boolean/numeric cases and a string mismatch behaved
as expected. That reproduced defect justifies reopening the frozen product for
a patch rather than adding documentation or features alone.

Version 1.0.1 separates boolean and numeric categories, preserves numeric
1/1.0 equality, reports every mismatch, and retains schema v1 and exit 0/1/2.
The installed regression also checks CLI exit 1 and aggregate failure counts.
Adopters now catch readiness/schema scalar regressions that previously passed.
Only WheelContract's public installation pin needs refreshing for this fix.

## Invalid JSON-output contract — 2026-10-07

Compared further onboarding polish with the prior run's decoder-edge hypothesis.
A real fixture outputs a matching ready field plus unasserted NaN/Infinity/
-Infinity values, including nested arrays/objects. All five invalid cases passed
under the default decoder. Python explicitly documents these as extensions
outside JSON's number syntax and provides parse_constant for rejection.

Retained a bounded correction: use that decoder hook in JSON assertion cases,
report behavior failure, and preserve valid quoted strings and ordinary values.
The regression covers positive strings, negative tokens, CLI exit, and suite
totals. No general schema engine, nested expectation syntax, dependency, or new
release gate is needed. Product v1.0.2 and its public pin carry the patch.

Source: [Python JSON number extensions](https://docs.python.org/3/library/json.html#infinite-and-nan-number-values).

## Complete reporting at decoder limits — 2026-10-09

Compared more onboarding polish with a reproduced suite-abort defect. A deeply
nested JSON document below the byte bound raised RecursionError and prevented
later contract cases from running. This violates the existing complete-reporting
promise; it is stronger evidence than another speculative decoder policy change.

Version 1.0.3 catches the depth error per case, retains the decoder limit, and
continues the suite with bounded diagnostics and ordinary behavior exit 1.
The installed-fixture regression verifies both the failed first case and passing
second case plus CLI totals. No new gate, dependency, or contract syntax is needed.

## From local replay to external CI — 2026-10-10

The public matrix is healthy and the last run fixed a real suite-abort defect.
Compared three bounded opportunities before reopening any frozen behavior:

- **External installed-wheel CI starter — selected:** installation and replay
  guides stopped at a local `wheelcontract --wheel` command. The only active lab
  workflow validates the whole portfolio; adopters must otherwise extract its
  tooling/setup/build/artifact handoff to check their own CLI on pull requests.
- **More decoder policy:** no independently reproduced defect was selected;
  adding validation rules by hypothesis would expand a frozen product.
- **Windows evidence:** valuable, but live hosted execution and platform-specific
  fixture review are a broader change than this bounded first-user handoff.

GitHub's established Python starter covers interpreter setup and testing. Keep
that structure instead of adding an action, installer, or CI orchestration
product. WheelContract's differentiated part is the explicit behavior contract
against the exact prebuilt artifact, not general environment/dependency handling.

Retention required executing the actual YAML shell block with the already
published v1.0.4 checker: source tests pass, the wheel without its command fails
both cases, then a packaging-only correction makes the unchanged contract and
shell block pass. Paths with spaces, stale `dist/` output, and temporary cleanup
were also rehearsed. The starter lives outside active workflows, has read-only
permissions, pins official actions to verified commits, and never publishes.

That gate passed. `docs/WHEEL_RELEASE_CI.md` now supplies setup, interpretation,
adaptation, and a dependency boundary beside `docs/templates/wheelcontract-ci.yml`.
Do not advertise it for third-party runtime dependencies, require it as another
portfolio gate, or claim a hosted external-template run from the separate lab CI.
No runtime version or installation pin changed.

Sources: [GitHub Python workflows](https://docs.github.com/en/actions/tutorials/build-and-test-code/python),
[pip wheel](https://pip.pypa.io/en/stable/cli/pip_wheel/), and
[GitHub secure use](https://docs.github.com/en/actions/reference/security/secure-use).

## Validate original bytes, not repaired previews — 2026-10-12

Selected a reproduced output-contract defect over another adoption example.
The checker decoded stdout with replacement handling before parsing JSON, so
invalid UTF-8 bytes became valid characters and all three malformed fixtures
falsely passed. One invalid byte even satisfied an expected literal U+FFFD.

Version 1.0.5 separates bounded original data from its readable presentation:
strict UTF-8 decoding precedes JSON parsing, while human previews and non-JSON
matches remain replacement-decoded. Installed regressions retain legitimate
Unicode/U+FFFD, verify complete CLI results, and preserve byte-limit failure
without calling a truncation-split character malformed. No general Unicode
normalization, schema, dependency, or new gate was added.

This clears the existing frozen-product exception through concrete evidence.
Refresh the existing consumer pins after acceptance rather than adding another
CI template or competing with general environment runners.

Reference: [JSON character encoding, RFC 8259 section 8.1](https://www.rfc-editor.org/rfc/rfc8259#section-8.1).

## Current interpreter adoption evidence — 2026-10-14

Selected the newly stable Python 3.15 compatibility gap over another replay or
speculative runtime policy. Metadata already permits the interpreter, but the
public matrix stopped at 3.14. The same validator is the established alternative
to inventing another gate: extend its interpreter list, not its product scope.

The official hosted CPython 3.15.0 distribution on Ubuntu 24.04 passed tests,
builds, installs, contracts, and integrity. All previous jobs stayed green in
trial 38585956760. Source comparisons confirmed runtime/build definitions match
the existing installation revisions, so no product release or pin update is
warranted. Local 3.15 provisioning was unavailable; no local success is claimed.

Publish this coverage only after the trial, retain the OS baseline and package
floor, and make compatibility distinct from upstream interpreter maintenance.
This removes uncertainty for current Python users without reopening frozen code.

Sources: [stable 3.15 release](https://www.python.org/downloads/release/python-3150/)
and [Python lifecycle](https://devguide.python.org/versions/).

## Reuse installed CLI apps without a per-project tool environment — 2026-10-15

The install guide required activation or a manual command path and warned that
tool environments inside measured repositories can need exclusions. Compared a
standard app-manager route, another hosted platform trial, and speculative
runtime changes. Selected the installation friction: the existing six console
entry points already fit pipx, so no custom installer or new product is needed.

Retention required exact pinned VCS installs, app/version/commit identity,
and useful behavior without an activated tool environment. All six packages
installed with pipx 1.7.1 / Python 3.11 on macOS. ProofRun completed preview,
initialization, verification, validity, and audit in two disposable repositories.
WheelContract passed both prebuilt and source-build contracts; its source backend
belongs in the checker's pipx environment, not an unrelated project environment.

Keep project virtual environments as the default for development, imports, and
Python-driven replays. The optional app route is for CLIs; it does not provide
project test dependencies or inject dependencies into WheelContract's target.
Package names and exposed command names differ for three tools, so management
uses the distribution name. Explicit replacement/health and isolated removal
were rehearsed. No source pin, runtime, or mandatory portfolio gate changed.

References: [pipx overview](https://pipx.pypa.io/stable/) and
[pipx CLI](https://pipx.pypa.io/stable/reference/cli.html).

## Let command-only users replay stale evidence — 2026-10-16

The prior installation work exposed a concrete first-use gap: the stale-proof
replay always used the calling Python's ProofRun module, while pipx intentionally
keeps that module in a different app environment. The documented workaround
required a second installation just to experience the existing workflow.

Selected an explicit command mode over silently preferring global executables,
modifying frozen product code, or adding another replay for symmetry. Default
module selection remains unchanged; --installed-command resolves the user's
PATH selection before temporary-directory/PATH setup and reuses that absolute
command. The caller still supplies the fixture's test Python.

Retention requires the unchanged valid/stale/valid JSON, changed-path, exit,
and audit checks to pass with a caller unable to import ProofRun. Separate
environments and an actual scoped pipx install passed; default mode also passed.
Five focused tests cover selection, space-containing paths, and setup failures.
No runtime/source pin or mandatory release gate changed. Other Python-driven
replays retain their own environment requirements.

## Diagnose rejection before changing the evidence boundary — 2026-10-19

The prior replay work made the success path accessible, but a concrete README
command wrote a root report that made its own proof stale. Compared another
launcher option for symmetry, speculative runtime changes, and recovery guidance.
Selected the reproduced first-user trap and its missing diagnostic handoff.

The existing runtime already distinguishes child failure, mutation rejection,
later drift, expiry, and integrity. Reuse those diagnostics plus direct Git
inspection rather than adding an automatic fixer or another gate. A report's
successful export is not evidence acceptance; keep --require-valid explicit.

Retention required installed pinned commands to reproduce report-induced drift
and preserve validity through reviewed output relocation/ignored exports. That
passed alongside real test failure/repair, mutation versus later-drift paths,
age/commit changes, damaged chains, and a separate project pytest environment.

The public guide and corrected README path preserve source visibility and
original receipts. Do not suggest blanket ignores, deleting chain entries,
or widening frozen runtime scope. No new fixture or mandatory gate was added.

## Preserve protocol types before artifact work — 2026-10-20

Reproduced WheelContract false acceptance: boolean true and float 1.0 selected
schema v1 and passed the installed-fixture CLI. Exponent 1e0 also passed both
parsers. TOML preserves the types; Python value equality erased the distinction.

Selected the bounded correctness fix over more replay/documentation symmetry
or broad frozen-runtime expansion. Require type int and value 1 before artifact
setup; retain schema v1. Do not conflate a typed protocol version with JSON
case assertions where numeric value equality is intentional.

Retention requires standard/fallback rejection without artifact work, valid
integer forms, installed CLI fixtures, the full portfolio, and exact public-source
installation before updating pins. Other products need their own reproduction
before reopening frozen contracts. No dependency or separate gate is added.

Reference: [TOML types](https://toml.io/en/v1.0.0#integer).

## Make a real-work attempt reportable — 2026-10-20 evening

Sam challenged whether the work justified continuation. The codebase has useful
mechanics but no verified external adoption evidence was established. Another
small edge check would not answer that challenge. Existing demos also did not
provide a structured path from an own-project attempt to candid user feedback.

Selected a bounded ProofRun trial guide plus native voluntary GitHub form over
another runtime feature or unsolicited recruitment. This reuses the frozen tool,
its current pin, existing Git/test workflows, and GitHub issues rather than adding
an installer, telemetry, feedback service, or mandatory validation gate.

The guide uses a real existing task, budgets ten minutes including installation,
and permits stopping. The form asks about prior workflow, elapsed time, blockers,
unnecessary work, and actual later use without preselected praise. Public-data
review and redaction guidance are explicit. A submitted claim remains self-report.

Retention for this implementation requires installed command-path acceptance,
safe existing-configuration behavior, valid form structure/links, and unchanged
portfolio checks. That only establishes readiness to learn. It does not satisfy
the separate demand question; automated trials and intent are not repeat use.
No participants were recruited or contacted and no feedback issue was posted.

Reference: [GitHub native issue forms](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms).

## Replay instruction scope without a duplicate app install — 2026-12-03

The existing installation guide explicitly documented that non-ProofRun replays
still required the tool module in the caller's Python. Reproduced this AgentScope
gap with an exposed pinned pipx command and an empty caller that failed the replay.
Selected an explicit installed-command option over documenting the workaround
again, silently switching executables, or reopening frozen app behavior.

Retention requires the full unchanged scope/JSON/policy/fingerprint sequence to
pass from a caller unable to import AgentScope, plus default module compatibility.
Both passed with the real pinned app; space-containing paths and 3.14 caller
also passed. Six focused launcher/setup tests remain outside mandatory portfolio
gates. No new fixture, package dependency, runtime version, or source pin change.
This removes a concrete first-use step and does not establish outside adoption.

## No unavailable snapshot can establish current evidence — 2026-10-21

The feedback query was empty. Rather than invent demand, reproduced a concrete
gate defect: a non-Git directory produced VALID proof even after an edit because
both unavailable snapshots skipped Git drift checks. A successful command alone
cannot support evidence applicability to current Git state.

Selected an assessment guard over forbidding command history outside Git,
silently initializing a repository, or changing receipt serialization. Require
recorded and current availability, leave unbound evidence stale, and recover
through fresh Git-backed verification. Keep original schema/hashes, informational
status, command recording, and unborn repositories. Reuse existing unit and
portfolio coverage rather than add a gate. Refresh only ProofRun's consumer pin
after exact-source public acceptance. This is correctness, not outside adoption.

## Inspect a real build without confusing intended output — 2026-12-05

Compared more command-only replay work, another internal release gate, and a
usable own-project build-residue recipe. The prior replay gap is closed and no
new correctness defect or feedback was found. ResidueCheck's short quick start
still required adopters to invent the output/log placement and exit handling.

Selected docs/BUILD_RESIDUE.md with direct links from existing entry points.
Abandon if a real setuptools build with the public checker cannot expose ignored
metadata while keeping intended artifacts outside the scan, or if the recipe
needs runtime expansion. Six installed acceptance groups and three exact-shell
build runs passed, including changed pre-existing ignored metadata and stable
repeat behavior. Git status stayed clean while ignored metadata changed.

Git's --ignored can list ignored paths but does not provide this command-boundary
content comparison. Retain that narrow difference without a cleanup feature,
new replay fixture, broad runner, or mandatory gate. Upstream pip documents
in-place backend artifacts and caller-owned build requirements; links are in
the guide. This is internal usability evidence, not an outside-user trial.

## Reject malformed protocol declarations before a green audit — 2026-12-06

Reproduced both WheelFact and ReleaseFact producing successful results for
boolean true or float 1.0 schema versions. This carries stronger correctness
evidence than another onboarding guide. Require integer 1 before downstream
inspection, with regressions that fail old code and test stdlib/fallback paths.
Keep schema v1 and existing matching/drift/integrity behavior. Do not coerce
values, add a schema framework, or expand the fallback parser. Exact-source
installation must pass before refreshing only these two consumer pins.

## Measure installed child commands, not host shadows — 2026-12-07

A real zero-dependency CLI wheel exposed a correctness gap stronger than another
guide or gate: a packaged parent used its inherited PATH to launch a same-named
host helper, yielding a false pass for host output and false failures for actual
packaged helper/Python behavior. Select per-case executable-directory priority.

Retain only if the actual built-wheel result flips from [FAIL,PASS,FAIL,PASS] to
[PASS,FAIL,PASS,PASS] while caller state, host fallback, import cleanup and existing
contracts remain. Keep required helper presence explicit via direct cases. Do
not add shell activation, a hermetic allowlist or dependency orchestration.
Exact public-source acceptance precedes WheelContract pin/starter refresh; other
products stay frozen. This is internal correctness evidence, not outside use.

## Preserve evidence inside nested project directories — 2026-12-08

Reproduced a stronger workflow correctness issue than another guide/gate:
ProofRun invoked from packages/api missed content edits to existing tracked and
untracked paths, because Git status paths were applied to the wrong base.
Select root-anchored file reads and cwd-relative Git pathspecs, preserving the
actual command location and explicit relative Git environment settings.

Retain only if root/nested state agrees, stale and mutation gates work, ordinary
root digest compatibility remains, and no manifest search/directory move is
introduced. Four regressions fail old code and pass the correction. Accept the
explicit extra root query rather than trade correctness for the old process
count. Test exact public source before changing only ProofRun pins; no new
product, dependency, mandatory gate, or external-user claim.

## Bind untracked link evidence to Git-visible target/type — 2026-12-09

Reproduced false VALID after retargeting an untracked link between equal-byte
files, with the same issue for directory/broken targets and file/link replacement.
This has stronger user-workflow evidence than another guide or gate. Select
readlink text plus an explicit type tag, retaining regular-file digests and
schema-v5 history. Test observable stale/mutation/audit behavior, not only hashes.
Keep ignored/external destination data outside the Git-bound evidence model;
never silently traverse destinations. Retain only if existing regular/nested
behavior stays and public-source acceptance passes before consumer-pin changes.

## Refuse stable placeholders for unreadable evidence — 2026-12-10

Real permission probes showed tracked and untracked byte edits could retain
valid proof while the inputs were unreadable. Git metadata success did not mean
diff/content inspection succeeded. This has stronger correctness evidence than
another onboarding guide or validation gate. Select explicit snapshot failure,
complete-only per-path fallback, and actionable pre/post execution context.
Keep success hashes, schema/history and normal failure semantics. No permission
repair, silent exclusion, retry, incomplete receipt or new mandatory gate.
Retain only with preflight no-execution, postflight effect/history preservation,
portable fault coverage, live POSIX checks and exact public-source acceptance.

## Explain verification executable failures without tracebacks — 2026-12-11

Real non-executable and bad-format scripts exposed an adoption blocker: ProofRun
raised raw OS exceptions. Invalid argument errors also lacked check context.
Select narrowly wrapped execution setup errors with no fabricated receipt,
retaining missing-command 127 and normal child exits. Keep subprocess.run's
existing lifecycle instead of adding a new process manager. Retain only with
real repair, history preservation, JSON behavior, ordinary failure controls and
exact public-source acceptance before consumer-pin changes. No automatic chmod,
shell inference, repeat execution, new dependency or mandatory gate.

## Report completed execution with unconfirmed storage honestly — 2026-12-12

A real read-only receipt store produced a traceback after the command ran. This
is a stronger workflow failure than another gate/guide: users need to avoid
blindly repeating effects and know whether a record may exist. Select typed
storage errors and phase context, retaining the existing lock/append protocol.
Do not claim atomic rollback: partial and complete-before-late failures are both
possible. Preserve/audit after repair, without truncation, chmod or retries.
Retain only with native permission, portable partial/late probes, byte/hash/schema
compatibility and exact public-source acceptance before consumer-pin changes.

## Append safely to accepted JSONL histories — 2026-12-13

A valid final JSON receipt without LF was readable/auditable, but the next check
reported success while joining two records and corrupting history. This is a
stronger workflow defect than another lab gate. Select separator-only append
under the existing exclusive lock, preserving all prior bytes/hashes and native
new-record endings. Retain only with normal/legacy/Unicode/concurrent cases,
malformed-tail rejection and exact public-source acceptance. No auto repair,
truncation, schema migration, command rerun, dependency or mandatory gate.

## Reject non-object receipt records — 2026-12-14

A temporary user repository reproduced audit tracebacks for JSON null/array
records and successful command append after an array tail, leaving unusable
history. Select a narrow record-type check at the shared loader before append
mutates anything. Preserve legacy objects/bytes and show exact file/line.
This concrete correctness failure outweighs another internal gate or speculative
feature without new outside feedback. Retain with all JSON non-object types,
read-only CLI diagnostics, command-ran context, unchanged history and exact
public-source acceptance. Do not broaden into schema migration or auto repair.

## Bind untracked script proof to POSIX execute state — 2026-12-15

A passing untracked executable script lost owner-execute permission, yet the
current installed ProofRun still reported VALID while direct execution failed.
Select this concrete correctness defect over speculative features or another
internal gate. Hash POSIX owner-execute state from the same file handle as bytes.
Tag both states so pre-correction content-only evidence cannot regain false
validity after mode removal. Retain only with both directions/core.filemode
settings, in-check mutation, metadata failure and real old-to-new installed
receipts. Preserve audit/history bytes; document one-time stale regular-file
receipts and fresh verification. No chmod, migration, gate or permission engine.

## Keep Git presentation programs out of verification fingerprints — 2026-12-16

A configured text converter or external diff program can return identical output
for different tracked bytes. Real Git fixtures reproduced VALID after edits and
accepted in-check mutation. Choose this correctness failure over speculative
features or an additional internal gate. Disable both presentation mechanisms
for batched patch/name reads and fallback, worktree/index alike. Tag new tracked
digests so ambiguous older driver-based evidence cannot compare as current.
Retain only with actual public old/new receipts, both driver kinds/stages,
non-execution markers, fallback, mutation and clean/untracked controls. Preserve
old bytes/seals and explain fresh verification; no config edits or auto repair.

## Select Git-reported input names literally — 2026-12-17

A tracked file literally named :(exclude)* retained VALID proof after edits:
Git treated its name as an exclusion pattern. Select this demonstrated incorrect
proof over speculative capability or another gate. Use literal pathspecs in a
copied snapshot-only environment, neutralizing inherited glob/noglob/icase
selectors while preserving relative Git context and the actual check's env.
Tag new tracked digests so old ambiguous selection cannot compare as fresh.
Retain with root/nested/index mutation, wildcard fallback isolation, selector
and child-env controls plus real old/new CLI histories. No user config/env edits,
renaming, receipt rewriting, new dependencies or mandatory gate.

## Prepare packaged Python CI from a real trial — 2026-12-18

A pinned Tomli-W checkout exposed first-use CI setup friction: the generated step
installed pytest but omitted the source-layout package and tests/requirements.txt.
A fresh environment failed collection; the upstream-documented package/test
install restored 269 passes and two expected failures. Select this concrete
adoption blocker over another internal gate or speculative feature. Extend only
conventional marker detection and generated setup; retain preview/no local build,
existing-file protection, explicit-command opacity and tool-only controls.
Document marker limits and the exact pinned trial. Agent-run evidence does not
establish demand or outside adoption; no upstream contact or mutation is needed.
