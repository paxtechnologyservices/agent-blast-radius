---
title: Cómo evitar que tu agente de programación lea .env y secretos
slug: evitar-que-agente-lea-env-y-secretos
source: stop-ai-agent-reading-env-secrets
date: 2026-12-03
updated: 2026-12-05
related: ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,mcp-server-security-checklist
description: Listas deny, archivos de ignorado y sandboxes para Claude Code, Codex y Cursor, con lo que cada control no bloquea.
---

La fuga habitual es aburrida. Un archivo `.env` está en el proyecto, un archivo de ajustes local guarda un token de API, o un agente ejecuta un comando de shell que puede leer todo lo que lee tu usuario. No necesitas un producto nuevo para reducirlo. Necesitas los controles que ya traen tus herramientas, usados a propósito y con una idea clara de sus límites.

Este es un repaso práctico para Claude Code, Codex y Cursor. Los nombres de ajustes se contrastaron con la documentación oficial el 3 de diciembre de 2026. Comprueba tu versión antes de copiar nada a producción, y prueba primero en un proyecto que no sea de producción.

## Empieza por git, para que los secretos no salgan del equipo

Apiiro encontró más de 100 000 archivos `.claude/settings.local.json` de Claude Code en repositorios públicos de GitHub, y unos 1100 contenían secretos, según [informó Ars Technica el 9 de noviembre de 2026](https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/) (en inglés). Claude Code guarda en ese archivo local algunas aprobaciones de "no volver a preguntar" ([permisos](https://code.claude.com/docs/es/permissions)).

Añade esto hoy a tu `.gitignore`:

```text
.claude/settings.local.json
.env
.env.*
!.env.example
```

Eso evita un commit. No detiene a un agente que ya se está ejecutando en la carpeta. Las siguientes capas son las reglas deny, los archivos de ignorado y un sandbox.

## Claude Code: deniega los archivos y luego activa el sandbox

En `.claude/settings.json` (o en tus ajustes de usuario, `~/.claude/settings.json`) puedes denegar la lectura de archivos secretos y de algunos comandos peligrosos. La referencia de ajustes de Anthropic muestra este patrón ([referencia de ajustes](https://code.claude.com/docs/es/settings-reference)):

```json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(./config/credentials.json)",
      "Bash(curl *)"
    ]
  }
}
```

Importan dos límites, y vienen de la misma documentación:

- Las reglas deny "no son un bloqueo completo". Se aplican a las herramientas de archivos integradas y a algunos comandos de Bash, como `cat .env`. No se aplican a un script que abre archivos por sí mismo, ni a un comando que lee archivos sin nombrarlos, como `grep -r pattern .`.
- Una regla deny de Bash coincide con el comando tal como lo escribe Claude. `Bash(curl *)` no detiene `/usr/bin/curl` ni `sh -c 'curl …'`.

Para una aplicación a nivel del sistema operativo, activa el sandbox ([sandbox](https://code.claude.com/docs/es/sandboxing)). Importa dónde pones estas entradas, porque las rutas del sandbox se resuelven según su prefijo ([prefijos de ruta del sandbox](https://code.claude.com/docs/es/settings-reference)). `~/` es tu carpeta personal y `/` es una ruta absoluta, en cualquier archivo. Una ruta `./` o una ruta sin prefijo es relativa a la raíz del proyecto en los ajustes del proyecto, pero relativa a `~/.claude` en los ajustes de usuario.

Así, el archivo del proyecto puede nombrar los archivos `.env` del proyecto:

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {
      "denyRead": ["./.env", "./.env.*", "~/.ssh", "~/.aws/credentials"]
    }
  }
}
```

Ese bloque va en el `.claude/settings.json` de tu proyecto, donde `./.env` significa `<project>/.env`. En `~/.claude/settings.json`, el mismo `./.env` apuntaría dentro de `~/.claude`, así que deja ahí solo las entradas con `~/`:

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {
      "denyRead": ["~/.ssh", "~/.aws/credentials"]
    }
  }
}
```

Las reglas deny `Read(./.env)` de más arriba son distintas. Las reglas de permisos tratan `./path` como relativo al directorio actual, así que funcionan en cualquiera de los dos archivos.

El sandbox viene desactivado por defecto. Cuando está activo, las escrituras quedan limitadas, pero las lecturas siguen incluyendo la mayor parte de la máquina, con `~/.ssh` y `~/.aws/credentials`, a menos que añadas `filesystem.denyRead`. La red empieza cerrada y pasa por un proxy. Las variables de entorno se heredan, incluidos los secretos que ya estén en el entorno del proceso.

El sandbox envuelve solo los comandos de shell. Las herramientas de archivos integradas (Read, Edit, Write, WebFetch), los servidores MCP, los hooks y varios procesos auxiliares se ejecutan fuera de él. Usa reglas deny para las herramientas de archivos y el sandbox para el shell, las dos cosas juntas.

También puedes establecer `permissions.disableBypassPermissionsMode` en `"disable"` para que nadie pueda entrar en el modo bypass-permissions. Con esa clave, `--dangerously-skip-permissions` se ignora ([referencia de ajustes](https://code.claude.com/docs/es/settings-reference)).

Un archivo de partida que combina deny, ask, sandbox y bypass desactivado está en el [repositorio de partida de código abierto](https://github.com/paxtechnologyservices/agent-blast-radius).

## Codex: primero el sandbox, y la red apagada salvo que la necesites

Los valores por defecto del usuario viven en `~/.codex/config.toml`. Una configuración local prudente es un sandbox workspace-write, aprobación bajo petición y sin red dentro de ese sandbox ([conceptos básicos de configuración](https://developers.openai.com/codex/config-basic), [sandbox](https://developers.openai.com/codex/sandboxing)):

```toml
sandbox_mode = "workspace-write"
approval_policy = "on-request"

[sandbox_workspace_write]
network_access = false
```

`workspace-write` permite que el agente edite dentro del espacio de trabajo y ejecute comandos locales rutinarios dentro de ese límite. `on-request` pregunta cuando el agente necesita salir de él. `danger-full-access` elimina los límites del sistema de archivos y de la red, y debe quedar desactivado en cualquier máquina con credenciales reales.

Si un archivo antiguo todavía tiene `approval_policy = "untrusted"`, quítalo. Codex y ChatGPT Work ya no admiten ese valor, y puede impedir que el cliente arranque ([aprobaciones y seguridad del agente](https://developers.openai.com/codex/agent-approvals-security)).

## Cursor: los archivos de ignorado ayudan, y no son un muro

Crea un `.cursorignore` en la raíz del proyecto, con la sintaxis de `.gitignore`. Cursor lo usa para bloquear el acceso de Agent, Tab y las menciones con `@` a esas rutas ([archivo de ignorado](https://cursor.com/docs/reference/ignore-file)).

```text
**/.env
**/.env.*
**/credentials.json
**/secrets.json
**/*.pem
**/*.key
```

Cursor ya ignora por defecto los archivos `.env*`, junto con las entradas de `.gitignore`. Aun así conviene añadir un `.cursorignore` para credenciales, claves y carpetas de secretos que no estén cubiertas, y para tener una regla que se vea en el repositorio.

La misma documentación, y la página de [seguridad del agente](https://cursor.com/docs/agent/security) de Cursor, son claras sobre el límite: `.cursorignore` no bloquea la terminal ni las herramientas MCP. Trata los archivos de ignorado como un filtro de contexto, no como una frontera de seguridad. Mantén activos los avisos de aprobación para los comandos de terminal y ten cuidado con los modos de ejecución, que Cursor describe como protecciones de mejor esfuerzo y no como una frontera firme.

## Un orden de operaciones breve

1. Añade el bloque de `.gitignore` y comprueba que `.env` y `.claude/settings.local.json` no estén ya en el historial de git.
2. Pon reglas deny y un sandbox de partida en los ajustes de Claude Code, o la configuración de Codex de arriba, o un `.cursorignore` si esa es tu herramienta.
3. Ejecuta el [inventario de 15 minutos](/articles/what-can-your-coding-agent-read.html) (en inglés) en la misma terminal que usas con el agente. Confirma las cuentas y los nombres de variables de entorno que esperas, y solo esos.
4. Prueba un prompt inofensivo que le pida al agente leer `.env`. Lo que quieres es una denegación, un aviso o un error del sandbox, no el contenido del archivo.
5. Repite cuando añadas un servidor MCP, un acceso a la nube o un agente nuevo. La [auditoría de permisos](/es/guias/auditoria-permisos-agente-de-codigo/) es un complemento de 10 minutos. Para los servidores en sí, usa la [lista de verificación de seguridad para servidores MCP](/es/guias/seguridad-servidor-mcp-lista-de-verificacion/).

Los modos que omiten todos los avisos, incluidos bypass-permissions o un sandbox de acceso total con las aprobaciones desactivadas, solo pertenecen a un contenedor o una máquina virtual desechable que no tenga credenciales de producción.

## ¿Quieres el checklist y los archivos de partida?

El [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=es-stop-ai-agent-reading-env-secrets) gratuito es una hoja de trabajo de 9 páginas más estos archivos de partida. Está en Gumroad y en inglés. Esta web no recoge correos. Los enlaces a la documentación de OpenAI y de Cursor llevan a páginas en inglés.
