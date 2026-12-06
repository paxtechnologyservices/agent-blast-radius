---
title: --dangerously-skip-permissions é seguro? Claude Code e Codex sem avisos de permissão
slug: dangerously-skip-permissions-e-seguro
source: dangerously-skip-permissions-safe
date: 2026-12-03
updated: 2026-12-03
related: ai-coding-agent-permissions-audit,stop-ai-agent-reading-env-secrets,mcp-server-security-checklist
description: O que o modo bypass do Claude Code e a flag yolo do Codex realmente desligam, o que continua protegendo você e um jeito mais seguro de ter menos avisos.
---

Resposta curta: não na sua máquina do dia a dia. A Anthropic e a OpenAI dizem isso na própria documentação, e os motivos são concretos. Este guia mostra o que os interruptores de "pular todos os avisos" desligam, o que continua valendo e como reduzir a fadiga de avisos sem entregar a sua conta inteira para o agente.

## O que o modo bypass do Claude Code faz

O Claude Code tem vários modos de permissão. O mais permissivo é o `bypassPermissions`. A tabela da Anthropic diz que o que roda sem perguntar é "Tudo", e que o melhor uso é "Somente contêineres isolados e máquinas virtuais" ([modos de permissão](https://code.claude.com/docs/pt/permission-modes)).

Ele é ativado na inicialização, com `claude --permission-mode bypassPermissions` ou com a flag antiga `--dangerously-skip-permissions`. Você não consegue entrar nesse modo a partir de uma sessão que começou sem ele.

A documentação traz um aviso claro: o `bypassPermissions` "não oferece proteção contra injeção de prompt nem ações não intencionais". Injeção de prompt é quando um texto que o agente lê, como uma página da web, uma issue ou um arquivo de um repositório que você clonou, traz instruções que o agente depois segue. Com os avisos desligados, nada segura isso.

## O que continua valendo no modo bypass

Nem tudo é desligado. Segundo a mesma página:

- As regras deny continuam bloqueando em todos os modos, inclusive no `bypassPermissions`.
- As regras allow não têm efeito nesse modo, porque tudo já está permitido.
- As ferramentas que batem com uma regra ask explícita continuam pedindo confirmação.
- As remoções reconhecidas com `rm` e `rmdir` em caminhos críticos continuam pedindo confirmação.

Por isso uma lista deny nas suas configurações ainda vale a pena, mesmo que você pretenda trabalhar sem avisos. Lembre dos limites dela: as regras deny cobrem as ferramentas internas do Claude e alguns comandos de shell, não todas as formas de um script ler um arquivo. Quem impõe limites no nível do sistema operacional é o sandbox. Há mais sobre isso em [Como impedir que o seu agente de programação leia .env e segredos](/pt/guias/impedir-agente-de-ler-env-e-segredos/).

## Proteções embutidas em torno do interruptor

O Claude Code adiciona algumas proteções próprias:

- No Linux e no macOS, ele se recusa a iniciar em modo bypass como root ou com `sudo`. Essa checagem é ignorada dentro de um sandbox reconhecido. Para execuções autônomas em contêiner, a Anthropic indica a configuração de contêiner de desenvolvimento dela, que roda o Claude Code como usuário sem privilégios ([documentação do contêiner de desenvolvimento](https://code.claude.com/docs/pt/devcontainer)).
- Um repositório não consegue ativá-lo por você. Se `"bypassPermissions"` aparecer como `defaultMode` em `.claude/settings.json` ou em `.claude/settings.local.json`, ele não tem efeito e a sessão começa no modo Manual.
- Administradores podem bloquear o modo por completo definindo `permissions.disableBypassPermissionsMode` como `"disable"` nas configurações gerenciadas.

## Um meio-termo: menos avisos sem bypass

Se o seu problema de verdade é "avisos demais", a Anthropic sugere o modo auto. No modo auto, um segundo modelo, o classificador, revisa as ações no seu lugar, com verificações de segurança em segundo plano. A documentação diz que, desde a versão v2.1.283 do Claude Code, ele é o modo inicial das sessões interativas de terminal e do VS Code, e que as versões anteriores o usam em certos planos pagos. Confira a sua versão e o seu modo com `Shift+Tab`.

Outras opções da mesma página:

- `acceptEdits`: as edições de arquivos e os comandos comuns do sistema de arquivos rodam sem perguntar, e todo o resto continua perguntando. Combina bem quando você vai revisar o diff de qualquer jeito.
- `plan`: o agente explora e propõe, sem editar o seu código-fonte.
- `dontAsk`: tudo o que pediria confirmação é negado, o que ajuda em uma CI bem restrita.

## O que o equivalente do Codex faz

O Codex tem duas camadas separadas: um modo de sandbox (o que ele pode fazer tecnicamente) e uma política de aprovação (quando ele deve perguntar). Essa separação dá uma distinção útil ([aprovações e segurança do agente](https://developers.openai.com/codex/agent-approvals-security)).

- `--ask-for-approval never` (ou `-a never`) só interrompe as perguntas. Funciona com todos os modos de sandbox, então `--sandbox workspace-write --ask-for-approval never` continua mantendo o sandbox do sistema operacional ativo.
- `--dangerously-bypass-approvals-and-sandbox`, com o alias `--yolo`, é diferente. A documentação o descreve como "No sandbox; no approvals (not recommended)". Equivale a `--sandbox danger-full-access` sem avisos.

Se você quer menos interrupções, mude o lado da aprovação e mantenha o sandbox. A documentação também descreve uma política de aprovação granular, que mantém algumas categorias de aviso interativas e recusa as outras, e um modo de revisão automática que envia os pedidos de aprovação elegíveis para um agente revisor em vez de enviar para você.

Outra regra do Codex que vale conhecer: chamadas destrutivas a aplicativos ou ferramentas MCP sempre exigem aprovação quando a ferramenta declara uma anotação destrutiva, a menos que ela declare uma anotação de somente leitura.

## Quando o modo sem avisos faz sentido

Os dois fabricantes apontam para o mesmo lugar: um ambiente isolado. A OpenAI observa que dentro de um contêiner pode ser preciso usar `danger-full-access`, porque o sandbox do Linux pode não iniciar sob o Docker, e aí a fronteira é o contêiner. Ela também avisa que um projeto malicioso pode exfiltrar qualquer coisa disponível dentro do contêiner de desenvolvimento, inclusive as credenciais do Codex, então use esse padrão somente com repositórios de confiança.

O nosso checklist para um ambiente descartável, baseado nesses avisos:

1. Use um contêiner ou uma máquina virtual que você possa apagar. Não use a sessão do seu notebook do dia a dia.
2. Coloque só a pasta do projeto. Não monte `~/.ssh`, `~/.aws`, `~/.kube` nem a configuração da sua CLI de nuvem.
3. Dê um token de escopo estreito e vida curta para aquele único trabalho, nunca um acesso de administrador nem credenciais de produção.
4. Mantenha o repositório confiável. Não aponte um agente sem avisos para um código que você acabou de clonar de um desconhecido.
5. Limite o acesso de rede de saída se puder, porque é por ali que os dados saem.
6. Revise o resultado como qualquer outro pull request antes que ele chegue perto da `main`.

## Resposta rápida para o seu caso

- Máquina do dia a dia: fique no modo padrão ou no auto, mantenha uma lista deny e ative o sandbox.
- Quer menos avisos: teste o modo auto, o `acceptEdits` ou o Codex com `on-request` e `workspace-write`.
- Trabalho sem supervisão ou em lote: um contêiner ou uma máquina virtual descartável, sem credenciais de produção e só com um repositório de confiança.

Para ver o que o seu agente poderia alcançar hoje, rode o [inventário de 15 minutos](/articles/what-can-your-coding-agent-read.html) (em inglês). Para as configurações em si, veja a [auditoria de permissões de 10 minutos](/pt/guias/auditoria-de-permissoes-agente-de-codigo/). Se o seu agente também usa servidores MCP, leia o [checklist de segurança para servidores MCP](/pt/guias/seguranca-servidor-mcp-checklist/).

Os nomes de configurações e flags deste artigo foram conferidos na documentação oficial do Claude Code e do Codex em 3 de dezembro de 2026. As ferramentas mudam rápido, então confira a sua versão. Os links para a documentação da OpenAI levam a páginas em inglês.

## Quer o checklist?

A PTS fez um checklist grátis de 9 páginas, com uma planilha de trabalho e arquivos iniciais para Claude Code e Codex. Ele está em inglês: [Agent Blast Radius Checklist no Gumroad](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=pt-dangerously-skip-permissions-safe).
