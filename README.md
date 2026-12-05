# Palas — Plugins para Claude Code y Codex

Palas reúne habilidades para la productividad personal y las tareas de negocio, con especial atención a las PYMEs. Cada plugin se instala por separado desde el marketplace de este repositorio.

**[Abrir el manual de instalación](./doc/instalacion.md)**. Elige Claude Code CLI, Codex CLI, Claude Desktop o Codex Desktop. Puedes instalar, comprobar y desinstalar un plugin antes de abrir tu proyecto o ejecutar una habilidad.

## Catálogo

| Plugin | Para qué sirve | Dónde instalarlo |
| --- | --- | --- |
| [Multi Harness](./plugins/palas-multi-harness/README.md) | Compartir instrucciones, reglas y habilidades de proyecto | Claude Code y Codex |
| [palas-basic](./plugins/palas-basic/README.md) | Corregir Markdown y quitar marcas de agua de NotebookLM | Claude Code |
| [palas-git](./plugins/palas-git/README.md) | Preparar commits con mensajes convencionales | Claude Code |
| [palas-security](./plugins/palas-security/README.md) | Buscar secretos y patrones de código peligrosos | Claude Code |
| [palas-ejemplo](./plugins/palas-ejemplo/README.md) | Consultar un ejemplo de comando, habilidad y configuración MCP | Claude Code |

![Herramientas comunes de Palas para tus proyectos](./assets/infographic.svg)

## Primer uso

Si quieres compartir un proyecto entre Claude Code y Codex, empieza por la [guía de Multi Harness](./plugins/palas-multi-harness/README.md). Allí puedes elegir entre revisar un proyecto existente e inicializar uno nuevo.

Cada habilidad tiene sus propios [requisitos de ejecución](./doc/dependencias.md). La instalación desde el catálogo se puede comprobar antes de preparar esas herramientas.

<details>
<summary>Opcional: crear un archivo de instrucciones para Claude Code</summary>

Si estás instalando o probando un plugin, puedes saltarte este apartado. Sigue el [manual de instalación](./doc/instalacion.md).

Usa esta plantilla si quieres escribir indicaciones que Claude Code pueda consultar al trabajar en tu proyecto, por ejemplo, qué comando usar para ejecutar las pruebas. En un proyecto nuevo, el script crea `.claude/CLAUDE.md` con un apartado «Notas del proyecto» que puedes editar. Si ya tienes un archivo de instrucciones de Claude Code, lo conserva.

Para crear la plantilla, ejecuta este comando desde la carpeta del proyecto en Bash (Git Bash en Windows):

```bash
curl -fsSL https://raw.githubusercontent.com/Jacopalas/agentic-ai-palas/main/starter/minimal-install.sh | bash
```

</details>

## Contribuir al proyecto

Para proponer una habilidad o preparar un plugin, consulta la [guía de contribución](./doc/contribuir.md).

Estos son los contribuidores actuales:

<!-- readme: contributors -start -->
<table>
 <tbody>
  <tr>
            <td align="center">
                <a href="https://github.com/Jacopalas">
                    <img src="https://github.com/Jacopalas.png" width="70" alt="Jacopalas"/>
                    <br />
                    <sub><b>Jacobo Palacios</b></sub>
                </a>
            </td>
            <td align="center">
                <a href="https://github.com/LuisPalacios">
                    <img src="https://github.com/LuisPalacios.png" width="70" alt="LuisPalacios"/>
                    <br />
                    <sub><b>Luis Palacios</b></sub>
                </a>
            </td>
  </tr>
 </tbody>
</table>
<!-- readme: contributors -end -->

## Referencias

- [Documentación de plugins de Claude Code](https://code.claude.com/docs/en/plugins)
- [Documentación de plugins de Codex](https://developers.openai.com/codex/plugins)
- [Planning with files](https://github.com/OthmanAdi/planning-with-files)

## Licencia

Usamos la licencia [MIT](./LICENSE).
