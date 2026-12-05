"""Plan changes against an ownership inventory and apply them with a write-ahead record."""

import difflib
import json
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

from .checks import check_outputs
from .engine import CONTROL, KINDS, load_manifest, render_manifest
from .markdown import HarnessError
from .state import (
    LOCK,
    File,
    inventories,
    lock_bytes,
    output_path,
    path_key,
    read_file,
    write_file,
)


def initialize(root: Path):
    control = root / CONTROL
    templates = Path(__file__).resolve().parents[1] / "templates"
    initial = {
        name: (templates / name).read_bytes() for name in ("harness.yaml", "main.md")
    }
    initial[LOCK.name] = lock_bytes({})
    with ExitStack() as cleanup:
        control.mkdir()
        cleanup.callback(control.rmdir)
        for name, content in initial.items():
            path = control / name
            with path.open("xb") as stream:
                cleanup.callback(path.unlink)
                stream.write(content)
        for kind in KINDS:
            directory = control / kind
            directory.mkdir()
            cleanup.callback(directory.rmdir)
        cleanup.pop_all()


@dataclass
class Change:
    path: Path
    before: File | None
    after: File | None

    def summary(self):
        action = "update"
        if self.before is None:
            action = "create"
        elif self.after is None:
            action = "delete"
        modes = " -> ".join(
            f"{f.mode:04o}" for f in (self.before, self.after) if f is not None
        )
        return f"{action} {self.path.as_posix()} ({modes})"

    def diff(self):
        before = self.before.content if self.before else b""
        after = self.after.content if self.after else b""
        if before == after:
            return []
        try:
            if b"\0" in before or b"\0" in after:
                return ["binary content differs"]
            return [
                line.rstrip("\n")
                for line in difflib.unified_diff(
                    before.decode().splitlines(keepends=True),
                    after.decode().splitlines(keepends=True),
                    fromfile=self.path.as_posix() if self.before else "/dev/null",
                    tofile=self.path.as_posix() if self.after else "/dev/null",
                )
            ]
        except UnicodeDecodeError:
            return ["binary content differs"]


@dataclass
class Plan:
    lock: File
    version: int
    baseline: dict
    desired: dict
    changes: list[Change]
    errors: list[str]
    warnings: list[str]

    @property
    def final_lock(self):
        return File(lock_bytes(self.desired, version=self.version), self.lock.mode)

    def lines(self, details=False):
        for change in self.changes:
            yield change.summary()
            if details:
                yield from change.diff()
        if self.final_lock != self.lock:
            yield f"update {LOCK.as_posix()}"
        yield from (f"warning: {w}" for w in self.warnings)
        yield from (f"conflict: {e}" for e in self.errors)
        if not (self.changes or self.errors or self.final_lock != self.lock):
            yield "in sync"


def matches(record, fingerprint):
    if record is None:
        return fingerprint is None
    return (record["sha256"], int(record["mode"], 8)) == fingerprint


def plan(root: Path) -> Plan:
    lock = read_file(root, LOCK)
    if lock is None:
        raise HarnessError(f"{LOCK}: missing ownership inventory")
    old, pending, creates = inventories(lock)
    cfg = load_manifest(root)
    version = json.loads(lock.content)["render_version"]
    if version == 1 and "literal" in cfg:
        raise HarnessError("literal masters require an explicit upgrade to renderer 2")
    outputs = render_manifest(root, cfg)
    names = {p.as_posix() for p in outputs}
    all_names = sorted(names | old.keys() | (pending or {}).keys())
    retired = {Path(n) for n in all_names if n not in names}
    errors, warnings = check_outputs(root, cfg, outputs, retired)
    result = Plan(lock, version, {}, {}, [], errors, warnings)
    spelling = {}
    for name in all_names:
        path = output_path(name)
        for component in (path, *path.parents):
            if (
                spelling.setdefault(path_key(component), component.as_posix())
                != component.as_posix()
            ):
                raise HarnessError(f"{path}: ambiguous path spelling for {component}")
        output = outputs.get(path)
        after = None
        if output is not None:
            after = File(output.content, output.mode)
            result.desired[name] = after.record(output.source)
        try:
            before = read_file(root, path)
        except HarnessError as exc:
            errors.append(str(exc))
            continue
        fingerprint = before.fingerprint() if before else None
        record = old.get(name)
        # During recovery either end of each interrupted operation is valid.
        if pending is not None and matches(pending.get(name), fingerprint):
            if record is None and before is not None:
                # A pre-existing file can appear between planning and exclusive creation.
                # Only a staged inode actually published by this sync belongs to it.
                info = (root / path).lstat()
                if creates.get(name) == [info.st_dev, info.st_ino]:
                    record = pending[name]
            else:
                record = pending.get(name)
        if not matches(record, fingerprint):
            errors.append(
                f"{name}: "
                + (
                    "unowned destination"
                    if record is None
                    else "locally changed or missing"
                )
            )
            continue
        if record is not None:
            result.baseline[name] = record
        if before != after:
            result.changes.append(Change(path, before, after))
    return result


def apply(root: Path, preview: Plan):
    """Caller holds the worktree guard. Keep the inventory recoverable across interruptions."""
    if preview.errors:
        raise HarnessError("resolve conflicts before syncing")
    if plan(root) != preview:
        raise HarnessError("project changed since the plan")
    if not preview.changes and preview.lock == preview.final_lock:
        return
    lock = preview.lock
    if preview.changes:
        # Persist both allowed fingerprints before the first output mutation.
        intent = File(
            lock_bytes(preview.baseline, preview.desired, version=preview.version),
            lock.mode,
        )
        if intent != lock:
            write_file(root, LOCK, lock, intent)
        receipts = {}

        def record_create(path, identity):
            nonlocal intent
            receipts[path.as_posix()] = identity
            updated = File(
                lock_bytes(
                    preview.baseline, preview.desired, receipts, version=preview.version
                ),
                lock.mode,
            )
            write_file(root, LOCK, intent, updated)
            intent = updated

        for change in preview.changes:
            write_file(
                root,
                change.path,
                change.before,
                change.after,
                record_create=record_create,
            )
        lock = intent
        final = plan(root)
        if final.errors or final.changes or final.desired != preview.desired:
            raise HarnessError(
                "project changed during sync; inspect diff before retrying"
            )
    write_file(root, LOCK, lock, preview.final_lock)
