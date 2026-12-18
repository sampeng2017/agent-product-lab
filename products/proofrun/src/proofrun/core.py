from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import time
import uuid
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, BinaryIO, Iterable, IO, Iterator, Sequence

if os.name == "nt":  # pragma: no cover - exercised on Windows
    import msvcrt
else:  # pragma: no cover - platform branch, locking behavior tested below
    import fcntl


SCHEMA_VERSION = 5
DEFAULT_STORE = Path(".proofrun/receipts.jsonl")
FILE_HASH_CHUNK_SIZE = 1024 * 1024


class GitInvocationError(RuntimeError):
    """The Git process could not be started to inspect repository state."""


class InputSnapshotError(RuntimeError):
    """A Git-visible input could not be fingerprinted completely."""


class CheckExecutionError(RuntimeError):
    """The check command could not complete execution reliably."""


class ReceiptStoreError(RuntimeError):
    """Receipt storage access or persistence could not be confirmed."""


@dataclass(frozen=True)
class GitState:
    available: bool
    head: str | None
    branch: str | None
    dirty: bool
    fingerprint: str | None
    tracked_changes: dict[str, str]
    untracked_files: dict[str, str]


@dataclass(frozen=True)
class CheckDefinition:
    name: str
    command: tuple[str, ...]
    cwd: str = "."
    env: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class _GitStatus:
    head: str | None
    branch: str | None
    tracked_paths: tuple[str, ...]
    untracked_paths: tuple[str, ...]


def _git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    # Snapshot arguments are exact Git-reported paths, never selection patterns.
    git_env = dict(os.environ)
    for name in ("GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS", "GIT_ICASE_PATHSPECS"):
        git_env.pop(name, None)
    git_env["GIT_LITERAL_PATHSPECS"] = "1"
    try:
        return subprocess.run(
            ["git", *args],
            cwd=cwd,
            env=git_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=check,
        )
    except OSError as exc:
        raise GitInvocationError(
            f"cannot start Git: {exc}. Check Git installation, PATH, "
            "and working-directory access."
        ) from exc


def _git_status(cwd: Path) -> _GitStatus | None:
    """Read repository metadata and changed paths in one NUL-safe Git call."""
    result = _git(
        cwd,
        "status",
        "--porcelain=v2",
        "--branch",
        "--untracked-files=all",
        "-z",
        check=False,
    )
    if result.returncode != 0:
        return None

    head: str | None = None
    branch: str | None = None
    tracked_paths: set[str] = set()
    untracked_paths: set[str] = set()
    entries = result.stdout.split(b"\0")
    index = 0
    while index < len(entries):
        entry = entries[index]
        index += 1
        if not entry:
            continue
        if entry.startswith(b"# branch.oid "):
            value = entry.removeprefix(b"# branch.oid ")
            head = None if value == b"(initial)" else value.decode("ascii")
        elif entry.startswith(b"# branch.head "):
            value = entry.removeprefix(b"# branch.head ")
            branch = None if value == b"(detached)" else os.fsdecode(value)
        elif entry.startswith(b"1 "):
            tracked_paths.add(os.fsdecode(entry.split(b" ", 8)[8]))
        elif entry.startswith(b"2 "):
            tracked_paths.add(os.fsdecode(entry.split(b" ", 9)[9]))
            # Rename/copy records are followed by the original path. The new
            # path is the one emitted by the old `git diff --name-only` scan.
            index += 1
        elif entry.startswith(b"u "):
            tracked_paths.add(os.fsdecode(entry.split(b" ", 10)[10]))
        elif entry.startswith(b"? "):
            untracked_paths.add(os.fsdecode(entry[2:]))

    return _GitStatus(
        head=head,
        branch=branch,
        tracked_paths=tuple(sorted(tracked_paths)),
        untracked_paths=tuple(sorted(untracked_paths)),
    )


def _file_digest(path: Path, relative: str) -> str:
    encoded_relative = os.fsencode(relative)
    digest = hashlib.sha256()
    digest.update(encoded_relative)
    is_symlink = False
    file_mode_prefix = ""
    try:
        is_symlink = path.is_symlink()
        if is_symlink:
            digest.update(os.fsencode(os.readlink(path)))
        else:
            with path.open("rb") as handle:
                if os.name != "nt":
                    executable = bool(os.fstat(handle.fileno()).st_mode & stat.S_IXUSR)
                    file_mode_prefix = "file:x:" if executable else "file:-:"
                while chunk := handle.read(FILE_HASH_CHUNK_SIZE):
                    digest.update(chunk)
    except OSError as exc:
        reason = exc.strerror or type(exc).__name__
        raise InputSnapshotError(
            f"cannot fingerprint untracked input {relative!r}: {reason}. "
            "Restore input access and verify again."
        ) from exc
    # A link and a regular file with equal bytes are different Git inputs.
    # Tag both POSIX modes: old content-only receipts cannot prove either mode.
    return ("symlink:" if is_symlink else file_mode_prefix) + digest.hexdigest()


def _tracked_change_digests(
    cwd: Path, relative_paths: Iterable[str], *, repository_root: Path | None = None
) -> dict[str, str]:
    paths = tuple(relative_paths)
    if not paths:
        return {}
    hashers = {relative: hashlib.sha256(os.fsencode(relative)) for relative in paths}
    raw_options = ("--no-relative", "--no-ext-diff", "--no-textconv")
    expected = set(paths)
    pathspecs: dict[str, str] = {}
    for relative in paths:
        path = (repository_root or cwd) / relative
        try:
            pathspecs[relative] = os.path.relpath(path, cwd)
        except ValueError:  # Different Windows drives under an explicit Git context.
            pathspecs[relative] = str(path)

    for cached in (False, True):
        prefix = ("diff", "--cached") if cached else ("diff",)
        patch = _git(
            cwd, *prefix, *raw_options, "--binary", "--", *pathspecs.values(), check=False
        )
        names = _git(
            cwd, *prefix, *raw_options, "--name-only", "-z", "--", *pathspecs.values(), check=False
        )
        blocks = _split_diff_blocks(patch.stdout) if patch.returncode == 0 else []
        changed_paths = [
            os.fsdecode(raw) for raw in names.stdout.split(b"\0") if raw
        ]

        # Normal Git patches contain one `diff --git` block per name in the
        # matching name-only output. Unexpected layouts retain the exact
        # per-path fallback, with the same raw diff and literal path settings.
        if (
            patch.returncode == 0
            and names.returncode == 0
            and len(changed_paths) == len(blocks)
            and len(changed_paths) == len(set(changed_paths))
            and set(changed_paths) <= expected
        ):
            for relative, block in zip(changed_paths, blocks):
                hashers[relative].update(block)
            continue

        for relative in paths:
            result = _git(
                cwd, *prefix, *raw_options, "--binary", "--", pathspecs[relative], check=False
            )
            if result.returncode != 0:
                raise InputSnapshotError(
                    f"cannot fingerprint tracked input {relative!r}: "
                    f"Git diff failed (exit {result.returncode}). "
                    "Check input access and Git diff configuration, then verify again."
                )
            hashers[relative].update(result.stdout)

    # Older output could use presentation drivers or path selection patterns.
    return {relative: "literal-diff:" + digest.hexdigest() for relative, digest in hashers.items()}


def _split_diff_blocks(output: bytes) -> list[bytes]:
    """Split a normal Git patch without changing any bytes in its file blocks."""
    marker = b"diff --git "
    starts: list[int] = []
    offset = 0
    for line in output.splitlines(keepends=True):
        if line.startswith(marker):
            starts.append(offset)
        offset += len(line)
    return [
        output[start:end]
        for start, end in zip(starts, starts[1:] + [len(output)])
    ]


def _untracked_file_digests(
    cwd: Path, relative_paths: Iterable[str]
) -> dict[str, str]:
    digests: dict[str, str] = {}
    for relative in relative_paths:
        digests[relative] = _file_digest(cwd / relative, relative)
    return digests


def _fingerprint_for_state(
    head: str | None,
    tracked_changes: dict[str, str],
    untracked_files: dict[str, str],
) -> str:
    digest = hashlib.sha256()
    digest.update((head or "unborn").encode())
    for relative, value in sorted(tracked_changes.items()):
        digest.update(relative.encode())
        digest.update(value.encode())
    for relative, value in sorted(untracked_files.items()):
        digest.update(relative.encode())
        digest.update(value.encode())
    return digest.hexdigest()


def git_state(cwd: Path) -> GitState:
    cwd = cwd.resolve()
    status = _git_status(cwd)
    if status is None:
        return GitState(False, None, None, False, None, {}, {})

    top_level = _git(cwd, "rev-parse", "--show-toplevel", check=False)
    root_bytes = top_level.stdout.removesuffix(b"\n")
    if os.name == "nt":
        root_bytes = root_bytes.removesuffix(b"\r")
    if top_level.returncode != 0 or not root_bytes or b"\0" in root_bytes:
        return GitState(False, None, None, False, None, {}, {})
    repository_root = Path(os.fsdecode(root_bytes))
    if not repository_root.is_absolute():
        return GitState(False, None, None, False, None, {}, {})

    # Status paths are root-relative; retain cwd for relative Git environment settings.
    tracked_changes = _tracked_change_digests(
        cwd, status.tracked_paths, repository_root=repository_root
    )
    untracked_files = _untracked_file_digests(repository_root, status.untracked_paths)
    dirty = bool(tracked_changes or untracked_files)
    return GitState(
        True,
        status.head,
        status.branch,
        dirty,
        _fingerprint_for_state(status.head, tracked_changes, untracked_files),
        tracked_changes,
        untracked_files,
    )


def ensure_store(store: Path) -> None:
    try:
        store.parent.mkdir(parents=True, exist_ok=True)
        if store.parent.name == ".proofrun":
            ignore = store.parent / ".gitignore"
            if not ignore.exists():
                # Keep evidence, including this file, out of the Git snapshot.
                ignore.write_text("*\n", encoding="utf-8")
    except OSError as exc:
        raise ReceiptStoreError(
            f"cannot prepare receipt store {str(store)!r}: {exc.strerror or type(exc).__name__}."
        ) from exc


def receipt_digest(receipt: dict[str, Any]) -> str:
    """Return the canonical digest used to seal and link a receipt."""
    payload = dict(receipt)
    payload.pop("receipt_hash", None)
    canonical = json.dumps(
        payload,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _lock_file(handle: BinaryIO, *, shared: bool) -> None:
    if os.name == "nt":  # pragma: no cover - exercised on Windows
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write(b"\0")
            handle.flush()
        handle.seek(0)
        # msvcrt has no shared lock mode, so readers take the same short
        # exclusive lock on Windows.
        msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
    else:
        mode = fcntl.LOCK_SH if shared else fcntl.LOCK_EX
        fcntl.flock(handle.fileno(), mode)


def _unlock_file(handle: BinaryIO) -> None:
    if os.name == "nt":  # pragma: no cover - exercised on Windows
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


@contextmanager
def receipt_store_lock(store: Path, *, shared: bool = False) -> Iterator[None]:
    """Coordinate receipt access using a sibling OS-managed lock file."""
    try:
        ensure_store(store)
        lock_path = store.with_name(f"{store.name}.lock")
        with lock_path.open("a+b") as handle:
            _lock_file(handle, shared=shared)
            try:
                yield
            finally:
                _unlock_file(handle)
    except OSError as exc:
        raise ReceiptStoreError(
            f"cannot access receipt store {str(store)!r}: {exc.strerror or type(exc).__name__}. "
            "Restore storage and lock-file access."
        ) from exc


def append_receipt(store: Path, receipt: dict[str, Any]) -> None:
    with receipt_store_lock(store):
        previous = _load_receipts_unlocked(store)
        receipt["schema_version"] = SCHEMA_VERSION
        receipt["previous_hash"] = receipt_digest(previous[-1]) if previous else None
        receipt.pop("receipt_hash", None)
        receipt["receipt_hash"] = receipt_digest(receipt)
        payload = json.dumps(receipt, sort_keys=True).encode("utf-8") + os.linesep.encode("ascii")
        with store.open("a+b") as handle:
            separator = b""
            if handle.seek(0, os.SEEK_END):
                handle.seek(-1, os.SEEK_END)
                if handle.read(1) != b"\n":
                    separator = b"\n"
            handle.write(separator + payload)


def load_receipts(store: Path) -> list[dict[str, Any]]:
    try:
        store.parent.stat()
    except FileNotFoundError:
        return []
    except OSError as exc:
        raise ReceiptStoreError(
            f"cannot inspect receipt store {str(store)!r}: {exc.strerror or type(exc).__name__}."
        ) from exc
    with receipt_store_lock(store, shared=True):
        return _load_receipts_unlocked(store)


def _load_receipts_unlocked(store: Path) -> list[dict[str, Any]]:
    try:
        handle = store.open(encoding="utf-8")
    except FileNotFoundError:
        return []
    receipts: list[dict[str, Any]] = []
    with handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                receipt = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid receipt at {store}:{line_number}") from exc
            if not isinstance(receipt, dict):
                raise ValueError(
                    f"invalid receipt at {store}:{line_number}: expected a JSON object"
                )
            receipts.append(receipt)
    return receipts


def audit_receipts(receipts: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Check receipt hashes and links while tolerating legacy unsealed entries."""
    receipt_list = list(receipts)
    results: list[dict[str, Any]] = []
    chain_started = False
    chain_broken = False

    for index, receipt in enumerate(receipt_list):
        schema_version = receipt.get("schema_version", 1)
        sealed = (
            (isinstance(schema_version, int) and schema_version >= 3)
            or "receipt_hash" in receipt
            or "previous_hash" in receipt
        )
        issues: list[str] = []

        if not sealed:
            if chain_started:
                issues.append("unsealed receipt after chain start")
                chain_broken = True
                state = "invalid"
            else:
                state = "unsealed"
        else:
            chain_started = True
            expected_hash = receipt_digest(receipt)
            if receipt.get("receipt_hash") != expected_hash:
                issues.append("receipt hash mismatch")

            expected_previous = (
                receipt_digest(receipt_list[index - 1]) if index > 0 else None
            )
            if receipt.get("previous_hash") != expected_previous:
                issues.append("previous receipt link mismatch")

            if chain_broken:
                issues.append("earlier chain failure")
            if issues:
                chain_broken = True
                state = "invalid"
            else:
                state = "valid"

        results.append(
            {
                "index": index + 1,
                "id": receipt.get("id"),
                "name": receipt.get("name", "unnamed"),
                "state": state,
                "issues": issues,
            }
        )
    return results


def _path_map_changes(before: dict[str, str], after: dict[str, str]) -> list[str]:
    return [
        path
        for path in sorted(set(before) | set(after))
        if before.get(path) != after.get(path)
    ]


def _repository_mutation(before: GitState, after: GitState) -> dict[str, Any]:
    detected = (
        before.available != after.available
        or before.head != after.head
        or before.dirty != after.dirty
        or before.fingerprint != after.fingerprint
    )
    return {
        "detected": detected,
        "head_changed": before.head != after.head,
        "tracked_paths": _path_map_changes(
            before.tracked_changes, after.tracked_changes
        ),
        "untracked_paths": _path_map_changes(
            before.untracked_files, after.untracked_files
        ),
    }


def run_check(
    *,
    name: str,
    command: Sequence[str],
    cwd: Path,
    store: Path,
    execution_cwd: Path | None = None,
    env: dict[str, str] | None = None,
    command_stdout: IO[Any] | int | None = None,
) -> tuple[int, dict[str, Any]]:
    if not command:
        raise ValueError("a command is required")

    try:
        ensure_store(store)
    except ReceiptStoreError as exc:
        raise ReceiptStoreError(f"Check {name!r} was not started. {exc}") from exc
    repository_cwd = cwd.resolve()
    effective_cwd = (execution_cwd or repository_cwd).resolve()
    env_overrides = dict(sorted((env or {}).items()))
    process_env = os.environ.copy()
    process_env.update(env_overrides)
    try:
        state_before = git_state(repository_cwd)
    except InputSnapshotError as exc:
        raise InputSnapshotError(
            f"{exc} Check {name!r} was not started; no receipt was appended."
        ) from exc
    started_at = datetime.now(timezone.utc)
    start = time.monotonic()
    try:
        completed = subprocess.run(
            list(command),
            cwd=effective_cwd,
            env=process_env,
            stdout=command_stdout,
            check=False,
        )
        command_exit_code = completed.returncode
    except FileNotFoundError:
        command_exit_code = 127
    except (OSError, ValueError) as exc:
        reason = (exc.strerror if isinstance(exc, OSError) else str(exc)) or type(exc).__name__
        raise CheckExecutionError(
            f"check {name!r} could not complete command {command[0]!r}: {reason}. "
            "No receipt was appended. Check executable permissions, interpreter, "
            "arguments and working-directory access; review any effects before retrying."
        ) from exc
    duration_ms = round((time.monotonic() - start) * 1000)
    try:
        state_after = git_state(repository_cwd)
    except InputSnapshotError as exc:
        raise InputSnapshotError(
            f"{exc} Check {name!r} already ran (command exit {command_exit_code}); "
            "no receipt was appended."
        ) from exc
    mutation = _repository_mutation(state_before, state_after)
    exit_code = 1 if command_exit_code == 0 and mutation["detected"] else command_exit_code
    try:
        receipt_cwd = effective_cwd.relative_to(repository_cwd).as_posix() or "."
    except ValueError:
        receipt_cwd = str(effective_cwd)
    receipt: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "id": uuid.uuid4().hex[:12],
        "name": name,
        "command": list(command),
        "context": {"cwd": receipt_cwd, "env": env_overrides},
        "started_at": started_at.isoformat(),
        "duration_ms": duration_ms,
        "command_exit_code": command_exit_code,
        "exit_code": exit_code,
        "git_before": asdict(state_before),
        "git": asdict(state_after),
        "repository_mutation": mutation,
    }
    try:
        append_receipt(store, receipt)
    except (ReceiptStoreError, ValueError) as exc:
        raise ReceiptStoreError(
            f"Check {name!r} execution attempt completed (command result {command_exit_code}); "
            f"receipt persistence could not be confirmed. {exc} "
            "Preserve the store, review effects and audit after repair before repeating work."
        ) from exc
    return exit_code, receipt


def run_suite(
    checks: Sequence[CheckDefinition],
    *,
    cwd: Path,
    store: Path,
    fail_fast: bool = False,
    jobs: int = 1,
    command_stdout: IO[Any] | int | None = None,
) -> tuple[int, list[dict[str, Any]]]:
    if jobs < 1:
        raise ValueError("jobs must be one or greater")

    repository_cwd = cwd.resolve()
    execution_contexts: list[tuple[CheckDefinition, Path, dict[str, str]]] = []
    for check in checks:
        execution_cwd = (repository_cwd / check.cwd).resolve()
        try:
            execution_cwd.relative_to(repository_cwd)
        except ValueError as exc:
            raise ValueError(
                f"check {check.name!r} cwd escapes the repository: {check.cwd}"
            ) from exc
        if not execution_cwd.is_dir():
            raise ValueError(
                f"check {check.name!r} cwd is not a directory: {check.cwd}"
            )
        execution_contexts.append((check, execution_cwd, dict(check.env)))

    def run_context(
        context: tuple[CheckDefinition, Path, dict[str, str]],
    ) -> dict[str, Any]:
        check, execution_cwd, env = context
        exit_code, receipt = run_check(
            name=check.name,
            command=check.command,
            cwd=cwd,
            store=store,
            execution_cwd=execution_cwd,
            env=env,
            command_stdout=command_stdout,
        )
        return {
            "name": check.name,
            "command": list(check.command),
            "exit_code": exit_code,
            "receipt": receipt,
        }

    completed: dict[int, dict[str, Any]] = {}
    next_index = 0
    stop_scheduling = False
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        pending: dict[Future[dict[str, Any]], int] = {}

        def fill_workers() -> None:
            nonlocal next_index
            while (
                not stop_scheduling
                and len(pending) < jobs
                and next_index < len(execution_contexts)
            ):
                future = executor.submit(run_context, execution_contexts[next_index])
                pending[future] = next_index
                next_index += 1

        fill_workers()
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            batch_failed = False
            for future in done:
                index = pending.pop(future)
                result = future.result()
                completed[index] = result
                batch_failed = batch_failed or result["exit_code"] != 0
            if fail_fast and batch_failed:
                stop_scheduling = True
            fill_workers()

    results = [completed[index] for index in sorted(completed)]
    suite_exit = next(
        (item["exit_code"] for item in results if item["exit_code"] != 0),
        0,
    )
    return suite_exit, results


def _coerce_path_map(raw: Any) -> dict[str, str] | None:
    if not isinstance(raw, dict):
        return None
    coerced: dict[str, str] = {}
    for key, value in raw.items():
        if isinstance(key, str) and isinstance(value, str):
            coerced[key] = value
    return coerced


def _changed_paths(recorded: Any, current: dict[str, str]) -> list[str]:
    recorded_map = _coerce_path_map(recorded)
    if recorded_map is None:
        return []

    return _path_map_changes(recorded_map, current)


def assess_receipts(
    receipts: Iterable[dict[str, Any]],
    *,
    current: GitState,
    max_age_hours: float,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    receipt_list = list(receipts)
    integrity = audit_receipts(receipt_list)
    latest: dict[str, tuple[int, dict[str, Any]]] = {}
    for index, receipt in enumerate(receipt_list):
        name = str(receipt.get("name", "unnamed"))
        current_latest = latest.get(name)
        if (
            current_latest is None
            or receipt.get("started_at", "")
            > current_latest[1].get("started_at", "")
        ):
            latest[name] = (index, receipt)

    now = now or datetime.now(timezone.utc)
    assessed: list[dict[str, Any]] = []
    for name in sorted(latest):
        index, receipt = latest[name]
        reasons: list[str] = []
        if integrity[index]["state"] == "invalid":
            reasons.append("receipt chain invalid")
        command_exit_code = receipt.get(
            "command_exit_code", receipt.get("exit_code")
        )
        if command_exit_code != 0:
            reasons.append("failed")
        mutation = receipt.get("repository_mutation")
        if isinstance(mutation, dict) and mutation.get("detected") is True:
            reasons.append("repository changed during check")

        try:
            started_at = datetime.fromisoformat(receipt["started_at"])
            age_hours = (now - started_at).total_seconds() / 3600
        except (KeyError, TypeError, ValueError):
            age_hours = float("inf")
            reasons.append("invalid timestamp")
        if max_age_hours > 0 and age_hours > max_age_hours:
            reasons.append("expired")

        recorded = receipt.get("git", {})
        working_tree_paths = {"tracked": [], "untracked": []}
        if not current.available or recorded.get("available") is not True:
            reasons.append("repository state unavailable")
        if recorded.get("available") != current.available:
            reasons.append("repository changed")
        elif current.available:
            if recorded.get("head") != current.head:
                reasons.append("commit changed")
            if recorded.get("fingerprint") != current.fingerprint:
                working_tree_paths = {
                    "tracked": _changed_paths(
                        recorded.get("tracked_changes"),
                        current.tracked_changes,
                    ),
                    "untracked": _changed_paths(
                        recorded.get("untracked_files"),
                        current.untracked_files,
                    ),
                }
                reasons.append("working tree changed")

        assessed.append(
            {
                "name": name,
                "state": "valid" if not reasons else "stale",
                "reasons": reasons,
                "age_hours": round(age_hours, 2),
                "working_tree_paths": working_tree_paths,
                "receipt": receipt,
            }
        )
    return assessed
