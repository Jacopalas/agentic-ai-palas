"""Validate the rendered tree as it would exist after applying the plan."""

import re
from pathlib import Path

from .engine import RenderedFile
from .markdown import FENCE_RE


def check_outputs(
    root: Path, cfg: dict, outputs: dict[Path, RenderedFile], retired: set[Path]
):
    errors, warnings = [], []
    for harness in cfg["harnesses"].values():
        entry = Path(harness["entry"])
        size = len(outputs[entry].content)
        for key, messages in (("max_bytes", errors), ("warn_bytes", warnings)):
            limit = harness[key]
            if limit is not None and size > limit:
                messages.append(f"{entry}: {size} bytes exceeds {key} {limit}")
                break

    planned = {root / path for path in outputs}
    directories = {parent for path in planned for parent in path.parents}
    for path, output in outputs.items():
        if path.suffix != ".md":
            continue
        text = output.content.decode("utf-8")
        if path.name == "SKILL.md" and text.count("\n") > cfg["budgets"]["skill_lines"]:
            warnings.append(f"{path}: exceeds skill_lines budget")
        fenced = False
        for line in text.splitlines():
            if FENCE_RE.match(line):
                fenced = not fenced
                continue
            if fenced:
                continue
            for link in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"`[^`]*`", "", line)):
                if link.startswith("#") or re.match(
                    r"[a-z][a-z0-9+.-]*:", link, re.IGNORECASE
                ):
                    continue
                target = (root / path.parent / link.split("#", 1)[0]).resolve()
                if (
                    not target.is_relative_to(root)
                    or target.relative_to(root) in retired
                    or not (
                        target in planned or target in directories or target.exists()
                    )
                ):
                    errors.append(f"{path}: unresolved project link {link}")
    return errors, warnings
