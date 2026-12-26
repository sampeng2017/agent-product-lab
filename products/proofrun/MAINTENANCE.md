# ProofRun maintenance history

Return to the [current user guide](README.md) for installation and commands,
or use the [recovery guide](../../docs/PROOFRUN_TROUBLESHOOTING.md) for a failure.

These notes describe each correction relative to its preceding implementation.
Statements about unchanged hashes or bytes apply to that correction, not every
later release. Read the applicable version notes when upgrading old evidence.

Version 1.8.2 fixes a false-valid gate outside Git repositories. When Git starts
but either snapshot is unavailable, status reports `repository state unavailable` and
`--require-valid` exits 1. `run`/`verify` can still record a command result,
but that result alone is not Git-bound evidence. Enter the intended accessible
Git project and verify again; making Git available later cannot bind an old
unbound receipt retroactively. Unborn Git repositories remain supported.
The receipt schema, hashes, audit consistency, and informational status exit
are unchanged. A successful audit does not make unavailable Git evidence valid.

Version 1.8.3 reports an OS-level Git launch failure, including Git missing from
PATH, as a setup error (exit 2) with an actionable diagnostic rather than a
traceback. A failed initial Git snapshot does not run the verification command
or append a receipt. Help, audit, history, and initialization preview still work
without Git; their read/preview behavior is unchanged. This is distinct from
Git starting successfully but reporting an unavailable repository context.

Repository metadata and changed-path discovery use one NUL-safe Git status
snapshot. Untracked regular-file contents are hashed exactly in bounded-memory
chunks. Untracked symbolic links use their target text without reading the
destination, including broken links and links to directories.
Tracked working-tree and staged patches are collected in batches and split into
their original per-path byte ranges, reducing the normal tracked-change path to
six Git subprocesses including repository-root discovery, regardless of file
count. If unusual Git output cannot be split safely, ProofRun falls back to
exact per-path diffing.

Version 1.8.4 anchors file reads and diff paths to Git's working-tree root, even
when invoked from a nested package directory. Evidence covers the whole Git
working tree; drift and mutation paths are Git-root-relative. Commands, local
manifest/store lookup, and relative check directories still use the invocation
directory. No automatic directory change or manifest search is introduced.

Earlier nested-directory receipts may have missed content-only edits. Run fresh
verification after upgrading; existing history and audits remain readable.
Receipt schema v5 and ordinary repository-root fingerprints are unchanged.

Version 1.8.5 fixes untracked symbolic-link evidence. Retargeting a link now
stales its proof even if both destinations contain identical bytes, are
directories, or do not exist. Replacing a regular file with a link also changes
its state. Link digests in `untracked_files` carry a `symlink:` type prefix so
a regular file with the same bytes cannot be mistaken for a link.

The link's destination contents are not covered through the link: Git-visible
destination files are checked under their own paths, while ignored or external
destinations remain outside this Git-state boundary. If earlier evidence
includes an untracked symlink, upgrade and run fresh verification. Schema v5,
receipt history/audits and regular-file fingerprints are preserved.

Version 1.8.6 reports incomplete input snapshots as setup exit 2. Unreadable
untracked files/link text and unrecoverable tracked-file diff failures no longer
produce stable placeholder digests that can hide content changes. A batch diff
failure can still recover through complete per-path diffs.

If the initial snapshot fails, the affected check does not run or append a
receipt. If its final snapshot fails, the diagnostic says the command already
ran and includes its exit code; effects remain and no incomplete receipt is
appended. Earlier/concurrent checks may retain their own completed receipts.
Status/report also exit 2 when current inputs cannot be inspected, instead of
reporting valid evidence. History and audit remain usable without a snapshot.
Library callers receive `InputSnapshotError` for these input failures.

Restore input access or repair Git diff configuration, review any command
effects, then verify again. Keep existing history. Earlier receipts that used
unreadable placeholders need fresh verification after repair. Schema v5 and
successfully read file/link digests are unchanged.

Version 1.8.7 reports check execution setup failures without a traceback.
Permission-denied executables, invalid executable formats, invalid arguments
such as embedded NULs, and other OS execution errors return setup exit 2 with
the check name, executable and repair guidance. The affected check appends no
receipt, and earlier completed receipts remain intact. Library callers receive
`CheckExecutionError` for these failures.

Review the intended permissions, interpreter, arguments and directory access,
then verify again. Review any command effects before repeating work; no automatic
repair, shell fallback or retry is performed. JSON setup errors leave stdout
empty and report the diagnostic on stderr. Missing-command errors retain the
existing recorded exit 127; ordinary command exits, receipt schema v5, input
fingerprints and audit/history behavior remain unchanged.

Version 1.8.8 reports receipt-store preparation, read, lock and persistence I/O
failures as setup exit 2, without a traceback. A preparation failure before the
check is identified as not started. A storage failure after the execution attempt
includes its known command result and says receipt persistence is unconfirmed.
Library callers receive `ReceiptStoreError` for storage access failures.

The command may already have changed files or other systems. A failed append
can leave no new data, a partial record, or even a complete receipt before a late
error. Preserve the store, review effects, restore access and inspect history/
audit before deciding whether to repeat the check. ProofRun does not retry,
truncate, repair permissions or rewrite history automatically. A partial tail
can prevent normal history/audit parsing until investigated.

Successful receipt bytes, hash chains, schema v5, locking scope and input hashes
are unchanged. Read-only inspection also needs access to the sibling lock file.

Version 1.8.14 fixes generated Python CI setup for packaged projects and nested
test requirements. An [agent-run Tomli-W trial](../../docs/trials/2026-12-18-tomli-w.md)
reproduced import failures with the old pytest-only setup; installing the package
and declared test dependencies restored 269 passing tests and two expected
failures. Local project environments remain user-managed. Receipt schema and
fingerprints are unchanged; this release adds no upgrade staleness rule.

Version 1.8.13 treats Git-reported input paths literally. A tracked filename such
as `:(exclude)*` can no longer act as a Git selection pattern and hide its own
edits. Snapshot Git processes use their own literal-path environment; your
verification command still inherits the original Git path-selection settings.
Root/nested snapshots and the per-path fallback use the same selection rules.

Older receipts with dirty tracked paths become stale once after this upgrade:
they cannot establish that the recorded paths were selected literally. Preserve
the store and verify again; history/audit and old seals remain intact. Clean
tracked-only and current untracked-only comparisons remain compatible. See
[literal path and upgrade recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#a-tracked-filename-was-treated-as-a-git-pattern).

Version 1.8.12 fingerprints tracked changes with Git text converters and external
diff drivers disabled. A presentation program cannot hide a later edit or
in-check mutation, and ProofRun snapshots do not run those diff programs.
Normal Git commands and repository configuration remain yours.

Older receipts containing dirty tracked paths become stale once after this
upgrade, because their fingerprints may have come from a presentation driver.
Run fresh verification. Old history and seals remain intact; clean tracked-only
and current untracked-only fingerprints keep their comparison format. This is
still Git's input boundary, not every filesystem or dependency change. See
[diff and upgrade recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#git-diff-presentation-hid-a-tracked-edit).

Version 1.8.11 includes the POSIX owner-execute bit in untracked regular-file
fingerprints. Removing or adding that bit makes earlier proof stale; a change
during a check rejects its result. Other permission bits are outside this check.
It reads metadata from the same open file used for content hashing.

After upgrading on POSIX, older receipts containing untracked regular files
become stale once, because their content-only fingerprints cannot prove either
execute state. Run fresh verification; old records remain readable/auditable and
are not rewritten. Receipts without those inputs retain their comparison format.
Windows fingerprint behavior is unchanged; no native Windows mode coverage is
claimed. See [permission and upgrade recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#an-untracked-files-execute-permission-changed).

Version 1.8.10 rejects non-object JSON receipt records with their file and physical
line number. Read commands exit 2 without a traceback; append rejects the history
before modifying it. If a check already ran before persistence failed, review its
effects before retrying. Legacy object records remain accepted; this does not
validate every field or automatically repair a damaged store. See
[history recovery](../../docs/PROOFRUN_TROUBLESHOOTING.md#a-history-record-is-not-a-json-object).

Version 1.8.9 safely appends to valid receipt histories whose final JSON value
has no newline. The reader already accepts such files; the writer now adds the
missing line boundary before the next receipt while holding the exclusive lock.
All existing bytes, values and receipt hashes remain untouched. Empty files and
already-terminated LF/CRLF histories keep their normal append behavior.

This is append framing, not corrupt-history repair. A malformed JSON tail is still
rejected without modification; preserve and investigate it as described in the
[recovery guide](../../docs/PROOFRUN_TROUBLESHOOTING.md). Receipt schema v5,
hash-chain rules, native new-record line endings and verification behavior stay.


Version 1.8.15 recognizes direct pytest declarations in the four conventional
requirement files used by scaffolding. A failing pytest-function fixture used to
select unittest and exit 0 with zero tests. Configured runner detection now uses
the declared dependency; comments and similarly named packages do not select it.
This remains a marker heuristic, not general zero-test rejection or dependency
resolution. Existing manifests, receipt formats and fingerprints are unchanged.

Version 1.8.16 adds actionable recovery commands to a missing-manifest error.
Setup exit 2, stderr routing and no-write behavior remain. The default preview
and one-off route are alternatives; custom manifest paths still require the
intended file. Receipt formats, existing configuration and runner logic stay.
