# Instalar plugins de Palas

Elige un plugin del [catálogo de Palas](../README.md#catálogo) y el cliente donde vas a usarlo. Los cinco plugins están disponibles en Claude Code y Codex. Los ejemplos usan `palas-multi-harness`; para otro plugin, sustituye ese nombre por el que figura en el catálogo. Para probar únicamente la instalación puedes trabajar en una carpeta vacía y terminar al comprobar el plugin en la lista de instalados.

| Desde dónde quieres instalar | Ir a |
| --- | --- |
| Terminal, con el comando `claude` | [Claude Code CLI](#claude-code-cli) |
| Terminal, con el comando `codex` | [Codex CLI](#codex-cli) |
| Pestaña Code de la app Claude | [Claude Desktop](#claude-desktop) |
| Entorno local de Codex en la app de escritorio | [Codex Desktop](#codex-desktop) |

El **origen** que se añade es `Jacopalas/agentic-ai-palas`. Una vez añadido, el **catálogo** se identifica como `palas-plugins-official` y puede mostrarse como **Palas**. Basta con registrar el catálogo una vez en cada entorno. La instalación descarga el plugin; puedes decidir cuándo usarlo en un proyecto.

Para añadir el catálogo desde GitHub necesitas conexión a Internet. Si el cliente indica que falta Git, instala [Git](https://git-scm.com/downloads) y vuelve a abrirlo.

## Claude Code CLI

1. Abre una terminal y ejecuta `claude --version`. Si el comando no existe, instala [Claude Code](https://code.claude.com/docs/en/quickstart) y abre una terminal nueva. Los comandos de este apartado se escriben directamente en la terminal.
2. Añade el catálogo si aún no figura en `claude plugin marketplace list`.

   ```sh
   claude plugin marketplace add Jacopalas/agentic-ai-palas
   ```

3. Este ejemplo instala `palas-multi-harness` para tu usuario y muestra la lista de plugins instalados.

   ```sh
   claude plugin install palas-multi-harness@palas-plugins-official
   claude plugin list
   ```

   Busca `palas-multi-harness@palas-plugins-official` con ámbito `user` y estado `enabled`. Si has elegido otro plugin, usa su nombre antes de `@` tanto al instalarlo como al desinstalarlo.
4. Si quieres desinstalarlo, ejecuta:

   ```sh
   claude plugin uninstall palas-multi-harness@palas-plugins-official
   claude plugin list
   ```

   Su entrada debe desaparecer de los instalados. El catálogo queda disponible para volver a instalarlo.

## Codex CLI

1. En la terminal, ejecuta `codex --version` y `codex plugin --help`. Si falta la CLI o tu versión no reconoce `plugin`, consulta la [instalación de Codex CLI](https://developers.openai.com/codex/cli).
2. Añade el catálogo si aún no figura en `codex plugin marketplace list`.

   ```sh
   codex plugin marketplace add Jacopalas/agentic-ai-palas
   ```

3. Instala el plugin y comprueba su estado.

   ```sh
   codex plugin add palas-multi-harness@palas-plugins-official
   codex plugin list --marketplace palas-plugins-official --json
   ```

   Busca el nombre del plugin que hayas elegido en la lista `installed`. Los campos `installed` y `enabled` deben valer `true`. Si solo querías comprobar la instalación, puedes pasar directamente al paso 4. Para usarlo, consulta [Usar los plugins en Codex CLI para Windows](#usar-los-plugins-en-codex-cli-para-windows).
4. Si quieres desinstalarlo, ejecuta:

   ```sh
   codex plugin remove palas-multi-harness@palas-plugins-official
   codex plugin list --marketplace palas-plugins-official --json
   ```

   El plugin debe desaparecer de `installed`. Si era el único instalado, verás `"installed": []`.

### Usar los plugins en Codex CLI para Windows

En Windows se usan los mismos comandos de instalación del apartado anterior. Para ejecutar una habilidad, prepara sus [dependencias](./dependencias.md), abre una terminal local en la carpeta del proyecto e inicia una sesión nueva con `codex`. Escribe la petición en el chat de Codex.

| Plugin instalado | Qué puedes pedir en Codex |
| --- | --- |
| `palas-multi-harness` | En un proyecto nuevo, escribe `$palas-multi-harness Inicializa este proyecto y muéstrame el diff`. Cuando hayas revisado los cambios, pide `sync` y después `verify`. |
| `palas-basic` | Para Markdown, escribe `$fixing-markdown Corrige el formato de README.md`. Para una imagen PNG o un PDF, escribe `$removing-notebooklm Quita la marca de agua de diapositivas.pdf`. Sustituye el nombre por el de tu archivo. |
| `palas-git` | Prepara los archivos con `git add` y escribe `$commit Crea un commit en español con los cambios preparados`. |
| `palas-security` | Escribe `$security-scan Revisa este proyecto e indica los archivos y líneas con posibles secretos sin mostrar sus valores`. |
| `palas-ejemplo` | Escribe `$example-skill Muestra una plantilla mínima de habilidad`. Para usar el MCP, escribe `$example-skill Usa echo con el texto Hola`. Si Codex pide permiso para llamar a `echo`, autoriza la llamada. La herramienta debe devolver `Hola`. |

## Claude Desktop

1. Abre la pestaña **Code** de Claude Desktop y elige una sesión **local**. Junto al cuadro de mensaje, pulsa **+** y elige **Add plugins**, o **Plugins → Browse plugins / Manage plugins**, según tu versión.
2. Si Palas todavía no aparece, abre la gestión de **Marketplaces** y añade `Jacopalas/agentic-ai-palas`. Si ves **Add → Add marketplace** y el formulario pide una URL, introduce `https://github.com/Jacopalas/agentic-ai-palas` y confirma.
3. En el catálogo de Palas, busca el plugin elegido (por ejemplo, `palas-multi-harness`), abre su ficha y pulsa **Install**. Elige **Install for you** si aparece el selector de ámbito. Abre **Manage plugins** y comprueba que figura instalado y habilitado.
4. Para retirarlo, selecciona el plugin instalado, pulsa **Uninstall** y confirma. Vuelve al catálogo: la ficha debe volver a ofrecer **Install**.

La [captura del gestor de plugins](../assets/install-screenshot.png) muestra cómo añadir Palas en una interfaz con la pestaña **Marketplaces**. La interfaz varía según la versión y las políticas de la cuenta. Las instalaciones de cuenta en Chat o Cowork pueden tener otro alcance. [Claude Code en Desktop](https://code.claude.com/docs/en/desktop#install-plugins) · [Ámbitos de instalación](./ámbitos.md)

## Codex Desktop

1. Abre el entorno **local** de Codex en la app y entra en **Plugins**. Busca el catálogo **Palas**.
2. Si falta, abre **Add → Add a marketplace**. En **Source**, escribe `Jacopalas/agentic-ai-palas`, deja los campos opcionales **Git ref** y **Sparse paths** vacíos y pulsa **Add marketplace**. Si tu versión no ofrece esa opción, puedes registrar el catálogo con el paso 2 de [Codex CLI](#codex-cli) y volver a abrir **Plugins**.
3. En **Palas**, abre el plugin elegido y pulsa **Install**. La ficha de `palas-multi-harness` se muestra como **Multi Harness**. Busca el plugin entre los instalados y abre su ficha. Verlo en los resultados de búsqueda solo confirma que está disponible.
4. Para retirarlo, abre las acciones del plugin instalado y selecciona **Uninstall**. Comprueba que vuelve a ofrecer **Install**. La opción **Disable** conserva la instalación y desactiva el plugin.

[Directorio de plugins de Codex](https://developers.openai.com/codex/plugins) · [Catálogos locales y de repositorio](https://developers.openai.com/codex/plugins/build)

## Comprobar si Desktop y la CLI comparten la instalación

Instala el plugin desde la app de escritorio y déjalo instalado. Abre una terminal nueva con el mismo usuario y consulta la CLI correspondiente:

| Instalado desde | Comprobación en la terminal |
| --- | --- |
| Claude Desktop, sesión local de Code | `claude plugin list` |
| Codex Desktop, entorno local | `codex plugin list --marketplace palas-plugins-official --json` |

Si aparece como instalado, ambas interfaces reconocen la instalación. Si solo aparece en Desktop, comprueba el usuario, el ámbito elegido y si la terminal usa un perfil personalizado (`CLAUDE_CONFIG_DIR` o `CODEX_HOME`). Para averiguar qué comparten, haz esta comprobación antes de instalarlo también desde la terminal.

## Si el catálogo está registrado pero falta el plugin

Comprueba en la lista de marketplaces que Palas procede de `Jacopalas/agentic-ai-palas`. Actualiza **solo el catálogo del cliente que estás usando** y vuelve a abrir la lista de plugins:

- Claude Code: `claude plugin marketplace update palas-plugins-official`
- Codex: `codex plugin marketplace upgrade palas-plugins-official`

Si la lista ya muestra el plugin instalado, puedes terminar aquí. Para ejecutarlo por primera vez, abre una sesión nueva en la carpeta de tu proyecto y sigue las instrucciones de su ficha en el [catálogo](../README.md#catálogo).
