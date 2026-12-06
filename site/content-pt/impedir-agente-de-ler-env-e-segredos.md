---
title: Como impedir que o seu agente de programação leia .env e segredos
slug: impedir-agente-de-ler-env-e-segredos
source: stop-ai-agent-reading-env-secrets
date: 2026-12-03
updated: 2026-12-05
related: ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,mcp-server-security-checklist
description: Listas deny, arquivos de ignore e sandboxes para Claude Code, Codex e Cursor, com o que cada controle não bloqueia.
---

O vazamento de sempre é sem graça. Um arquivo `.env` está no projeto, um arquivo de configuração local guarda um token de API, ou um agente roda um comando de shell que consegue ler tudo o que o seu usuário lê. Você não precisa de um produto novo para reduzir isso. Precisa dos controles que as suas ferramentas já trazem, usados de propósito e com uma ideia clara dos limites deles.

Esta é uma revisão prática para Claude Code, Codex e Cursor. Os nomes de configurações foram conferidos na documentação oficial em 3 de dezembro de 2026. Confira a sua versão antes de copiar qualquer coisa para produção, e teste primeiro em um projeto que não seja de produção.

## Comece pelo git, para os segredos não saírem do computador

A Apiiro encontrou mais de 100.000 arquivos `.claude/settings.local.json` do Claude Code em repositórios públicos do GitHub, e cerca de 1.100 tinham segredos, segundo [reportagem da Ars Technica de 9 de novembro de 2026](https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/) (em inglês). O Claude Code grava nesse arquivo local algumas aprovações de "não perguntar de novo" ([permissões](https://code.claude.com/docs/pt/permissions)).

Adicione isto hoje ao seu `.gitignore`:

```text
.claude/settings.local.json
.env
.env.*
!.env.example
```

Isso evita um commit. Não impede um agente que já está rodando na pasta. As próximas camadas são as regras deny, os arquivos de ignore e um sandbox.

## Claude Code: negue os arquivos e depois ligue o sandbox

Em `.claude/settings.json` (ou nas suas configurações de usuário, `~/.claude/settings.json`), você pode negar a leitura de arquivos secretos e de alguns comandos perigosos. A referência de configurações da Anthropic mostra este padrão ([referência de configurações](https://code.claude.com/docs/pt/settings-reference)):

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

Dois limites importam, e vêm da mesma documentação:

- As regras deny "não são um bloqueio completo". Elas valem para as ferramentas de arquivo internas e para alguns comandos de Bash, como `cat .env`. Não valem para um script que abre arquivos por conta própria, nem para um comando que lê arquivos sem nomeá-los, como `grep -r pattern .`.
- Uma regra deny de Bash casa com o comando do jeito que o Claude o escreve. `Bash(curl *)` não impede `/usr/bin/curl` nem `sh -c 'curl …'`.

Para uma aplicação no nível do sistema operacional, ative o sandbox ([sandbox](https://code.claude.com/docs/pt/sandboxing)). Onde você coloca estas entradas faz diferença, porque os caminhos do sandbox são resolvidos pelo prefixo ([prefixos de caminho do sandbox](https://code.claude.com/docs/pt/settings-reference)). `~/` é a sua pasta pessoal e `/` é um caminho absoluto, em qualquer arquivo. Um caminho `./` ou um caminho sem prefixo é relativo à raiz do projeto nas configurações do projeto, mas relativo a `~/.claude` nas configurações de usuário.

Assim, o arquivo do projeto pode nomear os arquivos `.env` do projeto:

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

Esse bloco vai no `.claude/settings.json` do seu projeto, onde `./.env` quer dizer `<project>/.env`. Em `~/.claude/settings.json`, o mesmo `./.env` apontaria para dentro de `~/.claude`, então deixe ali só as entradas com `~/`:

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

As regras deny `Read(./.env)` de cima são diferentes. As regras de permissão tratam `./path` como relativo ao diretório atual, então funcionam em qualquer um dos dois arquivos.

O sandbox vem desligado por padrão. Quando ligado, as escritas ficam limitadas, mas as leituras ainda incluem a maior parte da máquina, com `~/.ssh` e `~/.aws/credentials`, a menos que você adicione `filesystem.denyRead`. A rede começa fechada e passa por um proxy. As variáveis de ambiente são herdadas, inclusive os segredos que já estiverem no ambiente do processo.

O sandbox envolve só os comandos de shell. As ferramentas de arquivo internas (Read, Edit, Write, WebFetch), os servidores MCP, os hooks e vários processos auxiliares rodam fora dele. Use regras deny para as ferramentas de arquivo e o sandbox para o shell, as duas coisas juntas.

Você também pode definir `permissions.disableBypassPermissionsMode` como `"disable"` para que ninguém consiga entrar no modo bypass-permissions. Com essa chave, `--dangerously-skip-permissions` é ignorado ([referência de configurações](https://code.claude.com/docs/pt/settings-reference)).

Um arquivo inicial que combina deny, ask, sandbox e bypass desativado está no [repositório inicial de código aberto](https://github.com/paxtechnologyservices/agent-blast-radius).

## Codex: primeiro o sandbox, e a rede desligada a menos que você precise

Os padrões do usuário ficam em `~/.codex/config.toml`. Uma configuração local prudente é um sandbox workspace-write, aprovação sob demanda e sem rede dentro desse sandbox ([noções básicas de configuração](https://developers.openai.com/codex/config-basic), [sandbox](https://developers.openai.com/codex/sandboxing)):

```toml
sandbox_mode = "workspace-write"
approval_policy = "on-request"

[sandbox_workspace_write]
network_access = false
```

O `workspace-write` deixa o agente editar dentro do espaço de trabalho e rodar comandos locais rotineiros dentro desse limite. O `on-request` pergunta quando o agente precisa ir além dele. O `danger-full-access` remove os limites do sistema de arquivos e da rede, e deve ficar desligado em qualquer máquina com credenciais reais.

Se um arquivo antigo ainda tiver `approval_policy = "untrusted"`, remova. O Codex e o ChatGPT Work não aceitam mais esse valor, e ele pode impedir o cliente de iniciar ([aprovações e segurança do agente](https://developers.openai.com/codex/agent-approvals-security)).

## Cursor: arquivos de ignore ajudam, e não são um muro

Crie um `.cursorignore` na raiz do projeto, com a sintaxe do `.gitignore`. O Cursor o usa para bloquear o acesso do Agent, do Tab e das menções com `@` a esses caminhos ([arquivo de ignore](https://cursor.com/docs/reference/ignore-file)).

```text
**/.env
**/.env.*
**/credentials.json
**/secrets.json
**/*.pem
**/*.key
```

O Cursor já ignora por padrão os arquivos `.env*`, junto com as entradas do `.gitignore`. Mesmo assim vale ter um `.cursorignore` para credenciais, chaves e pastas de segredos que não estejam cobertas, e para ter uma regra visível no repositório.

A mesma documentação, e a página de [segurança do agente](https://cursor.com/docs/agent/security) do Cursor, são claras sobre o limite: o `.cursorignore` não bloqueia o terminal nem as ferramentas MCP. Trate os arquivos de ignore como um filtro de contexto, não como uma fronteira de segurança. Mantenha os avisos de aprovação ligados para os comandos de terminal e tenha cuidado com os modos de execução, que o Cursor descreve como proteções de melhor esforço e não como uma fronteira firme.

## Uma ordem de operações curta

1. Adicione o bloco do `.gitignore` e confira que `.env` e `.claude/settings.local.json` não estão no histórico do git.
2. Coloque regras deny e um sandbox inicial nas configurações do Claude Code, ou a configuração do Codex de cima, ou um `.cursorignore` se for a sua ferramenta.
3. Rode o [inventário de 15 minutos](/articles/what-can-your-coding-agent-read.html) (em inglês) no mesmo terminal que você usa com o agente. Confirme as contas e os nomes de variáveis de ambiente que você espera, e só esses.
4. Teste um prompt inofensivo pedindo ao agente para ler `.env`. O que você quer é uma negação, um aviso ou um erro do sandbox, não o conteúdo do arquivo.
5. Repita quando adicionar um servidor MCP, um acesso à nuvem ou um agente novo. A [auditoria de permissões](/pt/guias/auditoria-de-permissoes-agente-de-codigo/) é um complemento de 10 minutos. Para os servidores em si, use o [checklist de segurança para servidores MCP](/pt/guias/seguranca-servidor-mcp-checklist/).

Os modos que pulam todos os avisos, inclusive o bypass-permissions ou um sandbox de acesso total com as aprovações desligadas, só pertencem a um contêiner ou uma máquina virtual descartável que não tenha credenciais de produção.

## Quer o checklist e os arquivos iniciais?

O [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=pt-stop-ai-agent-reading-env-secrets) grátis é uma planilha de 9 páginas mais estes arquivos iniciais. Está no Gumroad e em inglês. Este site não coleta e-mails. Os links para a documentação da OpenAI e do Cursor levam a páginas em inglês.
