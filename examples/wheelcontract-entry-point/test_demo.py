from __future__ import annotations

import importlib.util
import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("wheelcontract_replay", Path(__file__).with_name("demo.py"))
assert spec is not None and spec.loader is not None
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class ReplayTests(unittest.TestCase):
    def test_default_uses_caller_module_without_lookup(self):
        with patch.object(demo.shutil, "which") as which:
            self.assertEqual(demo._wheelcontract_launcher(False), [demo.sys.executable, "-B", "-m", "wheelcontract"])
        which.assert_not_called()

    def test_explicit_command_is_one_absolute_path_with_spaces(self):
        with patch.object(demo.shutil, "which", return_value="tool apps/wheelcontract") as which:
            self.assertEqual(demo._wheelcontract_launcher(True), [str(Path("tool apps/wheelcontract").resolve())])
        which.assert_called_once_with("wheelcontract")

    def test_missing_command_precedes_backend_and_fixture(self):
        with (
            patch.object(demo.shutil, "which", return_value=None),
            patch.object(demo, "version") as version,
            patch.object(demo.tempfile, "TemporaryDirectory") as temporary,
            redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(demo.main(["--installed-command"]), 2)
        version.assert_not_called()
        temporary.assert_not_called()

    def test_caller_prerequisites_are_setup_errors_before_fixture(self):
        for backend, pip in ((demo.PackageNotFoundError("setuptools"), object()), ("76.0", object()), ("78.1", None)):
            with self.subTest(backend=str(backend), pip=pip is not None):
                options = {"side_effect": backend} if isinstance(backend, Exception) else {"return_value": backend}
                with (
                    patch.object(demo.shutil, "which", return_value="/apps/wheelcontract"),
                    patch.object(demo, "version", **options),
                    patch.object(demo, "find_spec", return_value=pip),
                    patch.object(demo.tempfile, "TemporaryDirectory") as temporary,
                    redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()),
                ):
                    self.assertEqual(demo.main(["--installed-command"]), 2)
                temporary.assert_not_called()

    def test_selected_preflight_failures_do_not_start_builds(self):
        outcomes = (subprocess.CompletedProcess([], 1), FileNotFoundError("missing interpreter"), PermissionError("denied"), subprocess.TimeoutExpired("checker", 30))
        for outcome in outcomes:
            with self.subTest(outcome=type(outcome).__name__):
                options = {"side_effect": outcome} if isinstance(outcome, Exception) else {"return_value": outcome}
                errors = io.StringIO()
                with (
                    patch.object(demo.shutil, "which", return_value="/apps/wheelcontract"),
                    patch.object(demo, "version", return_value="78.1"),
                    patch.object(demo, "find_spec", return_value=object()),
                    patch.object(demo.subprocess, "run", **options) as run,
                    patch.object(demo, "_build_wheel") as build,
                    redirect_stdout(io.StringIO()), redirect_stderr(errors),
                ):
                    self.assertEqual(demo.main(["--installed-command"]), 2)
                build.assert_not_called()
                self.assertEqual(run.call_args.args[0], [str(Path('/apps/wheelcontract').resolve()), "--version"])
                self.assertIn("selected WheelContract command could not run", errors.getvalue())

    def test_default_hint_offers_flag_but_does_not_switch_launcher(self):
        errors = io.StringIO()
        with (
            patch.object(demo.shutil, "which") as which,
            patch.object(demo, "version", return_value="78.1"),
            patch.object(demo.subprocess, "run", return_value=subprocess.CompletedProcess([], 1)) as run,
            redirect_stderr(errors),
        ):
            self.assertEqual(demo.main([]), 2)
        which.assert_not_called()
        self.assertEqual(run.call_args.args[0], [demo.sys.executable, "-B", "-m", "wheelcontract", "--version"])
        self.assertIn("--installed-command", errors.getvalue())

    def test_exactly_one_regular_wheel_is_required(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(ValueError, "exactly one"):
                demo._single_wheel(root)
            wheel = root / "one.whl"
            wheel.touch()
            (root / "not-a-wheel.txt").touch()
            self.assertEqual(demo._single_wheel(root), wheel.resolve())
            (root / "two.whl").touch()
            with self.assertRaisesRegex(ValueError, "exactly one"):
                demo._single_wheel(root)

    def test_build_uses_caller_and_offline_fresh_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project with spaces"
            project.mkdir()
            output = root / "fresh wheels"
            environment = {"PIP_DISABLE_PIP_VERSION_CHECK": "1"}
            def produce(argv, **kwargs):
                (Path(argv[argv.index("--wheel-dir") + 1]) / "built.whl").touch()
                return subprocess.CompletedProcess(argv, 0, "built\n", "")
            with patch.object(demo.subprocess, "run", side_effect=produce) as run, redirect_stdout(io.StringIO()):
                self.assertEqual(demo._build_wheel(project, output, environment), (output / "built.whl").resolve())
            argv = run.call_args.args[0]
            self.assertEqual(argv[:5], [demo.sys.executable, "-B", "-m", "pip", "wheel"])
            for flag in ("--no-index", "--no-deps", "--no-build-isolation"):
                self.assertIn(flag, argv)
            self.assertEqual(argv[-1], str(project))
            self.assertIs(run.call_args.kwargs["env"], environment)
            with patch.object(demo.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "backend failed")):
                with self.assertRaisesRegex(ValueError, "Caller wheel build failed"):
                    demo._build_wheel(project, root / "failed wheels", environment)


if __name__ == "__main__":
    unittest.main()
