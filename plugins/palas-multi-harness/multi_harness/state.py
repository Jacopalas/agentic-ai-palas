"""Versioned ownership records and guarded filesystem operations."""

import json
import os
import re
import stat
import tempfile
import unicodedata
from contextlib import contextmanager
from pathlib import Path

from .engine import CONTROL, File, relative_path
from .markdown import HarnessError

LOCK = CONTROL / "harness.lock"
RENDER_VERSION = 2
TOOL_VERSION = "0.5.0"


def path_key(path: Path) -> str:
    return unicodedata.normalize("NFC", path.as_posix()).casefold()


def output_path(name: str) -> Path:
    path = relative_path(name)
    if (
        name != path.as_posix()
        or path_key(path).split("/")[0] == CONTROL.name
        or any(
            path_key(Path(part)) == ".git" or ":" in part or part.endswith((".", " "))
            for part in path.parts
        )
    ):
        raise HarnessError(f"unsafe output path: {name}")
    return path


def read_file(root: Path, path: Path) -> File | None:
    for parent in reversed(path.parents):
        if parent == Path("."):
            continue
        try:
            mode = (root / parent).lstat().st_mode
        except FileNotFoundError:
            return None
        if not stat.S_ISDIR(mode):
            raise HarnessError(f"{parent}: parent is not a real directory")
    try:
        mode = (root / path).lstat().st_mode
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(mode):
        raise HarnessError(f"{path}: expected a regular file")
    return File((root / path).read_bytes(), stat.S_IMODE(mode))


def lock_bytes(
    files: dict,
    pending: dict | None = None,
    creates: dict | None = None,
    *,
    version: int = RENDER_VERSION,
) -> bytes:
    data = {"format_version": 1, "render_version": version, "files": files}
    if pending is not None:
        data["pending"] = pending
        data["creates"] = creates or {}
    return (
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode()


def inventories(lock: File) -> tuple[dict, dict | None, dict]:
    try:
        data = json.loads(lock.content)
        if (
            data["format_version"] != 1
            or type(data["render_version"]) is not int
            or data["render_version"] not in (1, RENDER_VERSION)
        ):
            raise HarnessError(f"{LOCK}: unsupported format or render version")
        for key in ("files", "pending"):
            if key == "pending" and key not in data:
                continue
            for name, record in data[key].items():
                output_path(name)
                source = relative_path(record["source"])
                if (
                    not source.is_relative_to(CONTROL)
                    or source == CONTROL
                    or not re.fullmatch(r"[a-f0-9]{64}", record["sha256"])
                    or not re.fullmatch(r"[0-7]{4}", record["mode"])
                ):
                    raise ValueError(f"invalid record for {name}")
        creates = data.get("creates", {})
        for name, identity in creates.items():
            if (
                name not in data["pending"]
                or name in data["files"]
                or not isinstance(identity, list)
                or len(identity) != 2
                or not all(type(n) is int for n in identity)
            ):
                raise ValueError(f"invalid create receipt for {name}")
        return data["files"], data.get("pending"), creates
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise HarnessError(f"{LOCK}: {exc}") from exc


def write_file(
    root: Path,
    path: Path,
    before: File | None,
    after: File | None,
    *,
    record_create=None,
):
    """Replace atomically. A create must never overwrite a newly occupied name."""

    def check():
        if read_file(root, path) != before:
            raise HarnessError(f"{path}: changed since the plan")

    check()
    target = root / path
    if after is None:
        target.unlink()
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=target.parent, prefix=".multi-harness-", delete=False
    ) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(after.content)
            stream.close()
            temporary.chmod(after.mode)
            check()
            if before is None:
                if record_create is not None:
                    info = temporary.stat()
                    record_create(path, [info.st_dev, info.st_ino])
                if os.name == "nt":
                    # Windows rename preserves the receipt's file ID and refuses collisions.
                    os.rename(temporary, target)
                else:
                    os.link(temporary, target)
            else:
                os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def worktree_guard(root: Path, *, bootstrap: bool = False):
    """Serialize writers across processes without touching a settled project."""
    if os.name == "nt":
        import msvcrt

        # init/adopt reserve the namespace before there is a manifest to lock.
        # Windows removes this reservation even if the creating process dies.
        reservation = root / ".multi-harness-bootstrap.lock"
        if bootstrap and not os.path.lexists(root / CONTROL):
            try:
                fd = os.open(
                    reservation, os.O_CREAT | os.O_EXCL | os.O_TEMPORARY | os.O_RDWR
                )
            except FileExistsError as exc:
                raise HarnessError(
                    f"{reservation.name}: occupied during setup"
                ) from exc
            try:
                yield
            finally:
                os.close(fd)
            return

        manifest = root / CONTROL / "harness.yaml"
        if (root / CONTROL).is_symlink() or manifest.is_symlink():
            raise HarnessError(f"{manifest}: expected a regular project manifest")
        with manifest.open("rb") as stream:
            # Lock one byte beyond the manifest data. Windows supports locking
            # past EOF without extending the file or interfering with readers.
            stream.seek(2**62)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except PermissionError as exc:
                raise HarnessError(
                    "another deployment is active in this worktree"
                ) from exc
            # Setup may have published the manifest while finishing its first sync.
            try:
                reservation.lstat()
            except FileNotFoundError:
                pass
            else:
                raise HarnessError(f"{reservation.name}: occupied during setup")
            yield  # closing the handle releases the byte-range lock
    else:
        import fcntl

        fd = os.open(root, os.O_RDONLY)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise HarnessError(
                    "another deployment is active in this worktree"
                ) from exc
            yield
        finally:
            os.close(fd)
