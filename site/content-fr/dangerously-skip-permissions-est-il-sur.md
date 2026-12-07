---
title: --dangerously-skip-permissions est-il sûr ? Claude Code et Codex sans demandes de permission
slug: dangerously-skip-permissions-est-il-sur
source: dangerously-skip-permissions-safe
date: 2026-12-03
updated: 2026-12-03
related: ai-coding-agent-permissions-audit,stop-ai-agent-reading-env-secrets,mcp-server-security-checklist
description: Ce que le mode bypass de Claude Code et l’option yolo de Codex désactivent vraiment, ce qui continue de vous protéger et une façon plus sûre de voir moins de demandes de confirmation.
---

Réponse courte : pas sur votre machine de tous les jours. Anthropic et OpenAI le disent dans leur propre documentation, et les raisons sont concrètes. Ce guide montre ce que désactivent les interrupteurs « ignorer toutes les confirmations », ce qui continue de s’appliquer et comment réduire la lassitude face aux demandes sans confier tout votre compte à l’agent.

## Ce que fait le mode bypass de Claude Code

Claude Code propose plusieurs modes de permissions. Le plus permissif est `bypassPermissions`. Le tableau d’Anthropic indique que ce qui s’exécute sans demander est « Tout », et que son meilleur usage est « Conteneurs et VM isolés uniquement » ([modes de permissions](https://code.claude.com/docs/fr/permission-modes)).

On l’active au démarrage, avec `claude --permission-mode bypassPermissions` ou avec l’ancienne option `--dangerously-skip-permissions`. Vous ne pouvez pas passer à ce mode depuis une session démarrée sans lui.

La documentation contient un avertissement clair : `bypassPermissions` « n’offre aucune protection contre l’injection de prompt ou les actions involontaires ». L’injection de prompt se produit quand un texte que l’agent lit, comme une page web, un ticket ou un fichier d’un dépôt que vous venez de cloner, contient des instructions que l’agent suit ensuite. Quand les confirmations sont désactivées, rien ne l’arrête.

## Ce qui s’applique encore en mode bypass

Tout ne s’éteint pas. Selon cette même page :

- Les règles deny continuent de bloquer dans tous les modes, y compris `bypassPermissions`.
- Les règles allow n’ont aucun effet dans ce mode, puisque tout est déjà autorisé.
- Les outils qui correspondent à une règle ask explicite demandent toujours confirmation.
- Les suppressions reconnues avec `rm` et `rmdir` sur des chemins critiques demandent toujours confirmation.

C’est pourquoi une liste deny dans vos paramètres reste utile même si vous comptez travailler sans confirmations. Gardez en tête ses limites : les règles deny couvrent les outils intégrés de Claude et certaines commandes shell, pas toutes les façons dont un script peut lire un fichier. Ce qui impose des limites au niveau du système d’exploitation, c’est le sandbox. Vous trouverez plus de détails dans [Comment empêcher votre agent de code de lire .env et vos secrets](/fr/guides/empecher-agent-de-lire-env-et-secrets/).

## Les protections intégrées autour de l’interrupteur

Claude Code ajoute quelques protections de son cru :

- Sous Linux et macOS, il refuse de démarrer en mode bypass en tant que root ou avec `sudo`. Cette vérification est ignorée dans un sandbox reconnu. Pour les exécutions autonomes dans un conteneur, Anthropic renvoie vers sa configuration de dev container, qui exécute Claude Code sous un utilisateur sans privilèges ([documentation du dev container](https://code.claude.com/docs/fr/devcontainer)).
- Un dépôt ne peut pas l’activer à votre place. Si `"bypassPermissions"` apparaît comme `defaultMode` dans `.claude/settings.json` ou dans `.claude/settings.local.json`, il n’a aucun effet et la session démarre en mode manuel.
- Les administrateurs peuvent bloquer complètement ce mode en réglant `permissions.disableBypassPermissionsMode` sur `"disable"` dans les paramètres gérés.

## Une voie du milieu : moins de demandes sans bypass

Si votre vrai problème est « trop de demandes de confirmation », Anthropic suggère le mode auto. Dans ce mode, un second modèle, le classificateur, examine les actions à votre place, avec des vérifications de sécurité en arrière-plan. La documentation indique que, depuis la version v2.1.283 de Claude Code, c’est le mode de départ des sessions interactives de terminal et de VS Code, et que les versions antérieures l’utilisent pour certains forfaits payants. Vérifiez votre version et votre mode avec `Shift+Tab`.

Autres options de la même page :

- `acceptEdits` : les modifications de fichiers et les commandes courantes du système de fichiers s’exécutent sans demander, et tout le reste demande toujours. C’est un bon choix quand vous allez de toute façon relire le diff.
- `plan` : l’agent explore et propose, sans modifier votre code source.
- `dontAsk` : tout ce qui demanderait une confirmation est refusé, ce qui est utile pour une CI très restreinte.

## Ce que fait l’équivalent de Codex

Codex a deux couches distinctes : un mode de sandbox (ce qu’il peut faire techniquement) et une politique d’approbation (quand il doit demander). Cette séparation donne une distinction utile ([approbations et sécurité de l’agent](https://developers.openai.com/codex/agent-approvals-security)).

- `--ask-for-approval never` (ou `-a never`) arrête seulement les questions. Cette option fonctionne avec tous les modes de sandbox : `--sandbox workspace-write --ask-for-approval never` garde donc actif le sandbox du système d’exploitation.
- `--dangerously-bypass-approvals-and-sandbox`, alias `--yolo`, est différent. La documentation le décrit comme « No sandbox; no approvals (not recommended) ». C’est l’équivalent de `--sandbox danger-full-access` sans aucune confirmation.

Si vous voulez moins d’interruptions, changez le côté approbation et gardez le sandbox. La documentation décrit aussi une politique d’approbation granulaire, qui garde certaines catégories de demandes interactives et refuse les autres, et un mode de révision automatique qui envoie les demandes d’approbation admissibles à un agent réviseur plutôt qu’à vous.

Une autre règle de Codex à connaître : les appels destructeurs vers des applications ou des outils MCP exigent toujours une approbation quand l’outil déclare une annotation destructrice, sauf s’il déclare aussi une annotation de lecture seule.

## Quand le mode sans confirmation est raisonnable

Les deux éditeurs pointent vers le même endroit : un environnement isolé. OpenAI note que, dans un conteneur, `danger-full-access` peut être nécessaire, parce que le sandbox Linux peut ne pas démarrer sous Docker ; la frontière devient alors le conteneur. L’éditeur avertit aussi qu’un projet malveillant peut exfiltrer tout ce qui est accessible dans le dev container, y compris les identifiants de Codex : n’utilisez donc ce modèle qu’avec des dépôts de confiance.

Notre liste de contrôle pour un environnement jetable, fondée sur ces avertissements :

1. Utilisez un conteneur ou une machine virtuelle que vous pouvez supprimer. N’utilisez pas la session de votre portable de tous les jours.
2. N’y mettez que le dossier du projet. Ne montez pas `~/.ssh`, `~/.aws`, `~/.kube` ni la configuration de votre CLI cloud.
3. Donnez-lui un jeton à portée étroite et à courte durée de vie pour cette seule tâche, jamais un accès administrateur ni des identifiants de production.
4. Gardez le dépôt de confiance. Ne pointez pas un agent sans confirmations vers du code que vous venez de cloner d’un inconnu.
5. Limitez l’accès réseau sortant si vous le pouvez, parce que c’est par là que sortent les données.
6. Révisez le résultat comme n’importe quelle autre demande de fusion (pull request) avant qu’il s’approche de `main`.

## Réponse rapide selon votre situation

- Machine de tous les jours : restez au mode par défaut ou au mode auto, gardez une liste deny et activez le sandbox.
- Vous voulez moins de demandes : essayez le mode auto, `acceptEdits` ou Codex avec `on-request` et `workspace-write`.
- Travail sans surveillance ou par lots : un conteneur ou une machine virtuelle jetable, sans identifiants de production et avec un seul dépôt de confiance.

Pour voir ce que votre agent pourrait atteindre aujourd’hui, faites l’[inventaire de 15 minutes](/articles/what-can-your-coding-agent-read.html) (en anglais). Pour les paramètres eux-mêmes, consultez l’[audit de permissions en 10 minutes](/fr/guides/audit-permissions-agent-de-code/). Si votre agent utilise aussi des serveurs MCP, lisez la [liste de vérification de sécurité des serveurs MCP](/fr/guides/securite-serveur-mcp-liste-de-verification/).

Les noms de paramètres et d’options de cet article ont été comparés à la documentation officielle de Claude Code et de Codex le 3 décembre 2026. Les outils changent vite : vérifiez donc votre version. Les liens vers la documentation d’OpenAI mènent à des pages en anglais.

## Vous voulez la liste de contrôle ?

PTS a écrit une liste de contrôle gratuite de 9 pages, avec une feuille de travail et des fichiers de départ pour Claude Code et Codex. Elle est en anglais : [Agent Blast Radius Checklist sur Gumroad](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=fr-dangerously-skip-permissions-safe).
