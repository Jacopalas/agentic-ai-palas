"""Build the local marketplace zip used by both plugin installers."""

import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

PLUGIN = Path(__file__).resolve().parents[1]
REPO = PLUGIN.parents[1]


def build(destination):
    entries = {}
    versions = set()
    for catalog, manifest in (
        (".agents/plugins/marketplace.json", ".codex-plugin/plugin.json"),
        (".claude-plugin/marketplace.json", ".claude-plugin/plugin.json"),
    ):
        data = json.loads((REPO / catalog).read_bytes())
        (plugin,) = [p for p in data["plugins"] if p["name"] == PLUGIN.name]
        data["plugins"] = [plugin]
        entries[catalog] = (
            json.dumps(data, ensure_ascii=False, indent=2).encode() + b"\n",
            0o644,
        )
        versions.add(json.loads((PLUGIN / manifest).read_bytes())["version"])
        if "version" in plugin:
            versions.add(plugin["version"])
    (version,) = versions
    paths = [
        PLUGIN / "multi-harness",
        PLUGIN / "README.md",
        PLUGIN / ".claude-plugin/plugin.json",
        PLUGIN / ".codex-plugin/plugin.json",
        *(PLUGIN / "multi_harness").glob("*.py"),
        *(PLUGIN / "templates").glob("*"),
        *(PLUGIN / "skills").rglob("*"),
    ]
    for path in paths:
        if path.is_file() and "__pycache__" not in path.parts:
            entries[path.relative_to(REPO).as_posix()] = (
                path.read_bytes(),
                0o755 if path == PLUGIN / "multi-harness" else 0o644,
            )
    entries["LICENSE"] = ((REPO / "LICENSE").read_bytes(), 0o644)
    destination.mkdir(parents=True, exist_ok=True)
    artifact = destination / f"{PLUGIN.name}-{version}.zip"
    with ZipFile(artifact, "w") as archive:
        for name, (content, mode) in sorted(entries.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = (0o100000 | mode) << 16
            archive.writestr(info, content, compress_type=ZIP_DEFLATED)
    return artifact


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=REPO / "dist")
    print(build(parser.parse_args().out))
