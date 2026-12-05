#!/usr/bin/env bash
# Crea instrucciones iniciales para Claude Code y muestra los plugins disponibles.
set -eu

plugin_commands() {
    cat <<'COMMANDS'
En Claude Code, añade el marketplace e instala los plugins que necesites:

```text
/plugin marketplace add Jacopalas/agentic-ai-palas
COMMANDS
    if [[ ${1:-all} == all ]]; then
        cat <<'COMMANDS'
/plugin install palas-basic@palas-plugins-official
/plugin install palas-security@palas-plugins-official
/plugin install palas-git@palas-plugins-official
/plugin install palas-ejemplo@palas-plugins-official
COMMANDS
    fi
    cat <<'COMMANDS'
/plugin install palas-multi-harness@palas-plugins-official
```

En Codex, añade el marketplace desde tu terminal e instala el plugin que necesites:

```sh
codex plugin marketplace add Jacopalas/agentic-ai-palas
COMMANDS
    if [[ ${1:-all} == all ]]; then
        cat <<'COMMANDS'
codex plugin add palas-basic@palas-plugins-official
codex plugin add palas-security@palas-plugins-official
codex plugin add palas-git@palas-plugins-official
codex plugin add palas-ejemplo@palas-plugins-official
COMMANDS
    fi
    cat <<'COMMANDS'
codex plugin add palas-multi-harness@palas-plugins-official
```
COMMANDS
}

case "$#" in
    0) ;;
    1)
        if [[ $1 == --multi-harness ]]; then
            plugin_commands multi
            echo 'En una sesión nueva, invoca /palas-multi-harness:palas-multi-harness en Claude Code o $palas-multi-harness en Codex.'
            echo 'Pídele que inicialice el proyecto o revise la adopción de sus instrucciones.'
            exit 0
        fi
        echo 'Uso: minimal-install.sh [--multi-harness]' >&2
        exit 2
        ;;
    *) echo 'Uso: minimal-install.sh [--multi-harness]' >&2; exit 2 ;;
esac

# Respeta las instrucciones existentes y las salidas gestionadas por Multi Harness.
if [[ -L .claude || -e .claude/CLAUDE.md || -L .claude/CLAUDE.md || -e CLAUDE.md || -L CLAUDE.md || -e .multi-harness || -L .multi-harness ]]; then
    echo 'Este proyecto ya tiene configuración. Se conserva tal cual.'
else
    mkdir -p .claude
    (
        set -o noclobber
        {
            printf '# Instrucciones del proyecto\n\n## Plugins de Palas\n\n'
            plugin_commands
            cat <<'SKILLS'

### Habilidades

- `/palas-git:commit` prepara commits.
- `/palas-basic:fixing-markdown` revisa el formato de Markdown.
- `/palas-basic:removing-notebooklm` elimina marcas de agua.
- `/palas-security:security-scan` busca secretos expuestos y vulnerabilidades.
- `/palas-multi-harness:palas-multi-harness` en Claude Code y `$palas-multi-harness` en Codex gestionan las instrucciones compartidas.

## Notas del proyecto

<!-- Añade aquí tus instrucciones. -->
SKILLS
        } > .claude/CLAUDE.md
    )
    echo 'Se ha creado .claude/CLAUDE.md.'
fi

plugin_commands
