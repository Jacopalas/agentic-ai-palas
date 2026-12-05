"""Plan imports in memory. An existing output requires a matching pre-import image."""

import glob
import os
import re
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path

import yaml

from .checks import check_outputs
from .deploy import apply, plan
from .engine import (
    CONTROL,
    KINDS,
    File,
    load_manifest,
    read_masters,
    relative_path,
    render_sources,
    sources,
)
from .markdown import HarnessError
from .state import LOCK, lock_bytes, output_path, path_key, read_file

LEGACY = Path("ai")
TEMPLATES = Path(__file__).resolve().parents[1] / "templates"


class NoSources(HarnessError):
    """The project has no adoptable project instructions."""


def legacy_text(text):
    return re.sub(
        r"(?<![\w./-])ai/(?=\*|<rules\||main\.md\b|harness\.yaml\b|(?:rules|context|skills)\b|[`'\"])",
        ".multi-harness/",
        text,
    )


def legacy_file(path, file):
    if path.suffix == ".md":
        return File(legacy_text(file.content.decode()).encode(), file.mode)
    return file


def legacy_import(root):
    cfg = load_manifest(root, LEGACY)
    masters = read_masters(root, LEGACY, cfg)
    if "literal" in cfg:
        raise HarnessError("unsupported literal field in legacy v2 manifest")
    previous = {
        p: File(f.content, f.mode) for p, f in render_sources(cfg, masters).items()
    }
    cfg.pop("masters", None)
    cfg["banner"] = legacy_text(cfg["banner"])
    adapted = {p: legacy_file(p, f) for p, f in masters.items()}
    messages = [f"adapt {LEGACY / p}" for p in masters if masters[p] != adapted[p]]
    for path, file in adapted.items():
        if b"ai/" in file.content and b"\0" not in file.content:
            messages.append(f"review legacy references in {CONTROL / path}")
    for folder in ("scripts", ".githooks", ".github/workflows"):
        base = Path(folder)
        if (
            any((root / part).is_symlink() for part in reversed((base, *base.parents)))
            or not (root / base).is_dir()
        ):
            continue
        for path in sorted((root / base).iterdir()):
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 512_000:
                continue
            data = path.read_bytes()
            if b"ai/" in data and b"\0" not in data:
                messages.append(
                    f"review external integration {base / path.name}: check references to the imported sources"
                )
    return cfg, adapted, previous, messages


def directory(root, path):
    for part in reversed((path, *path.parents)):
        try:
            mode = (root / part).lstat().st_mode
        except FileNotFoundError:
            return False
        if not stat.S_ISDIR(mode):
            raise HarnessError(f"{part}: expected a real directory")
    return True


def native_files(root, harness):
    entry = Path(harness["entry"])
    if (file := read_file(root, entry)) is not None:
        yield Path("main.md"), entry, file
    for kind in KINDS:
        base = Path(harness[kind])
        if not directory(root, base):
            continue
        if kind == "skills":
            items = []
            for folder in sorted((root / base).iterdir()):
                if folder.is_symlink():
                    raise HarnessError(f"{base / folder.name}: linked skill directory")
                if (
                    folder.is_dir()
                    and read_file(root, base / folder.name / "SKILL.md") is not None
                ):
                    items.extend(sources(root, base / folder.name))
        else:
            items = [(p, mode) for p, mode in sources(root, base) if p.suffix == ".md"]
        for path, _ in items:
            yield Path(kind) / path.relative_to(base), path, read_file(root, path)


def native_import(root):
    cfg = yaml.safe_load((TEMPLATES / "harness.yaml").read_bytes())
    if read_file(root, Path("CLAUDE.md")) is not None:
        if read_file(root, Path(".claude/CLAUDE.md")) is not None:
            raise HarnessError(
                "both CLAUDE.md and .claude/CLAUDE.md exist; resolve the two entry sources"
            )
        cfg["harnesses"]["claude"]["entry"] = "CLAUDE.md"
    masters, previous, origins, enabled = {}, {}, {}, {}
    for key, harness in cfg["harnesses"].items():
        for source, path, file in native_files(root, harness):
            if source in masters and file != masters[source]:
                raise HarnessError(f"{path}: conflicting native versions of {source}")
            enabled[key] = harness
            origins.setdefault(source, []).append(key)
            masters[source] = previous[path] = file
    if not masters:
        raise NoSources("no legacy masters or native instructions to adopt; use init")
    cfg["harnesses"] = enabled
    cfg["only"] = {
        key: [
            glob.escape(p.as_posix())
            for p, keys in origins.items()
            if p != Path("main.md") and keys == [key] and len(enabled) > 1
        ]
        for key in enabled
    }
    cfg["literal"] = sorted(p.as_posix() for p in masters if p.suffix == ".md")
    masters.setdefault(
        Path("main.md"), File((TEMPLATES / "main.md").read_bytes(), 0o644)
    )
    return cfg, masters, previous, []


@dataclass
class Adoption:
    masters: dict[Path, File]
    owned: dict
    desired: dict
    messages: list[str]
    errors: list[str]


def preview(root):
    if os.path.lexists(root / CONTROL):
        raise HarnessError(f"{CONTROL} already exists; inspect status")
    if (root / LEGACY).is_symlink() or os.path.lexists(root / LEGACY / "harness.yaml"):
        cfg, masters, previous, messages = legacy_import(root)
        kind = "ai/"
    else:
        cfg, masters, previous, messages = native_import(root)
        kind = "native files"
    reserved = {"harness.yaml", "harness.lock"}
    spelling = {}
    for path in masters:
        output_path(path.as_posix())
        if path_key(path).split("/")[0] in reserved or ".git" in path_key(path).split(
            "/"
        ):
            raise HarnessError(f"{path}: reserved master path")
        for part in (path, *path.parents):
            if spelling.setdefault(path_key(part), part.as_posix()) != part.as_posix():
                raise HarnessError(f"{part}: ambiguous master path")
    rendered = render_sources(cfg, masters)
    errors, warnings = check_outputs(root, cfg, rendered, set())
    messages = [f"import {kind} into {CONTROL}/", *sorted(messages), *warnings]
    owned, desired = {}, {}
    spelling.clear()
    for path, output in sorted(rendered.items()):
        name = path.as_posix()
        output_path(name)
        after = File(output.content, output.mode)
        desired[name] = after.record(output.source)
        for part in (path, *path.parents):
            if spelling.setdefault(path_key(part), part.as_posix()) != part.as_posix():
                raise HarnessError(f"{part}: ambiguous output path")
        if kind == "ai/" and path_key(path).split("/")[0] == "ai":
            raise HarnessError(f"{path}: output overlaps legacy sources")
        try:
            actual = read_file(root, path)
        except HarnessError as exc:
            errors.append(str(exc))
            continue
        if actual is None:
            messages.append(f"create {name}")
        elif actual != previous.get(path):
            errors.append(f"{name}: differs from import source (bytes or mode)")
        else:
            owned[name] = actual.record(output.source)
            action = "adopt" if actual == after else "adopt and update"
            messages.append(f"{action} {name}")
    masters[Path("harness.yaml")] = File(
        yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True).encode(), 0o644
    )
    return Adoption(masters, owned, desired, messages, errors)


def adopt(root, dry_run):
    proposed = preview(root)
    for line in proposed.messages:
        print(line)
    for error in proposed.errors:
        print(f"conflict: {error}")
    if dry_run or proposed.errors:
        return int(bool(proposed.errors))
    with tempfile.TemporaryDirectory(prefix=".multi-harness-import-", dir=root) as tmp:
        staged = Path(tmp) / CONTROL
        staged.mkdir()
        for kind in KINDS:
            (staged / kind).mkdir()
        for source, file in proposed.masters.items():
            dest = staged / relative_path(source.as_posix())
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(file.content)
            dest.chmod(file.mode)
        (staged / LOCK.name).write_bytes(lock_bytes(proposed.owned))
        if preview(root) != proposed:
            raise HarnessError("project changed during adoption; rerun adopt --dry-run")
        staged.rename(root / CONTROL)
    # From here, sync's journal can recover an interrupted deployment.
    deployment = plan(root)
    if (
        deployment.desired != proposed.desired
        or deployment.baseline != proposed.owned
        or deployment.errors
    ):
        raise HarnessError(
            "project changed after importing masters; inspect diff before sync"
        )
    apply(root, deployment)
    return 0
