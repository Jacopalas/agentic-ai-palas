# Herramientas para ejecutar las habilidades

Para instalar un plugin y comprobar que aparece en tu cliente, sigue el [manual de instalación](./instalacion.md). Prepara las herramientas de esta tabla cuando vayas a ejecutar la habilidad.

| Habilidad | Herramientas |
| --- | --- |
| palas-multi-harness | Python 3.11 o posterior y uv |
| palas-basic · quitar marcas de NotebookLM | Python 3.11 o posterior y uv |
| palas-basic · corregir Markdown | Python 3.11 o posterior, uv, Node.js y pnpm |
| palas-ejemplo · usar el eco MCP | uv y Python 3.11 o posterior. El servidor se ejecuta en tu ordenador |
| palas-git · crear commits | Git |
| palas-security · buscar secretos y patrones de riesgo | ripgrep (comando `rg`) y una shell con las utilidades Unix que usa la habilidad, como Git Bash en Windows |

## Python y uv

1. [Instala uv para tu sistema](https://docs.astral.sh/uv/getting-started/installation/).
2. Abre una terminal nueva. Con estos comandos puedes preparar una versión compatible de Python y comprobar que uv la encuentra:

   ```sh
   uv --version
   uv python install 3.11
   uv python find 3.11
   ```

El último comando muestra la ruta del intérprete. Al ejecutar una habilidad, uv puede descargar las dependencias declaradas por su script. La primera descarga requiere conexión.

## Node.js y pnpm

Para la habilidad de formato Markdown, instala [Node.js LTS](https://nodejs.org/en/download) y [pnpm](https://pnpm.io/installation). Comprueba desde una terminal nueva:

```sh
node --version
pnpm --version
```

La habilidad usa `pnpm dlx` para ejecutar las herramientas de formato.

## Git y ripgrep

Para `palas-git`, comprueba `git --version`; para `palas-security`, comprueba `rg --version`. Si falta alguno, consulta la [instalación de Git](https://git-scm.com/downloads) o la [instalación de ripgrep](https://github.com/BurntSushi/ripgrep#installation).

Si acabas de instalar una herramienta y solo la reconoce la terminal, cierra y vuelve a abrir la app de escritorio para que reciba el entorno actualizado.
