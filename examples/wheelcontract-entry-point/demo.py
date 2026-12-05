"""Show passing source tests with a missing installed console command."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from importlib.metadata import PackageNotFoundError, version
from importlib.util import find_spec
from pathlib import Path


def _wheelcontract_launcher(installed_command: bool) -> list[str]:
    if not installed_command:
        return [sys.executable, "-B", "-m", "wheelcontract"]
    command = shutil.which("wheelcontract")
    if command is None:
        raise ValueError("WheelContract command not found on PATH; install it or use the default Python-environment route.")
    return [str(Path(command).resolve())]


def _single_wheel(directory: Path) -> Path:
    wheels = sorted(directory.glob("*.whl"))
    if len(wheels) != 1 or not wheels[0].is_file():
        raise ValueError("Expected exactly one built wheel in the fresh output directory")
    return wheels[0].resolve()


def _build_wheel(project: Path, directory: Path, environment: dict[str, str]) -> Path:
    directory.mkdir()
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pip", "wheel", "--no-index", "--no-deps",
         "--no-build-isolation", "--wheel-dir", str(directory), str(project)],
        cwd=project.parent, env=environment, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=120,
    )
    if result.returncode:
        raise ValueError(f"Caller wheel build failed (exit {result.returncode}): {result.stdout}{result.stderr}")
    print(result.stdout + result.stderr, end="", flush=True)
    return _single_wheel(directory)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--installed-command", action="store_true",
        help="build sample wheels with this Python and check them with wheelcontract on PATH",
    )
    args = parser.parse_args(argv)
    try:
        launcher = _wheelcontract_launcher(args.installed_command)
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    try:
        backend_version = version("setuptools")
        if int(backend_version.split(".", 1)[0]) < 77:
            raise ValueError("old build backend")
    except (PackageNotFoundError, ValueError):
        print('Install the example build backend with python -m pip install "setuptools>=77".', file=sys.stderr)
        return 2

    if args.installed_command and find_spec("pip") is None:
        print("The calling Python needs pip to build the sample wheels; provision pip before retrying.", file=sys.stderr)
        return 2
    if args.installed_command:
        print(f"Using WheelContract command: {launcher[0]}", flush=True)

    environment = dict(os.environ)
    for key in ("PYTHONPATH", "PYTHONHOME"):
        environment.pop(key, None)
    try:
        with tempfile.TemporaryDirectory(prefix="wheelcontract-example-") as temporary:
            root = Path(temporary)
            environment["PIP_CACHE_DIR"] = str(root / "pip-cache")
            environment["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
            fixture = Path(__file__).resolve().parent
            shutil.copytree(
                fixture / "project", root / "project",
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info", "build", "dist"),
            )
            shutil.copy2(fixture / "wheelcontract.toml", root / "wheelcontract.toml")
            hint = (
                "The selected WheelContract command could not run; check its installation."
                if args.installed_command else
                "Install WheelContract in this Python environment, or pass --installed-command for a trusted app on PATH; see docs/INSTALLATION.md."
            )
            try:
                prerequisite = subprocess.run(
                    [*launcher, "--version"], cwd=root, env=environment,
                    capture_output=True, timeout=30,
                )
            except (OSError, subprocess.TimeoutExpired):
                print(hint, file=sys.stderr)
                return 2
            if prerequisite.returncode:
                print(hint, file=sys.stderr)
                return 2

            def run(command: list[str], expected: int, cwd: Path, env: dict[str, str]):
                result = subprocess.run(
                    command, cwd=cwd, env=env, capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=120,
                )
                if result.returncode != expected:
                    raise ValueError(f"Expected exit {expected}, got {result.returncode}: {result.stdout}{result.stderr}")
                print(result.stdout + result.stderr, end="", flush=True)
                print(f"Exit: {result.returncode}", flush=True)
                return result.stdout

            def checker_arguments(stage: str) -> list[str]:
                if not args.installed_command:
                    return ["wheelcontract.toml"]
                wheel = _build_wheel(root / "project", root / f"{stage}-wheels", environment)
                return ["--wheel", str(wheel), "wheelcontract.toml"]

            print("1. Source behavior tests pass before the package exposes a command.", flush=True)
            source_environment = {**environment, "PYTHONPATH": str(root / "project" / "src")}
            run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
                0, root / "project", source_environment,
            )

            print("\n2. Check the built wheel in an isolated installed environment.", flush=True)
            arguments = checker_arguments("broken")
            print("$ wheelcontract " + " ".join(arguments), flush=True)
            output = run([*launcher, *arguments], 1, root, environment)
            if output.count("installed command not found: release-demo") != 2 or "Result: 0 passed, 2 failed, 2 total" not in output:
                raise ValueError("The expected missing-command diagnosis was absent")

            print("\n3. Add the missing project.scripts entry in the temporary copy.", flush=True)
            project = root / "project" / "pyproject.toml"
            project.write_text(
                project.read_text(encoding="utf-8")
                + '\n[project.scripts]\nrelease-demo = "release_demo.cli:main"\n',
                encoding="utf-8",
            )
            arguments = checker_arguments("corrected")
            print("$ wheelcontract " + " ".join(arguments), flush=True)
            output = run([*launcher, *arguments], 0, root, environment)
            if "PASS greeting" not in output or "PASS version" not in output or "Result: 2 passed, 0 failed, 2 total" not in output:
                raise ValueError("The corrected artifact did not pass both cases")
            print("\nPASS: source tests passed -> installed command missing -> packaging corrected.")
        return 0
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        print(f"Example failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
