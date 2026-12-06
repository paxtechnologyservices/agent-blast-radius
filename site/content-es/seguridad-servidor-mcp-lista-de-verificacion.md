---
title: Seguridad de servidores MCP: lista de verificación para Claude Code, Codex y Cursor
slug: seguridad-servidor-mcp-lista-de-verificacion
source: mcp-server-security-checklist
date: 2026-12-03
updated: 2026-12-03
related: ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,stop-ai-agent-reading-env-secrets
description: Lista práctica para proteger servidores MCP en Claude Code, Codex y Cursor, basada en la documentación oficial, con lo que un servidor local puede tocar de verdad.
---

Un servidor MCP no es un complemento inofensivo. Un servidor local es un proceso normal que lanza tu agente de programación. La documentación oficial de MCP es tajante: hereda tus variables de entorno, puede leer todo lo que puede leer tu cuenta y puede abrir conexiones de red salientes, a menos que lo aísles tú ([seguridad de servidores locales](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Es un repaso práctico que puedes terminar en unos 15 minutos. Los nombres de ajustes y los límites se contrastaron con la documentación oficial el 3 de diciembre de 2026. Las herramientas cambian deprisa. Si una clave no coincide con tu versión, fíate más de la documentación del fabricante que de esta página. Prueba cualquier cambio primero en un proyecto que no sea de producción.

Si todavía no has mapeado cuentas, nombres de variables de entorno y servidores existentes, empieza por el [inventario de 15 minutos](/articles/what-can-your-coding-agent-read.html) (en inglés). La [auditoría de permisos](/es/guias/auditoria-permisos-agente-de-codigo/) cubre las listas deny, los sandboxes y los archivos de ignorado de Cursor.

## 1. Haz un inventario de cada servidor y borra los que no uses

La guía oficial de MCP dice que, si solo vas a hacer una cosa después de leerla, abras la configuración MCP de tu cliente, quites los servidores que ya no usas y te asegures de saber de dónde viene cada uno de los restantes, con su versión fijada ([seguridad de servidores locales](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Dónde mirar:

- Claude Code: ejecuta `/mcp` en una sesión y revisa el `.mcp.json` del proyecto y la configuración MCP de usuario y local. Los servidores del proyecto se comparten mediante el control de versiones, y las sesiones interactivas piden aprobación antes de usarlos ([MCP en Claude Code](https://code.claude.com/docs/es/mcp)).
- Codex: busca `[mcp_servers.*]` en `~/.codex/config.toml` y en cualquier `.codex/config.toml` del proyecto ([conceptos básicos de configuración](https://developers.openai.com/codex/config-basic)).
- Cursor: `.cursor/mcp.json` en el proyecto, o `~/.cursor/mcp.json` para los servidores a nivel de usuario.

Apunta, de cada servidor: el nombre, cómo se lanza (comando o URL), el publicador, la versión fijada si la tienes y la cuenta o API que puede alcanzar. Si no sabes explicar por qué está ahí, quítalo.

## 2. Trata un servidor stdio local como código que decidiste ejecutar

La mayoría de los servidores locales usan stdio: el cliente arranca el servidor como proceso hijo y habla con él por stdin y stdout. La documentación oficial de MCP dice que el cliente y un servidor stdio comparten un mismo dominio de confianza. El protocolo no aísla a uno del otro. Un servidor ya tiene ejecución de código en tu máquina por el mero hecho de lanzarse. El aislamiento es cosa tuya y de la aplicación anfitriona, no del transporte ([seguridad de servidores locales](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

La confianza, además, es acumulativa. Todos los servidores que añades comparten el mismo contexto del modelo, así que un servidor malo puede influir en cómo el agente usa las herramientas de todos los demás.

La página de MCP de Claude Code añade una advertencia directa: comprueba que confías en cada servidor antes de conectarlo, porque los servidores que traen contenido externo pueden exponerte al riesgo de inyección de prompts ([MCP en Claude Code](https://code.claude.com/docs/es/mcp)).

## 3. Fija el publicador y la versión

La misma guía oficial de servidores locales te dice que confirmes un publicador identificable y fijes la versión. Se supone que los clientes con instalación en un clic muestran el comando exacto antes de ejecutarlo. La documentación oficial de MCP describe ese requisito como SEP-1024 en [seguridad de servidores locales](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security). Lee ese comando. Un typosquat o un paquete abandonado con un publicador nuevo es una amenaza distinta de un fallo del protocolo.

Prefiere un servidor remoto y alojado cuando la herramienta no necesite nada de tu laptop. Un servidor remoto también tiene que merecer tu confianza, pero no es un proceso extra con tu carpeta personal y el entorno de tu shell.

## 4. No dejes que los servidores hereden todo tu shell

Indicación oficial: da a cada servidor solo sus propias credenciales de alcance estrecho, en su configuración. Nada heredado de tu shell y nada reutilizado entre servidores ([seguridad de servidores locales](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Si un servidor necesita un token de API, ponlo en el bloque env del propio servidor, con el mínimo privilegio que necesite la herramienta. No apuntes un servidor a tus claves de administrador de la nube solo porque ya estaban en la terminal.

Claude Code también documenta un caso concreto con los comandos `headersHelper` que puede aportar un repositorio o un plugin. Esos ayudantes pueden ser shell arbitrario. Para un servidor del `.mcp.json` de un proyecto, Claude Code ejecuta el ayudante solo después de que aceptes el diálogo de confianza de ese directorio de proyecto. Además, elimina muchas variables de entorno con pinta de credencial de los ayudantes con alcance de proyecto. Lee la [referencia de MCP](https://code.claude.com/docs/es/mcp) vigente para tu versión antes de contar con esa eliminación como un control completo. Es una mitigación, no una razón para dejar secretos amplios en el entorno.

## 5. Limita archivos y red, a propósito

Valores por defecto recomendados para servidores locales:

- Limita el acceso al sistema de archivos a directorios concretos, y de solo lectura cuando sea posible.
- Si un servidor no necesita la red, desactiva la salida. Si la necesita, apunta los destinos.
- Ejecuta los servidores locales de terceros aislados (contenedor, sandbox o máquina virtual), no como un proceso a pelo con toda tu cuenta de usuario.

Nada de eso lo proporciona el propio protocolo MCP. Tienes que configurarlo tú o tus herramientas.

Recuerda el límite que ya viste en las guías de inventario y auditoría: un sandbox que envuelve los comandos de shell no envuelve automáticamente los servidores MCP. La documentación oficial de Claude Code describe el sandbox como algo que envuelve el shell, mientras que las herramientas de archivos integradas, los servidores MCP y los hooks pueden ejecutarse fuera de él ([sandbox](https://code.claude.com/docs/es/sandboxing)). El archivo de ignorado de Cursor no bloquea la terminal ni las herramientas MCP ([archivo de ignorado](https://cursor.com/docs/reference/ignore-file)).

## 6. Aprueba los servidores del proyecto y las herramientas MCP con criterio

En Claude Code:

- No actives un ajuste general de "aprobar todos los servidores MCP del proyecto" a menos que entiendas la contrapartida. Es mejor aprobar servidores concretos.
- Las reglas de permisos pueden nombrar herramientas MCP. El patrón de la documentación oficial de permisos es `mcp__<server>__<tool>`, con comodines cuando los quieras ([permisos](https://code.claude.com/docs/es/permissions)). Pon las herramientas de alto impacto (escrituras, pagos, APIs de producción, envío de mensajes) en una lista ask o deny, y pruébalo.
- Mantén desactivados el modo bypass y los modos de omitir todos los avisos en cualquier máquina que guarde claves reales. Esos modos se explican en la [auditoría de permisos](/es/guias/auditoria-permisos-agente-de-codigo/).

En Cursor, deja activos los avisos de aprobación para MCP y para el uso de la terminal, y trata los modos de ejecución automática o estilo "yolo" como protecciones de mejor esfuerzo, no como una frontera firme. Las propias páginas de Cursor sobre [seguridad del agente](https://cursor.com/docs/agent/security) y [archivo de ignorado](https://cursor.com/docs/reference/ignore-file) son la fuente de esos límites.

En Codex, lee el `config.toml` del proyecto y del usuario para saber qué servidores arrancan con la sesión, y mantén los ajustes de aprobación y sandbox en los valores seguros de los [conceptos básicos de configuración](https://developers.openai.com/codex/config-basic).

## 7. Vigila las descripciones de herramientas que cambian

La guía oficial de servidores locales de MCP incluye este punto en su lista para tu propia máquina: revisa por encima las descripciones de herramientas de cada servidor y usa un cliente que vuelva a pedir confirmación cuando cambie la definición de una herramienta ([seguridad de servidores locales](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)). Un servidor que era seguro al instalarlo puede incorporar una herramienta nueva más adelante. Si tu cliente no vuelve a preguntar, relee tú mismo la lista de herramientas después de cada actualización.

## 8. Cuidado con los tokens y los proxies en servidores remotos

Si te conectas a servidores MCP remotos por HTTP, las Security Best Practices oficiales cubren un modelo de amenazas distinto: problemas de confused deputy en servidores proxy, token passthrough y ámbitos OAuth demasiado amplios ([buenas prácticas de seguridad](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices)). La versión práctica para una máquina de desarrollo:

- No le des a un servidor un token que también pueda llegar a sistemas que ese servidor nunca debería ver.
- Prefiere tokens de alcance estrecho y credenciales separadas para cada servidor.
- Lee la pantalla de consentimiento. Un token que dice "todo" tiene un radio de impacto mayor que uno que solo puede leer un repositorio o un buzón.

No necesitas implementar el protocolo para seguir esos hábitos.

## Una lista de verificación compacta

Cópiala en tus notas, o usa la hoja de trabajo del [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=es-mcp-server-security-checklist) gratuito (en inglés):

1. Puedo nombrar cada servidor MCP en Claude Code, Codex y Cursor, y quité los que no uso.
2. Conozco el publicador y la versión fijada de cada servidor que queda.
3. Cada servidor tiene sus propias credenciales de alcance estrecho. Nada se hereda de mi shell "porque ya estaba ahí".
4. El acceso al sistema de archivos se limita a los directorios que el servidor necesita de verdad.
5. Los servidores que no necesitan la red no pueden llegar a la red. Los demás tienen una lista conocida de destinos.
6. Los servidores locales de terceros se ejecutan aislados, no como un proceso a pelo con toda mi cuenta de usuario.
7. Las configuraciones MCP de los proyectos se aprueban a propósito, no con un permiso general.
8. Las herramientas MCP de alto impacto están en una lista ask o deny, y los modos de omitir todos los avisos están desactivados en las máquinas con claves reales.
9. He revisado por encima las descripciones de las herramientas y las volveré a revisar cuando un servidor se actualice.
10. Sé que los archivos de ignorado y algunos sandboxes no contienen automáticamente los servidores MCP.

## Páginas oficiales para volver a consultar

Los enlaces de Claude Code llevan a la versión en español. Los demás están en inglés.

- [Seguridad de servidores locales de MCP](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)
- [Buenas prácticas de seguridad de MCP](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices)
- [Conectar Claude Code a herramientas mediante MCP](https://code.claude.com/docs/es/mcp)
- [Permisos de Claude Code](https://code.claude.com/docs/es/permissions)
- [Sandbox de Claude Code](https://code.claude.com/docs/es/sandboxing)
- [Archivo de ignorado de Cursor](https://cursor.com/docs/reference/ignore-file)
- [Seguridad del agente de Cursor](https://cursor.com/docs/agent/security)
- [Conceptos básicos de configuración de Codex](https://developers.openai.com/codex/config-basic)
