# palas-multi-harness

Comparte instrucciones, reglas y habilidades de un proyecto entre Claude Code y Codex. Instala `palas-multi-harness` en cada cliente desde el que quieras gestionar el proyecto.

**[Instalar, comprobar o desinstalar palas-multi-harness](../../doc/instalacion.md)**. El manual incluye las dos CLI y las dos apps de escritorio. Para comprobar únicamente la instalación, basta con verlo en la lista de plugins instalados.

## Primer uso

Para ejecutar la habilidad, prepara [uv y Python 3.11 o posterior](../../doc/dependencias.md#python-y-uv). Abre una **sesión local nueva** en la carpeta raíz del proyecto. Usa la invocación que corresponde a tu cliente:

| Cliente | Cómo invocar la habilidad |
| --- | --- |
| Claude Code, en terminal o en la pestaña Code de Desktop | `/palas-multi-harness:palas-multi-harness` |
| Codex, en terminal o en el entorno local de escritorio | `$palas-multi-harness` |

Escribe la invocación en el cuadro de mensaje del cliente y añade la petición a continuación. Elige el caso que describe tu proyecto:

- **Proyecto con instrucciones existentes**, incluidos proyectos que ya tienen `ai/harness.yaml`: «Ejecuta solo `adopt --dry-run` en este proyecto. Muéstrame qué importarías y cualquier conflicto. Detente antes de aplicar cambios». La vista previa deja los archivos del proyecto intactos.
- **Proyecto nuevo**: «Inicializa este proyecto con `init` y muéstrame el `diff`». Esto crea la carpeta de gestión `.multi-harness/`. Cuando hayas revisado la propuesta, pide `sync` y después `verify`.
- **Proyecto que ya tiene `.multi-harness/`**: «Muéstrame el `status` y el `diff`». Así puedes ver qué está gestionado y si hay cambios pendientes.

Si la vista previa de adopción muestra conflictos, revisa las rutas indicadas antes de aplicar la adopción. Desinstalar el plugin conserva los archivos de proyecto que ya se hayan desplegado.
