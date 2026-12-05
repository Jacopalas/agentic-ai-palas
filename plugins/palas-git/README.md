# palas-git — Herramientas de Control de Versiones

Habilidades de IA para tu negocio y proyectos que te ayudan a trabajar con git.

## Instalación en Claude Code

Añade el catálogo de Palas una vez e instala `palas-git` desde la terminal:

```sh
claude plugin marketplace add Jacopalas/agentic-ai-palas
claude plugin install palas-git@palas-plugins-official
claude plugin list
```

Busca `palas-git@palas-plugins-official` en la lista de instalados. [Instalación en escritorio y desinstalación](../../doc/instalacion.md)

## Instalación en Codex

```sh
codex plugin marketplace add Jacopalas/agentic-ai-palas
codex plugin add palas-git@palas-plugins-official
codex plugin list --marketplace palas-plugins-official --json
```

En una sesión nueva, escribe en el cuadro de mensaje:

```text
$commit Prepara un commit para los cambios seleccionados.
```

## Estructura

```
palas-git/
├── .claude-plugin/
│   └── plugin.json           # Metadatos del plugin
└── skills/
    └── commit/
        └── SKILL.md          # Commits bien estructurados
```

## Habilidades Disponibles

### `/palas-git:commit` — Commits Consistentes

Crea commits de git con mensajes bien estructurados siguiendo Conventional Commits.

```text
/palas-git:commit [mensaje]
```

**Características:**

- Mensajes en español por defecto
- Formato Conventional Commits (feat, fix, docs, etc.)
- Analiza cambios automáticamente si no se proporciona mensaje
- Nunca hace push automático

**Tipos de commit:**

| Tipo | Descripción |
|------|-------------|
| `feat` | Nueva funcionalidad |
| `fix` | Corrección de bug |
| `docs` | Solo documentación |
| `style` | Formato, sin cambio de código |
| `refactor` | Reestructuración sin cambio de comportamiento |
| `perf` | Mejora de rendimiento |
| `test` | Añadir o corregir tests |
| `chore` | Build, config, dependencias |
| `ci` | Cambios de CI/CD |

## Requisitos

- **git** — Sistema de control de versiones

## Uso

```text
/palas-git:commit
-> Analiza cambios staged y crea un commit convencional

/palas-git:commit add user authentication
-> Crea: feat(auth): añade autenticación de usuario

/palas-git:commit fix login redirect bug
-> Crea: fix(auth): corrige bug de redirección en login
```

## Reglas de Seguridad

1. **Añade archivos concretos** — revisa qué cambios entrarán en el commit
2. **Revisa los archivos sensibles** — comprueba el contenido preparado antes de confirmar el commit
3. **Nunca hace push automático** — solo commit, el usuario hace push
4. **Nunca salta hooks** — deja que pre-commit hooks se ejecuten

## Más Información

Para contribuir o reportar problemas, visita el [repositorio principal](https://github.com/Jacopalas/agentic-ai-palas).
