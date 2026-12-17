"""French (fr) copy for the PTS security notes site. Standard French, vous form, Canadian-friendly."""
from __future__ import annotations

import re

CODE = "fr"
HREFLANG = "fr"
LOCALE = "fr_CA"
SEC_GUIDES = "guides"
SEC_TOOLS = "outils"
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
DATE_FMT = "{d} {month} {y}"
LLMS_HEADING = "Français"
HOME_TITLE_SHORT = "PTS security notes en français"
NB = "\u00a0"


def typo(text: str) -> str:
    """French spacing: no-break space before : ; ? ! and inside guillemets, and in digit groups."""
    text = re.sub(r"«\s+", "«" + NB, text)
    text = re.sub(r"\s+»", NB + "»", text)
    text = re.sub(r"(?<=[^\s:/]) ([:;?!])(?=\s|$)", NB + r"\1", text)
    text = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", NB, text)
    return text


UI = {
    "skip": "Passer au contenu",
    "home_aria": "Accueil de PTS security notes",
    "menu_open": "Ouvrir le menu",
    "nav_aria": "Principal",
    "nav_guides": "Guides",
    "nav_tools": "Outils",
    "nav_about": "À propos de PTS",
    "lang_label": "Langue",
    "cta_checklist": "Liste de contrôle gratuite (en anglais)",
    "cta_dgd": "Don't Get Drained gratuit (en anglais)",
    "footer_home_aria": "Accueil de PTS",
    "footer_home": "Accueil",
    "footer_tools": "Outils gratuits",
    "footer_aria": "Pied de page",
    "footer_checklist": "Liste de contrôle gratuite (en anglais)",
    "footer_repo": "Dépôt de départ",
    "footer_store": "Boutique PTS",
    "footer_x": "@paxtechservices sur X",
    "footer_privacy": "Politique de confidentialité (en anglais)",
    "footer_terms": "Conditions générales (en anglais)",
    "tagline": "Services-conseils en TI et en sécurité depuis 2017",
    "sticky_aria": "Accès rapide au guide gratuit",
    "sticky_blurb": "Liste de contrôle gratuite de 9 pages et fichiers de départ (en anglais).",
    "sticky_article": "Faites votre inventaire avec la liste de contrôle gratuite (en anglais).",
    "sticky_dgd": "Guide gratuit sur la sécurité des portefeuilles et les liens d’arnaque (en anglais).",
    "site_name": "PTS security notes",
    "org_desc": "Services-conseils en TI depuis 2017 : infonuagique, services gérés et sécurité, et accompagnement des équipes pour adopter l’IA et le web3 en toute sécurité.",
    "tools_title": "Outils gratuits",
    "tools_kicker": "Outils gratuits",
    "tool_kicker": "Outil gratuit",
    "open_tool": "Ouvrir l’outil",
    "read_guide": "Lire le guide",
    "copy": "Copier",
    "copied": "Copié",
    "toc_aria": "Sur cette page",
    "toc_h": "Sur cette page",
    "article_aria": "En-tête de l’article",
    "by": "Par",
    "published": "Publié le",
    "updated": "Mis à jour le",
    "docs_checked": "Documentation vérifiée le",
    "box_h": "Obtenez la liste de contrôle gratuite",
    "box_p": "Une feuille de travail de 9 pages et des fichiers de départ pour Claude Code et Codex. Le téléchargement se fait sur Gumroad et la liste est en anglais. Ce site ne collecte pas de courriels.",
    "box_btn": "Obtenir la liste de contrôle gratuite (en anglais)",
    "box_fine": "La liste de contrôle et les fichiers de départ sont en anglais. Les guides de ce site sont en français.",
    "keep_reading": "Pour aller plus loin",
    "substack": "Lire l’infolettre de PTS sur Substack (en anglais)",
    "what_checks": "Ce qui est vérifié",
    "what_types": "Ce que signifie chaque type",
    "tool_aria": "En-tête de l’outil",
    "the_tool": "L’outil",
    "id_how": "mode-d-emploi",
    "how_h": "Mode d’emploi",
    "id_checks": "ce-qui-est-verifie",
    "id_limits": "limites",
    "limits_h": "Limites réelles",
    "id_more": "pour-en-savoir-plus",
    "read_more": "Pour en savoir plus",
    "tool_fine": "Gratuit sur Gumroad. Ce site n’a ni formulaires, ni témoins, ni traceurs. Vous préférez une note hebdomadaire ?",
    "more_tools": "Plus d’outils gratuits",
    "tool_checked": "Outil vérifié le",
    "educational": "À des fins éducatives seulement. Ne constitue pas un conseil financier ni juridique.",
}

HOME = {
    "title": "Sécurité des agents de code : ce que Claude Code peut atteindre | PTS",
    "desc": "Découvrez ce que Claude Code, Codex ou Cursor peuvent atteindre sur votre machine et réduisez-le avec une liste de contrôle gratuite, des fichiers de départ et des guides en français.",
    "site_desc": "Des guides en langage clair pour celles et ceux qui programment avec des agents d’IA.",
    "hero_aria": "Introduction",
    "eyebrow": "Liste de contrôle gratuite de PTS (en anglais)",
    "h1": "Découvrez ce que votre agent de code peut atteindre",
    "lead": "Votre agent utilise le même terminal que vous. Si vous pouvez ouvrir .env, pousser sur main ou parler à la production, lui aussi. Cartographiez cette portée en 15 minutes, puis réduisez-la.",
    "btn_checklist": "Obtenir la liste de contrôle gratuite (en anglais)",
    "btn_guides": "Voir les guides en français",
    "trust_strong": "Une feuille de travail de 9 pages et des fichiers de départ.",
    "trust_rest": "Aucune carte requise. La liste de contrôle est en anglais. Documentation officielle vérifiée le 3 décembre 2026.",
    "mockup_alt": "Couverture de l’Agent Blast Radius Checklist gratuite de PTS, avec le titre et la première page de la feuille de travail.",
    "mockup_caption": "La liste de contrôle gratuite de 9 pages, avec une feuille de travail à remplir (en anglais).",
    "proof_kicker": "À la vue de tous",
    "proof_h2": "Des cas documentés, pas des histoires inventées",
    "proof": [
        (f"Des chercheurs ont audité 200 applications déployées publiquement et créées avec Claude Code et Lovable. {91}{NB}% d’entre elles avaient au moins une vulnérabilité.", "https://arxiv.org/abs/2606.23130", "arXiv 2606.23130"),
        (f"Apiiro a trouvé plus de 100{NB}000 fichiers settings.local.json de Claude Code dans des dépôts GitHub publics. Environ 1100 contenaient des secrets.", "https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/", "Ars Technica, 9 novembre 2026"),
        ("Un développeur a rapporté qu’un agent avait exécuté drizzle-kit push --force sur une base de données de production et supprimé ses tables.", "https://github.com/anthropics/claude-code/issues/27063", "claude-code, issue 27063"),
    ],
    "get_kicker": "Ce que vous obtenez",
    "get_h2": "Une feuille de travail et des fichiers que vous utiliserez vraiment",
    "get_lede": "La liste de contrôle est gratuite. C’est un PDF de 9 pages avec une feuille de travail à remplir et les mêmes fichiers de départ que ceux du dépôt open source. Elle est en anglais.",
    "cover_alt": "Grande couverture de l’Agent Blast Radius Checklist, avec un aperçu de la feuille de travail à droite.",
    "btn_download": "Télécharger la liste de contrôle gratuite (en anglais)",
    "btn_repo": "Voir le dépôt de départ",
    "inside_h": "Ce que contiennent les fichiers",
    "inside": [
        "Une feuille d’inventaire imprimable pour noter chaque compte et chaque rôle",
        "inventory.sh, qui n’affiche que des noms et des identités",
        "Un .claude/settings.json de départ avec deny, ask, sandbox et le mode bypass désactivé",
        "Un config.toml de Codex de départ avec workspace-write, approbation sur demande et réseau coupé",
        "Un bloc gitignore pour que les paramètres locaux de l’agent n’arrivent pas dans git",
    ],
    "for_h": "À qui cela s’adresse",
    "for_p": "À celles et ceux qui utilisent Claude Code, Codex ou Cursor sur une machine qui détient aussi de vraies clés, des sessions cloud ou un accès à la production.",
    "notfor_h": "À qui cela ne s’adresse pas",
    "notfor_p": "À celles et ceux qui cherchent une recommandation d’achat ou de vente, ou un outil qui promet un mur complet autour d’un agent. Une liste deny est une ceinture de sécurité, pas un mur.",
    "tools_h": "Conçu pour les outils que vous utilisez déjà",
    "tools_p": "Les noms de paramètres sont comparés à la documentation officielle. Les limites sont expliquées en termes clairs.",
    "how_kicker": "Comment la réduire",
    "how_h2": "Trois étapes, dans l’ordre",
    "steps": [
        ("Cartographiez ce qui est accessible", "Lancez l’inventaire dans le même terminal que celui que vous utilisez avec l’agent. Il n’affiche que des noms et des identités, jamais de valeurs secrètes."),
        ("Gardez les secrets hors de git", "Ignorez dès aujourd’hui les fichiers .env et .claude/settings.local.json. Les approbations locales sont l’une des façons dont des jetons finissent dans des dépôts publics."),
        ("Définissez une valeur par défaut sûre", "Refusez les fichiers secrets, demandez confirmation avant les commandes risquées et activez le sandbox. Refaites la vérification chaque fois que vous ajoutez un serveur MCP ou un accès cloud."),
    ],
    "term_aria": "Exemple de sortie du script d’inventaire",
    "term_bar": "inventory.sh · exemple de sortie, noms seulement",
    "guides_h2": "Des notes en langage clair, avec les sources à un clic",
    "guides_lede": "Des guides pratiques, des liens vers la documentation officielle et les limites de chaque contrôle.",
    "guides_all": "Voir tous les guides",
    "tools_teaser_h2": "Vérifiez ici, dans votre navigateur",
    "tools_teaser_lede": "Trois petits vérificateurs. Rien de ce que vous collez n’est envoyé à un serveur.",
    "tools_teaser_all": "Voir tous les outils",
    "about_kicker": "À propos de PTS",
    "about_h2": "Services-conseils en TI et en sécurité depuis 2017",
    "about_p1": "PTS est une firme de services-conseils en TI en activité depuis 2017. Elle couvre l’infonuagique, les services gérés et la sécurité, et aide les équipes à adopter l’IA et le web3 en toute sécurité.",
    "about_p2_a": "Ces notes viennent de cette même pratique : langage clair, documentation officielle, et aucun chiffre ni témoignage inventé. Nous sommes sur X à",
    "about_p2_b": ". La boutique se trouve sur",
    "about_p2_c": ".",
    "faq_kicker": "Questions fréquentes",
    "faq_h2": "Réponses courtes",
    "sticky": "Liste de contrôle gratuite de 9 pages, feuille de travail et fichiers de départ (en anglais).",
}

FAQS = [
    ("Qu’est-ce que le rayon d’impact d’un agent ?",
     "C’est tout ce que votre agent de code peut atteindre parce qu’il hérite de votre compte utilisateur et de votre terminal : fichiers, variables d’environnement, sessions cloud, serveurs MCP et commandes qu’il peut exécuter."),
    ("Une liste deny arrête-t-elle toutes les fuites ?",
     "Non. La documentation officielle de Claude Code indique que les règles deny ne sont pas un blocage complet. Les fichiers d’exclusion de Cursor ne bloquent ni le terminal ni les outils MCP. Utilisez aussi un sandbox et gardez désactivés les modes qui ignorent toutes les confirmations sur toute machine qui détient de vraies clés."),
    ("Dois-je vous donner mon courriel sur ce site ?",
     "Non. Ce site n’a ni formulaires, ni témoins, ni traceurs. La liste de contrôle gratuite est sur Gumroad, qui gère le téléchargement."),
    ("PTS est-elle affiliée à Anthropic, à OpenAI ou à Cursor ?",
     "Non. PTS publie des notes de sécurité indépendantes. Nous faisons des liens vers la documentation officielle pour que vous puissiez vérifier vous-même les noms des paramètres."),
    ("Qu’est-ce que Ship It Safe ?",
     "Un cours de PTS sur la sécurité des agents de programmation IA, maintenant disponible sur Gumroad (en anglais) : [édition Solo](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe) et [édition Team](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe). La liste de contrôle gratuite est le module 1 du cours."),
    ("Les fichiers de départ fonctionneront-ils sur ma machine ?",
     "Ce sont de petits modèles et un script d’inventaire en bash. Lisez-les d’abord et essayez-les sur un projet qui n’est pas en production. Consultez la documentation de chaque outil pour votre version."),
]

GUIDES_TITLE = "Guides de sécurité pour agents de code | PTS"
GUIDES_DESC = "Des guides en langage clair sur la sécurité de Claude Code, Codex et Cursor : permissions, MCP, secrets et sandbox, avec la documentation officielle et des limites explicites."
GUIDES_LEDE = "Des notes en langage clair sur la sécurité des agents de code. Documentation officielle, limites explicites et aucun chiffre inventé."
GUIDES_MORE_EN = "Il y a d’autres guides, pour l’instant seulement en anglais :"
GUIDES_MORE_LINK = "voir tous les guides en anglais"
GUIDES_ALL = "Tous les guides"

TOOLS_TITLE = "Outils gratuits pour Claude Code, MCP et Bitcoin | PTS"
TOOLS_DESC = "Des outils gratuits dans le navigateur : comparateur de listes d’outils MCP, analyseur de configuration de Claude Code et vérificateur de scripts Bitcoin. Rien de ce que vous collez n’est envoyé."
TOOLS_LEDE = "De petits vérificateurs pour celles et ceux qui programment avec des agents d’IA et des outils onchain. Chacun fonctionne dans votre navigateur : ce que vous collez ne quitte pas la page."
TOOLS_ALL = "Tous les outils"
TOOLS_CTA_H = "Commencez par la liste de contrôle"
TOOLS_CTA_P = "Les outils repèrent des problèmes. L’Agent Blast Radius Checklist gratuite, de 9 pages, vous aide à cartographier ce que votre agent peut atteindre et à le réduire, avec des fichiers de départ utilisables dès aujourd’hui."
TOOLS_CTA_FINE = "Gratuite sur Gumroad, en anglais. Vous préférez une courte note hebdomadaire ?"
TOOLS_LIST_NAME = "Outils gratuits de PTS"

PRIVACY = (
    '<div class="tool-privacy"><p><strong>Fonctionne dans votre navigateur. Rien n’est envoyé.</strong> '
    "Ce que vous collez reste sur cette page. Rien n’est transmis, enregistré ni journalisé. "
    "La Content-Security-Policy de la page bloque les requêtes réseau des scripts, et vous pouvez le vérifier dans le code source.</p></div>"
    '<noscript><p class="tool-noscript">Cet outil nécessite JavaScript. Il ne contacte jamais aucun serveur : activer les scripts sur cette page est donc sans risque.</p></noscript>'
)

# ----------------------------------------------------------------------------- tools

_DEVTO_MCP = "https://dev.to/paxtechnologyservices/you-approved-that-mcp-tool-how-would-you-know-if-it-changed-33ec"
_DEVTO_APPROVALS = "https://dev.to/paxtechnologyservices/your-claude-code-approvals-can-hold-your-api-keys-check-your-repo-today-4g47"
_DEVTO_BTC = "https://dev.to/paxtechnologyservices/is-bitcoin-freezing-satoshis-coins-what-the-draft-bips-say-down-to-the-script-level-5c41"
_BLOB = "https://github.com/paxtechnologyservices/agent-blast-radius/blob/main/"

TOOLS = {
    "mcp-tool-diff": {
        "slug": "comparateur-outils-mcp",
        "name": "Comparateur de listes d’outils MCP",
        "blurb": "Collez deux résultats de tools/list. Vous verrez ce qui est nouveau, ce qui a été retiré et ce qui a changé, jusqu’à un readOnlyHint inversé.",
        "desc": "Comparateur gratuit de listes d’outils MCP. Collez deux résultats de tools/list ou un lockfile et voyez quels outils sont nouveaux, lesquels ont été retirés et lesquels ont changé, annotations comme readOnlyHint comprises. Fonctionne dans votre navigateur.",
        "ui": """
<div class="tool-shell">
  <div class="tool-grid">
    <div class="tool-field">
      <label class="tool-label" for="mcp-before">Avant : la liste que vous avez approuvée</label>
      <p class="tool-hint" id="mcp-before-hint">Un lockfile de mcp_pin.py ou un résultat de tools/list.</p>
      <textarea id="mcp-before" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-before-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
    <div class="tool-field">
      <label class="tool-label" for="mcp-after">Après : la liste que vous avez maintenant</label>
      <p class="tool-hint" id="mcp-after-hint">Le même serveur, listé de nouveau aujourd’hui.</p>
      <textarea id="mcp-after" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-after-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="mcp-run">Comparer</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-example">Charger un exemple</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-swap">Inverser les côtés</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-clear">Effacer</button>
  </div>
  <div id="mcp-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "Vous avez approuvé un serveur MCP le mois dernier ? Collez la liste que vous avez approuvée et celle qu’il annonce maintenant. Vous verrez ce qui est nouveau, ce qui a disparu et ce qui a changé, y compris un readOnlyHint inversé.",
            "how": [
                "Récupérez la liste que vous avez approuvée. Si vous l’avez épinglée avec <a href=\"%(pin)s\"><code>mcp_pin.py</code></a>, ce lockfile convient tel quel. Sinon, copiez le JSON d’un appel <code>tools/list</code> depuis votre inspecteur MCP ou les journaux de votre client.",
                "Récupérez de la même façon la liste que le serveur annonce aujourd’hui.",
                "Collez la première dans <strong>Avant</strong> et la seconde dans <strong>Après</strong>, puis cliquez sur <strong>Comparer</strong>.",
                "Lisez chaque ligne <strong>NOUVEAU</strong>, <strong>SUPPRIMÉ</strong> et <strong>MODIFIÉ</strong> avant d’approuver de nouveau. Pour une modification, l’encadré montre quel champ a bougé, avec l’ancienne et la nouvelle valeur.",
            ],
            "accepts": "Accepte un lockfile de <code>mcp_pin.py</code>, une réponse JSON-RPC complète, <code>{\"tools\": [...]}</code>, un tableau d’outils ou un document JSON par ligne pour les listes paginées.",
            "checks": [
                "Compare l’objet complet de chaque outil, pas seulement la description. Il compare aussi les annotations comme <code>readOnlyHint</code>, parce que c’est le serveur lui-même qui les déclare et qu’une indication modifiée compte autant qu’une description modifiée.",
                "Traite un nouvel outil comme un échec, au même titre qu’une modification, pour que l’agent ne voie jamais un outil que personne n’a approuvé.",
                "Ignore l’ordre des clés. L’ordre des tableaux compte, comme dans <code>mcp_pin.py</code>.",
            ],
            "limits": [
                "Compare ce que le serveur dit de ses outils. Il n’exécute pas le serveur, et un serveur peut changer ce que fait un outil sans toucher à sa description.",
                "C’est une comparaison, pas un verdict. Une description modifiée peut être inoffensive. C’est vous qui décidez.",
                "Ne voit que ce que vous collez. Pour une liste paginée, collez toutes les pages.",
                "Les annotations sont des indications du serveur. Ne les traitez pas comme un contrôle de sécurité.",
            ],
            "reading": [
                ("Vous avez approuvé cet outil MCP. Comment sauriez-vous s’il avait changé ? (en anglais)", _DEVTO_MCP),
                ("Liste de vérification de sécurité des serveurs MCP", "/articles/mcp-server-security-checklist.html"),
                ("Vous préférez le terminal ? L’outil en ligne de commande mcp-pin (en anglais)", _BLOB + "tools/mcp-pin/README.md"),
            ],
            "cta_h": "Décidez ce que chaque serveur doit pouvoir atteindre",
            "cta_p": "La comparaison vous dit ce qui a changé. L’Agent Blast Radius Checklist gratuite vous aide à décider, dès le départ, ce que chaque serveur MCP, jeton et outil doit pouvoir atteindre. Elle est en anglais.",
        },
    },
    "claude-code-settings-scanner": {
        "slug": "analyseur-configuration-claude-code",
        "name": "Analyseur de configuration de Claude Code",
        "blurb": "Collez settings.json ou settings.local.json. Il signale les règles allow trop larges, les secrets enregistrés et les protections manquantes.",
        "desc": "Analyseur gratuit de configuration de Claude Code. Collez settings.json ou settings.local.json pour repérer les règles allow risquées, les secrets et les règles deny manquantes, avec des règles plus sûres à ajouter. Fonctionne dans votre navigateur.",
        "ui": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="scan-input">Collez votre fichier de paramètres</label>
    <p class="tool-hint" id="scan-hint">Le contenu de .claude/settings.json, .claude/settings.local.json ou ~/.claude/settings.json. JSON brut seulement.</p>
    <textarea id="scan-input" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="scan-hint" placeholder='{"permissions": {"allow": [ ... ]}}'></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="scan-run">Analyser</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-example">Charger un exemple</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-clear">Effacer</button>
  </div>
  <div id="scan-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "Votre fichier de paramètres décide ce que Claude Code exécute sans demander. Collez-le ici pour voir quelles règles allow sont plus larges qu’elles n’en ont l’air, si un secret y a été enregistré et quelles protections manquent.",
            "how": [
                "Ouvrez le fichier à examiner : <code>.claude/settings.json</code> (partagé), <code>.claude/settings.local.json</code> (à vous seulement) ou <code>~/.claude/settings.json</code> (tous les projets).",
                "Copiez tout le fichier dans la zone de texte et cliquez sur <strong>Analyser</strong>.",
                "Travaillez de haut en bas, en commençant par la gravité élevée. Si un secret apparaît, faites-en la rotation avant toute chose.",
                "Fusionnez les règles suggérées avec vos listes actuelles. Ne remplacez pas votre fichier par elles.",
            ],
            "accepts": "La syntaxe des règles a été comparée à la documentation officielle de Claude Code le %(checked)s : <a href=\"%(cc)s/permissions\">permissions</a> et <a href=\"%(cc)s/settings\">paramètres</a>.",
            "checks": [
                "Règles allow très larges : <code>Bash(*)</code>, <code>curl</code> et <code>wget</code>, <code>rm</code>, <code>git push</code>, interpréteurs et exécuteurs, CLI cloud, caractères génériques de <code>WebFetch</code>, chemins de fichiers couvrant tout votre dossier personnel et approbations de serveurs MCP entiers.",
                "Chaînes qui ressemblent à des secrets n’importe où dans le fichier, y compris dans les commandes approuvées et le bloc <code>env</code>. Les correspondances sont affichées en partie masquées.",
                "Règles deny et ask manquantes pour les fichiers secrets, <code>git push</code>, <code>curl</code>, <code>wget</code> et <code>rm -rf</code>, ainsi que les paramètres du sandbox et du mode bypass.",
                "Règles que Claude Code accepte mais n’applique jamais, comme une règle deny <code>Write(path)</code> ou une règle allow qui commence par <code>mcp__*</code>.",
            ],
            "limits": [
                "La vérification suit la documentation et travaille sur le texte de la règle. La documentation précise qu’une règle deny sur une commande n’est pas une frontière de sécurité, parce que des formes comme <code>/usr/bin/curl</code> ou <code>sh -c</code> passent entre les mailles. Activez aussi le sandbox.",
                "Il ne lit qu’un seul fichier. Claude Code combine les paramètres utilisateur, de projet, locaux et gérés : une règle d’un autre fichier peut donc changer le résultat.",
                "La détection de secrets repose sur des motifs. Elle peut manquer des formats maison et signaler des chaînes inoffensives.",
                "Les noms de paramètres changent d’une version à l’autre. Consultez la documentation de la vôtre.",
                "C’est un examen rapide, pas un audit de sécurité.",
            ],
            "reading": [
                ("Vos approbations de Claude Code peuvent contenir vos clés d’API. Vérifiez votre dépôt aujourd’hui (en anglais)", _DEVTO_APPROVALS),
                ("Audit des permissions d’un agent de code en 10 minutes", "/articles/ai-coding-agent-permissions-audit.html"),
                ("Vous préférez le terminal ? L’outil en ligne de commande claude-settings-scan (en anglais)", _BLOB + "tools/claude-settings-scan/README.md"),
            ],
            "cta_h": "Partez d’une valeur par défaut sûre",
            "cta_p": "L’Agent Blast Radius Checklist gratuite comprend un settings.json de départ avec des règles deny, ask et sandbox, et une feuille de travail pour tout ce que l’analyseur ne peut pas voir. Elle est en anglais.",
        },
    },
    "bitcoin-script-type-checker": {
        "slug": "verificateur-type-script-bitcoin",
        "name": "Vérificateur de type de script Bitcoin",
        "blurb": "Collez un scriptPubKey ou une adresse. Vous verrez le type de sortie et si une clé publique se trouve sur la chaîne.",
        "desc": "Vérificateur gratuit de type de script Bitcoin. Collez un scriptPubKey en hex ou une adresse pour voir s’il s’agit de P2PK, P2PKH, P2SH, P2WPKH, P2WSH ou P2TR et si la clé publique est exposée. Fonctionne dans votre navigateur.",
        "ui": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="btc-input">scriptPubKey (hex) ou adresse Bitcoin</label>
    <p class="tool-hint" id="btc-hint">Ne collez jamais une clé privée ni une phrase secrète. Cet outil les refuse, mais aucun site n’en a besoin. Appuyez sur Ctrl+Entrée pour vérifier.</p>
    <textarea id="btc-input" class="tool-input tool-input-short" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="btc-hint" placeholder="76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac"></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="btc-run">Vérifier</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="btc-clear">Effacer</button>
  </div>
  <p class="tool-hint" id="btc-examples-label">Essayez un exemple :</p>
  <div class="tool-examples" id="btc-examples" role="group" aria-labelledby="btc-examples-label"></div>
  <div id="btc-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "Chaque sortie Bitcoin est verrouillée par un script. Collez un scriptPubKey ou une adresse et voyez le type de sortie, et si une clé publique se trouve sur la chaîne ou reste cachée jusqu’à ce que les fonds soient dépensés.",
            "how": [
                "Récupérez un scriptPubKey en hex, par exemple avec <code>bitcoin-cli getrawtransaction &lt;txid&gt; 1</code> (le <code>scriptPubKey.hex</code> d’une sortie) ou depuis la vue de données brutes d’un explorateur de blocs. Ou utilisez une adresse ordinaire.",
                "Collez-le dans la zone de texte et cliquez sur <strong>Vérifier</strong>.",
                "Lisez le type, la ligne d’exposition et la note en dessous. Une adresse est d’abord reconvertie en son script.",
            ],
            "accepts": "Lit P2PK, P2PKH, P2SH, P2WPKH, P2WSH et P2TR, ainsi que le multisig nu et OP_RETURN. Les adresses base58 et bech32 ou bech32m sont vérifiées avec leur somme de contrôle sur mainnet et testnet.",
            "checks": [
                "P2PK et le multisig nu montrent une clé publique dans la sortie dès le départ.",
                "P2TR (taproot) place dès le départ une clé de sortie de 32 octets dans la sortie.",
                "P2PKH et P2WPKH ne contiennent qu’un hash de la clé jusqu’à la première dépense. P2SH et P2WSH contiennent un hash d’un script.",
                "Les formes suivent les modèles que reconnaît Solver() dans Bitcoin Core (<code>src/script/solver.cpp</code>). Le classificateur est un portage de <a href=\"%(blob)stools/classify_spk.py\"><code>classify_spk.py</code></a>, testé avec les mêmes vecteurs et comparé à la version Python.",
            ],
            "limits": [
                "Il ne lit que le script. Il ne voit pas la chaîne et ne peut donc pas savoir si une adresse a déjà dépensé. Une adresse réutilisée peut déjà avoir sa clé publique exposée.",
                "Il reconnaît les formes de script standard. Il n’exécute pas et ne valide pas complètement les scripts, et tout ce qui est inhabituel apparaît comme non standard.",
                "Il ne dit rien sur les soldes, la propriété ou ce que vous devriez faire de vos pièces.",
                "Savoir si les ordinateurs quantiques compteront, et quand, est une question ouverte. Cet outil montre seulement quelles sorties exposent une clé aujourd’hui.",
                "À des fins éducatives seulement. Ne constitue pas un conseil financier.",
            ],
            "reading": [
                ("Bitcoin va-t-il geler les pièces de Satoshi ? Ce que disent les BIP en brouillon, au niveau du script (en anglais)", _DEVTO_BTC),
                ("Vous préférez le terminal ? L’outil en ligne de commande btc-script-type (en anglais)", _BLOB + "tools/btc-script-type/README.md"),
            ],
            "cta_h": "Protégez le portefeuille, ne vous contentez pas de comprendre le script",
            "cta_p": "De faux avis de mise à jour et des liens de drainers atteignent aujourd’hui de vrais portefeuilles. Don't Get Drained est un guide gratuit de PTS, en anglais, pour les repérer avant de signer quoi que ce soit.",
        },
    },
}

from i18n_tool_strings_fr import FR as _FR
from i18n_tool_strings import ROWS as _ROWS

assert len(_FR) == len(_ROWS), (len(_FR), len(_ROWS))
JS_ROWS = [(r[0], typo(f)) for r, f in zip(_ROWS, _FR)]


def _typo_tree(x, skip=("ui", "slug", "reading")):
    if isinstance(x, str):
        return typo(x)
    if isinstance(x, list):
        return [_typo_tree(i) for i in x]
    if isinstance(x, tuple):
        return tuple(_typo_tree(i) if isinstance(i, str) and not i.startswith(("http", "/")) else i for i in x)
    if isinstance(x, dict):
        return {k: (v if k == "slug" else _typo_tree(v)) for k, v in x.items()}
    return x


UI = _typo_tree(UI)
HOME = _typo_tree(HOME)
FAQS = _typo_tree(FAQS)
TOOLS = _typo_tree(TOOLS)
for _n in ("GUIDES_TITLE", "GUIDES_DESC", "GUIDES_LEDE", "GUIDES_MORE_EN", "GUIDES_MORE_LINK", "TOOLS_TITLE", "TOOLS_DESC", "TOOLS_LEDE", "TOOLS_CTA_P", "TOOLS_CTA_FINE", "TOOLS_CTA_H", "TOOLS_ALL", "GUIDES_ALL"):
    globals()[_n] = typo(globals()[_n])
