from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, wait as wait_for_futures
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import proofrun.core
from proofrun.cli import main
from proofrun.core import (
    CheckDefinition,
    append_receipt,
    assess_receipts,
    audit_receipts,
    git_state,
    load_receipts,
    receipt_digest,
    run_check,
    run_suite,
)
from proofrun.manifest import load_manifest, select_checks
from proofrun.report import render_markdown_report
from proofrun.scaffold import (
    apply_scaffold_plan,
    detect_project_preset,
    plan_repository_initialization,
)


class ProofRunTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        subprocess.run(
            ["git", "init", "-q", "--initial-branch=main"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.email", "proofrun@example.com"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "ProofRun Tests"],
            cwd=self.root,
            check=True,
        )

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_successful_check_produces_valid_receipt(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        exit_code, receipt = run_check(
            name="smoke",
            command=[sys.executable, "-c", "print('ok')"],
            cwd=self.root,
            store=store,
        )

        self.assertEqual(exit_code, 0)
        self.assertEqual(load_receipts(store), [receipt])
        self.assertEqual(receipt["command_exit_code"], 0)
        self.assertFalse(receipt["repository_mutation"]["detected"])
        self.assertEqual(receipt["git_before"], receipt["git"])
        assessed = assess_receipts(
            [receipt], current=git_state(self.root), max_age_hours=24
        )
        self.assertEqual(assessed[0]["state"], "valid")

    def test_unbound_receipt_never_becomes_valid_without_fresh_git_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory)
            store = outside / ".proofrun" / "receipts.jsonl"
            source = outside / "input.py"
            source.write_text("before\n", encoding="utf-8")
            exit_code, receipt = run_check(
                name="unit", command=[sys.executable, "-c", "pass"],
                cwd=outside, store=store,
            )
            self.assertEqual(exit_code, 0)
            self.assertFalse(receipt["git"]["available"])
            source.write_text("changed after verification\n", encoding="utf-8")
            output = io.StringIO()
            with patch("proofrun.cli.Path.cwd", return_value=outside), redirect_stdout(output):
                self.assertEqual(main([
                    "--store", str(store), "status", "--require-valid", "--json", "unit",
                ]), 1)
            item = json.loads(output.getvalue())[0]
            self.assertEqual(item["state"], "stale")
            self.assertIn("repository state unavailable", item["reasons"])
            self.assertEqual(item["receipt"]["command_exit_code"], 0)
            self.assertIn("repository state unavailable", render_markdown_report(
                [receipt], current=git_state(outside), max_age_hours=24,
            ))
            with patch("proofrun.cli.Path.cwd", return_value=outside), redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--store", str(store), "status", "unit"]), 0)
                self.assertEqual(main(["--store", str(store), "audit"]), 0)

            current = git_state(self.root)
            self.assertTrue(current.available)
            self.assertEqual(assess_receipts([receipt], current=current, max_age_hours=24)[0]["state"], "stale")
            # A fresh bound receipt can supersede the unbound one without
            # deleting history or changing its sealed schema.
            exit_code, bound = run_check(
                name="unit", command=[sys.executable, "-c", "pass"],
                cwd=self.root, store=store,
            )
            self.assertEqual(exit_code, 0)
            self.assertEqual(assess_receipts([receipt, bound], current=git_state(self.root), max_age_hours=24)[0]["state"], "valid")

    def test_current_git_unavailability_rejects_bound_proof_until_recovery(self) -> None:
        _, receipt = run_check(
            name="unit", command=[sys.executable, "-c", "pass"],
            cwd=self.root, store=self.root / ".proofrun" / "receipts.jsonl",
        )
        unavailable = proofrun.core.GitState(False, None, None, False, None, {}, {})
        assessed = assess_receipts([receipt], current=unavailable, max_age_hours=24)[0]
        self.assertEqual(assessed["state"], "stale")
        self.assertIn("repository state unavailable", assessed["reasons"])
        # Unborn repositories are still valid Git contexts. Restoring access
        # to the unchanged context does not mutate or invalidate its receipt.
        current = git_state(self.root)
        self.assertIsNone(current.head)
        self.assertEqual(assess_receipts([receipt], current=current, max_age_hours=24)[0]["state"], "valid")

    def test_missing_git_is_cli_setup_error_before_check_execution(self) -> None:
        command = [
            sys.executable, "-c",
            "from pathlib import Path; Path('command-ran').touch()",
        ]
        (self.root / "proofrun.toml").write_text(
            "[checks.unit]\ncommand = " + json.dumps(command) + "\n",
            encoding="utf-8",
        )
        environment = dict(
            os.environ, PATH="", PYTHONDONTWRITEBYTECODE="1",
            PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"),
        )
        actions = (
            ["run", "--name", "unit", "--", *command],
            ["verify", "unit"], ["verify", "--json", "unit"],
            ["status", "--require-valid", "--json", "unit"], ["report"],
        )
        for action in actions:
            with self.subTest(action=action[0:2]):
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "proofrun", *action],
                    cwd=self.root, env=environment, capture_output=True,
                    text=True, timeout=30,
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn("cannot start Git", result.stderr)
                self.assertIn("PATH", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse((self.root / "command-ran").exists())
        self.assertEqual(load_receipts(self.root / ".proofrun" / "receipts.jsonl"), [])

    def test_git_free_commands_and_git_launch_permission_error(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(name="unit", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
        original = store.read_bytes()
        environment = dict(
            os.environ, PATH="", PYTHONDONTWRITEBYTECODE="1",
            PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"),
        )
        actions = (
            ["audit"], ["history", "--json"], ["--help"],
            ["init", "--dry-run", "--", sys.executable, "-c", "pass"],
        )
        for action in actions:
            with self.subTest(action=action[0]):
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "proofrun", *action],
                    cwd=self.root, env=environment, capture_output=True,
                    text=True, timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(store.read_bytes(), original)
        self.assertFalse((self.root / "proofrun.toml").exists())
        errors = io.StringIO()
        with (
            patch("proofrun.cli.Path.cwd", return_value=self.root),
            patch("proofrun.core.subprocess.run", side_effect=PermissionError("Git launch denied")),
            redirect_stderr(errors),
        ):
            self.assertEqual(main(["status", "--require-valid", "unit"]), 2)
        self.assertIn("cannot start Git", errors.getvalue())
        self.assertEqual(store.read_bytes(), original)
        # A missing verification command is not a Git/setup failure.
        exit_code, failed = run_check(
            name="missing-verifier", command=[str(self.root / "missing-verifier")],
            cwd=self.root, store=store,
        )
        self.assertEqual(exit_code, 127)
        self.assertEqual(failed["command_exit_code"], 127)
        self.assertTrue(store.read_bytes().startswith(original))

    def test_non_object_json_receipts_are_rejected_with_physical_line_number(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        proofrun.core.ensure_store(store)
        for value in (None, True, False, 0, 2.5, "text", [], [["name", "fake"]]):
            with self.subTest(value=value):
                prefix = b'{"name":"legacy"}\n\n'
                original = prefix + json.dumps(value).encode() + b"\n"
                store.write_bytes(original)
                with self.assertRaisesRegex(ValueError, "expected a JSON object") as failure:
                    load_receipts(store)
                self.assertIn(f"{store}:3", str(failure.exception))
                candidate = {"name": "new"}
                with self.assertRaisesRegex(ValueError, "expected a JSON object"):
                    append_receipt(store, candidate)
                self.assertEqual(candidate, {"name": "new"})
                self.assertEqual(store.read_bytes(), original)
        # Preserve accepted legacy objects and blank lines, without field migration.
        store.write_bytes(b'{}\n\n{"name":"legacy"}')
        self.assertEqual(load_receipts(store), [{}, {"name": "legacy"}])

    def test_history_readers_report_non_object_receipts_without_tracebacks(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        proofrun.core.ensure_store(store)
        original = b"null\n"
        store.write_bytes(original)
        for arguments in (["history"], ["history", "--json"], ["audit", "--json"],
                          ["status", "--require-valid"], ["report"]):
            with self.subTest(arguments=arguments):
                output, errors = io.StringIO(), io.StringIO()
                with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stdout(output), redirect_stderr(errors):
                    self.assertEqual(main(arguments), 2)
                self.assertEqual(output.getvalue(), "")
                self.assertIn(f"{store}:1", errors.getvalue())
                self.assertIn("expected a JSON object", errors.getvalue())
                self.assertNotIn("Traceback", errors.getvalue())
                self.assertEqual(store.read_bytes(), original)

    def test_check_execution_is_reported_when_non_object_history_blocks_append(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        proofrun.core.ensure_store(store)
        original = b"[]\n"
        store.write_bytes(original)
        marker = self.root / "executions.txt"
        command = [sys.executable, "-c", "from pathlib import Path; Path('executions.txt').write_text('once')"]
        errors = io.StringIO()
        with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stdout(io.StringIO()), redirect_stderr(errors):
            self.assertEqual(main(["run", "--name", "probe", "--", *command]), 2)
        self.assertEqual(marker.read_text(), "once")
        self.assertIn("execution attempt completed (command result 0)", errors.getvalue())
        self.assertIn("expected a JSON object", errors.getvalue())
        self.assertNotIn("Traceback", errors.getvalue())
        self.assertEqual(store.read_bytes(), original)

    def test_append_separates_valid_unterminated_receipts_without_rewriting_prefix(self) -> None:
        for index, suffix in enumerate((b"", b" \t", b"\r")):
            with self.subTest(suffix=suffix):
                store = self.root / ".proofrun" / f"receipts-{index}.jsonl"
                first = {"id": "first", "name": "first", "exit_code": 0, "git": {}}
                append_receipt(store, first)
                prefix = store.read_bytes().removesuffix(os.linesep.encode()) + suffix
                store.write_bytes(prefix)
                self.assertEqual(load_receipts(store), [first])
                second = {"id": "second", "name": "second", "exit_code": 0, "git": {}}
                append_receipt(store, second)
                self.assertTrue(store.read_bytes().startswith(prefix + b"\n"))
                self.assertEqual(load_receipts(store), [first, second])
                self.assertEqual(second["previous_hash"], receipt_digest(first))
                self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(load_receipts(store))))

    def test_append_preserves_empty_and_existing_line_ending_behavior(self) -> None:
        for index, initial in enumerate((None, b"", b" \t")):
            with self.subTest(initial=initial):
                store = self.root / ".proofrun" / f"empty-{index}.jsonl"
                proofrun.core.ensure_store(store)
                if initial is not None:
                    store.write_bytes(initial)
                receipt = {"id": "one", "name": "one", "exit_code": 0, "git": {}}
                append_receipt(store, receipt)
                self.assertEqual(load_receipts(store), [receipt])
                self.assertIsNone(receipt["previous_hash"])
                if not initial:
                    self.assertEqual(store.read_bytes(), (json.dumps(receipt, sort_keys=True) + os.linesep).encode())
        for index, ending in enumerate((b"\n", b"\r\n")):
            with self.subTest(ending=ending):
                store = self.root / ".proofrun" / f"ended-{index}.jsonl"
                first = {"id": "first", "name": "first", "exit_code": 0, "git": {}}
                append_receipt(store, first)
                prefix = json.dumps(first, sort_keys=True).encode() + ending
                store.write_bytes(prefix)
                second = {"id": "second", "name": "second", "exit_code": 0, "git": {}}
                append_receipt(store, second)
                expected = prefix + (json.dumps(second, sort_keys=True) + os.linesep).encode()
                self.assertEqual(store.read_bytes(), expected)
                self.assertEqual(load_receipts(store), [first, second])

    def test_concurrent_appends_preserve_unterminated_unicode_legacy_prefix(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        proofrun.core.ensure_store(store)
        legacy = {"id": "legacy", "name": "旧記録", "exit_code": 0, "git": {}}
        prefix = json.dumps(legacy, ensure_ascii=False).encode("utf-8")
        store.write_bytes(prefix)
        ready = threading.Barrier(4)
        def write(index):
            ready.wait()
            append_receipt(store, {"id": str(index), "name": f"check-{index}", "exit_code": 0, "git": {}})
        with ThreadPoolExecutor(max_workers=4) as executor:
            list(executor.map(write, range(4)))
        self.assertTrue(store.read_bytes().startswith(prefix + b"\n"))
        receipts = load_receipts(store)
        self.assertEqual(len(receipts), 5)
        self.assertEqual(receipts[0], legacy)
        self.assertEqual([item["state"] for item in audit_receipts(receipts)], ["unsealed"] + ["valid"] * 4)

    def test_append_rejects_malformed_tail_and_reports_tail_read_failure(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        append_receipt(store, {"id": "first", "name": "first", "exit_code": 0, "git": {}})
        valid = store.read_bytes()
        corrupt = valid + b'{"broken":'
        store.write_bytes(corrupt)
        with self.assertRaises(ValueError):
            append_receipt(store, {"id": "rejected"})
        self.assertEqual(store.read_bytes(), corrupt)
        prefix = valid.removesuffix(os.linesep.encode())
        store.write_bytes(prefix)
        original = Path.open
        class TailReadError:
            def __init__(self, handle):
                self.handle = handle
            def __enter__(self):
                self.handle.__enter__()
                return self
            def __exit__(self, *args):
                return self.handle.__exit__(*args)
            def __getattr__(self, name):
                return getattr(self.handle, name)
            def read(self, *args):
                raise OSError(5, "tail read failed")
        def fail_tail(path, *args, **kwargs):
            handle = original(path, *args, **kwargs)
            if path.resolve() == store.resolve() and args and args[0] == "a+b":
                return TailReadError(handle)
            return handle
        with patch.object(Path, "open", autospec=True, side_effect=fail_tail):
            with self.assertRaisesRegex(RuntimeError, "receipt store"):
                append_receipt(store, {"id": "no-tail"})
        self.assertEqual(store.read_bytes(), prefix)

    @unittest.skipIf(os.name == "nt" or getattr(os, "geteuid", lambda: 0)() == 0,
                     "read-only-store denial requires a non-root POSIX account")
    def test_real_store_write_failure_reports_completed_attempt_and_preserves_effects(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(name="prior", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
        before = store.read_bytes()
        marker = store.parent / "ran"
        for result in (0, 7):
            with self.subTest(result=result):
                command = [sys.executable, "-c", "from pathlib import Path; "
                           f"p=Path('.proofrun/ran'); p.write_text(p.read_text()+'ran\\n' if p.exists() else 'ran\\n'); raise SystemExit({result})"]
                store.chmod(0o400)
                try:
                    output, errors = io.StringIO(), io.StringIO()
                    with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stdout(output), redirect_stderr(errors):
                        code = main(["run", "--name", "blocked", "--", *command])
                    self.assertEqual(code, 2)
                    self.assertEqual(output.getvalue(), "")
                    self.assertIn("execution attempt completed", errors.getvalue())
                    self.assertIn(f"command result {result}", errors.getvalue())
                    self.assertIn("could not be confirmed", errors.getvalue())
                    self.assertNotIn("Traceback", errors.getvalue())
                    self.assertEqual(store.read_bytes(), before)
                finally:
                    store.chmod(0o600)
        self.assertEqual(marker.read_text(), "ran\nran\n")
        self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(load_receipts(store))))
        code, _ = run_check(name="recovered", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
        self.assertEqual(code, 0)
        self.assertEqual([item["name"] for item in load_receipts(store)], ["prior", "recovered"])

    def test_store_preparation_lock_and_read_errors_are_setup_failures(self) -> None:
        blocker = self.root / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")
        marker = self.root / "must-not-run"
        errors = io.StringIO()
        with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stderr(errors):
            code = main(["--store", str(blocker / "receipts.jsonl"), "run", "--name", "unit", "--",
                         sys.executable, "-c", f"from pathlib import Path; Path({str(marker)!r}).touch()"])
        self.assertEqual(code, 2)
        self.assertFalse(marker.exists())
        self.assertIn("not started", errors.getvalue())
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(name="prior", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
        before = store.read_bytes()
        original = Path.open
        for target in (store, store.with_name(store.name + ".lock")):
            with self.subTest(target=target.name):
                def denied(path, *args, **kwargs):
                    if path.resolve() == target.resolve():
                        raise PermissionError(13, "Permission denied")
                    return original(path, *args, **kwargs)
                for action in (["history", "--json"], ["audit"]):
                    output, errors = io.StringIO(), io.StringIO()
                    with (
                        patch.object(Path, "open", autospec=True, side_effect=denied),
                        patch("proofrun.cli.Path.cwd", return_value=self.root),
                        redirect_stdout(output), redirect_stderr(errors),
                    ):
                        self.assertEqual(main(action), 2)
                    self.assertEqual(output.getvalue(), "")
                    self.assertIn("receipt store", errors.getvalue())
                    self.assertNotIn("Traceback", errors.getvalue())
                self.assertEqual(store.read_bytes(), before)

    def test_partial_store_write_is_reported_as_uncertain_without_repair(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(name="prior", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
        before = store.read_bytes()
        original = Path.open
        class PartialWriter:
            def __init__(self, handle):
                self.handle = handle
            def __enter__(self):
                self.handle.__enter__()
                return self
            def __exit__(self, *args):
                return self.handle.__exit__(*args)
            def __getattr__(self, name):
                return getattr(self.handle, name)
            def write(self, text):
                self.handle.write(text[:12])
                self.handle.flush()
                raise OSError(28, "No space left on device")
        def partial(path, *args, **kwargs):
            handle = original(path, *args, **kwargs)
            if path.resolve() == store.resolve() and args and args[0] in {"a", "a+b"}:
                return PartialWriter(handle)
            return handle
        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(Path, "open", autospec=True, side_effect=partial),
            patch("proofrun.cli.Path.cwd", return_value=self.root),
            redirect_stdout(output), redirect_stderr(errors),
        ):
            code = main(["run", "--name", "partial", "--", sys.executable, "-c", "pass"])
        self.assertEqual(code, 2)
        self.assertIn("could not be confirmed", errors.getvalue())
        self.assertNotIn("No receipt was appended", errors.getvalue())
        self.assertTrue(store.read_bytes().startswith(before))
        self.assertNotEqual(store.read_bytes(), before)
        with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stderr(io.StringIO()):
            self.assertEqual(main(["audit"]), 2)

    def test_late_store_error_can_leave_a_complete_receipt_without_retry(self) -> None:
        original = proofrun.core._unlock_file
        def late_error(handle):
            original(handle)
            raise OSError(5, "release failed")
        marker = self.root / ".proofrun" / "ran"
        command = [sys.executable, "-c", "from pathlib import Path; p=Path('.proofrun/ran'); "
                   "p.write_text(p.read_text()+'ran\\n' if p.exists() else 'ran\\n')"]
        output, errors = io.StringIO(), io.StringIO()
        with (
            patch("proofrun.core._unlock_file", side_effect=late_error),
            patch("proofrun.cli.Path.cwd", return_value=self.root),
            redirect_stdout(output), redirect_stderr(errors),
        ):
            code = main(["run", "--name", "late", "--", *command])
        self.assertEqual(code, 2)
        self.assertIn("could not be confirmed", errors.getvalue())
        self.assertEqual(marker.read_text(), "ran\n")
        receipts = load_receipts(self.root / ".proofrun" / "receipts.jsonl")
        self.assertEqual([item["name"] for item in receipts], ["late"])
        self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(receipts)))

    def test_check_execution_errors_are_setup_errors_without_new_receipts(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        (self.root / "proofrun.toml").write_text(
            '[checks.unit]\ncommand = ["fixture-runner"]\n', encoding="utf-8"
        )
        run_check(name="prior", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
        before = store.read_bytes()
        original = subprocess.run
        for error in (PermissionError(13, "Permission denied"), OSError(8, "Exec format error"), ValueError("embedded null byte")):
            with self.subTest(error=type(error).__name__):
                def cannot_execute(argv, **kwargs):
                    if argv[0] == "fixture-runner":
                        raise error
                    return original(argv, **kwargs)
                output, errors = io.StringIO(), io.StringIO()
                with (
                    patch("proofrun.core.subprocess.run", side_effect=cannot_execute),
                    patch("proofrun.cli.Path.cwd", return_value=self.root),
                    redirect_stdout(output), redirect_stderr(errors),
                ):
                    self.assertEqual(main(["verify", "--json", "unit"]), 2)
                self.assertEqual(output.getvalue(), "")
                self.assertIn("could not complete command", errors.getvalue())
                self.assertIn("No receipt was appended", errors.getvalue())
                self.assertNotIn("Traceback", errors.getvalue())
                self.assertEqual(store.read_bytes(), before)
        self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(load_receipts(store))))

    @unittest.skipIf(os.name == "nt", "live executable-format fixture uses POSIX scripts")
    def test_real_check_permission_and_format_errors_recover_without_rewriting_history(self) -> None:
        script = self.root / "check script.sh"
        store = self.root / ".proofrun" / "receipts.jsonl"
        marker = store.parent / "ran"
        for name, body, mode in (
            ("permission", "#!/bin/sh\n: > .proofrun/ran\n", 0o600),
            ("format", "not an executable format\n", 0o700),
        ):
            with self.subTest(name=name):
                script.write_text(body, encoding="utf-8")
                script.chmod(mode)
                output, errors = io.StringIO(), io.StringIO()
                with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stdout(output), redirect_stderr(errors):
                    code = main(["run", "--name", name, "--", str(script)])
                self.assertEqual(code, 2)
                self.assertEqual(output.getvalue(), "")
                self.assertIn("could not complete command", errors.getvalue())
                self.assertFalse(marker.exists())
                self.assertEqual(load_receipts(store), [])
        script.write_text("#!/bin/sh\n: > .proofrun/ran\n", encoding="utf-8")
        script.chmod(0o700)
        with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stdout(io.StringIO()):
            self.assertEqual(main(["run", "--name", "repaired", "--", str(script)]), 0)
        self.assertTrue(marker.exists())
        self.assertEqual([item["name"] for item in load_receipts(store)], ["repaired"])

    def test_missing_commands_and_ordinary_nonzero_exits_keep_receipt_behavior(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        for name, command, expected in (
            ("missing", [str(self.root / "absent-command")], 127),
            ("failed", [sys.executable, "-c", "raise SystemExit(7)"], 7),
        ):
            with self.subTest(name=name):
                code, receipt = run_check(name=name, command=command, cwd=self.root, store=store)
                self.assertEqual(code, expected)
                self.assertEqual(receipt["command_exit_code"], expected)
                self.assertEqual(receipt["schema_version"], 5)
        self.assertEqual([item["name"] for item in load_receipts(store)], ["missing", "failed"])
        self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(load_receipts(store))))

    def test_check_execution_error_keeps_earlier_completed_suite_receipts(self) -> None:
        (self.root / "proofrun.toml").write_text(
            "[checks.first]\ncommand = " + json.dumps([sys.executable, "-c", "pass"])
            + '\n[checks.second]\ncommand = ["fixture-runner"]\n', encoding="utf-8"
        )
        original = subprocess.run
        def cannot_execute(argv, **kwargs):
            if argv[0] == "fixture-runner":
                raise PermissionError(13, "Permission denied")
            return original(argv, **kwargs)
        errors = io.StringIO()
        with (
            patch("proofrun.core.subprocess.run", side_effect=cannot_execute),
            patch("proofrun.cli.Path.cwd", return_value=self.root),
            redirect_stdout(io.StringIO()), redirect_stderr(errors),
        ):
            self.assertEqual(main(["verify"]), 2)
        receipts = load_receipts(self.root / ".proofrun" / "receipts.jsonl")
        self.assertEqual([item["name"] for item in receipts], ["first"])
        self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(receipts)))
        self.assertIn("second", errors.getvalue())

    def test_untracked_read_error_stops_check_and_json_output(self) -> None:
        source = self.root / "input.txt"
        source.write_text("input\n", encoding="utf-8")
        store = self.root / ".proofrun" / "receipts.jsonl"
        marker = store.parent / "ran"
        command = [sys.executable, "-c", "from pathlib import Path; Path('.proofrun/ran').touch()"]
        (self.root / "proofrun.toml").write_text(
            "[checks.unit]\ncommand = " + json.dumps(command) + "\n", encoding="utf-8"
        )
        original = Path.open
        def denied(path, *args, **kwargs):
            if path == source.resolve():
                raise PermissionError(13, "Permission denied")
            return original(path, *args, **kwargs)
        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(Path, "open", autospec=True, side_effect=denied),
            patch("proofrun.cli.Path.cwd", return_value=self.root),
            redirect_stdout(output), redirect_stderr(errors),
        ):
            self.assertEqual(main(["verify", "--json", "unit"]), 2)
        self.assertFalse(marker.exists())
        self.assertEqual(load_receipts(store), [])
        self.assertEqual(output.getvalue(), "")
        self.assertIn("cannot fingerprint untracked input 'input.txt'", errors.getvalue())
        self.assertIn("not started", errors.getvalue())
        self.assertNotIn("Traceback", errors.getvalue())

    def test_tracked_diff_errors_require_complete_per_path_fallback(self) -> None:
        for name in ("a.txt", "b.txt"):
            (self.root / name).write_text("committed\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        for name in ("a.txt", "b.txt"):
            (self.root / name).write_text("changed contents\n", encoding="utf-8")
        expected = git_state(self.root)
        original = proofrun.core._git
        def failed_batch(cwd, *args, **kwargs):
            if args[0] == "diff" and len(args[args.index("--") + 1:]) > 1:
                return subprocess.CompletedProcess(args, 128 if "--binary" in args else 0, b"", b"read failed")
            return original(cwd, *args, **kwargs)
        with patch("proofrun.core._git", side_effect=failed_batch):
            self.assertEqual(git_state(self.root), expected)
        def failed_diff(cwd, *args, **kwargs):
            if args[0] == "diff":
                return subprocess.CompletedProcess(args, 128 if "--binary" in args else 0, b"", b"read failed")
            return original(cwd, *args, **kwargs)
        with patch("proofrun.core._git", side_effect=failed_diff):
            with self.assertRaisesRegex(RuntimeError, "cannot fingerprint tracked input"):
                git_state(self.root)

    def test_post_check_snapshot_error_preserves_effects_and_history(self) -> None:
        source = self.root / "input.txt"
        source.write_text("input\n", encoding="utf-8")
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(name="prior", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
        before = store.read_bytes()
        marker = store.parent / "ran"
        original = Path.open
        def denied_after_run(path, *args, **kwargs):
            if path == source.resolve() and marker.exists():
                raise PermissionError(13, "Permission denied")
            return original(path, *args, **kwargs)
        for command_exit in (0, 7):
            with self.subTest(command_exit=command_exit):
                marker.unlink(missing_ok=True)
                command = [sys.executable, "-c", "from pathlib import Path; "
                           f"Path('.proofrun/ran').touch(); raise SystemExit({command_exit})"]
                with patch.object(Path, "open", autospec=True, side_effect=denied_after_run):
                    with self.assertRaisesRegex(RuntimeError, f"already ran.*command exit {command_exit}"):
                        run_check(name="incomplete", command=command, cwd=self.root, store=store)
                self.assertTrue(marker.exists())
                self.assertEqual(store.read_bytes(), before)
        self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(load_receipts(store))))

    def test_partial_file_and_link_read_errors_never_return_sentinel_digests(self) -> None:
        source = self.root / "input.txt"
        source.write_bytes(b"content")
        class PartialReader(io.BytesIO):
            def fileno(self):
                return source_handle.fileno()
            def read(self, size=-1):
                if self.tell():
                    raise OSError(5, "read failed")
                return super().read(1)
        with source.open("rb") as source_handle:
            with patch.object(Path, "open", return_value=PartialReader(b"content")):
                with self.assertRaisesRegex(RuntimeError, "read failed"):
                    proofrun.core._file_digest(source, "input.txt")
        with (
            patch.object(Path, "is_symlink", return_value=True),
            patch("proofrun.core.os.readlink", side_effect=PermissionError(13, "Permission denied")),
        ):
            with self.assertRaisesRegex(RuntimeError, "cannot fingerprint untracked input"):
                proofrun.core._file_digest(source, "input.txt")

    @unittest.skipIf(os.name == "nt" or getattr(os, "geteuid", lambda: 0)() == 0,
                     "mode-000 denial requires a non-root POSIX account")
    def test_real_unreadable_inputs_fail_before_command(self) -> None:
        tracked = self.root / "tracked.txt"
        tracked.write_text("committed\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        tracked.write_text("dirty contents with a different length\n", encoding="utf-8")
        untracked = self.root / "input.txt"
        untracked.write_text("input\n", encoding="utf-8")
        marker = self.root / ".proofrun" / "ran"
        for source in (tracked, untracked):
            with self.subTest(source=source.name):
                source.chmod(0)
                try:
                    errors = io.StringIO()
                    with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stderr(errors):
                        code = main(["run", "--name", "unit", "--", sys.executable, "-c",
                                     "from pathlib import Path; Path('.proofrun/ran').touch()"])
                    self.assertEqual(code, 2)
                    self.assertFalse(marker.exists())
                    self.assertIn("cannot fingerprint", errors.getvalue())
                finally:
                    source.chmod(0o600)

    @unittest.skipIf(os.name == "nt", "live symlink fixture requires POSIX permissions")
    def test_untracked_symlink_retargets_change_file_directory_and_broken_state(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory)
            for name in ("a", "b"):
                (outside / name).write_bytes(b"same bytes\n")
                (outside / (name + "-dir")).mkdir()
            targets = (
                (str(outside / "a"), str(outside / "b")),
                (str(outside / "a-dir"), str(outside / "b-dir")),
                ("missing-a", "missing-b"),
            )
            link = self.root / "selected"
            for first, second in targets:
                with self.subTest(first=first):
                    link.unlink(missing_ok=True)
                    link.symlink_to(first)
                    before = git_state(self.root)
                    link.unlink()
                    link.symlink_to(second)
                    after = git_state(self.root)
                    self.assertNotEqual(before.fingerprint, after.fingerprint)
                    self.assertEqual(set(after.untracked_files), {"selected"})

    @unittest.skipIf(os.name == "nt", "live symlink fixture requires POSIX permissions")
    def test_untracked_symlink_drift_and_mutation_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory)
            for name in ("a", "b"):
                (outside / name).write_bytes(b"same bytes\n")
            link = self.root / "selected"
            link.symlink_to(outside / "a")
            store = self.root / ".proofrun" / "receipts.jsonl"
            code, receipt = run_check(name="unit", command=[sys.executable, "-c", "pass"], cwd=self.root, store=store)
            self.assertEqual(code, 0)
            link.unlink()
            link.symlink_to(outside / "b")
            state = assess_receipts([receipt], current=git_state(self.root), max_age_hours=24)[0]
            self.assertEqual(state["state"], "stale")
            self.assertEqual(state["working_tree_paths"]["untracked"], ["selected"])
            with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stdout(io.StringIO()):
                self.assertEqual(main(["status", "--require-valid", "unit"]), 1)
            command = [sys.executable, "-c", "from pathlib import Path; "
                       f"p=Path('selected'); p.unlink(); p.symlink_to({str(outside / 'a')!r})"]
            code, receipt = run_check(name="mutator", command=command, cwd=self.root, store=store)
            self.assertEqual(code, 1)
            self.assertEqual(receipt["command_exit_code"], 0)
            self.assertEqual(receipt["repository_mutation"]["untracked_paths"], ["selected"])
            self.assertTrue(all(item["state"] == "valid" for item in audit_receipts(load_receipts(store))))

    @unittest.skipIf(os.name == "nt", "live symlink fixture requires POSIX permissions")
    def test_untracked_symlink_destinations_are_not_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "outside.txt"
            target.write_bytes(b"before\n")
            link = self.root / "selected"
            link.symlink_to(target)
            with patch.object(Path, "open", side_effect=AssertionError("destination read")):
                value = proofrun.core._file_digest(link, "selected")
            self.assertTrue(value.startswith("symlink:"))
            before = git_state(self.root)
            target.write_bytes(b"after\n")
            self.assertEqual(before, git_state(self.root))

    @unittest.skipIf(os.name == "nt", "live symlink fixture requires POSIX permissions")
    def test_untracked_file_symlink_type_changes_keep_content_hash_component(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            payload = b"same bytes\n"
            target = Path(directory) / "target.txt"
            target.write_bytes(payload)
            selected = self.root / "selected"
            selected.write_bytes(payload)
            regular = git_state(self.root)
            expected = hashlib.sha256(os.fsencode("selected") + payload).hexdigest()
            self.assertEqual(regular.untracked_files["selected"], "file:-:" + expected)
            selected.unlink()
            selected.symlink_to(target)
            linked = git_state(self.root)
            self.assertNotEqual(regular.fingerprint, linked.fingerprint)
            selected.unlink()
            selected.write_bytes(payload)
            self.assertEqual(regular, git_state(self.root))

    @unittest.skipIf(os.name == "nt", "owner execute mode requires POSIX")
    def test_untracked_owner_execute_changes_stale_proof_in_both_directions(self) -> None:
        script = self.root / "check.sh"
        script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        for setting in ("true", "false"):
            subprocess.run(["git", "config", "core.filemode", setting], cwd=self.root, check=True)
            for before, after in ((0o755, 0o644), (0o644, 0o755)):
                with self.subTest(filemode=setting, before=oct(before)):
                    script.chmod(before)
                    code, receipt = run_check(
                        name="script", command=["sh", "check.sh"], cwd=self.root,
                        store=self.root / ".proofrun" / "receipts.jsonl",
                    )
                    self.assertEqual(code, 0)
                    initial = git_state(self.root)
                    script.chmod(after)
                    current = git_state(self.root)
                    self.assertNotEqual(initial.fingerprint, current.fingerprint)
                    item = assess_receipts([receipt], current=current, max_age_hours=24)[0]
                    self.assertEqual(item["state"], "stale")
                    self.assertEqual(script.read_text(), "#!/bin/sh\nexit 0\n")
        # Other readable permission changes are not owner-execute changes.
        script.chmod(0o644)
        initial = git_state(self.root)
        script.chmod(0o600)
        self.assertEqual(initial, git_state(self.root))

    @unittest.skipIf(os.name == "nt", "owner execute mode requires POSIX")
    def test_owner_execute_mutation_during_check_is_rejected(self) -> None:
        script = self.root / "check.sh"
        script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        script.chmod(0o755)
        code, receipt = run_check(
            name="mutation", command=[sys.executable, "-c", "import os; os.chmod('check.sh', 0o644)"],
            cwd=self.root, store=self.root / ".proofrun" / "receipts.jsonl",
        )
        self.assertEqual(receipt["command_exit_code"], 0)
        self.assertEqual(code, 1)
        self.assertTrue(receipt["repository_mutation"]["detected"])
        self.assertEqual(receipt["repository_mutation"]["untracked_paths"], ["check.sh"])

    @unittest.skipIf(os.name == "nt", "owner execute mode requires POSIX")
    def test_pre_mode_receipts_stale_for_both_regular_file_modes(self) -> None:
        script = self.root / "check.sh"
        payload = b"#!/bin/sh\nexit 0\n"
        script.write_bytes(payload)
        for mode in (0o644, 0o755):
            with self.subTest(mode=oct(mode)):
                script.chmod(mode)
                _, receipt = run_check(
                    name="legacy", command=["sh", "check.sh"], cwd=self.root,
                    store=self.root / ".proofrun" / "receipts.jsonl",
                )
                # Model the previous release's path+content-only fingerprint.
                legacy = json.loads(json.dumps(receipt))
                for key in ("git", "git_before"):
                    snapshot = legacy[key]
                    snapshot["untracked_files"]["check.sh"] = hashlib.sha256(os.fsencode("check.sh") + payload).hexdigest()
                    snapshot["fingerprint"] = proofrun.core._fingerprint_for_state(
                        snapshot["head"], snapshot["tracked_changes"], snapshot["untracked_files"],
                    )
                legacy["previous_hash"] = None
                legacy["receipt_hash"] = receipt_digest(legacy)
                self.assertEqual(audit_receipts([legacy])[0]["state"], "valid")
                assessed = assess_receipts([legacy], current=git_state(self.root), max_age_hours=24)[0]
                self.assertEqual(assessed["state"], "stale")
                # Fresh evidence works without rewriting old receipt bytes.
                receipt["previous_hash"] = None
                receipt["receipt_hash"] = receipt_digest(receipt)
                self.assertEqual(assess_receipts([receipt], current=git_state(self.root), max_age_hours=24)[0]["state"], "valid")

    @unittest.skipIf(os.name == "nt", "owner execute mode requires POSIX")
    def test_owner_execute_metadata_failure_prevents_check_execution(self) -> None:
        (self.root / "input.txt").write_text("input", encoding="utf-8")
        marker = self.root / "must-not-run"
        with patch("proofrun.core.os.fstat", side_effect=OSError(5, "mode read failed")):
            with self.assertRaisesRegex(RuntimeError, "cannot fingerprint untracked input"):
                run_check(
                    name="blocked", command=[sys.executable, "-c", "from pathlib import Path; Path('must-not-run').touch()"],
                    cwd=self.root, store=self.root / ".proofrun" / "receipts.jsonl",
                )
        self.assertFalse(marker.exists())
        self.assertEqual(load_receipts(self.root / ".proofrun" / "receipts.jsonl"), [])

    def test_nested_git_state_matches_root_and_tracks_content_edits(self) -> None:
        package = self.root / "packages" / "api"
        package.mkdir(parents=True)
        tracked = package / "app.py"
        outside = self.root / "shared.txt"
        tracked.write_text("committed\n", encoding="utf-8")
        outside.write_text("committed\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        tracked.write_text("first edit\n", encoding="utf-8")
        untracked = package / "new file.txt"
        untracked.write_text("first contents\n", encoding="utf-8")
        before = git_state(package)
        self.assertEqual(before, git_state(self.root))
        for path in (tracked, untracked, outside):
            with self.subTest(path=path.name):
                path.write_text("changed contents\n", encoding="utf-8")
                after = git_state(package)
                self.assertNotEqual(before.fingerprint, after.fingerprint)
                self.assertEqual(after, git_state(self.root))
                before = after
        subprocess.run(["git", "add", "packages/api/app.py"], cwd=self.root, check=True)
        self.assertEqual(git_state(package), git_state(self.root))
        subprocess.run(["git", "config", "diff.relative", "true"], cwd=self.root, check=True)
        expected = git_state(self.root)
        self.assertEqual(git_state(package), expected)
        with patch.dict(os.environ, {
            "GIT_DIR": os.path.relpath(self.root / ".git", package),
            "GIT_WORK_TREE": os.path.relpath(self.root, package),
        }):
            self.assertEqual(git_state(package), expected)

    def test_nested_check_detects_drift_and_mutation_without_moving_execution(self) -> None:
        package = self.root / "packages" / "api"
        package.mkdir(parents=True)
        tracked = package / "app.py"
        tracked.write_text("committed\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        source = package / "new.txt"
        source.write_text("before\n", encoding="utf-8")
        store = package / ".proofrun" / "receipts.jsonl"
        code, receipt = run_check(
            name="unit", cwd=package, store=store,
            command=[sys.executable, "-c", "from pathlib import Path; "
                     "Path('.proofrun/observed-cwd.txt').write_text(str(Path.cwd()))"],
        )
        self.assertEqual(code, 0)
        self.assertEqual((store.parent / "observed-cwd.txt").read_text(), str(package.resolve()))
        self.assertEqual(assess_receipts([receipt], current=git_state(package), max_age_hours=24)[0]["state"], "valid")
        source.write_text("after\n", encoding="utf-8")
        assessed = assess_receipts([receipt], current=git_state(package), max_age_hours=24)[0]
        self.assertEqual(assessed["state"], "stale")
        self.assertEqual(assessed["working_tree_paths"]["untracked"], ["packages/api/new.txt"])
        with patch("proofrun.cli.Path.cwd", return_value=package), redirect_stdout(io.StringIO()):
            self.assertEqual(main(["status", "--require-valid", "unit"]), 1)
        tracked.write_text("dirty before\n", encoding="utf-8")
        code, receipt = run_check(
            name="mutator", cwd=package, store=store,
            command=[sys.executable, "-c", "from pathlib import Path; Path('app.py').write_text('changed during check')"],
        )
        self.assertEqual(code, 1)
        self.assertEqual(receipt["command_exit_code"], 0)
        self.assertEqual(receipt["repository_mutation"]["tracked_paths"], ["packages/api/app.py"])

    def test_git_state_requires_a_valid_repository_root_lookup(self) -> None:
        original = proofrun.core._git
        for returncode, output in ((128, b""), (0, b"\n"), (0, b"relative\n")):
            with self.subTest(returncode=returncode, output=output):
                def lookup(cwd, *args, **kwargs):
                    if args == ("rev-parse", "--show-toplevel"):
                        return subprocess.CompletedProcess(args, returncode, output, b"")
                    return original(cwd, *args, **kwargs)
                with patch("proofrun.core._git", side_effect=lookup):
                    state = git_state(self.root)
                self.assertFalse(state.available)
                self.assertIsNone(state.fingerprint)

    def test_repository_root_lookup_preserves_path_whitespace(self) -> None:
        names = ("work tree with spaces",) if os.name == "nt" else ("work tree with spaces", "work tree\n")
        for name in names:
            with self.subTest(name=name):
                root = self.root / name
                package = root / "package"
                package.mkdir(parents=True)
                subprocess.run(["git", "init", "-q", "--initial-branch=main"], cwd=root, check=True)
                source = package / "input.txt"
                source.write_text("before\n", encoding="utf-8")
                before = git_state(package)
                self.assertEqual(before, git_state(root))
                source.write_text("after\n", encoding="utf-8")
                self.assertNotEqual(before.fingerprint, git_state(package).fingerprint)

    def test_git_state_uses_one_status_scan_for_untracked_files(self) -> None:
        tracked = self.root / "tracked.py"
        tracked.write_text("committed\n", encoding="utf-8")
        subprocess.run(["git", "add", "tracked.py"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        unusual = self.root / "line\nbreak.txt"
        unusual.write_text("untracked\n", encoding="utf-8")

        with patch("proofrun.core._git", wraps=proofrun.core._git) as git:
            state = git_state(self.root)

        self.assertEqual(git.call_count, 2)
        self.assertEqual(
            git.call_args_list[0].args[1:],
            (
                "status",
                "--porcelain=v2",
                "--branch",
                "--untracked-files=all",
                "-z",
            ),
        )
        self.assertEqual(git.call_args_list[1].args[1:], ("rev-parse", "--show-toplevel"))
        self.assertTrue(state.dirty)
        self.assertEqual(state.branch, "main")
        self.assertEqual(state.tracked_changes, {})
        self.assertEqual(set(state.untracked_files), {"line\nbreak.txt"})

    def test_git_state_handles_staged_rename_and_detached_head(self) -> None:
        original = self.root / "before name.txt"
        original.write_text("same content\n", encoding="utf-8")
        subprocess.run(["git", "add", original.name], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "mv", original.name, "after name.txt"],
            cwd=self.root,
            check=True,
        )

        renamed = git_state(self.root)

        self.assertEqual(set(renamed.tracked_changes), {"after name.txt"})
        subprocess.run(["git", "commit", "-qm", "rename"], cwd=self.root, check=True)
        subprocess.run(["git", "checkout", "-q", "--detach"], cwd=self.root, check=True)

        detached = git_state(self.root)

        self.assertIsNone(detached.branch)
        self.assertFalse(detached.dirty)

    def test_git_state_batches_raw_tracked_diffs_with_matching_content_hashes(self) -> None:
        paths = ["unstaged.txt", "staged.txt", "both.txt", "old.txt", "line\nbreak"]
        for path in paths:
            (self.root / path).write_text("before\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)

        (self.root / "unstaged.txt").write_text("unstaged\n", encoding="utf-8")
        (self.root / "staged.txt").write_text("staged\n", encoding="utf-8")
        subprocess.run(["git", "add", "staged.txt"], cwd=self.root, check=True)
        (self.root / "both.txt").write_text("staged both\n", encoding="utf-8")
        subprocess.run(["git", "add", "both.txt"], cwd=self.root, check=True)
        (self.root / "both.txt").write_text("unstaged both\n", encoding="utf-8")
        subprocess.run(["git", "mv", "old.txt", "renamed.txt"], cwd=self.root, check=True)
        (self.root / "line\nbreak").write_text("newline path\n", encoding="utf-8")

        status = proofrun.core._git_status(self.root)
        self.assertIsNotNone(status)
        changed_paths = status.tracked_paths
        expected: dict[str, str] = {}
        for relative in changed_paths:
            digest = hashlib.sha256(os.fsencode(relative))
            for args in (
                ("diff", "--binary", "--", relative),
                ("diff", "--cached", "--binary", "--", relative),
            ):
                result = proofrun.core._git(self.root, *args, check=False)
                if result.returncode == 0:
                    digest.update(result.stdout)
            expected[relative] = "literal-diff:" + digest.hexdigest()

        with patch("proofrun.core._git", wraps=proofrun.core._git) as git:
            actual = git_state(self.root)

        self.assertEqual(actual.tracked_changes, expected)
        self.assertEqual(git.call_count, 6)

        with patch("proofrun.core._split_diff_blocks", return_value=[]):
            fallback = git_state(self.root)
        self.assertEqual(fallback.tracked_changes, expected)

    def _configure_masking_diff(self, kind: str | None) -> Path:
        source = self.root / "data.txt"
        source.write_text("base\n", encoding="utf-8")
        (self.root / ".gitattributes").write_text("data.txt diff=summary\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], cwd=self.root, check=True)
        if kind is not None:
            driver = self.root / ".git" / "summary.py"
            driver.write_text("from pathlib import Path; Path('.git/driver-ran').touch(); print('constant')", encoding="utf-8")
            import shlex
            subprocess.run(
                ["git", "config", f"diff.summary.{kind}", shlex.join([sys.executable, str(driver)])],
                cwd=self.root, check=True,
            )
        return source

    @unittest.skipIf(os.name == "nt", "native Git driver command fixture uses POSIX quoting")
    def test_textconv_cannot_hide_tracked_drift_or_run_during_snapshot(self) -> None:
        source = self._configure_masking_diff("textconv")
        for staged in (False, True):
            with self.subTest(staged=staged):
                source.write_text("first edit\n", encoding="utf-8")
                if staged:
                    subprocess.run(["git", "add", "data.txt"], cwd=self.root, check=True)
                code, receipt = run_check(
                    name="unit", command=[sys.executable, "-c", "pass"], cwd=self.root,
                    store=self.root / ".proofrun" / f"receipts-{staged}.jsonl",
                )
                self.assertEqual(code, 0)
                source.write_text("second edit\n", encoding="utf-8")
                if staged:
                    subprocess.run(["git", "add", "data.txt"], cwd=self.root, check=True)
                assessed = assess_receipts([receipt], current=git_state(self.root), max_age_hours=24)[0]
                self.assertEqual(assessed["state"], "stale")
                self.assertFalse((self.root / ".git" / "driver-ran").exists())

    @unittest.skipIf(os.name == "nt", "native Git driver command fixture uses POSIX quoting")
    def test_external_diff_cannot_hide_tracked_mutation_or_run_during_snapshot(self) -> None:
        source = self._configure_masking_diff("command")
        for staged in (False, True):
            with self.subTest(staged=staged):
                source.write_text("before check\n", encoding="utf-8")
                if staged:
                    subprocess.run(["git", "add", "data.txt"], cwd=self.root, check=True)
                script = "from pathlib import Path; Path('data.txt').write_text('during check\\n')"
                if staged:
                    script += "; import subprocess; subprocess.run(['git', 'add', 'data.txt'], check=True)"
                code, receipt = run_check(
                    name="mutation", command=[sys.executable, "-c", script], cwd=self.root,
                    store=self.root / ".proofrun" / f"receipts-{staged}.jsonl",
                )
                self.assertEqual(receipt["command_exit_code"], 0)
                self.assertEqual(code, 1)
                self.assertEqual(receipt["repository_mutation"]["tracked_paths"], ["data.txt"])
                self.assertFalse((self.root / ".git" / "driver-ran").exists())

    @unittest.skipIf(os.name == "nt", "native Git driver command fixture uses POSIX quoting")
    def test_raw_diff_fallback_still_detects_changes_without_textconv(self) -> None:
        source = self._configure_masking_diff("textconv")
        source.write_text("first edit\n", encoding="utf-8")
        with patch("proofrun.core._split_diff_blocks", return_value=[]):
            before = git_state(self.root)
            source.write_text("second edit\n", encoding="utf-8")
            after = git_state(self.root)
        self.assertNotEqual(before.fingerprint, after.fingerprint)
        self.assertFalse((self.root / ".git" / "driver-ran").exists())

    def test_pre_raw_diff_receipt_needs_fresh_verification_for_dirty_tracked_files(self) -> None:
        source = self._configure_masking_diff(None)
        source.write_text("dirty input\n", encoding="utf-8")
        _, receipt = run_check(
            name="legacy", command=[sys.executable, "-c", "pass"], cwd=self.root,
            store=self.root / ".proofrun" / "receipts.jsonl",
        )
        legacy = json.loads(json.dumps(receipt))
        for key in ("git", "git_before"):
            snapshot = legacy[key]
            snapshot["tracked_changes"] = {
                path: value.removeprefix("literal-diff:").removeprefix("raw-diff:") for path, value in snapshot["tracked_changes"].items()
            }
            snapshot["fingerprint"] = proofrun.core._fingerprint_for_state(
                snapshot["head"], snapshot["tracked_changes"], snapshot["untracked_files"],
            )
        legacy["receipt_hash"] = receipt_digest(legacy)
        self.assertEqual(audit_receipts([legacy])[0]["state"], "valid")
        self.assertEqual(assess_receipts([legacy], current=git_state(self.root), max_age_hours=24)[0]["state"], "stale")
        self.assertEqual(assess_receipts([receipt], current=git_state(self.root), max_age_hours=24)[0]["state"], "valid")

    def _seed_literal_paths(self, names: list[str]) -> None:
        for name in names:
            (self.root / name).write_text("base\n", encoding="utf-8")
        subprocess.run(["git", "--literal-pathspecs", "add", "--", *names], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "literal fixture"], cwd=self.root, check=True)

    @unittest.skipIf(os.name == "nt", "colon/star filenames require POSIX")
    def test_literal_exclusion_filename_detects_edits_and_mutations(self) -> None:
        name = ":(exclude)*"
        self._seed_literal_paths([name])
        source = self.root / name
        nested = self.root / "package"
        nested.mkdir()
        for staged in (False, True):
            with self.subTest(staged=staged):
                source.write_text("before check\n", encoding="utf-8")
                if staged:
                    subprocess.run(["git", "--literal-pathspecs", "add", "--", name], cwd=self.root, check=True)
                _, receipt = run_check(
                    name="unit", command=[sys.executable, "-c", "pass"], cwd=self.root,
                    store=self.root / ".proofrun" / f"receipts-{staged}.jsonl",
                )
                source.write_text("later edit\n", encoding="utf-8")
                if staged:
                    subprocess.run(["git", "--literal-pathspecs", "add", "--", name], cwd=self.root, check=True)
                current = git_state(self.root)
                self.assertEqual(current, git_state(nested))
                self.assertEqual(assess_receipts([receipt], current=current, max_age_hours=24)[0]["state"], "stale")
                script = f"from pathlib import Path; Path({name!r}).write_text('during check\\n')"
                if staged:
                    script += f"; import subprocess; subprocess.run(['git','--literal-pathspecs','add','--',{name!r}],check=True)"
                code, mutated = run_check(
                    name="mutation", command=[sys.executable, "-c", script], cwd=self.root,
                    store=self.root / ".proofrun" / "mutations.jsonl",
                )
                self.assertEqual(mutated["command_exit_code"], 0)
                self.assertEqual(code, 1)
                self.assertEqual(mutated["repository_mutation"]["tracked_paths"], [name])

    @unittest.skipIf(os.name == "nt", "live pattern filename fixture uses POSIX")
    def test_literal_wildcard_fallback_does_not_mix_other_file_patches(self) -> None:
        self._seed_literal_paths(["[ab].txt", "a.txt"])
        (self.root / "[ab].txt").write_text("selected edit\n", encoding="utf-8")
        (self.root / "a.txt").write_text("other edit\n", encoding="utf-8")
        with patch("proofrun.core._split_diff_blocks", return_value=[]):
            before = git_state(self.root)
            (self.root / "a.txt").write_text("another other edit\n", encoding="utf-8")
            after = git_state(self.root)
        self.assertEqual(before.tracked_changes["[ab].txt"], after.tracked_changes["[ab].txt"])
        self.assertNotEqual(before.tracked_changes["a.txt"], after.tracked_changes["a.txt"])

    @unittest.skipIf(os.name == "nt", "colon/star filenames require POSIX")
    def test_literal_snapshot_ignores_pathspec_environment_but_check_inherits_it(self) -> None:
        self._seed_literal_paths([":(exclude)*"])
        (self.root / ":(exclude)*").write_text("dirty input\n", encoding="utf-8")
        selectors = ("GIT_LITERAL_PATHSPECS", "GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS", "GIT_ICASE_PATHSPECS")
        base = {key: value for key, value in os.environ.items() if key not in selectors}
        with patch.dict(os.environ, base, clear=True):
            expected = git_state(self.root)
        for selected in ({"GIT_GLOB_PATHSPECS": "1"}, {"GIT_ICASE_PATHSPECS": "1"},
                         {"GIT_LITERAL_PATHSPECS": "1"}, {"GIT_NOGLOB_PATHSPECS": "1"},
                         {"GIT_GLOB_PATHSPECS": "1", "GIT_ICASE_PATHSPECS": "1"}):
            with self.subTest(selected=selected), patch.dict(os.environ, dict(base, **selected), clear=True):
                inherited = dict(os.environ)
                self.assertEqual(git_state(self.root), expected)
                self.assertEqual(dict(os.environ), inherited)
                code, _ = run_check(
                    name="environment", command=[sys.executable, "-c", "import os,json; from pathlib import Path; keys=" + repr(selectors) + "; Path('.proofrun/seen.json').write_text(json.dumps({key:os.environ.get(key) for key in keys}))"],
                    cwd=self.root, store=self.root / ".proofrun" / "receipts.jsonl",
                )
                self.assertEqual(code, 0)
                seen = json.loads((self.root / ".proofrun" / "seen.json").read_text())
                for key in selectors:
                    self.assertEqual(seen.get(key), selected.get(key))
                self.assertEqual(dict(os.environ), inherited)

    def test_pre_literal_diff_receipt_requires_fresh_dirty_tracked_proof(self) -> None:
        self._seed_literal_paths(["data.txt"])
        (self.root / "data.txt").write_text("dirty input\n", encoding="utf-8")
        _, receipt = run_check(
            name="legacy", command=[sys.executable, "-c", "pass"], cwd=self.root,
            store=self.root / ".proofrun" / "receipts.jsonl",
        )
        legacy = json.loads(json.dumps(receipt))
        for key in ("git", "git_before"):
            snapshot = legacy[key]
            snapshot["tracked_changes"] = {
                path: value.replace("literal-diff:", "raw-diff:", 1) for path, value in snapshot["tracked_changes"].items()
            }
            snapshot["fingerprint"] = proofrun.core._fingerprint_for_state(snapshot["head"], snapshot["tracked_changes"], snapshot["untracked_files"])
        legacy["receipt_hash"] = receipt_digest(legacy)
        self.assertEqual(audit_receipts([legacy])[0]["state"], "valid")
        self.assertEqual(assess_receipts([legacy], current=git_state(self.root), max_age_hours=24)[0]["state"], "stale")

    def test_passing_check_that_mutates_repository_is_rejected(self) -> None:
        tracked = self.root / "tracked.py"
        tracked.write_text("before\n", encoding="utf-8")
        subprocess.run(["git", "add", "tracked.py"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        store = self.root / ".proofrun" / "receipts.jsonl"
        command = [
            sys.executable,
            "-c",
            "from pathlib import Path; Path('tracked.py').write_text('after\\n'); Path('generated.txt').write_text('new\\n')",
        ]

        exit_code, receipt = run_check(
            name="mutator", command=command, cwd=self.root, store=store
        )
        assessed = assess_receipts(
            [receipt], current=git_state(self.root), max_age_hours=24
        )

        self.assertEqual(exit_code, 1)
        self.assertEqual(receipt["command_exit_code"], 0)
        self.assertEqual(receipt["exit_code"], 1)
        self.assertEqual(receipt["schema_version"], 5)
        self.assertTrue(receipt["repository_mutation"]["detected"])
        self.assertFalse(receipt["repository_mutation"]["head_changed"])
        self.assertEqual(
            receipt["repository_mutation"]["tracked_paths"], ["tracked.py"]
        )
        self.assertEqual(
            receipt["repository_mutation"]["untracked_paths"], ["generated.txt"]
        )
        self.assertEqual(assessed[0]["state"], "stale")
        self.assertEqual(
            assessed[0]["reasons"], ["repository changed during check"]
        )
        output = io.StringIO()
        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                self.assertEqual(main(["--store", str(store), "status"]), 0)
        self.assertIn(
            "repository changed during check: tracked.py, generated.txt",
            output.getvalue(),
        )
        report = render_markdown_report(
            [receipt], current=git_state(self.root), max_age_hours=24
        )
        self.assertIn(
            "- Result: rejected (repository changed; command exit 0)", report
        )
        self.assertIn("- Mutated tracked paths: `tracked.py`", report)
        self.assertIn("- Mutated untracked paths: `generated.txt`", report)

    def test_failing_mutating_check_preserves_command_exit_code(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        exit_code, receipt = run_check(
            name="failing-mutator",
            command=[
                sys.executable,
                "-c",
                "from pathlib import Path; import sys; Path('artifact.txt').write_text('x'); sys.exit(7)",
            ],
            cwd=self.root,
            store=store,
        )

        self.assertEqual(exit_code, 7)
        self.assertEqual(receipt["command_exit_code"], 7)
        self.assertEqual(receipt["exit_code"], 7)
        assessed = assess_receipts(
            [receipt], current=git_state(self.root), max_age_hours=24
        )
        self.assertEqual(
            assessed[0]["reasons"], ["failed", "repository changed during check"]
        )

    def test_working_tree_change_makes_receipt_stale(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        _, receipt = run_check(
            name="smoke",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        (self.root / "new.py").write_text("print('changed')\n", encoding="utf-8")

        assessed = assess_receipts(
            [receipt], current=git_state(self.root), max_age_hours=24
        )
        self.assertEqual(assessed[0]["state"], "stale")
        self.assertIn("working tree changed", assessed[0]["reasons"])
        self.assertEqual(assessed[0]["working_tree_paths"]["tracked"], [])
        self.assertEqual(assessed[0]["working_tree_paths"]["untracked"], ["new.py"])

    def test_status_reports_changed_tracked_and_untracked_paths(self) -> None:
        tracked = self.root / "tracked.py"
        tracked.write_text("print('v1')\n", encoding="utf-8")
        subprocess.run(["git", "add", "tracked.py"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)

        store = self.root / ".proofrun" / "receipts.jsonl"
        _, receipt = run_check(
            name="smoke",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )

        tracked.write_text("print('v2')\n", encoding="utf-8")
        (self.root / "scratch.txt").write_text("hello\n", encoding="utf-8")

        assessed = assess_receipts(
            [receipt], current=git_state(self.root), max_age_hours=24
        )
        self.assertEqual(assessed[0]["working_tree_paths"]["tracked"], ["tracked.py"])
        self.assertEqual(assessed[0]["working_tree_paths"]["untracked"], ["scratch.txt"])

    def test_path_limit_compacts_human_output_but_json_keeps_all_paths(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(
            name="smoke",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        for index in range(12):
            (self.root / f"change-{index:02}.txt").write_text(
                f"{index}\n", encoding="utf-8"
            )

        output = io.StringIO()
        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                exit_code = main(
                    ["--store", str(store), "status", "--path-limit", "3"]
                )

        self.assertEqual(exit_code, 0)
        self.assertIn(
            "working tree changed: change-00.txt, change-01.txt, change-02.txt, +9 more",
            output.getvalue(),
        )

        output = io.StringIO()
        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                main(
                    [
                        "--store",
                        str(store),
                        "status",
                        "--path-limit",
                        "1",
                        "--json",
                    ]
                )
        status = json.loads(output.getvalue())
        self.assertEqual(len(status[0]["working_tree_paths"]["untracked"]), 12)

        report = render_markdown_report(
            load_receipts(store),
            current=git_state(self.root),
            max_age_hours=24,
            path_limit=2,
        )
        self.assertIn(
            "- Invalidating untracked paths: `change-00.txt`, `change-01.txt`",
            report,
        )
        self.assertIn("- Additional invalidating paths: 10 not shown", report)

    def test_status_require_valid_accepts_selected_fresh_proof(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(
            name="unit",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        run_check(
            name="lint",
            command=[sys.executable, "-c", "import sys; sys.exit(3)"],
            cwd=self.root,
            store=store,
        )
        output = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                exit_code = main(
                    ["--store", str(store), "status", "--require-valid", "unit"]
                )

        self.assertEqual(exit_code, 0)
        self.assertIn("VALID  unit: evidence applies", output.getvalue())
        self.assertNotIn("lint", output.getvalue())

    def test_status_require_valid_reports_stale_and_missing_proof_as_json(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(
            name="lint",
            command=[sys.executable, "-c", "import sys; sys.exit(3)"],
            cwd=self.root,
            store=store,
        )
        output = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                exit_code = main(
                    [
                        "--store",
                        str(store),
                        "status",
                        "--require-valid",
                        "--json",
                        "lint",
                        "integration",
                    ]
                )

        status = json.loads(output.getvalue())
        self.assertEqual(exit_code, 1)
        self.assertEqual([item["name"] for item in status], ["lint", "integration"])
        self.assertEqual([item["state"] for item in status], ["stale", "missing"])
        self.assertEqual(status[1]["reasons"], ["no receipt"])
        self.assertIsNone(status[1]["age_hours"])
        self.assertIsNone(status[1]["receipt"])

    def test_status_require_valid_fails_when_store_is_empty(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        output = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                exit_code = main(
                    ["--store", str(store), "status", "--require-valid"]
                )

        self.assertEqual(exit_code, 1)
        self.assertEqual(output.getvalue(), "No verification receipts yet.\n")

    def test_failed_or_expired_receipt_is_stale(self) -> None:
        old = datetime.now(timezone.utc) - timedelta(hours=48)
        current = git_state(self.root)
        receipt = {
            "name": "lint",
            "started_at": old.isoformat(),
            "exit_code": 1,
            "git": {
                "available": current.available,
                "head": current.head,
                "fingerprint": current.fingerprint,
            },
        }

        assessed = assess_receipts([receipt], current=current, max_age_hours=24)
        self.assertEqual(assessed[0]["state"], "stale")
        self.assertEqual(assessed[0]["reasons"], ["failed", "expired"])

    def test_legacy_receipt_without_path_details_stays_readable(self) -> None:
        current = git_state(self.root)
        receipt = {
            "name": "lint",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "exit_code": 0,
            "git": {
                "available": current.available,
                "head": current.head,
                "fingerprint": "old-fingerprint",
            },
        }

        assessed = assess_receipts([receipt], current=current, max_age_hours=24)
        self.assertEqual(assessed[0]["reasons"], ["working tree changed"])
        self.assertEqual(
            assessed[0]["working_tree_paths"],
            {"tracked": [], "untracked": []},
        )

    def test_receipts_are_sealed_and_linked(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        _, first = run_check(
            name="first",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        _, second = run_check(
            name="second",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )

        self.assertEqual(first["schema_version"], 5)
        self.assertIsNone(first["previous_hash"])
        self.assertEqual(first["receipt_hash"], receipt_digest(first))
        self.assertEqual(second["previous_hash"], receipt_digest(first))
        self.assertEqual(second["receipt_hash"], receipt_digest(second))
        self.assertEqual(
            [item["state"] for item in audit_receipts([first, second])],
            ["valid", "valid"],
        )

    def test_concurrent_receipt_writers_preserve_one_valid_chain(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        writer_count = 8
        ready = threading.Barrier(writer_count)
        original_digest = receipt_digest

        def slow_digest(receipt: dict[str, object]) -> str:
            time.sleep(0.01)
            return original_digest(receipt)

        def write_receipt(index: int) -> None:
            receipt = {
                "id": f"concurrent-{index}",
                "name": f"check-{index}",
                "started_at": datetime.now(timezone.utc).isoformat(),
                "exit_code": 0,
                "git": {},
            }
            ready.wait()
            append_receipt(store, receipt)

        with patch("proofrun.core.receipt_digest", side_effect=slow_digest):
            with ThreadPoolExecutor(max_workers=writer_count) as executor:
                list(executor.map(write_receipt, range(writer_count)))

        receipts = load_receipts(store)
        self.assertEqual(len(receipts), writer_count)
        self.assertEqual(
            [item["state"] for item in audit_receipts(receipts)],
            ["valid"] * writer_count,
        )

    def test_receipt_reader_waits_for_in_progress_append(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        digest_started = threading.Event()
        allow_append = threading.Event()
        original_digest = receipt_digest
        receipt = {
            "id": "blocked-writer",
            "name": "smoke",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "exit_code": 0,
            "git": {},
        }

        def blocking_digest(value: dict[str, object]) -> str:
            digest_started.set()
            allow_append.wait(timeout=2)
            return original_digest(value)

        with patch("proofrun.core.receipt_digest", side_effect=blocking_digest):
            with ThreadPoolExecutor(max_workers=2) as executor:
                writer = executor.submit(append_receipt, store, receipt)
                self.assertTrue(digest_started.wait(timeout=2))
                reader = executor.submit(load_receipts, store)
                time.sleep(0.02)
                self.assertFalse(reader.done())
                allow_append.set()
                writer.result(timeout=2)
                self.assertEqual(reader.result(timeout=2), [receipt])

    def test_tampering_breaks_chain_and_invalidates_downstream_proof(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        _, first = run_check(
            name="first",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        _, second = run_check(
            name="second",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        first["exit_code"] = 9

        audited = audit_receipts([first, second])
        assessed = assess_receipts(
            [first, second], current=git_state(self.root), max_age_hours=24
        )

        self.assertEqual([item["state"] for item in audited], ["invalid", "invalid"])
        self.assertIn("receipt hash mismatch", audited[0]["issues"])
        self.assertIn("previous receipt link mismatch", audited[1]["issues"])
        self.assertIn("receipt chain invalid", assessed[1]["reasons"])

    def test_new_receipt_seals_the_end_of_a_legacy_store(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        legacy = {
            "schema_version": 2,
            "id": "legacy",
            "name": "old",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "exit_code": 0,
            "git": {},
        }
        store.parent.mkdir(parents=True)
        store.write_text(f"{json.dumps(legacy)}\n", encoding="utf-8")

        _, receipt = run_check(
            name="new",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )

        self.assertEqual(receipt["previous_hash"], receipt_digest(legacy))
        self.assertEqual(
            [item["state"] for item in audit_receipts(load_receipts(store))],
            ["unsealed", "valid"],
        )

    def test_audit_cli_returns_failure_and_json_for_tampered_store(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(
            name="smoke",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        receipts = load_receipts(store)
        receipts[0]["exit_code"] = 3
        store.write_text(
            "".join(f"{json.dumps(receipt)}\n" for receipt in receipts),
            encoding="utf-8",
        )

        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main(["--store", str(store), "audit", "--json"])

        summary = json.loads(output.getvalue())
        self.assertEqual(exit_code, 1)
        self.assertEqual(summary["state"], "invalid")
        self.assertEqual(summary["invalid_count"], 1)
        self.assertEqual(summary["receipts"][0]["issues"], ["receipt hash mismatch"])

    def test_markdown_report_contains_status_metadata_and_changed_paths(self) -> None:
        tracked = self.root / "tracked.py"
        tracked.write_text("print('v1')\n", encoding="utf-8")
        subprocess.run(["git", "add", "tracked.py"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        store = self.root / ".proofrun" / "receipts.jsonl"
        _, receipt = run_check(
            name="unit",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        tracked.write_text("print('v2')\n", encoding="utf-8")
        (self.root / "scratch.md").write_text("notes\n", encoding="utf-8")
        now = datetime.fromisoformat(receipt["started_at"]) + timedelta(hours=1)

        report = render_markdown_report(
            [receipt],
            current=git_state(self.root),
            max_age_hours=24,
            now=now,
        )

        self.assertIn("# ProofRun verification report", report)
        self.assertIn("- Checks: 0/1 currently valid", report)
        self.assertIn("- Receipt chain: VALID", report)
        self.assertIn("### `unit`", report)
        self.assertIn("- Status: **STALE** — working tree changed", report)
        self.assertIn(f"- Receipt: `{receipt['id']}`", report)
        self.assertIn("- Invalidating tracked paths: `tracked.py`", report)
        self.assertIn("- Invalidating untracked paths: `scratch.md`", report)
        self.assertEqual(
            report,
            render_markdown_report(
                [receipt],
                current=git_state(self.root),
                max_age_hours=24,
                now=now,
            ),
        )

    def test_report_cli_writes_file_and_fails_for_invalid_chain(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        run_check(
            name="smoke",
            command=[sys.executable, "-c", "pass"],
            cwd=self.root,
            store=store,
        )
        receipts = load_receipts(store)
        receipts[0]["exit_code"] = 3
        store.write_text(
            "".join(f"{json.dumps(receipt)}\n" for receipt in receipts),
            encoding="utf-8",
        )
        output_path = self.root / "proof.md"
        output = io.StringIO()

        with redirect_stdout(output):
            exit_code = main(
                [
                    "--store",
                    str(store),
                    "report",
                    "--output",
                    str(output_path),
                ]
            )

        self.assertEqual(exit_code, 1)
        self.assertIn("wrote Markdown report", output.getvalue())
        report = output_path.read_text(encoding="utf-8")
        self.assertIn("- Receipt chain: INVALID", report)
        self.assertIn("receipt chain invalid", report)

    def test_manifest_load_and_selection(self) -> None:
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            """
[checks.unit]
command = ["python3", "-c", "print('unit')"]

[checks.lint]
command = ["python3", "-c", "print('lint')"]
""".strip()
            + "\n",
            encoding="utf-8",
        )

        checks = load_manifest(manifest)
        selected = select_checks(checks, ["lint"])

        self.assertEqual([check.name for check in checks], ["unit", "lint"])
        self.assertEqual([check.name for check in selected], ["lint"])
        self.assertEqual(selected[0].command, ("python3", "-c", "print('lint')"))

    def test_init_detects_unittest_and_refuses_to_overwrite_manifest(self) -> None:
        tests = self.root / "tests"
        tests.mkdir()
        (tests / "test_example.py").write_text("", encoding="utf-8")
        output = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                self.assertEqual(main(["init"]), 0)

        manifest = self.root / "proofrun.toml"
        launcher = (
            "python3" if Path(sys.executable).name.startswith("python3") else "python"
        )
        expected = (
            "[checks.test]\n"
            f'command = ["{launcher}", "-B", "-m", "unittest", '
            '"discover", "-s", "tests", "-v"]\n'
        )
        self.assertEqual(manifest.read_text(encoding="utf-8"), expected)
        self.assertIn("detected Python (unittest)", output.getvalue())

        error = io.StringIO()
        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stderr(error):
                self.assertEqual(main(["init", "--", "python", "-m", "pytest"]), 2)
        self.assertIn(
            "refusing to overwrite existing files: proofrun.toml",
            error.getvalue(),
        )
        self.assertEqual(manifest.read_text(encoding="utf-8"), expected)

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(
                    main(["init", "--force", "--", "python", "-m", "pytest"]),
                    0,
                )
        self.assertEqual(
            manifest.read_text(encoding="utf-8"),
            '[checks.test]\ncommand = ["python", "-m", "pytest"]\n',
        )

    def test_init_detects_supported_projects_and_rejects_ambiguity(self) -> None:
        launcher = (
            "python3" if Path(sys.executable).name.startswith("python3") else "python"
        )
        cases = [
            (
                "pytest",
                (("tests/conftest.py", ""),),
                (launcher, "-B", "-m", "pytest", "-p", "no:cacheprovider"),
            ),
            (
                "node",
                (("package.json", '{"scripts":{"test":"node --test"}}'),),
                ("npm", "test"),
            ),
            ("rust", (("Cargo.toml", ""),), ("cargo", "test")),
            ("go", (("go.mod", ""),), ("go", "test", "./...")),
        ]
        for name, files, expected in cases:
            with self.subTest(name=name):
                root = self.root / name
                for relative, content in files:
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding="utf-8")
                self.assertEqual(detect_project_preset(root).command, expected)

        rust_preset = detect_project_preset(self.root / "rust")
        self.assertEqual(
            rust_preset.env,
            (("CARGO_TARGET_DIR", ".proofrun/cargo-target"),),
        )

        mixed = self.root / "mixed"
        mixed.mkdir()
        (mixed / "package.json").write_text(
            '{"scripts":{"test":"node --test"}}\n', encoding="utf-8"
        )
        (mixed / "go.mod").write_text("module example.test/mixed\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "multiple project types detected"):
            detect_project_preset(mixed)

    def test_init_python_launcher_matches_running_interpreter_family(self) -> None:
        tests = self.root / "tests"
        tests.mkdir()

        cases = [
            ("/usr/local/bin/python3.14", "python3"),
            ("/opt/pypy3/bin/pypy3", "python3"),
            (r"C:\\Python312\\python.exe", "python"),
            ("/workspace/.venv/bin/python", "python"),
        ]
        for executable, expected in cases:
            with self.subTest(executable=executable):
                with patch("proofrun.scaffold.sys.executable", executable):
                    preset = detect_project_preset(self.root)
                self.assertEqual(preset.command[0], expected)

    def test_init_python_unittest_scaffold_verifies_without_mutation(self) -> None:
        tests = self.root / "tests"
        tests.mkdir()
        (tests / "test_smoke.py").write_text(
            "import unittest\n\n"
            "class SmokeTest(unittest.TestCase):\n"
            "    def test_ok(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["init"]), 0)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            ["git", "commit", "-qm", "python fixture"], cwd=self.root, check=True
        )

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(main(["verify"]), 0)

        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(status.stdout, "")

    def test_init_pytest_scaffold_verifies_without_mutation(self) -> None:
        if importlib.util.find_spec("pytest") is None:
            self.skipTest("real pytest runtime is not installed")

        tests = self.root / "tests"
        tests.mkdir()
        (tests / "test_smoke.py").write_text(
            "def test_ok():\n"
            "    assert 6 * 7 == 42\n",
            encoding="utf-8",
        )
        (self.root / "pyproject.toml").write_text(
            "[tool.pytest.ini_options]\naddopts = [\"-q\"]\n",
            encoding="utf-8",
        )
        (self.root / "requirements-test.txt").write_text(
            "pytest>=8\n", encoding="utf-8"
        )

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(
                    main(
                        [
                            "init",
                            "--github-actions",
                            "--ci-install",
                            "proofrun @ git+https://example.test/proofrun.git@v1.8.0",
                        ]
                    ),
                    0,
                )

        workflow = (
            self.root / ".github" / "workflows" / "proofrun.yml"
        ).read_text(encoding="utf-8")
        self.assertIn(
            "python -m pip install -r requirements-test.txt pytest", workflow
        )
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            ["git", "commit", "-qm", "pytest fixture"], cwd=self.root, check=True
        )

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(main(["verify"]), 0)
                self.assertEqual(main(["status", "--require-valid", "test"]), 0)

        self.assertFalse((self.root / ".pytest_cache").exists())
        self.assertFalse(any(self.root.rglob("__pycache__")))
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(status.stdout, "")

    def test_init_rust_scaffold_redirects_build_output_without_mutation(self) -> None:
        (self.root / "Cargo.toml").write_text(
            '[package]\nname = "proofrun-fixture"\nversion = "0.1.0"\n',
            encoding="utf-8",
        )
        source = self.root / "src"
        source.mkdir()
        (source / "lib.rs").write_text(
            "pub fn answer() -> u8 { 42 }\n", encoding="utf-8"
        )

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["init"]), 0)

        manifest = self.root / "proofrun.toml"
        self.assertEqual(
            manifest.read_text(encoding="utf-8"),
            '[checks.test]\ncommand = ["cargo", "test"]\n\n'
            '[checks.test.env]\n'
            'CARGO_TARGET_DIR = ".proofrun/cargo-target"\n',
        )
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            ["git", "commit", "-qm", "rust fixture"], cwd=self.root, check=True
        )

        with tempfile.TemporaryDirectory() as bin_directory:
            fake_cargo = Path(bin_directory) / "cargo"
            fake_cargo.write_text(
                f"#!{sys.executable}\n"
                "import os, pathlib, sys\n"
                "assert sys.argv[1:] == ['test']\n"
                "target = pathlib.Path(os.environ['CARGO_TARGET_DIR'])\n"
                "target.mkdir(parents=True, exist_ok=True)\n"
                "(target / 'fixture-artifact').write_text('built\\n')\n",
                encoding="utf-8",
            )
            fake_cargo.chmod(0o755)
            path = f"{bin_directory}{os.pathsep}{os.environ.get('PATH', '')}"
            with patch.dict(os.environ, {"PATH": path}):
                with patch("proofrun.cli.Path.cwd", return_value=self.root):
                    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                        self.assertEqual(main(["verify"]), 0)
                        self.assertEqual(
                            main(["status", "--require-valid", "test"]), 0
                        )

        self.assertTrue(
            (self.root / ".proofrun" / "cargo-target" / "fixture-artifact").is_file()
        )
        receipt = load_receipts(self.root / ".proofrun" / "receipts.jsonl")[-1]
        self.assertEqual(
            receipt["context"]["env"],
            {"CARGO_TARGET_DIR": ".proofrun/cargo-target"},
        )
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(status.stdout, "")

    def test_init_uses_declared_or_locked_node_package_manager(self) -> None:
        cases = [
            (
                "declared-pnpm",
                {"packageManager": " pnpm@10.0.0 "},
                None,
                ("pnpm", "test"),
            ),
            ("yarn-lock", {}, "yarn.lock", ("yarn", "test")),
            ("bun-lock", {}, "bun.lock", ("bun", "run", "test")),
        ]
        for name, package_fields, lockfile, expected in cases:
            with self.subTest(name=name):
                root = self.root / name
                root.mkdir()
                package = {"scripts": {"test": "vitest run"}, **package_fields}
                (root / "package.json").write_text(
                    json.dumps(package), encoding="utf-8"
                )
                if lockfile:
                    (root / lockfile).write_text("", encoding="utf-8")
                preset = detect_project_preset(root)
                self.assertEqual(preset.command, expected)
                self.assertIn(expected[0], preset.label)
                if name == "declared-pnpm":
                    self.assertEqual(preset.package_manager_version, "10.0.0")

    def test_init_rejects_unrunnable_or_ambiguous_node_projects(self) -> None:
        cases = [
            ("missing", {}),
            (
                "placeholder",
                {"scripts": {"test": 'echo "Error: no test specified" && exit 1'}},
            ),
            (
                "unversioned-manager",
                {
                    "scripts": {"test": "node --test"},
                    "packageManager": "pnpm",
                },
            ),
        ]
        for name, package in cases:
            with self.subTest(name=name):
                root = self.root / name
                root.mkdir()
                (root / "package.json").write_text(
                    json.dumps(package), encoding="utf-8"
                )
                error = (
                    "manager@version"
                    if name == "unversioned-manager"
                    else "provide a command after --"
                )
                with self.assertRaisesRegex(ValueError, error):
                    detect_project_preset(root)

        ambiguous = self.root / "ambiguous-locks"
        ambiguous.mkdir()
        (ambiguous / "package.json").write_text(
            '{"scripts":{"test":"vitest run"}}', encoding="utf-8"
        )
        (ambiguous / "pnpm-lock.yaml").write_text("", encoding="utf-8")
        (ambiguous / "yarn.lock").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "multiple Node package managers"):
            detect_project_preset(ambiguous)

    def test_init_preflights_all_targets_before_writing(self) -> None:
        workflow = self.root / ".github" / "workflows" / "proofrun.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text("existing\n", encoding="utf-8")
        error = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stderr(error):
                exit_code = main(
                    [
                        "init",
                        "--github-actions",
                        "--ci-install",
                        "proofrun @ git+https://example.test/proofrun.git@v1.2.0",
                        "--",
                        "python",
                        "-m",
                        "pytest",
                    ]
                )

        self.assertEqual(exit_code, 2)
        self.assertFalse((self.root / "proofrun.toml").exists())
        self.assertEqual(workflow.read_text(encoding="utf-8"), "existing\n")
        self.assertIn(".github/workflows/proofrun.yml", error.getvalue())

    def test_init_creates_custom_manifest_and_runnable_workflow(self) -> None:
        output = io.StringIO()
        requirement = "proofrun @ git+https://example.test/proofrun.git@v1.2.0"

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                exit_code = main(
                    [
                        "init",
                        "--check-name",
                        "quality",
                        "--github-actions",
                        "--ci-install",
                        requirement,
                        "--",
                        "python",
                        "-m",
                        "pytest",
                        "-q",
                    ]
                )

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            (self.root / "proofrun.toml").read_text(encoding="utf-8"),
            '[checks.quality]\ncommand = ["python", "-m", "pytest", "-q"]\n',
        )
        workflow = (self.root / ".github" / "workflows" / "proofrun.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("python -m pip install 'proofrun @ git+", workflow)
        self.assertIn("proofrun verify --json", workflow)
        self.assertIn("proofrun status --require-valid", workflow)
        self.assertIn("wrote proofrun.toml", output.getvalue())
        self.assertIn("wrote .github/workflows/proofrun.yml", output.getvalue())

    def test_init_generated_workflow_bootstraps_detected_node_manager(self) -> None:
        cases = [
            (
                "npm",
                {},
                "package-lock.json",
                ("actions/setup-node@v6", "npm ci"),
                ("pnpm/action-setup", "setup-bun", "corepack enable"),
            ),
            (
                "pnpm-declared",
                {"packageManager": "pnpm@10.0.0"},
                None,
                (
                    "actions/setup-node@v6",
                    "pnpm/action-setup@v6",
                    'version: "10.0.0"',
                    "pnpm install",
                ),
                ("version: latest", "setup-bun", "corepack enable"),
            ),
            (
                "pnpm-locked",
                {},
                "pnpm-lock.yaml",
                (
                    "pnpm/action-setup@v6",
                    "version: latest",
                    "pnpm install --frozen-lockfile",
                ),
                ("setup-bun", "corepack enable"),
            ),
            (
                "yarn",
                {},
                "yarn.lock",
                (
                    "actions/setup-node@v6",
                    "corepack enable",
                    "yarn install --frozen-lockfile",
                ),
                ("pnpm/action-setup", "setup-bun"),
            ),
            (
                "bun",
                {},
                "bun.lock",
                ("oven-sh/setup-bun@v2", "bun ci"),
                ("actions/setup-node", "pnpm/action-setup", "corepack enable"),
            ),
        ]
        for name, package_fields, lockfile, expected, absent in cases:
            with self.subTest(name=name):
                root = self.root / name
                root.mkdir()
                package = {"scripts": {"test": "vitest run"}, **package_fields}
                (root / "package.json").write_text(
                    json.dumps(package), encoding="utf-8"
                )
                if lockfile:
                    (root / lockfile).write_text("", encoding="utf-8")

                plan = plan_repository_initialization(
                    root,
                    check_name="test",
                    command=None,
                    github_actions=True,
                    ci_install=(
                        "proofrun @ "
                        "git+https://example.test/proofrun.git@v1.5.0"
                    ),
                    force=False,
                )
                workflow = plan.targets[1].content

                for marker in expected:
                    self.assertIn(marker, workflow)
                for marker in absent:
                    self.assertNotIn(marker, workflow)

    def test_init_generated_workflow_bootstraps_python_test_dependencies(self) -> None:
        cases = [
            (
                "pytest-minimal",
                ("tests/conftest.py",),
                "python -m pip install pytest",
            ),
            (
                "pytest-requirements",
                (
                    "tests/conftest.py",
                    "requirements.txt",
                    "requirements-dev.txt",
                    "requirements-test.txt",
                ),
                (
                    "python -m pip install -r requirements.txt "
                    "-r requirements-dev.txt -r requirements-test.txt pytest"
                ),
            ),
            (
                "unittest-requirements",
                ("tests/test_smoke.py", "requirements.txt"),
                "python -m pip install -r requirements.txt",
            ),
        ]
        for name, files, expected in cases:
            with self.subTest(name=name):
                root = self.root / name
                for relative in files:
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("", encoding="utf-8")

                plan = plan_repository_initialization(
                    root,
                    check_name="test",
                    command=None,
                    github_actions=True,
                    ci_install=(
                        "proofrun @ git+https://example.test/proofrun.git@v1.8.0"
                    ),
                    force=False,
                )
                workflow = plan.targets[1].content

                self.assertIn(expected, workflow)

    def test_python_workflow_installs_declared_project_and_nested_test_requirements(self) -> None:
        (self.root / "tests").mkdir()
        (self.root / "tests" / "requirements.txt").write_text("pytest\n", encoding="utf-8")
        (self.root / "pyproject.toml").write_text(
            '[build-system]  # conventional build marker\nrequires = ["setuptools>=77"]\n'
            'build-backend = "setuptools.build_meta"\n[tool.pytest.ini_options]\naddopts = "-q"\n', encoding="utf-8",
        )
        plan = plan_repository_initialization(
            self.root, check_name="trial", command=None, github_actions=True,
            ci_install="proofrun @ git+https://example.test/project.git@v1", force=False,
        )
        self.assertIn("python -m pip install -r tests/requirements.txt pytest .", plan.targets[1].content)
        self.assertFalse((self.root / "proofrun.toml").exists())
        self.assertFalse((self.root / ".github").exists())
        self.assertEqual(plan.preset.python_runner, "pytest")

    def test_python_workflow_installs_setup_py_project_without_executing_it(self) -> None:
        (self.root / "tests").mkdir()
        (self.root / "tests" / "test_smoke.py").write_text("", encoding="utf-8")
        (self.root / "setup.py").write_text("raise RuntimeError('must not execute during detection')", encoding="utf-8")
        plan = plan_repository_initialization(
            self.root, check_name="trial", command=None, github_actions=True,
            ci_install="proofrun @ git+https://example.test/project.git@v1", force=False,
        )
        self.assertIn("run: python -m pip install .\n", plan.targets[1].content)
        self.assertNotIn("pip install pytest", plan.targets[1].content)
        self.assertEqual(plan.preset.python_runner, "unittest")

    def test_python_workflow_does_not_install_tool_only_pyproject_as_project(self) -> None:
        (self.root / "tests").mkdir()
        (self.root / "tests" / "conftest.py").write_text("", encoding="utf-8")
        (self.root / "pyproject.toml").write_text(
            '# [build-system] is only a comment\n[tool.ruff]\nline-length = 88\n', encoding="utf-8",
        )
        plan = plan_repository_initialization(
            self.root, check_name="trial", command=None, github_actions=True,
            ci_install="proofrun @ git+https://example.test/project.git@v1", force=False,
        )
        install = [line.strip() for line in plan.targets[1].content.splitlines() if "pip install" in line]
        self.assertEqual(install[0], "run: python -m pip install pytest")
        self.assertFalse((self.root / "proofrun.toml").exists())

    def test_pytest_requirement_selects_pytest_without_config_markers(self) -> None:
        for filename in ("requirements.txt", "requirements-dev.txt", "requirements-test.txt", "tests/requirements.txt"):
            for declaration in ("pytest", "PyTest>=8", "pytest[extra] == 8.0", "pytest; python_version >= '3.10'", "pytest @ https://example.test/pytest.whl"):
                with self.subTest(filename=filename, declaration=declaration), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    (root / "tests").mkdir()
                    (root / "tests/test_example.py").write_text("def test_example(): assert False\n", encoding="utf-8")
                    path = root / filename
                    path.write_text(declaration + "\n", encoding="utf-8")
                    preset = detect_project_preset(root)
                    self.assertEqual(preset.python_runner, "pytest")
                    self.assertIn("pytest", preset.command)
                    self.assertEqual(preset.python_requirements, (filename,))

    def test_pytest_requirement_detection_ignores_comments_and_other_names(self) -> None:
        (self.root / "tests").mkdir()
        (self.root / "requirements.txt").write_text(
            "# pytest>=8\npytest-cov\nmy-pytest-helper\n-r other.txt\n", encoding="utf-8",
        )
        self.assertEqual(detect_project_preset(self.root).python_runner, "unittest")

    def test_missing_manifest_gives_safe_recovery_commands(self) -> None:
        for arguments in (["verify"], ["verify", "--json"], ["verify", "--manifest", "custom.toml"]):
            with self.subTest(arguments=arguments):
                output, errors = io.StringIO(), io.StringIO()
                with patch("proofrun.cli.Path.cwd", return_value=self.root), redirect_stdout(output), redirect_stderr(errors):
                    self.assertEqual(main(arguments), 2)
                self.assertEqual(output.getvalue(), "")
                self.assertIn("manifest not found", errors.getvalue())
                self.assertIn("proofrun init --dry-run", errors.getvalue())
                self.assertIn("proofrun run --name NAME -- COMMAND", errors.getvalue())
                self.assertEqual(list(self.root.glob("*.toml")), [])
                self.assertFalse((self.root / ".proofrun").exists())

    def test_init_requires_explicit_ci_install_source(self) -> None:
        error = io.StringIO()
        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stderr(error):
                exit_code = main(
                    ["init", "--github-actions", "--", "python", "-m", "pytest"]
                )

        self.assertEqual(exit_code, 2)
        self.assertFalse((self.root / "proofrun.toml").exists())
        self.assertIn("--github-actions requires --ci-install", error.getvalue())

    def test_init_dry_run_previews_detected_scaffold_without_writing(self) -> None:
        tests = self.root / "tests"
        tests.mkdir()
        output = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                exit_code = main(["init", "--dry-run"])

        self.assertEqual(exit_code, 0)
        self.assertFalse((self.root / "proofrun.toml").exists())
        preview = output.getvalue()
        self.assertIn("detected Python (unittest)", preview)
        self.assertIn("would create proofrun.toml", preview)

    def test_init_json_preview_exposes_declared_package_manager_version(self) -> None:
        (self.root / "package.json").write_text(
            json.dumps(
                {
                    "packageManager": "pnpm@10.28.1+sha512.fixture",
                    "scripts": {"test": "node --test"},
                }
            ),
            encoding="utf-8",
        )
        output = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                self.assertEqual(main(["init", "--dry-run", "--json"]), 0)

        preview = json.loads(output.getvalue())
        self.assertEqual(preview["check"]["package_manager"], "pnpm")
        self.assertEqual(preview["check"]["package_manager_version"], "10.28.1")
        self.assertFalse((self.root / "proofrun.toml").exists())

    def test_init_json_preview_includes_exact_targets_without_writing(self) -> None:
        output = io.StringIO()
        requirement = "proofrun @ git+https://example.test/proofrun.git@v1.4.0"
        manifest = self.root / "proofrun.toml"
        manifest.write_text("existing\n", encoding="utf-8")

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stdout(output):
                exit_code = main(
                    [
                        "init",
                        "--dry-run",
                        "--json",
                        "--force",
                        "--check-name",
                        "quality",
                        "--github-actions",
                        "--ci-install",
                        requirement,
                        "--",
                        "python",
                        "-m",
                        "pytest",
                        "-q",
                    ]
                )

        self.assertEqual(exit_code, 0)
        self.assertEqual(manifest.read_text(encoding="utf-8"), "existing\n")
        self.assertFalse((self.root / ".github").exists())
        preview = json.loads(output.getvalue())
        self.assertEqual(preview["schema_version"], 1)
        self.assertEqual(preview["mode"], "dry-run")
        self.assertTrue(preview["force"])
        self.assertEqual(preview["check"]["source"], "explicit")
        self.assertIsNone(preview["check"]["package_manager"])
        self.assertEqual(
            preview["check"]["command"], ["python", "-m", "pytest", "-q"]
        )
        self.assertEqual(
            [target["path"] for target in preview["targets"]],
            ["proofrun.toml", ".github/workflows/proofrun.yml"],
        )
        self.assertEqual(
            [target["action"] for target in preview["targets"]],
            ["overwrite", "create"],
        )
        self.assertEqual(
            preview["targets"][0]["content"],
            '[checks.quality]\ncommand = ["python", "-m", "pytest", "-q"]\n',
        )
        self.assertIn(requirement, preview["targets"][1]["content"])

    def test_init_json_requires_dry_run(self) -> None:
        error = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with redirect_stderr(error):
                exit_code = main(["init", "--json", "--", "python", "-m", "pytest"])

        self.assertEqual(exit_code, 2)
        self.assertFalse((self.root / "proofrun.toml").exists())
        self.assertIn("--json requires --dry-run", error.getvalue())

    def test_scaffold_apply_rejects_target_that_appeared_after_plan(self) -> None:
        plan = plan_repository_initialization(
            self.root,
            check_name="test",
            command=["python", "-m", "pytest"],
            github_actions=True,
            ci_install="proofrun @ git+https://example.test/proofrun.git@v1.4.0",
            force=False,
        )
        workflow = self.root / ".github" / "workflows" / "proofrun.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text("appeared\n", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "changed after planning"):
            apply_scaffold_plan(plan)

        self.assertFalse((self.root / "proofrun.toml").exists())
        self.assertEqual(workflow.read_text(encoding="utf-8"), "appeared\n")

    def test_manifest_context_runs_from_subdirectory_and_is_recorded(self) -> None:
        package = self.root / "packages" / "api"
        package.mkdir(parents=True)
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            f"""
[checks.context]
command = ["{sys.executable}", "-c", "import os, pathlib; assert pathlib.Path.cwd().name == 'api'; assert os.environ['APP_MODE'] == 'test'"]
cwd = "packages/api"

[checks.context.env]
APP_MODE = "test"
Z_FLAG = "last"
""".strip()
            + "\n",
            encoding="utf-8",
        )
        store = self.root / ".proofrun" / "receipts.jsonl"

        exit_code, results = run_suite(
            load_manifest(manifest), cwd=self.root, store=store
        )

        self.assertEqual(exit_code, 0)
        receipt = results[0]["receipt"]
        self.assertEqual(receipt["context"]["cwd"], "packages/api")
        self.assertEqual(
            receipt["context"]["env"],
            {"APP_MODE": "test", "Z_FLAG": "last"},
        )
        self.assertEqual(receipt["git"]["untracked_files"].keys(), {"proofrun.toml"})
        report = render_markdown_report(
            [receipt], current=git_state(self.root), max_age_hours=24
        )
        self.assertIn("- Working directory: `packages/api`", report)
        self.assertIn("- Environment: `APP_MODE=test`, `Z_FLAG=last`", report)

    def test_manifest_context_is_strictly_validated(self) -> None:
        manifest = self.root / "proofrun.toml"
        invalid_manifests = [
            ('cwd = "../outside"', "cwd must stay within"),
            ('env = ["not", "a", "table"]', "env"),
            ('extra = true', "unsupported key"),
        ]
        for config, message in invalid_manifests:
            with self.subTest(config=config):
                manifest.write_text(
                    f'[checks.unit]\ncommand = ["python3", "-V"]\n{config}\n',
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(ValueError, message):
                    load_manifest(manifest)

    def test_python_310_fallback_parses_cwd_and_environment_table(self) -> None:
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            """
[checks.unit]
command = ["python3", "-V"]
cwd = "pkg"

[checks.unit.env]
PYTHONPATH = "../src"
""".strip()
            + "\n",
            encoding="utf-8",
        )

        with patch("proofrun.manifest.tomllib", None):
            check = load_manifest(manifest)[0]

        self.assertEqual(check.cwd, "pkg")
        self.assertEqual(check.env, (("PYTHONPATH", "../src"),))

    def test_suite_rejects_missing_context_directory_before_running(self) -> None:
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            f"""
[checks.first]
command = ["{sys.executable}", "-c", "print('should not run')"]

[checks.missing]
command = ["{sys.executable}", "-c", "pass"]
cwd = "missing"
""".strip()
            + "\n",
            encoding="utf-8",
        )
        store = self.root / ".proofrun" / "receipts.jsonl"

        with self.assertRaisesRegex(ValueError, "cwd is not a directory"):
            run_suite(load_manifest(manifest), cwd=self.root, store=store)

        self.assertFalse(store.exists())

    def test_run_suite_records_each_check_and_stops_on_fail_fast(self) -> None:
        store = self.root / ".proofrun" / "receipts.jsonl"
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            f"""
[checks.fail]
command = ["{sys.executable}", "-c", "import sys; sys.exit(5)"]

[checks.pass]
command = ["{sys.executable}", "-c", "print('ok')"]
""".strip()
            + "\n",
            encoding="utf-8",
        )

        exit_code, results = run_suite(
            load_manifest(manifest),
            cwd=self.root,
            store=store,
            fail_fast=True,
        )

        self.assertEqual(exit_code, 5)
        self.assertEqual([item["name"] for item in results], ["fail"])
        self.assertEqual(load_receipts(store)[0]["name"], "fail")

    def test_run_suite_bounds_parallel_jobs_and_preserves_manifest_order(self) -> None:
        checks = [
            CheckDefinition(name=f"check-{index}", command=("unused",))
            for index in range(5)
        ]
        active = 0
        maximum_active = 0
        lock = threading.Lock()
        two_started = threading.Event()
        release = threading.Event()

        def controlled_run_check(**kwargs: object) -> tuple[int, dict[str, object]]:
            nonlocal active, maximum_active
            name = str(kwargs["name"])
            with lock:
                active += 1
                maximum_active = max(maximum_active, active)
                if active == 2:
                    two_started.set()
            release.wait(timeout=2)
            with lock:
                active -= 1
            return 0, {"id": f"receipt-{name}"}

        with patch("proofrun.core.run_check", side_effect=controlled_run_check):
            with ThreadPoolExecutor(max_workers=1) as executor:
                suite = executor.submit(
                    run_suite,
                    checks,
                    cwd=self.root,
                    store=self.root / ".proofrun" / "receipts.jsonl",
                    jobs=2,
                )
                self.assertTrue(two_started.wait(timeout=2))
                self.assertEqual(maximum_active, 2)
                release.set()
                exit_code, results = suite.result(timeout=2)

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            [item["name"] for item in results],
            [check.name for check in checks],
        )
        self.assertLessEqual(maximum_active, 2)

    def test_parallel_fail_fast_finishes_running_checks_without_starting_more(self) -> None:
        checks = [
            CheckDefinition(name=name, command=("unused",))
            for name in ("fail", "in-flight", "later")
        ]
        started: list[str] = []
        lock = threading.Lock()
        two_started = threading.Event()
        failure_observed = threading.Event()
        release_in_flight = threading.Event()

        def controlled_run_check(**kwargs: object) -> tuple[int, dict[str, object]]:
            name = str(kwargs["name"])
            with lock:
                started.append(name)
                if len(started) == 2:
                    two_started.set()
            self.assertTrue(two_started.wait(timeout=2))
            if name == "fail":
                return 9, {"id": "receipt-fail"}
            release_in_flight.wait(timeout=2)
            return 0, {"id": f"receipt-{name}"}

        def observed_wait(*args: object, **kwargs: object) -> object:
            done, pending = wait_for_futures(*args, **kwargs)
            if any(future.result()["exit_code"] != 0 for future in done):
                failure_observed.set()
            return done, pending

        with patch("proofrun.core.run_check", side_effect=controlled_run_check):
            with patch("proofrun.core.wait", side_effect=observed_wait):
                with ThreadPoolExecutor(max_workers=1) as executor:
                    suite = executor.submit(
                        run_suite,
                        checks,
                        cwd=self.root,
                        store=self.root / ".proofrun" / "receipts.jsonl",
                        fail_fast=True,
                        jobs=2,
                    )
                    self.assertTrue(failure_observed.wait(timeout=2))
                    release_in_flight.set()
                    exit_code, results = suite.result(timeout=2)

        self.assertEqual(exit_code, 9)
        self.assertEqual(set(started), {"fail", "in-flight"})
        self.assertEqual([item["name"] for item in results], ["fail", "in-flight"])

    def test_run_suite_rejects_nonpositive_job_count_before_execution(self) -> None:
        check = CheckDefinition(name="unit", command=("unused",))

        with self.assertRaisesRegex(ValueError, "jobs must be one or greater"):
            run_suite(
                [check],
                cwd=self.root,
                store=self.root / ".proofrun" / "receipts.jsonl",
                jobs=0,
            )

    def test_verify_cli_passes_parallel_job_count_to_suite(self) -> None:
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            '[checks.unit]\ncommand = ["python3", "-V"]\n',
            encoding="utf-8",
        )
        store = self.root / ".proofrun" / "receipts.jsonl"

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with patch("proofrun.cli.run_suite", return_value=(0, [])) as run:
                with redirect_stdout(io.StringIO()):
                    exit_code = main(
                        [
                            "--store",
                            str(store),
                            "verify",
                            "--manifest",
                            str(manifest),
                            "--jobs",
                            "3",
                        ]
                    )

        self.assertEqual(exit_code, 0)
        self.assertEqual(run.call_args.kwargs["jobs"], 3)

    def test_verify_json_is_clean_when_check_writes_to_stdout(self) -> None:
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            f"""
[checks.noisy]
command = ["{sys.executable}", "-c", "print('check output')"]
""".strip()
            + "\n",
            encoding="utf-8",
        )
        store = self.root / ".proofrun" / "receipts.jsonl"
        env = os.environ.copy()
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")

        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "proofrun",
                "--store",
                str(store),
                "verify",
                "--manifest",
                str(manifest),
                "--json",
            ],
            cwd=self.root,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )

        summary = json.loads(completed.stdout)
        self.assertEqual(completed.returncode, 0)
        self.assertIn("check output", completed.stderr)
        self.assertEqual(summary["schema_version"], 1)
        self.assertEqual(summary["state"], "passed")
        self.assertEqual(summary["selected_count"], 1)
        self.assertEqual(summary["executed_count"], 1)
        self.assertEqual(summary["passed_count"], 1)
        self.assertEqual(summary["failed_count"], 0)
        self.assertEqual(summary["skipped_count"], 0)
        self.assertEqual(summary["skipped_checks"], [])
        self.assertEqual(summary["results"][0]["name"], "noisy")
        self.assertEqual(summary["results"][0]["state"], "passed")
        self.assertEqual(summary["results"][0]["exit_code"], 0)
        self.assertIn("receipt_hash", summary["results"][0]["receipt"])

    def test_verify_json_reports_fail_fast_skips_and_exit_code(self) -> None:
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            """
[checks.fail]
command = ["python3", "-c", "pass"]

[checks.later]
command = ["python3", "-c", "pass"]
""".strip()
            + "\n",
            encoding="utf-8",
        )
        store = self.root / ".proofrun" / "receipts.jsonl"
        results = [
            {
                "name": "fail",
                "command": ["python3", "-c", "pass"],
                "exit_code": 5,
                "receipt": {"id": "failed-receipt", "duration_ms": 12},
            }
        ]
        output = io.StringIO()

        with patch("proofrun.cli.Path.cwd", return_value=self.root):
            with patch("proofrun.cli.run_suite", return_value=(5, results)) as run:
                with redirect_stdout(output):
                    exit_code = main(
                        [
                            "--store",
                            str(store),
                            "verify",
                            "--manifest",
                            str(manifest),
                            "--fail-fast",
                            "--json",
                        ]
                    )

        summary = json.loads(output.getvalue())
        self.assertEqual(exit_code, 5)
        self.assertIs(run.call_args.kwargs["command_stdout"], sys.stderr)
        self.assertEqual(summary["state"], "failed")
        self.assertEqual(summary["exit_code"], 5)
        self.assertEqual(summary["executed_count"], 1)
        self.assertEqual(summary["failed_count"], 1)
        self.assertEqual(summary["skipped_count"], 1)
        self.assertEqual(summary["skipped_checks"], ["later"])
        self.assertEqual(summary["results"][0]["state"], "failed")

    def test_select_checks_rejects_unknown_names(self) -> None:
        manifest = self.root / "proofrun.toml"
        manifest.write_text(
            """
[checks.unit]
command = ["python3", "-c", "print('unit')"]
""".strip()
            + "\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "unknown checks: lint"):
            select_checks(load_manifest(manifest), ["lint"])


if __name__ == "__main__":
    unittest.main()
