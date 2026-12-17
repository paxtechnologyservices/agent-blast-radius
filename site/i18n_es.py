"""Spanish (es) copy for the PTS security notes site. Neutral Spanish, tú form."""
from __future__ import annotations

CODE = "es"
HREFLANG = "es"
LOCALE = "es_ES"
SEC_GUIDES = "guias"
SEC_TOOLS = "herramientas"
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
DATE_FMT = "{d} de {month} de {y}"
LLMS_HEADING = "Español"
HOME_TITLE_SHORT = "PTS security notes en español"
NB = "\u00a0"

UI = {
    "skip": "Saltar al contenido",
    "home_aria": "Inicio de PTS security notes",
    "menu_open": "Abrir menú",
    "nav_aria": "Principal",
    "nav_guides": "Guías",
    "nav_tools": "Herramientas",
    "nav_about": "Sobre PTS",
    "lang_label": "Idioma",
    "cta_checklist": "Checklist gratis (en inglés)",
    "cta_dgd": "Don't Get Drained gratis (en inglés)",
    "footer_home_aria": "Inicio de PTS",
    "footer_home": "Inicio",
    "footer_tools": "Herramientas gratis",
    "footer_aria": "Pie de página",
    "footer_checklist": "Checklist gratis (en inglés)",
    "footer_repo": "Repositorio de partida",
    "footer_store": "Tienda de PTS",
    "footer_x": "@paxtechservices en X",
    "footer_privacy": "Política de privacidad (en inglés)",
    "footer_terms": "Términos y condiciones (en inglés)",
    "tagline": "Consultoría de TI y seguridad desde 2017",
    "sticky_aria": "Acceso rápido a la guía gratuita",
    "sticky_blurb": "Checklist gratis de 9 páginas y archivos de partida (en inglés).",
    "sticky_article": "Haz tu inventario con el checklist gratis (en inglés).",
    "sticky_dgd": "Guía gratis sobre seguridad de wallets y enlaces de estafa (en inglés).",
    "site_name": "PTS security notes",
    "org_desc": "Consultoría y asesoría de TI desde 2017: nube, servicios gestionados y seguridad, y ayuda a los equipos para adoptar la IA y la web3 con seguridad.",
    "tools_title": "Herramientas gratis",
    "tools_kicker": "Herramientas gratis",
    "tool_kicker": "Herramienta gratis",
    "open_tool": "Abrir la herramienta",
    "read_guide": "Leer la guía",
    "copy": "Copiar",
    "copied": "Copiado",
    "toc_aria": "En esta página",
    "toc_h": "En esta página",
    "article_aria": "Cabecera del artículo",
    "by": "Por",
    "published": "Publicado el",
    "updated": "Actualizado el",
    "docs_checked": "Documentación revisada el",
    "box_h": "Consigue el checklist gratis",
    "box_p": "Una hoja de trabajo de 9 páginas y archivos de partida para Claude Code y Codex. Se descarga en Gumroad y está en inglés. Esta web no recoge correos.",
    "box_btn": "Obtener el checklist gratis (en inglés)",
    "box_fine": "El checklist y los archivos de partida están en inglés. Las guías de esta web, en español.",
    "keep_reading": "Sigue leyendo",
    "substack": "Lee el boletín de PTS en Substack (en inglés)",
    "what_checks": "Qué comprueba",
    "what_types": "Qué significa cada tipo",
    "tool_aria": "Cabecera de la herramienta",
    "the_tool": "La herramienta",
    "id_how": "como-usarla",
    "how_h": "Cómo usarla",
    "id_checks": "que-comprueba",
    "id_limits": "limites",
    "limits_h": "Límites reales",
    "id_more": "mas-informacion",
    "read_more": "Más información",
    "tool_fine": "Gratis en Gumroad. Esta web no tiene formularios, cookies ni rastreadores. ¿Prefieres una nota semanal?",
    "more_tools": "Más herramientas gratis",
    "tool_checked": "Herramienta revisada el",
    "educational": "Solo con fines educativos. No es asesoría financiera ni legal.",
}

HOME = {
    "title": "Seguridad de agentes de programación: qué puede alcanzar Claude Code | PTS",
    "desc": "Descubre qué pueden alcanzar Claude Code, Codex o Cursor en tu equipo y redúcelo con un checklist gratis, archivos de partida y guías en español.",
    "site_desc": "Guías en lenguaje claro para quien programa con agentes de IA.",
    "hero_aria": "Introducción",
    "eyebrow": "Checklist gratis de PTS (en inglés)",
    "h1": "Descubre qué puede alcanzar tu agente de programación",
    "lead": "Tu agente usa la misma terminal que tú. Si tú puedes abrir .env, hacer push a main o hablar con producción, el agente también. Mapea ese alcance en 15 minutos y luego redúcelo.",
    "btn_checklist": "Obtener el checklist gratis (en inglés)",
    "btn_guides": "Ver las guías en español",
    "trust_strong": "Una hoja de trabajo de 9 páginas y archivos de partida.",
    "trust_rest": "No hace falta tarjeta. El checklist está en inglés. Documentación oficial revisada el 3 de diciembre de 2026.",
    "mockup_alt": "Portada del Agent Blast Radius Checklist gratuito de PTS, con el título y la primera página de la hoja de trabajo.",
    "mockup_caption": "El checklist gratuito de 9 páginas, con una hoja de trabajo para rellenar (en inglés).",
    "proof_kicker": "A la vista de todos",
    "proof_h2": "Casos documentados, no historias inventadas",
    "proof": [
        (f"Unos investigadores auditaron 200 aplicaciones desplegadas públicamente y creadas con Claude Code y Lovable. El 91{NB}% tenía al menos una vulnerabilidad.", "https://arxiv.org/abs/2606.23130", "arXiv 2606.23130"),
        (f"Apiiro encontró más de 100{NB}000 archivos settings.local.json de Claude Code en repositorios públicos de GitHub. Unos 1100 contenían secretos.", "https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/", "Ars Technica, 9 de noviembre de 2026"),
        ("Un desarrollador contó que un agente ejecutó drizzle-kit push --force contra una base de datos de producción y borró sus tablas.", "https://github.com/anthropics/claude-code/issues/27063", "claude-code, issue 27063"),
    ],
    "get_kicker": "Qué incluye",
    "get_h2": "Una hoja de trabajo y archivos que sí vas a usar",
    "get_lede": "El checklist es gratis. Es un PDF de 9 páginas con una hoja de trabajo para rellenar y los mismos archivos de partida que están en el repositorio de código abierto. Está en inglés.",
    "cover_alt": "Portada ancha del Agent Blast Radius Checklist, con una vista previa de la hoja de trabajo a la derecha.",
    "btn_download": "Descargar el checklist gratis (en inglés)",
    "btn_repo": "Ver el repositorio de partida",
    "inside_h": "Qué hay en los archivos",
    "inside": [
        "Una hoja de inventario imprimible para anotar cada cuenta y cada rol",
        "inventory.sh, que imprime solo nombres e identidades",
        "Un .claude/settings.json de partida con deny, ask, sandbox y el modo bypass desactivado",
        "Un config.toml de Codex de partida con workspace-write, aprobación bajo petición y red desactivada",
        "Un bloque de gitignore para que los ajustes locales del agente no lleguen a git",
    ],
    "for_h": "Para quién es",
    "for_p": "Para quien usa Claude Code, Codex o Cursor en una máquina que también guarda claves reales, sesiones en la nube o acceso a producción.",
    "notfor_h": "Para quién no es",
    "notfor_p": "Para quien busque una recomendación de compra o venta, o una herramienta que prometa un muro completo alrededor de un agente. Una lista deny es un cinturón de seguridad, no un muro.",
    "tools_h": "Hecho para las herramientas que ya usas",
    "tools_p": "Los nombres de los ajustes se contrastan con la documentación oficial. Los límites se explican con palabras claras.",
    "how_kicker": "Cómo reducirlo",
    "how_h2": "Tres pasos, en orden",
    "steps": [
        ("Mapea lo que puede alcanzar", "Ejecuta el inventario en la misma terminal que usas con el agente. Imprime solo nombres e identidades, nunca valores secretos."),
        ("Mantén los secretos fuera de git", "Ignora hoy mismo los archivos .env y .claude/settings.local.json. Las aprobaciones locales son una de las formas en que los tokens acaban en repositorios públicos."),
        ("Fija un valor por defecto seguro", "Deniega los archivos secretos, pide confirmación antes de los comandos de riesgo y activa el sandbox. Repite la revisión cada vez que añadas un servidor MCP o un acceso a la nube."),
    ],
    "term_aria": "Ejemplo de salida del script de inventario",
    "term_bar": "inventory.sh · salida de ejemplo, solo nombres",
    "guides_h2": "Notas en lenguaje claro, con fuentes a un clic",
    "guides_lede": "Guías prácticas, enlaces a la documentación oficial y los límites de cada control.",
    "guides_all": "Ver todas las guías",
    "tools_teaser_h2": "Compruébalo aquí, en tu navegador",
    "tools_teaser_lede": "Tres comprobadores pequeños. Nada de lo que pegues se sube a ningún servidor.",
    "tools_teaser_all": "Ver todas las herramientas",
    "about_kicker": "Sobre PTS",
    "about_h2": "Consultoría de TI y seguridad desde 2017",
    "about_p1": "PTS es una consultora de TI y asesoría que trabaja desde 2017. Cubre la nube, los servicios gestionados y la seguridad, y ayuda a los equipos a adoptar la IA y la web3 con seguridad.",
    "about_p2_a": "Estas notas salen de esa misma práctica: lenguaje claro, documentación oficial y ninguna cifra ni testimonio inventado. En X estamos en",
    "about_p2_b": ". La tienda está en",
    "about_p2_c": ".",
    "faq_kicker": "Preguntas frecuentes",
    "faq_h2": "Respuestas cortas",
    "sticky": "Checklist gratis de 9 páginas, hoja de trabajo y archivos de partida (en inglés).",
}

FAQS = [
    ("¿Qué es el radio de impacto de un agente?",
     "Es todo lo que tu agente de programación puede alcanzar porque hereda tu cuenta de usuario y tu terminal: archivos, variables de entorno, sesiones en la nube, servidores MCP y los comandos que puede ejecutar."),
    ("¿Una lista deny frena todas las fugas?",
     "No. La documentación oficial de Claude Code dice que las reglas deny no son un bloqueo completo. Los archivos de ignorado de Cursor no bloquean la terminal ni las herramientas MCP. Usa también un sandbox y mantén desactivados los modos que omiten todos los avisos en cualquier máquina con claves reales."),
    ("¿Tengo que darte mi correo en esta web?",
     "No. Esta web no tiene formularios, cookies ni rastreadores. El checklist gratuito está en Gumroad, que se encarga de la descarga."),
    ("¿PTS está afiliada a Anthropic, OpenAI o Cursor?",
     "No. PTS publica notas de seguridad independientes. Enlazamos la documentación oficial para que puedas comprobar tú mismo los nombres de los ajustes."),
    ("¿Qué es Ship It Safe?",
     "Un curso de PTS sobre seguridad para agentes de programación con IA, ya disponible en Gumroad (en inglés): [edición Solo](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe) y [edición Team](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe). El checklist gratuito es el Módulo 1 del curso."),
    ("¿Los archivos de partida funcionarán en mi máquina?",
     "Son plantillas pequeñas y un script de inventario en bash. Léelos primero y pruébalos en un proyecto que no sea de producción. Consulta la documentación de cada herramienta para tu versión."),
]

GUIDES_TITLE = "Guías de seguridad para agentes de programación | PTS"
GUIDES_DESC = "Guías en lenguaje claro sobre la seguridad de Claude Code, Codex y Cursor: permisos, MCP, secretos y sandbox, con documentación oficial y límites explícitos."
GUIDES_LEDE = "Notas en lenguaje claro sobre la seguridad de los agentes de programación. Documentación oficial, límites explícitos y ninguna cifra inventada."
GUIDES_MORE_EN = "Hay más guías, por ahora solo en inglés:"
GUIDES_MORE_LINK = "ver todas las guías en inglés"
GUIDES_ALL = "Todas las guías"

TOOLS_TITLE = "Herramientas gratis para Claude Code, MCP y Bitcoin | PTS"
TOOLS_DESC = "Herramientas gratuitas en el navegador: comparador de listas de herramientas MCP, escáner de configuración de Claude Code y verificador de scripts de Bitcoin. Nada de lo que pegues se sube."
TOOLS_LEDE = "Pequeños verificadores para quien programa con agentes de IA y herramientas onchain. Cada uno funciona en tu navegador, así que lo que pegas no sale de la página."
TOOLS_ALL = "Todas las herramientas"
TOOLS_CTA_H = "Empieza por el checklist"
TOOLS_CTA_P = "Las herramientas encuentran problemas. El Agent Blast Radius Checklist gratuito, de 9 páginas, te ayuda a mapear lo que puede alcanzar tu agente y a reducirlo, con archivos de partida que puedes usar hoy."
TOOLS_CTA_FINE = "Gratis en Gumroad, en inglés. ¿Prefieres una nota semanal corta?"
TOOLS_LIST_NAME = "Herramientas gratuitas de PTS"

PRIVACY = (
    '<div class="tool-privacy"><p><strong>Funciona en tu navegador. No se sube nada.</strong> '
    "Lo que pegas se queda en esta página. No se envía, no se guarda y no se registra. "
    "La Content-Security-Policy de la página bloquea las peticiones de red de los scripts, y puedes comprobarlo en el código fuente.</p></div>"
    '<noscript><p class="tool-noscript">Esta herramienta necesita JavaScript. Nunca contacta con ningún servidor, así que activar los scripts en esta página es seguro.</p></noscript>'
)

# ----------------------------------------------------------------------------- tools

_DEVTO_MCP = "https://dev.to/paxtechnologyservices/you-approved-that-mcp-tool-how-would-you-know-if-it-changed-33ec"
_DEVTO_APPROVALS = "https://dev.to/paxtechnologyservices/your-claude-code-approvals-can-hold-your-api-keys-check-your-repo-today-4g47"
_DEVTO_BTC = "https://dev.to/paxtechnologyservices/is-bitcoin-freezing-satoshis-coins-what-the-draft-bips-say-down-to-the-script-level-5c41"
_BLOB = "https://github.com/paxtechnologyservices/agent-blast-radius/blob/main/"

TOOLS = {
    "mcp-tool-diff": {
        "slug": "comparador-herramientas-mcp",
        "name": "Comparador de listas de herramientas MCP",
        "blurb": "Pega dos resultados de tools/list. Verás qué es nuevo, qué se quitó y qué cambió, hasta un readOnlyHint que se invirtió.",
        "desc": "Comparador gratuito de listas de herramientas MCP. Pega dos resultados de tools/list o un lockfile y mira qué herramientas son nuevas, cuáles se quitaron y cuáles cambiaron, anotaciones como readOnlyHint incluidas. Funciona en tu navegador.",
        "ui": """
<div class="tool-shell">
  <div class="tool-grid">
    <div class="tool-field">
      <label class="tool-label" for="mcp-before">Antes: la lista que aprobaste</label>
      <p class="tool-hint" id="mcp-before-hint">Un lockfile de mcp_pin.py o un resultado de tools/list.</p>
      <textarea id="mcp-before" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-before-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
    <div class="tool-field">
      <label class="tool-label" for="mcp-after">Después: la lista que tienes ahora</label>
      <p class="tool-hint" id="mcp-after-hint">El mismo servidor, listado de nuevo hoy.</p>
      <textarea id="mcp-after" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-after-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="mcp-run">Comparar</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-example">Cargar un ejemplo</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-swap">Intercambiar lados</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-clear">Borrar</button>
  </div>
  <div id="mcp-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "¿Aprobaste un servidor MCP el mes pasado? Pega la lista que aprobaste y la que anuncia ahora. Verás qué hay de nuevo, qué ya no está y qué cambió, incluido un readOnlyHint que se invirtió.",
            "how": [
                "Consigue la lista que aprobaste. Si la fijaste con <a href=\"%(pin)s\"><code>mcp_pin.py</code></a>, ese lockfile sirve tal cual. Si no, copia el JSON de una llamada <code>tools/list</code> desde tu inspector MCP o los registros de tu cliente.",
                "Consigue la lista que anuncia hoy el servidor, de la misma manera.",
                "Pega la primera en <strong>Antes</strong> y la segunda en <strong>Después</strong>, y pulsa <strong>Comparar</strong>.",
                "Lee cada línea <strong>NUEVA</strong>, <strong>ELIMINADA</strong> y <strong>CAMBIADA</strong> antes de volver a aprobar. En un cambio, el recuadro muestra qué campo se movió y los valores antiguo y nuevo.",
            ],
            "accepts": "Acepta un lockfile de <code>mcp_pin.py</code>, una respuesta JSON-RPC completa, <code>{\"tools\": [...]}</code>, un array de herramientas o un documento JSON por línea para listas paginadas.",
            "checks": [
                "Compara el objeto completo de cada herramienta, no solo la descripción. También compara anotaciones como <code>readOnlyHint</code>, porque las declara el propio servidor y una pista cambiada importa tanto como una descripción cambiada.",
                "Trata una herramienta nueva como un fallo, igual que una edición, para que el agente nunca vea una herramienta que nadie aprobó.",
                "Ignora el orden de las claves. El orden de los arrays sí cuenta, igual que en <code>mcp_pin.py</code>.",
            ],
            "limits": [
                "Compara lo que el servidor dice de sus herramientas. No ejecuta el servidor, y un servidor puede cambiar lo que hace una herramienta sin tocar su listado.",
                "Es una comparación, no un veredicto. Una descripción cambiada puede ser inofensiva. Decides tú.",
                "Solo ve lo que pegues. En una lista paginada, pega todas las páginas.",
                "Las anotaciones son pistas del servidor. No las trates como un control de seguridad.",
            ],
            "reading": [
                ("Aprobaste esa herramienta MCP. ¿Cómo sabrías si cambió? (en inglés)", _DEVTO_MCP),
                ("Lista de verificación de seguridad para servidores MCP", "/articles/mcp-server-security-checklist.html"),
                ("¿Prefieres la terminal? La herramienta de línea de comandos mcp-pin (en inglés)", _BLOB + "tools/mcp-pin/README.md"),
            ],
            "cta_h": "Decide qué debe alcanzar cada servidor",
            "cta_p": "La comparación te dice qué cambió. El Agent Blast Radius Checklist gratuito te ayuda a decidir qué debe poder alcanzar cada servidor MCP, token y herramienta desde el principio. Está en inglés.",
        },
    },
    "claude-code-settings-scanner": {
        "slug": "escaner-configuracion-claude-code",
        "name": "Escáner de configuración de Claude Code",
        "blurb": "Pega settings.json o settings.local.json. Señala reglas allow demasiado amplias, secretos guardados y protecciones que faltan.",
        "desc": "Escáner gratuito de configuración de Claude Code. Pega settings.json o settings.local.json para detectar reglas allow arriesgadas, secretos y reglas deny que faltan, con reglas más seguras para añadir. Funciona en tu navegador.",
        "ui": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="scan-input">Pega tu archivo de ajustes</label>
    <p class="tool-hint" id="scan-hint">El contenido de .claude/settings.json, .claude/settings.local.json o ~/.claude/settings.json. Solo JSON plano.</p>
    <textarea id="scan-input" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="scan-hint" placeholder='{"permissions": {"allow": [ ... ]}}'></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="scan-run">Escanear</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-example">Cargar un ejemplo</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-clear">Borrar</button>
  </div>
  <div id="scan-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "Tu archivo de ajustes decide qué ejecuta Claude Code sin preguntar. Pégalo aquí y mira qué reglas allow son más amplias de lo que parecen, si se guardó algún secreto y qué protecciones faltan.",
            "how": [
                "Abre el archivo que quieres revisar: <code>.claude/settings.json</code> (compartido), <code>.claude/settings.local.json</code> (solo tuyo) o <code>~/.claude/settings.json</code> (todos los proyectos).",
                "Copia el archivo entero en el recuadro y pulsa <strong>Escanear</strong>.",
                "Trabaja de arriba abajo, empezando por lo de gravedad alta. Si aparece un secreto, rótalo antes que nada.",
                "Combina las reglas sugeridas con tus listas actuales. No reemplaces tu archivo por ellas.",
            ],
            "accepts": "La sintaxis de las reglas se contrastó con la documentación oficial de Claude Code el %(checked)s: <a href=\"%(cc)s/permissions\">permisos</a> y <a href=\"%(cc)s/settings\">ajustes</a>.",
            "checks": [
                "Reglas allow muy amplias: <code>Bash(*)</code>, <code>curl</code> y <code>wget</code>, <code>rm</code>, <code>git push</code>, intérpretes y ejecutores, CLI de la nube, comodines de <code>WebFetch</code>, rutas de archivo que abarcan toda tu carpeta personal y aprobaciones de servidores MCP enteros.",
                "Cadenas con pinta de secreto en cualquier parte del archivo, incluidos los comandos aprobados y el bloque <code>env</code>. Las coincidencias se muestran ocultas en parte.",
                "Reglas deny y ask que faltan para archivos secretos, <code>git push</code>, <code>curl</code>, <code>wget</code> y <code>rm -rf</code>, además de los ajustes del sandbox y del modo bypass.",
                "Reglas que Claude Code acepta pero nunca aplica, como una regla deny <code>Write(path)</code> o una regla allow que empieza por <code>mcp__*</code>.",
            ],
            "limits": [
                "La comprobación sigue la documentación y trabaja sobre el texto de la regla. La documentación dice que una regla deny sobre un comando no es una frontera de seguridad, porque formas como <code>/usr/bin/curl</code> o <code>sh -c</code> se cuelan. Activa también el sandbox.",
                "Lee un solo archivo. Claude Code combina ajustes de usuario, de proyecto, locales y gestionados, así que una regla de otro archivo puede cambiar el resultado.",
                "La detección de secretos se basa en patrones. Puede pasar por alto formatos propios y puede marcar cadenas inofensivas.",
                "Los nombres de los ajustes cambian entre versiones. Consulta la documentación de la tuya.",
                "Es una revisión rápida, no una auditoría de seguridad.",
            ],
            "reading": [
                ("Tus aprobaciones de Claude Code pueden guardar tus claves de API. Revisa tu repositorio hoy (en inglés)", _DEVTO_APPROVALS),
                ("Auditoría de permisos de un agente de programación en 10 minutos", "/articles/ai-coding-agent-permissions-audit.html"),
                ("¿Prefieres la terminal? La herramienta de línea de comandos claude-settings-scan (en inglés)", _BLOB + "tools/claude-settings-scan/README.md"),
            ],
            "cta_h": "Parte de un valor por defecto seguro",
            "cta_p": "El Agent Blast Radius Checklist gratuito incluye un settings.json de partida con reglas deny, ask y sandbox, y una hoja de trabajo para todo lo que el escáner no puede ver. Está en inglés.",
        },
    },
    "bitcoin-script-type-checker": {
        "slug": "verificador-tipo-script-bitcoin",
        "name": "Verificador de tipo de script de Bitcoin",
        "blurb": "Pega un scriptPubKey o una dirección. Verás el tipo de salida y si hay una clave pública en la cadena.",
        "desc": "Verificador gratuito del tipo de script de Bitcoin. Pega un scriptPubKey en hex o una dirección para ver si es P2PK, P2PKH, P2SH, P2WPKH, P2WSH o P2TR y si la clave pública está expuesta. Funciona en tu navegador.",
        "ui": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="btc-input">scriptPubKey (hex) o una dirección de Bitcoin</label>
    <p class="tool-hint" id="btc-hint">Nunca pegues una clave privada ni una frase semilla. Esta herramienta las rechaza, pero ninguna web las necesita. Pulsa Ctrl+Enter para comprobar.</p>
    <textarea id="btc-input" class="tool-input tool-input-short" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="btc-hint" placeholder="76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac"></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="btc-run">Comprobar</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="btc-clear">Borrar</button>
  </div>
  <p class="tool-hint" id="btc-examples-label">Prueba un ejemplo:</p>
  <div class="tool-examples" id="btc-examples" role="group" aria-labelledby="btc-examples-label"></div>
  <div id="btc-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "Cada salida de Bitcoin está bloqueada por un script. Pega un scriptPubKey o una dirección y mira el tipo de salida, y si hay una clave pública en la cadena o si sigue oculta hasta que se gasten las monedas.",
            "how": [
                "Consigue un scriptPubKey en hex, por ejemplo con <code>bitcoin-cli getrawtransaction &lt;txid&gt; 1</code> (el <code>scriptPubKey.hex</code> de una salida) o desde la vista de datos en bruto de un explorador de bloques. O usa una dirección normal.",
                "Pégalo en el recuadro y pulsa <strong>Comprobar</strong>.",
                "Lee el tipo, la línea de exposición y la nota de debajo. Una dirección se convierte primero de nuevo en su script.",
            ],
            "accepts": "Lee P2PK, P2PKH, P2SH, P2WPKH, P2WSH y P2TR, además de multifirma desnuda y OP_RETURN. Las direcciones base58 y bech32 o bech32m se verifican con su checksum en mainnet y testnet.",
            "checks": [
                "P2PK y la multifirma desnuda muestran una clave pública en la salida desde el principio.",
                "P2TR (taproot) pone una clave de salida de 32 bytes en la salida desde el principio.",
                "P2PKH y P2WPKH solo guardan un hash de la clave hasta el primer gasto. P2SH y P2WSH guardan un hash de un script.",
                "Las formas siguen las plantillas que reconoce Solver() en Bitcoin Core (<code>src/script/solver.cpp</code>). El clasificador es un port de <a href=\"%(blob)stools/classify_spk.py\"><code>classify_spk.py</code></a>, probado con los mismos vectores y contrastado con la versión en Python.",
            ],
            "limits": [
                "Lee solo el script. No ve la cadena, así que no puede saber si una dirección ya gastó. Una dirección reutilizada puede tener ya su clave pública.",
                "Reconoce formas de script estándar. No ejecuta ni valida scripts por completo, y todo lo inusual aparece como no estándar.",
                "No dice nada sobre saldos, titularidad ni sobre qué deberías hacer con tus monedas.",
                "Si los ordenadores cuánticos importarán, y cuándo, es una pregunta abierta. Esta herramienta solo muestra qué salidas enseñan una clave hoy.",
                "Solo con fines educativos. No es asesoría financiera.",
            ],
            "reading": [
                ("¿Va Bitcoin a congelar las monedas de Satoshi? Qué dicen los BIP en borrador, a nivel de script (en inglés)", _DEVTO_BTC),
                ("¿Prefieres la terminal? La herramienta de línea de comandos btc-script-type (en inglés)", _BLOB + "tools/btc-script-type/README.md"),
            ],
            "cta_h": "Protege la wallet, no solo entiendas el script",
            "cta_p": "Hoy llegan a wallets reales avisos falsos de actualización y enlaces de drainers. Don't Get Drained es una guía gratuita de PTS, en inglés, para detectarlos antes de firmar nada.",
        },
    },
}

from i18n_tool_strings import ROWS as _ROWS

JS_ROWS = [(r[0], r[1]) for r in _ROWS]
