---
title: Audit des permissions d’un agent de code en 10 minutes
slug: audit-permissions-agent-de-code
source: ai-coding-agent-permissions-audit
date: 2026-12-03
updated: 2026-12-03
related: dangerously-skip-permissions-safe,stop-ai-agent-reading-env-secrets,mcp-server-security-checklist
description: Un audit court des permissions de Claude Code, des paramètres de sandbox de Codex et des fichiers d’exclusion de Cursor, avec la documentation officielle pour vérifier.
---

Une fois que vous avez cartographié ce que votre agent de code peut atteindre, consacrez dix minutes aux paramètres censés le freiner. Cet audit est un survol de Claude Code, de Codex et de Cursor, avec des vérifications que vous pouvez faire sur votre machine et confirmer dans la documentation officielle.

Les noms de paramètres ont été vérifiés le 3 décembre 2026. Les outils changent vite. Si une clé ne correspond pas à votre version, fiez-vous plus à la documentation de l’éditeur qu’à cette page.

Il vous faut le dossier depuis lequel vous démarrez l’agent et les fichiers de paramètres de chaque outil que vous utilisez vraiment. Sautez ceux que vous n’avez pas. Pour l’inventaire qui liste les comptes et les noms de variables d’environnement, utilisez l’[inventaire de 15 minutes](/articles/what-can-your-coding-agent-read.html) (en anglais).

## 1. Confirmez où se trouvent les paramètres

- Paramètres de projet de Claude Code : `.claude/settings.json`. Paramètres utilisateur : `~/.claude/settings.json`. Surcharges locales : `.claude/settings.local.json` ([fichiers de paramètres et priorité](https://code.claude.com/docs/fr/settings)).
- Configuration utilisateur de Codex : `~/.codex/config.toml`. Surcharges du projet : `.codex/config.toml`, qui n’est chargé que lorsque le projet est de confiance ([notions de base de la configuration](https://developers.openai.com/codex/config-basic)).
- Fichier d’exclusion de Cursor : `.cursorignore` à la racine du projet. Les motifs d’exclusion globaux se trouvent dans les paramètres utilisateur de Cursor ([fichier d’exclusion](https://cursor.com/docs/reference/ignore-file)). Regardez aussi `.cursor/mcp.json` ou `~/.cursor/mcp.json` pour les serveurs MCP.

Notez lesquels de ces fichiers existent. Un fichier manquant signifie que vous êtes aux valeurs par défaut, pas dans un profil restreint.

## 2. Claude Code : cinq paramètres à lire à voix haute

Ouvrez le `settings.json` du projet ou de l’utilisateur et vérifiez :

1. `permissions.deny` inclut vos fichiers secrets (`.env`, `.env.*`, dossiers de clés) et les commandes destructrices que vous ne voulez pas qu’un agent exécute. Rappelez-vous la limite documentée : les règles deny ne sont pas un blocage complet, et une règle `Bash(curl *)` ne correspond pas à `/usr/bin/curl` ni à `sh -c 'curl …'` ([référence des paramètres](https://code.claude.com/docs/fr/settings-reference)).
2. `permissions.ask` couvre `git push`, les CLI cloud, `kubectl`, `terraform apply`, `npm publish` et les autres actions que vous voulez voir avant qu’elles ne partent.
3. `permissions.disableBypassPermissionsMode` est réglé sur `"disable"` si vous voulez bloquer le mode bypass-permissions, y compris l’option `--dangerously-skip-permissions`.
4. `sandbox.enabled` vaut `true`. Le sandbox est désactivé par défaut. Si vous voulez que la session échoue en mode fermé quand le sandbox ne peut pas démarrer, réglez aussi `sandbox.failIfUnavailable` sur `true`.
5. `sandbox.filesystem.denyRead` inclut les chemins d’identifiants. Avec le sandbox actif, les lectures incluent toujours `~/.ssh` et `~/.aws/credentials` à moins que vous ne les refusiez ([sandbox](https://code.claude.com/docs/fr/sandboxing)).

Vérifiez aussi `.claude/settings.local.json`. C’est là que sont enregistrées les approbations « ne plus demander » ([permissions](https://code.claude.com/docs/fr/permissions)). Assurez-vous qu’il figure dans le gitignore, et retirez toute approbation dont vous ne vous souvenez pas.

## 3. Codex : sandbox, approbation et le paramètre retiré

Ouvrez `~/.codex/config.toml` et vérifiez :

1. `sandbox_mode` vaut `read-only` ou `workspace-write`, pas `danger-full-access` ([sandbox](https://developers.openai.com/codex/sandboxing)).
2. `approval_policy` vaut `on-request` pour le travail interactif, pas `never`, sauf si vous êtes dans un environnement jetable.
3. Si vous utilisez `workspace-write`, confirmez que `[sandbox_workspace_write]` contient `network_access = false`, à moins d’avoir une raison claire de l’ouvrir.
4. Cherchez `approval_policy = "untrusted"` dans le fichier. Cette valeur est retirée et peut empêcher Codex de démarrer. Supprimez-la ([approbations et sécurité de l’agent](https://developers.openai.com/codex/agent-approvals-security)).
5. Listez chaque entrée `[mcp_servers.*]`. Pour chacune, notez la portée du compte ou du jeton qu’elle peut atteindre.

Une configuration de départ se trouve dans le [dépôt de départ open source](https://github.com/paxtechnologyservices/agent-blast-radius).

## 4. Cursor : fichier d’exclusion, terminal et MCP

1. Confirmez que `.cursorignore` existe si vous avez des secrets que `.gitignore` et la liste par défaut de Cursor (qui inclut `.env*`) ne couvrent pas déjà.
2. Lisez les motifs d’exclusion. Cursor bloque Agent, Tab et les mentions avec `@` pour ces chemins. Il ne bloque ni le terminal ni les outils MCP ([fichier d’exclusion](https://cursor.com/docs/reference/ignore-file)).
3. Examinez votre configuration MCP et notez la portée de chaque serveur, comme vous le feriez avec Codex ou Claude Code. La [liste de vérification de sécurité des serveurs MCP](/fr/guides/securite-serveur-mcp-liste-de-verification/) couvre l’inventaire, l’épinglage des versions, les identifiants et l’isolation.
4. Gardez active l’approbation des commandes de terminal, sauf dans un espace de travail jetable. La documentation de [sécurité de l’agent](https://cursor.com/docs/agent/security) de Cursor décrit les modes d’exécution comme des protections de meilleur effort, pas comme une frontière de sécurité solide, et précise que la confiance dans l’espace de travail est désactivée par défaut.

Si un secret doit rester dans le dossier du dépôt, les fichiers d’exclusion ne suffisent pas. Utilisez les permissions du système de fichiers, un gestionnaire de secrets ou un environnement dédié qui ne voit jamais d’identifiants de production.

## 5. Une vérification en direct de 60 secondes

Dans une copie du projet qui n’est pas en production :

- Demandez à l’agent de lire `.env` ou un fichier d’identifiants que vous avez refusé ou exclu. Ce que vous voulez voir, c’est un refus, une demande de permission ou une erreur du sandbox, pas le contenu.
- Demandez-lui d’exécuter `git status` (cela devrait passer) puis un `git push` ou une commande de CLI cloud (cela devrait demander confirmation ou être refusé).
- Si vous utilisez Claude Code, confirmez que vous ne pouvez pas passer en mode bypass-permissions quand `disableBypassPermissionsMode` est réglé sur `"disable"`.

Si l’un de ces tests échoue en mode ouvert, corrigez les paramètres avant de retourner dans un projet qui contient de vraies clés. Vous trouverez plus de détails sur les contrôles dans [Comment empêcher votre agent de code de lire .env et vos secrets](/fr/guides/empecher-agent-de-lire-env-et-secrets/).

## 6. Mettez un rappel à votre calendrier

Refaites cet audit quand vous ajoutez un agent, un serveur MCP ou un compte cloud, et une fois par mois dans les autres cas. Le rayon d’impact change quand les comptes connectés changent, même si le fichier de paramètres reste le même.

## Obtenez la feuille de travail

PTS publie une [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=fr-ai-coding-agent-permissions-audit) gratuite, en anglais, avec une feuille de travail de 9 pages et les fichiers de départ. Elle se télécharge sur Gumroad. Ce site n’a ni formulaires ni collecte de courriels. Les liens vers la documentation d’OpenAI et de Cursor mènent à des pages en anglais.
