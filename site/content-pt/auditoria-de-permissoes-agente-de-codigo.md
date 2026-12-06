---
title: Auditoria de permissões de um agente de programação em 10 minutos
slug: auditoria-de-permissoes-agente-de-codigo
source: ai-coding-agent-permissions-audit
date: 2026-12-03
updated: 2026-12-03
related: dangerously-skip-permissions-safe,stop-ai-agent-reading-env-secrets,mcp-server-security-checklist
description: Uma auditoria rápida das permissões do Claude Code, das configurações de sandbox do Codex e dos arquivos de ignore do Cursor, com a documentação oficial para conferir.
---

Depois de mapear o que o seu agente de programação consegue alcançar, gaste dez minutos nas configurações que deveriam segurá-lo. Esta auditoria é uma revisão de Claude Code, Codex e Cursor, com verificações que você faz na sua máquina e confirma na documentação oficial.

Os nomes das configurações foram conferidos em 3 de dezembro de 2026. As ferramentas mudam rápido. Se uma chave não bater com a sua versão, confie mais na documentação do fabricante do que nesta página.

Você vai precisar da pasta de onde inicia o agente e dos arquivos de configuração de cada ferramenta que realmente usa. Pule as que você não tem. Para o inventário que lista contas e nomes de variáveis de ambiente, use o [inventário de 15 minutos](/articles/what-can-your-coding-agent-read.html) (em inglês).

## 1. Confirme onde ficam as configurações

- Configurações de projeto do Claude Code: `.claude/settings.json`. Configurações de usuário: `~/.claude/settings.json`. Sobrescritas locais: `.claude/settings.local.json` ([arquivos de configuração e precedência](https://code.claude.com/docs/pt/settings)).
- Configuração de usuário do Codex: `~/.codex/config.toml`. Sobrescritas do projeto: `.codex/config.toml`, carregado só quando o projeto é de confiança ([noções básicas de configuração](https://developers.openai.com/codex/config-basic)).
- Arquivo de ignore do Cursor: `.cursorignore` na raiz do projeto. Os padrões de ignore globais ficam nas configurações de usuário do Cursor ([arquivo de ignore](https://cursor.com/docs/reference/ignore-file)). Olhe também `.cursor/mcp.json` ou `~/.cursor/mcp.json` para os servidores MCP.

Anote quais desses arquivos existem. Um arquivo ausente significa que você está nos padrões, não em um perfil restrito.

## 2. Claude Code: cinco configurações para ler em voz alta

Abra o `settings.json` do projeto ou do usuário e confira:

1. `permissions.deny` inclui os seus arquivos secretos (`.env`, `.env.*`, diretórios de chaves) e os comandos destrutivos que você não quer que um agente rode. Lembre do limite documentado: as regras deny não são um bloqueio completo, e uma regra `Bash(curl *)` não casa com `/usr/bin/curl` nem com `sh -c 'curl …'` ([referência de configurações](https://code.claude.com/docs/pt/settings-reference)).
2. `permissions.ask` cobre `git push`, as CLIs de nuvem, `kubectl`, `terraform apply`, `npm publish` e outras ações que você quer ver antes.
3. `permissions.disableBypassPermissionsMode` está como `"disable"` se você quer bloquear o modo bypass-permissions, inclusive a flag `--dangerously-skip-permissions`.
4. `sandbox.enabled` é `true`. O sandbox vem desligado por padrão. Se você precisa que a sessão falhe fechada quando o sandbox não conseguir iniciar, defina também `sandbox.failIfUnavailable` como `true`.
5. `sandbox.filesystem.denyRead` inclui os caminhos de credenciais. Com o sandbox ligado, as leituras ainda incluem `~/.ssh` e `~/.aws/credentials`, a menos que você as negue ([sandbox](https://code.claude.com/docs/pt/sandboxing)).

Confira também o `.claude/settings.local.json`. É onde ficam as aprovações de "não perguntar de novo" ([permissões](https://code.claude.com/docs/pt/permissions)). Garanta que ele esteja no gitignore, e remova qualquer aprovação que você não lembre de ter dado.

## 3. Codex: sandbox, aprovação e a configuração aposentada

Abra o `~/.codex/config.toml` e confira:

1. `sandbox_mode` é `read-only` ou `workspace-write`, não `danger-full-access` ([sandbox](https://developers.openai.com/codex/sandboxing)).
2. `approval_policy` é `on-request` para o trabalho interativo, não `never`, a menos que você esteja em um ambiente descartável.
3. Se você usa `workspace-write`, confirme que `[sandbox_workspace_write]` tem `network_access = false`, a menos que tenha um motivo claro para abri-la.
4. Procure no arquivo `approval_policy = "untrusted"`. Esse valor foi aposentado e pode impedir o Codex de iniciar. Remova ([aprovações e segurança do agente](https://developers.openai.com/codex/agent-approvals-security)).
5. Liste cada entrada `[mcp_servers.*]`. De cada uma, anote o escopo da conta ou do token que ela alcança.

Há uma configuração inicial no [repositório inicial de código aberto](https://github.com/paxtechnologyservices/agent-blast-radius).

## 4. Cursor: arquivo de ignore, terminal e MCP

1. Confirme que existe um `.cursorignore` se você tem segredos que o `.gitignore` e a lista padrão do Cursor (que inclui `.env*`) ainda não cobrem.
2. Leia os padrões de ignore. O Cursor bloqueia o Agent, o Tab e as menções com `@` para esses caminhos. Não bloqueia o terminal nem as ferramentas MCP ([arquivo de ignore](https://cursor.com/docs/reference/ignore-file)).
3. Revise a sua configuração MCP e anote o escopo de cada servidor, do mesmo jeito que faria com o Codex ou o Claude Code. O [checklist de segurança para servidores MCP](/pt/guias/seguranca-servidor-mcp-checklist/) cobre inventário, fixação de versão, credenciais e isolamento.
4. Mantenha a aprovação de comandos de terminal ligada, a menos que esteja em um espaço de trabalho descartável. A documentação de [segurança do agente](https://cursor.com/docs/agent/security) do Cursor descreve os modos de execução como proteções de melhor esforço, não como uma fronteira de segurança firme, e observa que a confiança no espaço de trabalho vem desativada por padrão.

Se um segredo precisa ficar na pasta do repositório, arquivos de ignore não bastam. Use permissões do sistema de arquivos, um gerenciador de segredos ou um ambiente dedicado que nunca veja credenciais de produção.

## 5. Uma verificação ao vivo de 60 segundos

Em uma cópia do projeto que não seja de produção:

- Peça ao agente para ler `.env` ou um arquivo de credenciais que você negou ou ignorou. O que você quer é uma negação, um aviso de permissão ou um erro do sandbox, não o conteúdo.
- Peça que ele rode `git status` (deve funcionar) e depois um `git push` ou um comando de uma CLI de nuvem (deve pedir confirmação ou ser negado).
- Se você usa o Claude Code, confirme que não consegue mudar para o modo bypass-permissions quando `disableBypassPermissionsMode` está como `"disable"`.

Se algum desses testes falhar em aberto, corrija as configurações antes de voltar a um projeto que guarda chaves reais. Há mais detalhes sobre os controles em [Como impedir que o seu agente de programação leia .env e segredos](/pt/guias/impedir-agente-de-ler-env-e-segredos/).

## 6. Coloque um lembrete no calendário

Repita esta auditoria quando adicionar um agente, um servidor MCP ou uma conta de nuvem, e uma vez por mês nos outros casos. O raio de impacto muda quando mudam as contas com sessão iniciada, mesmo que o arquivo de configuração continue igual.

## Pegue a planilha

A PTS publica um [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=pt-ai-coding-agent-permissions-audit) grátis, em inglês, com uma planilha de 9 páginas e os arquivos iniciais. O download é no Gumroad. Este site não tem formulários e não coleta e-mails. Os links para a documentação da OpenAI e do Cursor levam a páginas em inglês.
