"""Read the control directory and return a plan keyed by project-relative paths."""

from __future__ import annotations

import fnmatch
import hashlib
import re
import stat
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

import yaml

from .markdown import (
    Harness,
    HarnessError,
    first_sentence,
    render_markdown,
    split_frontmatter,
    table,
)

CONTROL = Path(".multi-harness")
KINDS = ("rules", "context", "skills")
IGNORED = {".DS_Store", "Thumbs.db", "__pycache__"}


@dataclass(frozen=True)
class File:
    content: bytes
    mode: int

    def fingerprint(self):
        return hashlib.sha256(self.content).hexdigest(), self.mode

    def record(self, source: Path):
        digest, mode = self.fingerprint()
        return {"sha256": digest, "mode": f"{mode:04o}", "source": source.as_posix()}


@dataclass(frozen=True)
class RenderedFile:
    content: bytes
    source: Path
    mode: int


def relative_path(value: str) -> Path:
    if (
        not isinstance(value, str)
        or not value
        or "\\" in value
        or PureWindowsPath(value).anchor
        or ".." in Path(value).parts
        or not Path(value).parts
    ):
        raise HarnessError(f"expected a project-relative path, got {value!r}")
    return Path(value)


def source_mode(root: Path, source: Path) -> int:
    path = root / source
    mode = path.lstat().st_mode
    if not stat.S_ISREG(mode):
        raise HarnessError(f"{source}: expected a regular source file")
    return stat.S_IMODE(mode)


def sources(root: Path, directory: Path):
    path = root / directory
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise HarnessError(f"{directory}: expected a source directory")
    if path.is_dir():
        for child in sorted(path.iterdir()):
            if child.name in IGNORED:
                continue
            source = directory / child.name
            if not child.is_symlink() and child.is_dir():
                yield from sources(root, source)
            else:
                yield source, source_mode(root, source)


def index_table(
    kind: str,
    base: Path,
    files: dict[Path, RenderedFile],
    harness: Harness,
    description_limit: int,
) -> str:
    rows = []
    for destination, output in sorted(files.items()):
        if kind == "skills":
            if destination.name != "SKILL.md" or destination.parent.parent != base:
                continue
        elif destination.parent != base or destination.suffix != ".md":
            continue
        _, data, _ = split_frontmatter(output.content.decode("utf-8"))
        if kind == "rules":
            paths = data.get("paths")
            if not isinstance(paths, list) or not paths:
                raise HarnessError(
                    f"{output.source}: frontmatter needs a `paths:` list"
                )
            rows.append(
                (", ".join(f"`{p}`" for p in paths), f"`{destination.as_posix()}`")
            )
        elif kind == "context":
            when = data.get("read-when")
            if not isinstance(when, str) or not when:
                raise HarnessError(
                    f"{output.source}: frontmatter needs a `read-when:` sentence"
                )
            rows.append((" ".join(when.split()), f"`{destination.as_posix()}`"))
        else:
            name, description = data.get("name"), data.get("description")
            if name != destination.parent.name:
                raise HarnessError(f"{output.source}: skill name must match its folder")
            if (
                not isinstance(description, str)
                or not description
                or len(description) > description_limit
            ):
                raise HarnessError(
                    f"{output.source}: missing or oversized skill description"
                )
            rows.append((f"`{harness.invoke}{name}`", first_sentence(description)))

    headers = {
        "rules": ("When editing", "Read first"),
        "context": ("Task", "Read first"),
        "skills": ("Skill", "Purpose"),
    }
    return table(headers[kind], rows)


def render_entry(
    text: str,
    harness: Harness,
    files: dict[Path, RenderedFile],
    banner: str,
    description_limit: int,
    source: Path,
) -> bytes:
    for kind in KINDS:
        start, end = f"<!-- index:{kind} -->", f"<!-- /index:{kind} -->"
        pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
        matches = list(pattern.finditer(text))
        if len(matches) > 1:
            raise HarnessError(
                f"{source}: more than one {start} block for {harness.key}"
            )
        if matches:
            body = index_table(
                kind, Path(harness.dest(kind)), files, harness, description_limit
            )
            left, right = matches[0].span()
            text = text[:left] + f"{start}\n\n{body}\n\n{end}" + text[right:]

    lines = text.split("\n")
    if not lines[0].startswith("# "):
        raise HarnessError(f"{source}: first line must be the H1 title")
    return "\n".join([f"# {harness.title}", "", f"> {banner}", *lines[1:]]).encode(
        "utf-8"
    )


def render_project(root: Path) -> dict[Path, RenderedFile]:
    """Render in memory. Both destination keys and source paths are relative to root."""
    return render_manifest(root, load_manifest(root))


def load_manifest(root: Path, base: Path = CONTROL) -> dict:
    if (root / base).is_symlink():
        raise HarnessError(f"{base}: expected a source directory")
    manifest = base / "harness.yaml"
    source_mode(root, manifest)
    cfg = yaml.safe_load((root / manifest).read_text(encoding="utf-8"))
    if not isinstance(cfg, dict) or cfg.get("version") != 2 or not cfg.get("harnesses"):
        raise HarnessError(
            f"{manifest}: expected a v2 manifest with configured harnesses"
        )
    return cfg


def render_manifest(root: Path, cfg: dict) -> dict[Path, RenderedFile]:
    masters = read_masters(root, CONTROL, cfg)
    return render_sources(cfg, masters)


def read_masters(root, base, cfg):
    if (root / base).is_symlink() or relative_path(
        cfg.get("masters", base.as_posix())
    ) != base:
        raise HarnessError(f"{base}: unsupported masters path")
    main = base / relative_path(cfg["main"])
    for parent in main.parents:
        if (root / parent).is_symlink():
            raise HarnessError(f"{parent}: symlink in source path")
    items = [(main, source_mode(root, main))]
    for kind in KINDS:
        items.extend(sources(root, base / kind))
    return {
        path.relative_to(base): File((root / path).read_bytes(), mode)
        for path, mode in items
    }


def render_sources(cfg, masters: dict[Path, File]) -> dict[Path, RenderedFile]:
    manifest = CONTROL / "harness.yaml"
    literal = cfg.get("literal", [])
    if not isinstance(literal, list):
        raise HarnessError(f"{manifest}: literal must be a list of master paths")
    literal = {relative_path(p) for p in literal}
    harnesses = [Harness(key=key, **values) for key, values in cfg["harnesses"].items()]
    known = {h.key for h in harnesses}
    only = cfg.get("only") or {}
    if set(only) - known:
        raise HarnessError(f"{manifest}: unknown harness in only")
    for globs in only.values():
        if globs is not None and (
            not isinstance(globs, list) or not all(isinstance(g, str) for g in globs)
        ):
            raise HarnessError(f"{manifest}: expected a list of only globs")

    main_path = relative_path(cfg["main"])
    main = CONTROL / main_path
    main_file = masters[main_path]
    banner = " ".join(cfg["banner"].split())
    planned = {}
    for harness in harnesses:
        files = {}
        excluded = [
            g
            for key, globs in only.items()
            if key != harness.key
            for g in (globs or [])
        ]
        for kind in KINDS:
            destination = relative_path(harness.dest(kind))
            for path, file in masters.items():
                if not path.is_relative_to(kind):
                    continue
                if any(fnmatch.fnmatchcase(path.as_posix(), glob) for glob in excluded):
                    continue
                source = CONTROL / path
                data = file.content
                if path.suffix == ".md" and path not in literal:
                    data = render_markdown(
                        data.decode("utf-8"), harness, known, str(source)
                    ).encode()
                target = destination / path.relative_to(kind)
                if target in files:
                    raise HarnessError(f"{target}: duplicate output")
                files[target] = RenderedFile(data, source, file.mode)

        entry = relative_path(harness.entry)
        if entry in files:
            raise HarnessError(f"{entry}: duplicate output")
        content = main_file.content
        if main_path not in literal:
            text = render_markdown(content.decode("utf-8"), harness, known, str(main))
            content = render_entry(
                text, harness, files, banner, cfg["budgets"]["description_chars"], main
            )
        files[entry] = RenderedFile(content, main, main_file.mode)
        for target, output in files.items():
            if target in planned:
                raise HarnessError(f"{target}: duplicate output")
            if target.parts[0] in {CONTROL.name, ".git"}:
                raise HarnessError(f"{target}: reserved output path")
            planned[target] = output

    for target in planned:
        if any(parent in planned for parent in target.parents):
            raise HarnessError(f"{target}: an output file is also its parent directory")
    return planned
