# Ámbitos de instalación en Claude Code

Para probar un plugin en terminal y en la pestaña Code de Claude Desktop con tu usuario, elige **Install for you**. Es el ámbito predeterminado de `claude plugin install`.

| Opción | Ámbito CLI | Configuración |
| --- | --- | --- |
| Install for you | `user` | Preferencia de usuario para tus proyectos, en `~/.claude/settings.json`. |
| Install for this project | `project` | Preferencia del proyecto en `.claude/settings.json`. Puede compartirse por Git y requerir que cada colaborador acepte la instalación. |
| Install locally | `local` | Preferencia personal para ese proyecto, en `.claude/settings.local.json`. |

`claude plugin list` muestra el ámbito y estado de cada instalación. Para retirar una instalación de proyecto o local, abre la terminal en ese proyecto e indica el mismo ámbito con `--scope project` o `--scope local`.

[Volver al manual de instalación](./instalacion.md#claude-code-cli) · [Referencia de configuración de Claude Code](https://code.claude.com/docs/en/settings)
