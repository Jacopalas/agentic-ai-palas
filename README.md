# Palas — Plugins para Claude Code y Codex

Palas reúne habilidades para la productividad personal y las tareas de negocio, con especial atención a las PYMEs. Cada plugin se instala por separado desde el marketplace de este repositorio.

**[Abrir el manual de instalación](./doc/instalacion.md)**. Elige Claude Code CLI, Codex CLI, Claude Desktop o Codex Desktop. Puedes instalar, comprobar y desinstalar un plugin antes de abrir tu proyecto o ejecutar una habilidad.

## Catálogo

| Plugin | Para qué sirve | Dónde instalarlo |
| --- | --- | --- |
| [palas-multi-harness](./plugins/palas-multi-harness/README.md) | Compartir instrucciones, reglas y habilidades de proyecto | Claude Code y Codex |
| [palas-basic](./plugins/palas-basic/README.md) | Corregir Markdown y quitar marcas de agua de NotebookLM | Claude Code y Codex |
| [palas-git](./plugins/palas-git/README.md) | Preparar commits con mensajes convencionales | Claude Code y Codex |
| [palas-security](./plugins/palas-security/README.md) | Buscar secretos y patrones de código peligrosos | Claude Code y Codex |
| [palas-ejemplo](./plugins/palas-ejemplo/README.md) | Probar una habilidad y una herramienta MCP local de eco | Claude Code y Codex |

![Herramientas comunes de Palas para tus proyectos](./assets/infographic.svg)

## Usar un plugin

Abre la ficha del plugin que hayas instalado en el [catálogo](#catálogo). Cada ficha explica cómo invocar sus habilidades y qué herramientas necesitas para ejecutarlas. [Requisitos por habilidad](./doc/dependencias.md)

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
