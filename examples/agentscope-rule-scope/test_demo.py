from __future__ import annotations

import importlib.util
import io
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("agentscope_replay", Path(__file__).with_name("demo.py"))
assert spec is not None and spec.loader is not None
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class ReplayLauncherTests(unittest.TestCase):
    def test_default_stays_bound_to_caller_without_path_lookup(self) -> None:
        with patch.object(demo.sys, "executable", "/caller/python"), patch.object(demo.shutil, "which") as which:
            self.assertEqual(demo._agentscope_launcher(False), ["/caller/python", "-B", "-m", "agentscope"])
        which.assert_not_called()

    def test_explicit_selection_resolves_once_and_preserves_spaces(self) -> None:
        with patch.object(demo.shutil, "which", return_value="tool apps/agentscope") as which:
            self.assertEqual(demo._agentscope_launcher(True), [str(Path("tool apps/agentscope").resolve())])
        which.assert_called_once_with("agentscope")

    def test_missing_selection_is_setup_error_before_fixture_creation(self) -> None:
        output = io.StringIO()
        with (
            patch.object(demo.shutil, "which", return_value=None),
            patch.object(demo.tempfile, "TemporaryDirectory") as temporary,
            redirect_stderr(output),
        ):
            self.assertEqual(demo.main(["--installed-command"]), 2)
        temporary.assert_not_called()
        self.assertIn("AgentScope command not found on PATH", output.getvalue())

    def test_preflight_uses_captured_command_and_clean_environment(self) -> None:
        output = io.StringIO()
        with (
            patch.dict(demo.os.environ, {"PATH": "caller path", "PYTHONPATH": "unrelated modules", "PYTHONHOME": "other Python"}),
            patch.object(demo.shutil, "which", return_value="tool apps/agentscope") as which,
            patch.object(demo.subprocess, "run", return_value=subprocess.CompletedProcess([], 4)) as run,
            redirect_stdout(io.StringIO()), redirect_stderr(output),
        ):
            self.assertEqual(demo.main(["--installed-command"]), 2)
        which.assert_called_once_with("agentscope")
        self.assertEqual(run.call_args.args[0], [str(Path("tool apps/agentscope").resolve()), "--version"])
        environment = run.call_args.kwargs["env"]
        self.assertEqual(environment["PATH"], "caller path")
        self.assertNotIn("PYTHONPATH", environment)
        self.assertNotIn("PYTHONHOME", environment)
        self.assertIn("selected AgentScope command could not run", output.getvalue())

    def test_preflight_launch_errors_are_setup_failures(self) -> None:
        for error in (FileNotFoundError("missing interpreter"), PermissionError("not executable"), subprocess.TimeoutExpired("agentscope", 30)):
            with self.subTest(error=type(error).__name__):
                output = io.StringIO()
                with (
                    patch.object(demo.shutil, "which", return_value="/apps/agentscope"),
                    patch.object(demo.subprocess, "run", side_effect=error),
                    redirect_stdout(io.StringIO()), redirect_stderr(output),
                ):
                    self.assertEqual(demo.main(["--installed-command"]), 2)
                self.assertIn("selected AgentScope command could not run", output.getvalue())


    def test_default_setup_hint_exposes_opt_in_without_switching_launcher(self) -> None:
        output = io.StringIO()
        with (
            patch.object(demo.shutil, "which") as which,
            patch.object(demo.subprocess, "run", return_value=subprocess.CompletedProcess([], 1)) as run,
            redirect_stderr(output),
        ):
            self.assertEqual(demo.main([]), 2)
        which.assert_not_called()
        self.assertEqual(run.call_args.args[0], [demo.sys.executable, "-B", "-m", "agentscope", "--version"])
        self.assertIn("--installed-command", output.getvalue())


if __name__ == "__main__":
    unittest.main()
