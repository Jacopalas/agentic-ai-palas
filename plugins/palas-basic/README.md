# palas-basic — Herramientas Comunes

Habilidades de IA para tu negocio y proyectos: herramientas básicas comunes que pueden reutilizarse en cualquier contexto.

## Instalación en Claude Code

Añade el catálogo de Palas una vez e instala `palas-basic` desde la terminal:

```sh
claude plugin marketplace add Jacopalas/agentic-ai-palas
claude plugin install palas-basic@palas-plugins-official
claude plugin list
```

Busca `palas-basic@palas-plugins-official` en la lista de instalados. [Instalación en escritorio y desinstalación](../../doc/instalacion.md)

## Instalación en Codex

```sh
codex plugin marketplace add Jacopalas/agentic-ai-palas
codex plugin add palas-basic@palas-plugins-official
codex plugin list --marketplace palas-plugins-official --json
```

En una sesión nueva, escribe en el cuadro de mensaje:

```text
$fixing-markdown docs/
$removing-notebooklm diapositiva.png
```

## Estructura

```text
palas-basic/
├── .claude-plugin/
│   └── plugin.json           # Metadatos del plugin
└── skills/
    ├── fixing-markdown/
    │   ├── SKILL.md          # Validar y corregir formato markdown
    │   ├── .markdownlint-cli2.jsonc
    │   ├── .prettierrc
    │   └── scripts/
    │       └── fix_md_extra.py
    └── removing-notebooklm/
        ├── SKILL.md          # Eliminar watermark de NotebookLM
        └── scripts/
            └── removing-notebooklm.py
```

## Habilidades Disponibles

### `/palas-basic:fixing-markdown` — Validar y Corregir Markdown

Ejecuta markdownlint-cli2 + prettier para auto-corregir formato.

```text
/palas-basic:fixing-markdown <objetivo>
```

**Características:**

- Corrige problemas estructurales (encabezados, listas, bloques de código)
- Formatea visualmente (alineación de tablas, espaciado)
- Excluye automáticamente `.agent/` (Antigravity Kit)

### `/palas-basic:removing-notebooklm` — Eliminar Watermark

Elimina automáticamente la marca de agua de NotebookLM de PDFs e imágenes.

```text
/palas-basic:removing-notebooklm <archivo> [--output <ruta>]
```

**Soporta:**

- PDFs (presentaciones de múltiples páginas)
- Imágenes PNG/JPG (infografías)
- Usa inpainting de OpenCV para reconstruir el fondo

## Requisitos

Para procesar PDFs o imágenes necesitas uv y Python 3.11 o posterior. Para corregir Markdown también necesitas Node.js y pnpm. [Preparar las herramientas](../../doc/dependencias.md)

## Uso

Las habilidades se invocan usando el prefijo `/palas-basic:`:

```text
/palas-basic:fixing-markdown docs/
/palas-basic:removing-notebooklm presentation.pdf
```

## Nota sobre Idiomas

Las instrucciones de las habilidades están en inglés.

- La documentación está en español
- Las frases de activación son bilingües

## Más Información

Para contribuir o reportar problemas, visita el [repositorio principal](https://github.com/Jacopalas/agentic-ai-palas).
