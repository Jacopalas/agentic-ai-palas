---
name: palas-multi-harness
description: Manage Multi Harness project masters and native outputs. Use for "manage or sync Multi Harness", "adopta el proyecto" or "sincroniza los harnesses".
---

# Manage Multi Harness

Use the engine bundled with this installed skill. From the directory containing **this SKILL.md**, go up two directories to the plugin root. The file named `multi-harness` there is the Python entry point. Resolve its **absolute** path before running any commands. The project root is the user's working project. Keep the two paths distinct.

Run `uv run --script "<absolute path to bundled multi-harness>" <command> --root "<absolute project path>"`. Quote both paths. If uv is unavailable, run the same entry point with a provisioned Python interpreter that has the declared dependencies. Use the interpreter selected by `MULTI_HARNESS_PYTHON` when configured. On Windows, use an available shell and quote paths using its syntax.

- Use `status` for inspection. Use `init` only for an explicitly requested new setup. Opening a frozen project must leave it frozen.
- For adoption or an upgrade, show the plan with `adopt --dry-run` or `upgrade --dry-run` first. Apply the requested operation if the plan is conflict-free.
- In managed projects, create project skills under `.multi-harness/skills/` with their scripts and resources. Use `diff`, then `sync` and `verify` to deploy authorized changes. Surface any conflict with the specific path. Preserve unrelated files.
