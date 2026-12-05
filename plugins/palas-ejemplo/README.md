# palas-ejemplo — Habilidad y herramienta MCP de ejemplo

El plugin incluye una habilidad que explica cómo escribir un `SKILL.md` y una herramienta local, `echo`, que devuelve el texto que recibe. Puedes probar ambas en Claude Code y Codex.

## Instalación en Claude Code

```sh
claude plugin marketplace add Jacopalas/agentic-ai-palas
claude plugin install palas-ejemplo@palas-plugins-official
claude plugin list
```

## Instalación en Codex

```sh
codex plugin marketplace add Jacopalas/agentic-ai-palas
codex plugin add palas-ejemplo@palas-plugins-official
codex plugin list --marketplace palas-plugins-official --json
```

Añade el catálogo una sola vez. Busca `palas-ejemplo@palas-plugins-official` entre los plugins instalados. [Instalación en escritorio y desinstalación](../../doc/instalacion.md)

## Primer uso

Prepara [uv y Python 3.11 o posterior](../../doc/dependencias.md#python-y-uv) para usar el servidor MCP. En la primera ejecución uv descarga el SDK. Abre una sesión nueva y escribe el mensaje de tu cliente:

| Objetivo | Claude Code | Codex |
| --- | --- | --- |
| Ver una plantilla de habilidad | `/palas-ejemplo:example-skill Muestra un SKILL.md de ejemplo.` | `$example-skill Muestra un SKILL.md de ejemplo.` |
| Probar el eco local | `/palas-ejemplo:example-skill Usa el eco MCP con el texto Hola Palas.` | `$example-skill Usa el eco MCP con el texto Hola Palas.` |

En el segundo caso, acepta la llamada a `echo` si el cliente pide permiso. La actividad de la sesión debe mostrar la llamada y su resultado, `Hola Palas`. Si la herramienta no aparece, comprueba que la app puede ejecutar `uv` y abre una sesión nueva.

Claude Code ofrece además el comando `/palas-ejemplo:example-command` para recibir una petición con argumentos. En Codex, escribe la misma petición después de `$example-skill`.

## Archivos del ejemplo

- [Habilidad compartida](skills/example-skill/SKILL.md)
- [Comando de Claude Code](commands/example-command.md)
- [Servidor de eco](scripts/echo_server.py)
- [Configuración MCP de Claude Code](.mcp.json) y [de Codex](.codex-plugin/mcp.json)
