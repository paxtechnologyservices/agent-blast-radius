---
title: ¿Es seguro --dangerously-skip-permissions? Claude Code y Codex sin avisos de permisos
slug: dangerously-skip-permissions-es-seguro
source: dangerously-skip-permissions-safe
date: 2026-12-03
updated: 2026-12-03
related: ai-coding-agent-permissions-audit,stop-ai-agent-reading-env-secrets,mcp-server-security-checklist
description: Qué desactivan realmente el modo bypass de Claude Code y el flag yolo de Codex, qué te sigue protegiendo y una forma más segura de tener menos avisos.
---

Respuesta corta: no en tu máquina de todos los días. Anthropic y OpenAI lo dicen en su propia documentación, y los motivos son concretos. Esta guía muestra qué desactivan los interruptores de "omitir todos los avisos", qué sigue aplicándose y cómo reducir la fatiga de avisos sin entregarle toda tu cuenta al agente.

## Qué hace el modo bypass de Claude Code

Claude Code tiene varios modos de permisos. El más permisivo es `bypassPermissions`. La tabla de Anthropic indica que lo que se ejecuta sin preguntar es "Todo", y que su mejor uso es "Solo contenedores aislados y máquinas virtuales" ([modos de permisos](https://code.claude.com/docs/es/permission-modes)).

Se activa al arrancar, con `claude --permission-mode bypassPermissions` o con el flag antiguo `--dangerously-skip-permissions`. No puedes pasar a ese modo desde una sesión que empezó sin él.

La documentación incluye una advertencia clara: `bypassPermissions` "no ofrece protección contra la inyección de prompts ni las acciones no deseadas". La inyección de prompts ocurre cuando un texto que el agente lee, como una página web, un issue o un archivo de un repositorio que clonaste, contiene instrucciones que el agente luego sigue. Con los avisos desactivados, nada lo frena.

## Qué sigue aplicándose en modo bypass

No todo se apaga. Según esa misma página:

- Las reglas deny siguen bloqueando en todos los modos, incluido `bypassPermissions`.
- Las reglas allow no tienen efecto en este modo, porque todo está ya permitido.
- Las herramientas que coinciden con una regla ask explícita siguen pidiendo confirmación.
- Las eliminaciones reconocidas con `rm` y `rmdir` sobre rutas críticas siguen pidiendo confirmación.

Por eso una lista deny en tus ajustes sigue valiendo la pena aunque pienses trabajar sin avisos. Recuerda sus límites: las reglas deny cubren las herramientas integradas de Claude y algunos comandos de shell, no todas las formas en que un script puede leer un archivo. Lo que impone límites a nivel del sistema operativo es el sandbox. Hay más sobre esto en [Cómo evitar que tu agente de programación lea .env y secretos](/es/guias/evitar-que-agente-lea-env-y-secretos/).

## Protecciones integradas alrededor del interruptor

Claude Code añade algunas protecciones propias:

- En Linux y macOS se niega a arrancar en modo bypass como root o con `sudo`. Esa comprobación se omite dentro de un sandbox reconocido. Para ejecuciones autónomas en un contenedor, Anthropic remite a su configuración de contenedor de desarrollo, que ejecuta Claude Code como usuario sin privilegios ([documentación del contenedor de desarrollo](https://code.claude.com/docs/es/devcontainer)).
- Un repositorio no puede activarlo por ti. Si `"bypassPermissions"` aparece como `defaultMode` en `.claude/settings.json` o en `.claude/settings.local.json`, no surte efecto y la sesión arranca en modo Manual.
- Los administradores pueden bloquear el modo por completo si establecen `permissions.disableBypassPermissionsMode` en `"disable"` en los ajustes gestionados.

## Un camino intermedio: menos avisos sin bypass

Si tu problema real es "demasiados avisos", Anthropic sugiere el modo auto. En el modo auto, un segundo modelo, el clasificador, revisa las acciones en tu lugar, con comprobaciones de seguridad en segundo plano. La documentación dice que desde la versión v2.1.283 de Claude Code es el modo inicial de las sesiones interactivas de terminal y de VS Code, y que las versiones anteriores lo usan en ciertos planes de pago. Comprueba tu versión y tu modo con `Shift+Tab`.

Otras opciones de la misma página:

- `acceptEdits`: las ediciones de archivos y los comandos habituales del sistema de archivos se ejecutan sin preguntar, y todo lo demás sigue preguntando. Encaja bien cuando de todos modos vas a revisar el diff.
- `plan`: el agente explora y propone, sin editar tu código fuente.
- `dontAsk`: todo lo que pediría confirmación se deniega, algo útil para una CI muy restringida.

## Qué hace el equivalente de Codex

Codex tiene dos capas separadas: un modo de sandbox (lo que puede hacer técnicamente) y una política de aprobación (cuándo debe preguntar). Esa separación te da una distinción útil ([aprobaciones y seguridad del agente](https://developers.openai.com/codex/agent-approvals-security)).

- `--ask-for-approval never` (o `-a never`) solo detiene las preguntas. Funciona con todos los modos de sandbox, así que `--sandbox workspace-write --ask-for-approval never` sigue manteniendo activo el sandbox del sistema operativo.
- `--dangerously-bypass-approvals-and-sandbox`, alias `--yolo`, es distinto. La documentación lo describe como "No sandbox; no approvals (not recommended)". Equivale a `--sandbox danger-full-access` sin avisos.

Si quieres menos interrupciones, cambia el lado de la aprobación y conserva el sandbox. La documentación también describe una política de aprobación granular, que mantiene interactivas algunas categorías de aviso y rechaza las demás, y un modo de revisión automática que envía las solicitudes de aprobación elegibles a un agente revisor en lugar de a ti.

Otra regla de Codex que conviene conocer: las llamadas destructivas a aplicaciones o herramientas MCP siempre requieren aprobación cuando la herramienta declara una anotación destructiva, salvo que declare una anotación de lectura.

## Cuándo es razonable el modo sin avisos

Ambos fabricantes apuntan al mismo sitio: un entorno aislado. OpenAI señala que dentro de un contenedor puede hacer falta `danger-full-access`, porque el sandbox de Linux puede no arrancar bajo Docker, y entonces la frontera es el contenedor. También advierte de que un proyecto malicioso puede exfiltrar cualquier cosa disponible dentro del contenedor de desarrollo, incluidas las credenciales de Codex, así que usa ese patrón solo con repositorios de confianza.

Nuestro checklist para un entorno desechable, basado en esas advertencias:

1. Usa un contenedor o una máquina virtual que puedas borrar. No uses la sesión de tu laptop de todos los días.
2. Mete solo la carpeta del proyecto. No montes `~/.ssh`, `~/.aws`, `~/.kube` ni la configuración de tu CLI de la nube.
3. Dale un token con alcance estrecho y vida corta para ese único trabajo, nunca un acceso de administrador ni credenciales de producción.
4. Mantén el repositorio de confianza. No apuntes un agente sin avisos a código que acabas de clonar de un desconocido.
5. Limita el acceso de red saliente si puedes, porque por ahí salen los datos.
6. Revisa el resultado como cualquier otro pull request antes de que se acerque a `main`.

## Respuesta rápida para tu caso

- Máquina de todos los días: quédate en el modo por defecto o en el auto, mantén una lista deny y activa el sandbox.
- Quieres menos avisos: prueba el modo auto, `acceptEdits` o Codex con `on-request` y `workspace-write`.
- Trabajo desatendido o por lotes: un contenedor o una máquina virtual desechable, sin credenciales de producción y solo con un repositorio de confianza.

Para ver qué podría alcanzar hoy tu agente, ejecuta el [inventario de 15 minutos](/articles/what-can-your-coding-agent-read.html) (en inglés). Para los ajustes en sí, consulta la [auditoría de permisos de 10 minutos](/es/guias/auditoria-permisos-agente-de-codigo/). Si tu agente también usa servidores MCP, lee la [lista de verificación de seguridad para servidores MCP](/es/guias/seguridad-servidor-mcp-lista-de-verificacion/).

Los nombres de ajustes y flags de este artículo se contrastaron con la documentación oficial de Claude Code y de Codex el 3 de diciembre de 2026. Las herramientas cambian deprisa, así que comprueba tu versión. Los enlaces a la documentación de OpenAI llevan a páginas en inglés.

## ¿Quieres el checklist?

PTS escribió un checklist gratuito de 9 páginas con una hoja de trabajo y archivos de partida para Claude Code y Codex. Está en inglés: [Agent Blast Radius Checklist en Gumroad](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=es-dangerously-skip-permissions-safe).
