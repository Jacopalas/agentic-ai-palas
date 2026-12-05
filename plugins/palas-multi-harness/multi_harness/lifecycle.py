"""Report project state and explicitly migrate the pinned renderer."""

import json
import os

from .adopt import NoSources, preview
from .deploy import plan
from .engine import CONTROL, File
from .markdown import HarnessError
from .state import (
    LOCK,
    RENDER_VERSION,
    TOOL_VERSION,
    inventories,
    lock_bytes,
    read_file,
    write_file,
)


def status(root):
    print(f"tool {TOOL_VERSION}; available renderer {RENDER_VERSION}")
    if not os.path.lexists(root / CONTROL):
        try:
            proposed = preview(root)
        except NoSources:
            print("unmanaged; use init")
            return 0
        print(
            f"unmanaged; {proposed.messages[0]}; {len(proposed.owned)} matching native files"
        )
        for error in proposed.errors:
            print(f"conflict: {error}")
        return int(bool(proposed.errors))
    lock = read_file(root, LOCK)
    if lock is None:
        raise HarnessError(f"{LOCK}: missing ownership inventory")
    data = json.loads(lock.content)
    print(f"project renderer {data['render_version']}")
    current = plan(root)
    print(f"{len(data['files'])} owned files")
    if "pending" in data:
        print("interrupted deployment; inspect diff and run sync")
    if current.version < RENDER_VERSION:
        print("upgrade available")
    print("\n".join(current.lines()))
    return int(bool(current.errors))


def upgrade(root, dry_run):
    current = plan(root)
    if current.version == RENDER_VERSION:
        print(f"already at renderer {RENDER_VERSION}")
        return 0
    files, pending, _ = inventories(current.lock)
    print(f"upgrade renderer {current.version} -> {RENDER_VERSION}")
    if (
        pending is not None
        or current.errors
        or current.changes
        or current.final_lock != current.lock
    ):
        raise HarnessError(
            "resolve project differences with diff and sync before upgrading"
        )
    # v2 adds opt-in literal Markdown. Existing v1 masters have identical rendering.
    replacement = File(lock_bytes(files, version=RENDER_VERSION), current.lock.mode)
    print(f"update {LOCK}; preserve {len(files)} native files")
    if not dry_run:
        if plan(root) != current:
            raise HarnessError("project changed during upgrade")
        write_file(root, LOCK, current.lock, replacement)
    return 0
