# palas-ejemplo — Plugin de Ejemplo

Un plugin completo de ejemplo que demuestra las opciones de extensión de Claude Code.

## Instalación en Claude Code

Añade el catálogo de Palas una vez e instala `palas-ejemplo` desde la terminal:

```sh
claude plugin marketplace add Jacopalas/agentic-ai-palas
claude plugin install palas-ejemplo@palas-plugins-official
claude plugin list
```

Busca `palas-ejemplo@palas-plugins-official` en la lista de instalados. [Instalación en escritorio y desinstalación](../../doc/instalacion.md)

## Estructura

```
palas-ejemplo/
├── .claude-plugin/
│   └── plugin.json        # Metadatos del plugin
├── .mcp.json              # Configuración del servidor MCP
├── commands/
│   └── example-command.md # Definición del comando slash
└── skills/
    └── example-skill/
        └── SKILL.md       # Definición de la habilidad
```

## Opciones de Extensión

### Comandos (`commands/`)

Los comandos slash son invocados por el usuario mediante `/nombre-comando`. Se definen como archivos markdown con frontmatter:

```yaml
---
description: Descripción corta para /help
argument-hint: <arg1> [arg-opcional]
allowed-tools: [Read, Glob, Grep]
---
```

**Campos del frontmatter:**

| Campo | Descripción |
|-------|-------------|
| `description` | Descripción mostrada en /help |
| `argument-hint` | Pistas sobre los argumentos del comando |
| `allowed-tools` | Herramientas pre-aprobadas (reduce prompts de permisos) |
| `model` | Sobrescribir el modelo (ej. "haiku", "sonnet", "opus") |

### Habilidades (`skills/`)

Las habilidades son capacidades invocadas por el modelo. Crea un `SKILL.md` en un subdirectorio:

```yaml
---
name: nombre-habilidad
description: Condiciones de activación para esta habilidad
version: 1.0.0
---
```

**Diferencias clave:**

| Tipo | Invocación | Uso |
|------|------------|-----|
| Comando | Usuario escribe `/comando` | Acciones explícitas solicitadas |
| Habilidad | Claude la reconoce o el usuario la invoca | Guía contextual incorporada |

### Servidores MCP (`.mcp.json`)

Configura integración con herramientas externas mediante Model Context Protocol:

```json
{
  "nombre-servidor": {
    "type": "http",
    "url": "https://mcp.example.com/api"
  }
}
```

**Tipos de conexión:**

| Tipo | Descripción |
|------|-------------|
| `http` | Servidor HTTP/HTTPS |
| `stdio` | Proceso local via stdin/stdout |
| `sse` | Server-Sent Events |
| `ws` | WebSocket |

## Uso

- `/palas-ejemplo:example-command <argumento>` — Ejecuta el comando slash de ejemplo
- La habilidad de ejemplo se activa según el contexto de la tarea
- El archivo MCP muestra una URL de ejemplo. Para usarlo, configura un servidor real.

## Crear Tu Propio Plugin

1. Copia esta estructura de directorios
2. Modifica `plugin.json` con tu nombre y descripción
3. Añade tus comandos en `commands/`
4. Añade tus habilidades en `skills/`
5. Configura servidores MCP si necesitas integración externa

## Más Información

Para más detalles sobre desarrollo de plugins de Claude Code, consulta la [documentación oficial](https://code.claude.com/docs/en/plugins).
