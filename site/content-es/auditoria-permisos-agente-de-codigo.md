---
title: Auditoría de permisos de un agente de programación en 10 minutos
slug: auditoria-permisos-agente-de-codigo
source: ai-coding-agent-permissions-audit
date: 2026-12-03
updated: 2026-12-03
related: dangerously-skip-permissions-safe,stop-ai-agent-reading-env-secrets,mcp-server-security-checklist
description: Una auditoría breve de los permisos de Claude Code, los ajustes de sandbox de Codex y los archivos de ignorado de Cursor, con documentación oficial para contrastar.
---

Cuando ya has mapeado lo que puede alcanzar tu agente de programación, dedica diez minutos a los ajustes que se supone que lo frenan. Esta auditoría es un repaso de Claude Code, Codex y Cursor, con comprobaciones que puedes hacer en tu máquina y confirmar en la documentación oficial.

Los nombres de los ajustes se contrastaron el 3 de diciembre de 2026. Las herramientas cambian deprisa. Si una clave no coincide con tu versión, fíate más de la documentación del fabricante que de esta página.

Necesitarás la carpeta desde la que arrancas el agente y los archivos de ajustes de cada herramienta que uses de verdad. Salta las que no tengas. Para el inventario que lista cuentas y nombres de variables de entorno, usa el [inventario de 15 minutos](/articles/what-can-your-coding-agent-read.html) (en inglés).

## 1. Confirma dónde viven los ajustes

- Ajustes de proyecto de Claude Code: `.claude/settings.json`. Ajustes de usuario: `~/.claude/settings.json`. Anulaciones locales: `.claude/settings.local.json` ([archivos de ajustes y precedencia](https://code.claude.com/docs/es/settings)).
- Configuración de usuario de Codex: `~/.codex/config.toml`. Anulaciones del proyecto: `.codex/config.toml`, que solo se carga cuando el proyecto es de confianza ([conceptos básicos de configuración](https://developers.openai.com/codex/config-basic)).
- Archivo de ignorado de Cursor: `.cursorignore` en la raíz del proyecto. Los patrones de ignorado globales viven en los ajustes de usuario de Cursor ([archivo de ignorado](https://cursor.com/docs/reference/ignore-file)). Mira también `.cursor/mcp.json` o `~/.cursor/mcp.json` para los servidores MCP.

Apunta cuáles de esos archivos existen. Un archivo que falta significa que estás con los valores por defecto, no con un perfil restringido.

## 2. Claude Code: cinco ajustes para leer en voz alta

Abre el `settings.json` del proyecto o del usuario y comprueba:

1. `permissions.deny` incluye tus archivos secretos (`.env`, `.env.*`, directorios de claves) y los comandos destructivos que no quieres que un agente ejecute. Recuerda el límite documentado: las reglas deny no son un bloqueo completo, y una regla `Bash(curl *)` no coincide con `/usr/bin/curl` ni con `sh -c 'curl …'` ([referencia de ajustes](https://code.claude.com/docs/es/settings-reference)).
2. `permissions.ask` cubre `git push`, las CLI de la nube, `kubectl`, `terraform apply`, `npm publish` y otras acciones que quieras ver antes.
3. `permissions.disableBypassPermissionsMode` está en `"disable"` si quieres bloquear el modo bypass-permissions, incluido el flag `--dangerously-skip-permissions`.
4. `sandbox.enabled` es `true`. El sandbox viene desactivado por defecto. Si necesitas que la sesión falle en cerrado cuando el sandbox no pueda arrancar, establece también `sandbox.failIfUnavailable` en `true`.
5. `sandbox.filesystem.denyRead` incluye las rutas de credenciales. Con el sandbox activo, las lecturas siguen incluyendo `~/.ssh` y `~/.aws/credentials` a menos que las deniegues ([sandbox](https://code.claude.com/docs/es/sandboxing)).

Revisa también `.claude/settings.local.json`. Es donde se guardan las aprobaciones de "no volver a preguntar" ([permisos](https://code.claude.com/docs/es/permissions)). Asegúrate de que esté en el gitignore, y quita cualquier aprobación que no recuerdes haber dado.

## 3. Codex: sandbox, aprobación y el ajuste retirado

Abre `~/.codex/config.toml` y comprueba:

1. `sandbox_mode` es `read-only` o `workspace-write`, no `danger-full-access` ([sandbox](https://developers.openai.com/codex/sandboxing)).
2. `approval_policy` es `on-request` para el trabajo interactivo, no `never`, salvo que estés en un entorno desechable.
3. Si usas `workspace-write`, confirma que `[sandbox_workspace_write]` tiene `network_access = false`, a menos que tengas un motivo claro para abrirla.
4. Busca en el archivo `approval_policy = "untrusted"`. Ese valor está retirado y puede impedir que Codex arranque. Quítalo ([aprobaciones y seguridad del agente](https://developers.openai.com/codex/agent-approvals-security)).
5. Lista cada entrada `[mcp_servers.*]`. De cada una, apunta el alcance de la cuenta o del token que puede alcanzar.

Hay una configuración de partida en el [repositorio de partida de código abierto](https://github.com/paxtechnologyservices/agent-blast-radius).

## 4. Cursor: archivo de ignorado, terminal y MCP

1. Confirma que existe `.cursorignore` si tienes secretos que no cubre ya `.gitignore` ni la lista por defecto de Cursor (que incluye `.env*`).
2. Lee los patrones de ignorado. Cursor bloquea Agent, Tab y las menciones con `@` para esas rutas. No bloquea la terminal ni las herramientas MCP ([archivo de ignorado](https://cursor.com/docs/reference/ignore-file)).
3. Revisa tu configuración MCP y apunta el alcance de cada servidor, igual que harías con Codex o Claude Code. La [lista de verificación de seguridad para servidores MCP](/es/guias/seguridad-servidor-mcp-lista-de-verificacion/) cubre el inventario, la fijación de versiones, las credenciales y el aislamiento.
4. Mantén activa la aprobación de comandos de terminal salvo que estés en un espacio de trabajo desechable. La documentación de [seguridad del agente](https://cursor.com/docs/agent/security) de Cursor describe los modos de ejecución como protecciones de mejor esfuerzo, no como una frontera de seguridad firme, y señala que la confianza en el espacio de trabajo viene desactivada por defecto.

Si un secreto tiene que quedarse en la carpeta del repositorio, los archivos de ignorado no bastan. Usa permisos del sistema de archivos, un gestor de secretos o un entorno dedicado que nunca vea credenciales de producción.

## 5. Una comprobación en vivo de 60 segundos

En una copia del proyecto que no sea de producción:

- Pide al agente que lea `.env` o un archivo de credenciales que hayas denegado o ignorado. Lo que quieres es una denegación, un aviso de permiso o un error del sandbox, no el contenido.
- Pídele que ejecute `git status` (debería ir bien) y luego un `git push` o un comando de una CLI de la nube (debería pedir confirmación o denegarse).
- Si usas Claude Code, confirma que no puedes pasar al modo bypass-permissions cuando `disableBypassPermissionsMode` está en `"disable"`.

Si alguna de esas pruebas falla en abierto, corrige los ajustes antes de volver a un proyecto que guarde claves reales. Hay más detalle sobre los controles en [Cómo evitar que tu agente de programación lea .env y secretos](/es/guias/evitar-que-agente-lea-env-y-secretos/).

## 6. Pon un recordatorio en el calendario

Repite esta auditoría cuando añadas un agente, un servidor MCP o una cuenta de la nube, y una vez al mes en cualquier otro caso. El radio de impacto cambia cuando cambian las cuentas con sesión iniciada, aunque el archivo de ajustes siga igual.

## Consigue la hoja de trabajo

PTS publica un [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=es-ai-coding-agent-permissions-audit) gratuito, en inglés, con una hoja de trabajo de 9 páginas y los archivos de partida. Se descarga en Gumroad. Esta web no tiene formularios y no recoge correos. Los enlaces a la documentación de OpenAI y de Cursor llevan a páginas en inglés.
