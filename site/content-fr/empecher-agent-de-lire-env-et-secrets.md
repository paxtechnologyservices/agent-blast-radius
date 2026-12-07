---
title: Comment empêcher votre agent de code de lire .env et vos secrets
slug: empecher-agent-de-lire-env-et-secrets
source: stop-ai-agent-reading-env-secrets
date: 2026-12-03
updated: 2026-12-05
related: ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,mcp-server-security-checklist
description: Listes deny, fichiers d’exclusion et sandboxes pour Claude Code, Codex et Cursor, avec ce que chaque contrôle ne bloque pas.
---

La fuite habituelle est banale. Un fichier `.env` traîne dans le projet, un fichier de paramètres local garde un jeton d’API, ou un agent exécute une commande shell qui peut lire tout ce que lit votre utilisateur. Vous n’avez pas besoin d’un nouveau produit pour réduire ce risque. Il vous faut les contrôles que vos outils offrent déjà, utilisés à dessein et avec une idée claire de leurs limites.

Voici un tour d’horizon pratique pour Claude Code, Codex et Cursor. Les noms de paramètres ont été comparés à la documentation officielle le 3 décembre 2026. Vérifiez votre version avant de copier quoi que ce soit en production, et essayez d’abord sur un projet qui n’est pas en production.

## Commencez par git, pour que les secrets ne quittent pas la machine

Apiiro a trouvé plus de 100 000 fichiers `.claude/settings.local.json` de Claude Code dans des dépôts GitHub publics, et environ 1100 contenaient des secrets, selon [Ars Technica le 9 novembre 2026](https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/) (en anglais). Claude Code enregistre dans ce fichier local certaines approbations « ne plus demander » ([permissions](https://code.claude.com/docs/fr/permissions)).

Ajoutez ceci dès aujourd’hui à votre `.gitignore` :

```text
.claude/settings.local.json
.env
.env.*
!.env.example
```

Cela évite un commit. Cela n’arrête pas un agent déjà en cours d’exécution dans le dossier. Les couches suivantes sont les règles deny, les fichiers d’exclusion et un sandbox.

## Claude Code : refusez les fichiers, puis activez le sandbox

Dans `.claude/settings.json` (ou dans vos paramètres utilisateur, `~/.claude/settings.json`), vous pouvez refuser la lecture des fichiers secrets et de certaines commandes dangereuses. La référence des paramètres d’Anthropic montre ce modèle ([référence des paramètres](https://code.claude.com/docs/fr/settings-reference)) :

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

Deux limites comptent, et elles viennent de la même documentation :

- Les règles deny ne constituent pas un blocage complet. Elles s’appliquent aux outils de fichiers intégrés et à certaines commandes Bash, comme `cat .env`. Elles ne s’appliquent pas à un script qui ouvre des fichiers de lui-même, ni à une commande qui lit des fichiers sans les nommer, comme `grep -r pattern .`.
- Une règle deny de Bash correspond à la commande telle que Claude l’écrit. `Bash(curl *)` n’arrête pas `/usr/bin/curl` ni `sh -c 'curl …'`.

Pour une application au niveau du système d’exploitation, activez le sandbox ([sandbox](https://code.claude.com/docs/fr/sandboxing)). L’endroit où vous placez ces entrées compte, car les chemins du sandbox sont résolus selon leur préfixe ([préfixes de chemin du sandbox](https://code.claude.com/docs/fr/settings-reference)). `~/` désigne votre dossier personnel et `/` un chemin absolu, dans n’importe quel fichier. Un chemin `./` ou un chemin sans préfixe est relatif à la racine du projet dans les paramètres du projet, mais relatif à `~/.claude` dans les paramètres utilisateur.

Ainsi, le fichier du projet peut nommer les fichiers `.env` du projet :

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

Ce bloc va dans le `.claude/settings.json` de votre projet, où `./.env` signifie `<project>/.env`. Dans `~/.claude/settings.json`, le même `./.env` pointerait à l’intérieur de `~/.claude` : n’y laissez donc que les entrées en `~/` :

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

Les règles deny `Read(./.env)` plus haut sont différentes. Les règles de permissions traitent `./path` comme relatif au répertoire courant : elles fonctionnent donc dans l’un ou l’autre fichier.

Le sandbox est désactivé par défaut. Une fois actif, les écritures sont limitées, mais les lectures incluent toujours la plus grande partie de la machine, avec `~/.ssh` et `~/.aws/credentials`, à moins d’ajouter `filesystem.denyRead`. Le réseau démarre fermé et passe par un proxy. Les variables d’environnement sont héritées, y compris les secrets déjà présents dans l’environnement du processus.

Le sandbox n’enveloppe que les commandes shell. Les outils de fichiers intégrés (Read, Edit, Write, WebFetch), les serveurs MCP, les hooks et plusieurs processus auxiliaires s’exécutent en dehors. Utilisez les règles deny pour les outils de fichiers et le sandbox pour le shell, les deux ensemble.

Vous pouvez aussi régler `permissions.disableBypassPermissionsMode` sur `"disable"` pour que personne ne puisse entrer en mode bypass-permissions. Avec cette clé, `--dangerously-skip-permissions` est ignoré ([référence des paramètres](https://code.claude.com/docs/fr/settings-reference)).

Un fichier de départ qui combine deny, ask, sandbox et bypass désactivé se trouve dans le [dépôt de départ open source](https://github.com/paxtechnologyservices/agent-blast-radius).

## Codex : d’abord le sandbox, et le réseau coupé sauf besoin

Les valeurs par défaut de l’utilisateur se trouvent dans `~/.codex/config.toml`. Une configuration locale prudente est un sandbox workspace-write, une approbation sur demande et aucun réseau dans ce sandbox ([notions de base de la configuration](https://developers.openai.com/codex/config-basic), [sandbox](https://developers.openai.com/codex/sandboxing)) :

```toml
sandbox_mode = "workspace-write"
approval_policy = "on-request"

[sandbox_workspace_write]
network_access = false
```

`workspace-write` permet à l’agent de modifier à l’intérieur de l’espace de travail et d’exécuter les commandes locales courantes dans cette limite. `on-request` demande quand l’agent doit en sortir. `danger-full-access` supprime les limites du système de fichiers et du réseau, et doit rester désactivé sur toute machine qui détient de vrais identifiants.

Si un ancien fichier contient encore `approval_policy = "untrusted"`, supprimez-le. Codex et ChatGPT Work ne prennent plus en charge cette valeur, et elle peut empêcher le client de démarrer ([approbations et sécurité de l’agent](https://developers.openai.com/codex/agent-approvals-security)).

## Cursor : les fichiers d’exclusion aident, mais ce n’est pas un mur

Créez un `.cursorignore` à la racine du projet, avec la syntaxe de `.gitignore`. Cursor l’utilise pour bloquer l’accès de Agent, de Tab et des mentions avec `@` à ces chemins ([fichier d’exclusion](https://cursor.com/docs/reference/ignore-file)).

```text
**/.env
**/.env.*
**/credentials.json
**/secrets.json
**/*.pem
**/*.key
```

Cursor ignore déjà par défaut les fichiers `.env*`, ainsi que les entrées de `.gitignore`. Il vaut tout de même la peine d’ajouter un `.cursorignore` pour les identifiants, les clés et les dossiers de secrets qui ne sont pas couverts, et pour avoir une règle visible dans le dépôt.

La même documentation, et la page de [sécurité de l’agent](https://cursor.com/docs/agent/security) de Cursor, sont claires sur la limite : `.cursorignore` ne bloque ni le terminal ni les outils MCP. Traitez les fichiers d’exclusion comme un filtre de contexte, pas comme une frontière de sécurité. Gardez actives les demandes d’approbation pour les commandes de terminal et soyez prudent avec les modes d’exécution, que Cursor décrit comme des protections de meilleur effort et non comme une frontière solide.

## Un ordre des opérations court

1. Ajoutez le bloc de `.gitignore` et vérifiez que `.env` et `.claude/settings.local.json` ne sont pas déjà dans l’historique git.
2. Mettez des règles deny et un sandbox de départ dans les paramètres de Claude Code, ou la configuration Codex ci-dessus, ou un `.cursorignore` si c’est votre outil.
3. Faites l’[inventaire de 15 minutes](/articles/what-can-your-coding-agent-read.html) (en anglais) dans le même terminal que celui que vous utilisez avec l’agent. Confirmez les comptes et les noms de variables d’environnement que vous attendez, et seulement ceux-là.
4. Essayez un prompt inoffensif qui demande à l’agent de lire `.env`. Ce que vous voulez voir, c’est un refus, une demande de confirmation ou une erreur du sandbox, pas le contenu du fichier.
5. Recommencez quand vous ajoutez un serveur MCP, un accès cloud ou un nouvel agent. L’[audit de permissions](/fr/guides/audit-permissions-agent-de-code/) est un complément de 10 minutes. Pour les serveurs eux-mêmes, utilisez la [liste de vérification de sécurité des serveurs MCP](/fr/guides/securite-serveur-mcp-liste-de-verification/).

Les modes qui ignorent toutes les confirmations, y compris bypass-permissions ou un sandbox en accès total avec les approbations désactivées, n’ont leur place que dans un conteneur ou une machine virtuelle jetable sans identifiants de production.

## Vous voulez la liste de contrôle et les fichiers de départ ?

L’[Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=fr-stop-ai-agent-reading-env-secrets) gratuite est une feuille de travail de 9 pages accompagnée de ces fichiers de départ. Elle est sur Gumroad et en anglais. Ce site ne collecte pas de courriels. Les liens vers la documentation d’OpenAI et de Cursor mènent à des pages en anglais.
