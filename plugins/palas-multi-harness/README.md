# Multi Harness

Usa las mismas instrucciones, reglas y habilidades de proyecto en Claude Code y Codex. El plugin y su habilidad de gestión se llaman `palas-multi-harness`.

## Claude Code

```sh
claude plugin marketplace add Jacopalas/agentic-ai-palas
claude plugin install palas-multi-harness@palas-plugins-official
```

En una sesión nueva del proyecto, invoca `/palas-multi-harness:palas-multi-harness`.

## Codex

```sh
codex plugin marketplace add Jacopalas/agentic-ai-palas
codex plugin add palas-multi-harness@palas-plugins-official
```

En una sesión nueva del proyecto, invoca `$palas-multi-harness`.

## Primer uso

Necesitas Python 3.11 o posterior y uv. En un proyecto nuevo, pide a la habilidad que inicialice y sincronice las instrucciones. Si el proyecto ya tiene instrucciones, pídele primero una vista previa de la adopción. Puedes revisar las diferencias antes de sincronizar.
