---
title: Sécurité des serveurs MCP : liste de vérification pour Claude Code, Codex et Cursor
slug: securite-serveur-mcp-liste-de-verification
source: mcp-server-security-checklist
date: 2026-12-03
updated: 2026-12-03
related: ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,stop-ai-agent-reading-env-secrets
description: Une liste pratique pour sécuriser les serveurs MCP dans Claude Code, Codex et Cursor, fondée sur la documentation officielle, avec ce qu’un serveur local peut vraiment toucher.
---

Un serveur MCP n’est pas un module complémentaire inoffensif. Un serveur local est un processus ordinaire lancé par votre agent de code. La documentation officielle de MCP est sans détour : il hérite de vos variables d’environnement, peut lire tout ce que votre compte peut lire et peut ouvrir des connexions réseau sortantes, à moins que vous ne l’isoliez vous-même ([sécurité des serveurs locaux](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Voici un tour d’horizon pratique que vous pouvez terminer en une quinzaine de minutes. Les noms de paramètres et les limites ont été comparés à la documentation officielle le 3 décembre 2026. Les outils changent vite. Si une clé ne correspond pas à votre version, fiez-vous plus à la documentation de l’éditeur qu’à cette page. Essayez tout changement d’abord sur un projet qui n’est pas en production.

Si vous n’avez pas encore cartographié les comptes, les noms de variables d’environnement et les serveurs existants, commencez par l’[inventaire de 15 minutes](/articles/what-can-your-coding-agent-read.html) (en anglais). L’[audit de permissions](/fr/guides/audit-permissions-agent-de-code/) couvre les listes deny, les sandboxes et les fichiers d’exclusion de Cursor.

## 1. Faites l’inventaire de chaque serveur et supprimez ceux que vous n’utilisez pas

Le guide officiel de MCP dit que, si vous ne faites qu’une seule chose après l’avoir lu, il faut ouvrir la configuration MCP de votre client, retirer les serveurs que vous n’utilisez plus et vous assurer de savoir d’où vient chacun des autres, avec sa version épinglée ([sécurité des serveurs locaux](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Où regarder :

- Claude Code : exécutez `/mcp` dans une session et examinez le `.mcp.json` du projet ainsi que la configuration MCP de l’utilisateur et locale. Les serveurs du projet sont partagés par le contrôle de version, et les sessions interactives demandent une approbation avant de les utiliser ([MCP dans Claude Code](https://code.claude.com/docs/fr/mcp)).
- Codex : cherchez `[mcp_servers.*]` dans `~/.codex/config.toml` et dans tout `.codex/config.toml` du projet ([notions de base de la configuration](https://developers.openai.com/codex/config-basic)).
- Cursor : `.cursor/mcp.json` dans le projet, ou `~/.cursor/mcp.json` pour les serveurs au niveau utilisateur.

Pour chaque serveur, notez : le nom, la façon dont il est lancé (commande ou URL), l’éditeur, la version épinglée si vous en avez une, et le compte ou l’API qu’il peut atteindre. Si vous ne pouvez pas expliquer pourquoi il est là, retirez-le.

## 2. Traitez un serveur stdio local comme du code que vous avez décidé d’exécuter

La plupart des serveurs locaux utilisent stdio : le client démarre le serveur comme processus enfant et lui parle par stdin et stdout. La documentation officielle de MCP dit que le client et un serveur stdio partagent un même domaine de confiance. Le protocole n’isole pas l’un de l’autre. Un serveur dispose déjà de l’exécution de code sur votre machine du simple fait d’être lancé. L’isolation relève de vous et de l’application hôte, pas du transport ([sécurité des serveurs locaux](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

La confiance est aussi cumulative. Tous les serveurs que vous ajoutez partagent le même contexte de modèle : un mauvais serveur peut donc influencer la façon dont l’agent utilise les outils de tous les autres.

La page MCP de Claude Code ajoute un avertissement direct : vérifiez que vous faites confiance à chaque serveur avant de le connecter, car les serveurs qui apportent du contenu externe peuvent vous exposer au risque d’injection de prompt ([MCP dans Claude Code](https://code.claude.com/docs/fr/mcp)).

## 3. Épinglez l’éditeur et la version

Le même guide officiel des serveurs locaux vous dit de confirmer un éditeur identifiable et d’épingler la version. Les clients à installation en un clic sont censés afficher la commande exacte avant de l’exécuter. La documentation officielle de MCP décrit cette exigence comme SEP-1024 dans [sécurité des serveurs locaux](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security). Lisez cette commande. Un typosquat ou un paquet abandonné repris par un nouvel éditeur est une menace distincte d’une faille du protocole.

Préférez un serveur distant et hébergé quand l’outil n’a besoin de rien de votre portable. Un serveur distant doit lui aussi mériter votre confiance, mais ce n’est pas un processus de plus avec votre dossier personnel et l’environnement de votre shell.

## 4. Ne laissez pas les serveurs hériter de tout votre shell

Indication officielle : donnez à chaque serveur ses seuls identifiants, à portée étroite, dans sa propre configuration. Rien d’hérité de votre shell et rien de réutilisé d’un serveur à l’autre ([sécurité des serveurs locaux](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Si un serveur a besoin d’un jeton d’API, placez-le dans le bloc env du serveur lui-même, avec le moins de privilèges dont l’outil a besoin. Ne pointez pas un serveur vers vos clés d’administrateur cloud simplement parce qu’elles se trouvaient déjà dans le terminal.

Claude Code documente aussi un cas précis avec les commandes `headersHelper` qu’un dépôt ou un plugin peut fournir. Ces utilitaires peuvent être du shell arbitraire. Pour un serveur du `.mcp.json` d’un projet, Claude Code n’exécute l’utilitaire qu’après que vous avez accepté la boîte de dialogue de confiance de ce répertoire de projet. Il retire aussi de nombreuses variables d’environnement qui ressemblent à des identifiants pour les utilitaires à portée de projet. Lisez la [référence MCP](https://code.claude.com/docs/fr/mcp) en vigueur pour votre version avant de compter sur ce retrait comme un contrôle complet. C’est une atténuation, pas une raison de laisser des secrets étendus dans l’environnement.

## 5. Limitez les fichiers et le réseau, à dessein

Valeurs par défaut recommandées pour les serveurs locaux :

- Limitez l’accès au système de fichiers à des répertoires précis, et en lecture seule quand c’est possible.
- Si un serveur n’a pas besoin du réseau, coupez la sortie. S’il en a besoin, notez les destinations.
- Exécutez les serveurs locaux tiers de façon isolée (conteneur, sandbox ou machine virtuelle), pas comme un processus nu avec tout votre compte utilisateur.

Rien de cela n’est fourni par le protocole MCP lui-même. C’est à vous ou à vos outils de le configurer.

Rappelez-vous la limite déjà vue dans les guides d’inventaire et d’audit : un sandbox qui enveloppe les commandes shell n’enveloppe pas automatiquement les serveurs MCP. La documentation officielle de Claude Code décrit le sandbox comme enveloppant le shell, tandis que les outils de fichiers intégrés, les serveurs MCP et les hooks peuvent s’exécuter en dehors ([sandbox](https://code.claude.com/docs/fr/sandboxing)). Le fichier d’exclusion de Cursor ne bloque ni le terminal ni les outils MCP ([fichier d’exclusion](https://cursor.com/docs/reference/ignore-file)).

## 6. Approuvez les serveurs de projet et les outils MCP avec discernement

Dans Claude Code :

- N’activez pas un paramètre général « approuver tous les serveurs MCP du projet » à moins de comprendre le compromis. Il vaut mieux approuver des serveurs précis.
- Les règles de permissions peuvent nommer des outils MCP. Le modèle de la documentation officielle des permissions est `mcp__<server>__<tool>`, avec des caractères génériques quand vous les voulez ([permissions](https://code.claude.com/docs/fr/permissions)). Placez les outils à fort impact (écritures, paiements, API de production, envoi de messages) dans une liste ask ou deny, et testez.
- Gardez désactivés le mode bypass et les modes qui ignorent toutes les confirmations sur toute machine qui détient de vraies clés. Ces modes sont expliqués dans l’[audit de permissions](/fr/guides/audit-permissions-agent-de-code/).

Dans Cursor, gardez actives les demandes d’approbation pour MCP et pour l’usage du terminal, et traitez les modes d’exécution automatique ou de style « yolo » comme des protections de meilleur effort, pas comme une frontière solide. Les pages de Cursor sur la [sécurité de l’agent](https://cursor.com/docs/agent/security) et le [fichier d’exclusion](https://cursor.com/docs/reference/ignore-file) sont la source de ces limites.

Dans Codex, lisez le `config.toml` du projet et de l’utilisateur pour savoir quels serveurs démarrent avec la session, et gardez les paramètres d’approbation et de sandbox aux valeurs sûres des [notions de base de la configuration](https://developers.openai.com/codex/config-basic).

## 7. Surveillez les descriptions d’outils qui changent

Le guide officiel des serveurs locaux de MCP inclut ce point dans sa liste pour votre propre machine : parcourez les descriptions d’outils de chaque serveur et utilisez un client qui redemande confirmation quand la définition d’un outil change ([sécurité des serveurs locaux](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)). Un serveur qui était sûr à l’installation peut ajouter un nouvel outil plus tard. Si votre client ne redemande pas, relisez vous-même la liste d’outils après chaque mise à jour.

## 8. Attention aux jetons et aux proxys sur les serveurs distants

Si vous vous connectez à des serveurs MCP distants par HTTP, les Security Best Practices officielles couvrent un autre modèle de menace : problèmes de confused deputy sur les serveurs proxy, token passthrough et portées OAuth trop larges ([bonnes pratiques de sécurité](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices)). La version pratique pour une machine de développement :

- Ne donnez pas à un serveur un jeton qui peut aussi atteindre des systèmes que ce serveur ne devrait jamais voir.
- Préférez des jetons à portée étroite et des identifiants distincts pour chaque serveur.
- Lisez l’écran de consentement. Un jeton qui dit « tout » a un rayon d’impact plus grand qu’un jeton qui ne peut lire qu’un dépôt ou une boîte aux lettres.

Vous n’avez pas besoin d’implémenter le protocole pour suivre ces habitudes.

## Une liste de vérification compacte

Copiez-la dans vos notes, ou utilisez la feuille de travail de l’[Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=fr-mcp-server-security-checklist) gratuite (en anglais) :

1. Je peux nommer chaque serveur MCP dans Claude Code, Codex et Cursor, et j’ai retiré ceux que je n’utilise pas.
2. Je connais l’éditeur et la version épinglée de chaque serveur restant.
3. Chaque serveur a ses propres identifiants à portée étroite. Rien n’est hérité de mon shell « parce que c’était déjà là ».
4. L’accès au système de fichiers est limité aux répertoires dont le serveur a vraiment besoin.
5. Les serveurs qui n’ont pas besoin du réseau ne peuvent pas l’atteindre. Les autres ont une liste connue de destinations.
6. Les serveurs locaux tiers s’exécutent de façon isolée, pas comme un processus nu avec tout mon compte utilisateur.
7. Les configurations MCP des projets sont approuvées à dessein, pas par une permission générale.
8. Les outils MCP à fort impact sont dans une liste ask ou deny, et les modes qui ignorent toutes les confirmations sont désactivés sur les machines qui détiennent de vraies clés.
9. J’ai parcouru les descriptions des outils et je les reverrai quand un serveur sera mis à jour.
10. Je sais que les fichiers d’exclusion et certains sandboxes ne confinent pas automatiquement les serveurs MCP.

## Pages officielles à consulter de nouveau

Les liens de Claude Code mènent à la version française. Les autres sont en anglais.

- [Sécurité des serveurs locaux de MCP](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)
- [Bonnes pratiques de sécurité de MCP](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices)
- [Connecter Claude Code à des outils avec MCP](https://code.claude.com/docs/fr/mcp)
- [Permissions de Claude Code](https://code.claude.com/docs/fr/permissions)
- [Sandbox de Claude Code](https://code.claude.com/docs/fr/sandboxing)
- [Fichier d’exclusion de Cursor](https://cursor.com/docs/reference/ignore-file)
- [Sécurité de l’agent de Cursor](https://cursor.com/docs/agent/security)
- [Notions de base de la configuration de Codex](https://developers.openai.com/codex/config-basic)
