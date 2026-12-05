# Palas — Plugins para Claude Code y Codex

Palas reúne habilidades para la productividad personal y las tareas de negocio, con especial atención a las PYMEs. Cada plugin se instala por separado desde el marketplace de este repositorio.

**[Abrir el manual de instalación](./doc/instalacion.md)**. Elige Claude Code CLI, Codex CLI, Claude Desktop o Codex Desktop. Puedes instalar, comprobar y desinstalar un plugin antes de abrir tu proyecto o ejecutar una habilidad.

## Catálogo

Los cinco plugins se pueden instalar en Claude Code y en Codex.

| Plugin | Uso comprobado en Codex CLI para Windows |
| --- | --- |
| [palas-multi-harness](./plugins/palas-multi-harness/README.md) | Inicializar un proyecto, sincronizar sus archivos de instrucciones y comprobar su estado con `init`, `sync` y `verify`. |
| [palas-basic](./plugins/palas-basic/README.md) | Corregir el formato Markdown y quitar marcas de agua de NotebookLM en PNG y PDF. |
| [palas-git](./plugins/palas-git/README.md) | Crear un commit convencional en español con los cambios preparados y la identidad configurada en Git. |
| [palas-security](./plugins/palas-security/README.md) | Detectar posibles secretos y archivos sensibles como `.env`, e indicar dónde aparecen sin mostrar sus valores. |
| [palas-ejemplo](./plugins/palas-ejemplo/README.md) | Generar una plantilla de habilidad y llamar a la herramienta MCP local `echo` para recuperar el texto enviado. |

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
