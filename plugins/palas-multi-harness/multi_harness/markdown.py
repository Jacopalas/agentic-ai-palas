"""Markdown transformations shared by all configured harnesses."""

from __future__ import annotations

import re
from dataclasses import dataclass

import yaml

BLOCK_RE = re.compile(r"^<!-- harness:([a-z]+) -->$")
BLOCK_END = "<!-- /harness -->"
TOKEN_RE = re.compile(
    r"\{\{(!*)([A-Z_]+)\}\}"
)  # each leading ! escapes one level: {{!NAME}} -> {{NAME}}
FENCE_RE = re.compile(r"^\s*(```|~~~)")


class HarnessError(ValueError):
    """The sources cannot be rendered into a valid output plan."""


@dataclass(frozen=True)
class Harness:
    """One AI tool's native layout, from the project manifest."""

    key: str
    name: str
    entry: str
    title: str
    rules: str
    context: str
    skills: str
    invoke: str
    max_bytes: int | None
    warn_bytes: int | None

    def tokens(self) -> dict[str, str]:
        return {
            "HARNESS": self.name,
            "ENTRY": self.entry,
            "RULES": self.rules,
            "CONTEXT": self.context,
            "SKILLS": self.skills,
            "INVOKE": self.invoke,
        }

    def dest(self, kind: str) -> str:
        return {"rules": self.rules, "context": self.context, "skills": self.skills}[
            kind
        ]


def split_frontmatter(text: str) -> tuple[str, dict, str]:
    """Returns (raw frontmatter block incl. fences, parsed mapping, body)."""
    if not text.startswith("---"):
        return "", {}, text
    match = re.match(r"---\r?\n(.*?)\r?\n---\r?\n?", text, re.DOTALL)
    if not match:
        return "", {}, text
    data = yaml.safe_load(match.group(1)) or {}
    if not isinstance(data, dict):
        raise HarnessError("frontmatter is not a mapping")
    return match.group(0), data, text[match.end() :]


def select_blocks(text: str, harness: str, known: set[str], where: str) -> str:
    """Keeps shared lines and this harness's blocks; drops the other harnesses' blocks."""
    out, active, fenced = [], None, False
    for n, line in enumerate(text.split("\n"), 1):
        stripped = line.strip()
        if FENCE_RE.match(line):
            fenced = not fenced
        start = None if fenced else BLOCK_RE.match(stripped)
        if start:
            if active is not None:
                raise HarnessError(f"{where}:{n}: harness block opened inside another")
            if start.group(1) not in known:
                raise HarnessError(f"{where}:{n}: unknown harness {start.group(1)!r}")
            active = start.group(1)
            continue
        if not fenced and stripped == BLOCK_END:
            if active is None:
                raise HarnessError(f"{where}:{n}: {BLOCK_END} without an opening block")
            active = None
            continue
        if active is None or active == harness:
            out.append(line)
    if active is not None:
        raise HarnessError(f"{where}: harness block {active!r} is never closed")
    return collapse_blank_lines("\n".join(out))


def collapse_blank_lines(text: str) -> str:
    """A dropped block must not leave two blank lines behind (MD012)."""
    out, fenced = [], False
    for line in text.split("\n"):
        if FENCE_RE.match(line):
            fenced = not fenced
        if not fenced and line.strip() == "" and out and out[-1].strip() == "":
            continue
        out.append(line)
    return "\n".join(out)


def expand_tokens(text: str, harness: Harness, where: str) -> str:
    tokens = harness.tokens()

    def sub(m: re.Match) -> str:
        escaped, name = m.groups()
        if escaped:
            return "{{" + escaped[1:] + name + "}}"
        if name not in tokens:
            raise HarnessError(f"{where}: unknown token {{{{{name}}}}}")
        return tokens[name]

    return TOKEN_RE.sub(sub, text)


def render_frontmatter(raw: str, data: dict, harness: Harness, known: set[str]) -> str:
    """Merges the harness's own frontmatter keys; untouched bytes when there are none."""
    if not any(k in data for k in known):
        return raw
    merged = {k: v for k, v in data.items() if k not in known}
    own = data.get(harness.key) or {}
    if not isinstance(own, dict):
        raise HarnessError(f"frontmatter key {harness.key!r} must be a mapping")
    merged.update(own)
    dumped = yaml.safe_dump(merged, sort_keys=False, allow_unicode=True, width=10_000)
    return f"---\n{dumped}---\n"


def render_markdown(text: str, harness: Harness, known: set[str], where: str) -> str:
    raw, data, body = split_frontmatter(text)
    head = render_frontmatter(raw, data, harness, known)
    body = select_blocks(body, harness.key, known, where)
    return expand_tokens(head + body, harness, where)


def first_sentence(text: str) -> str:
    text = " ".join(text.split())
    match = re.match(r"(.+?[.!?])(\s|$)", text)
    return match.group(1) if match else text


def table(header: tuple[str, str], rows: list[tuple[str, str]]) -> str:
    """A compact Markdown table: padding would spend the Codex size budget."""
    rows = [tuple(c.replace("|", "\\|") for c in row) for row in rows]
    return "\n".join(f"| {a} | {b} |" for a, b in [header, ("---", "---"), *rows])
