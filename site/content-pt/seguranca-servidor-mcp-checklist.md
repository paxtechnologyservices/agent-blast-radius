---
title: Segurança de servidores MCP: checklist para Claude Code, Codex e Cursor
slug: seguranca-servidor-mcp-checklist
source: mcp-server-security-checklist
date: 2026-12-03
updated: 2026-12-03
related: ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,stop-ai-agent-reading-env-secrets
description: Um checklist prático para servidores MCP no Claude Code, Codex e Cursor, com base na documentação oficial, incluindo o que um servidor local consegue tocar de verdade.
---

Um servidor MCP não é um plugin inofensivo. Um servidor local é um processo comum que o seu agente de programação inicia. A documentação oficial do MCP é direta: ele herda as suas variáveis de ambiente, pode ler tudo o que a sua conta lê e pode abrir conexões de rede de saída, a menos que você mesmo o isole ([segurança de servidores locais](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Esta é uma revisão prática que você termina em uns 15 minutos. Os nomes de configurações e os limites foram conferidos na documentação oficial em 3 de dezembro de 2026. As ferramentas mudam rápido. Se uma chave não bater com a sua versão, confie mais na documentação do fabricante do que nesta página. Teste qualquer mudança primeiro em um projeto que não seja de produção.

Se você ainda não mapeou contas, nomes de variáveis de ambiente e servidores existentes, comece pelo [inventário de 15 minutos](/articles/what-can-your-coding-agent-read.html) (em inglês). A [auditoria de permissões](/pt/guias/auditoria-de-permissoes-agente-de-codigo/) cobre as listas deny, os sandboxes e os arquivos de ignore do Cursor.

## 1. Faça o inventário de cada servidor e apague os que você não usa

A orientação oficial do MCP diz que, se você fizer só uma coisa depois de ler, abra a configuração MCP do seu cliente, remova os servidores que não usa mais e garanta que sabe de onde vem cada um dos restantes, com a versão fixada ([segurança de servidores locais](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Onde olhar:

- Claude Code: rode `/mcp` em uma sessão e confira o `.mcp.json` do projeto e a configuração MCP de usuário e local. Os servidores do projeto são compartilhados pelo controle de versão, e as sessões interativas pedem aprovação antes de usá-los ([MCP no Claude Code](https://code.claude.com/docs/pt/mcp)).
- Codex: procure `[mcp_servers.*]` em `~/.codex/config.toml` e em qualquer `.codex/config.toml` do projeto ([noções básicas de configuração](https://developers.openai.com/codex/config-basic)).
- Cursor: `.cursor/mcp.json` no projeto, ou `~/.cursor/mcp.json` para os servidores no nível do usuário.

Anote, para cada servidor: o nome, como ele é iniciado (comando ou URL), o publicador, a versão fixada se você tiver e a conta ou API que ele alcança. Se você não consegue explicar por que ele está ali, remova.

## 2. Trate um servidor stdio local como código que você escolheu rodar

A maioria dos servidores locais usa stdio: o cliente inicia o servidor como processo filho e conversa com ele por stdin e stdout. A documentação oficial do MCP diz que o cliente e um servidor stdio compartilham um único domínio de confiança. O protocolo não isola um do outro. Um servidor já tem execução de código na sua máquina só por ser iniciado. O isolamento é tarefa sua e do aplicativo anfitrião, não do transporte ([segurança de servidores locais](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

A confiança também é cumulativa. Todos os servidores que você adiciona compartilham o mesmo contexto do modelo, então um servidor ruim pode influenciar como o agente usa as ferramentas de todos os outros.

A página de MCP do Claude Code acrescenta um aviso direto: confirme que você confia em cada servidor antes de conectá-lo, porque servidores que buscam conteúdo externo podem expor você ao risco de injeção de prompt ([MCP no Claude Code](https://code.claude.com/docs/pt/mcp)).

## 3. Fixe o publicador e a versão

O mesmo guia oficial de servidores locais manda confirmar um publicador identificável e fixar a versão. Os clientes com instalação em um clique devem mostrar o comando exato antes de executá-lo. A documentação oficial do MCP descreve esse requisito como SEP-1024 em [segurança de servidores locais](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security). Leia esse comando. Um typosquat ou um pacote abandonado com um publicador novo é uma ameaça diferente de um bug de protocolo.

Prefira um servidor remoto e hospedado quando a ferramenta não precisa de nada do seu notebook. Um servidor remoto também precisa merecer a sua confiança, mas ele não é um processo extra com a sua pasta pessoal e o ambiente do seu shell.

## 4. Não deixe os servidores herdarem o seu shell inteiro

Orientação oficial: dê a cada servidor só as credenciais de escopo estreito dele, na configuração do próprio servidor. Nada herdado do seu shell e nada reaproveitado entre servidores ([segurança de servidores locais](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)).

Se um servidor precisa de um token de API, coloque o token no bloco env do próprio servidor, com o menor privilégio que a ferramenta precisa. Não aponte um servidor para as suas chaves de administrador da nuvem só porque elas já estavam no terminal.

O Claude Code também documenta um caso específico para os comandos `headersHelper` que um repositório ou plugin pode fornecer. Esses helpers podem ser shell arbitrário. Para um servidor do `.mcp.json` de um projeto, o Claude Code só roda o helper depois que você aceita o diálogo de confiança daquele diretório de projeto. Ele também remove muitas variáveis de ambiente com cara de credencial dos helpers com escopo de projeto. Leia a [referência de MCP](https://code.claude.com/docs/pt/mcp) atual para a sua versão antes de contar com essa remoção como um controle completo. É uma mitigação, não um motivo para deixar segredos amplos no ambiente.

## 5. Limite arquivos e rede, de propósito

Padrões recomendados para servidores locais:

- Limite o acesso ao sistema de arquivos a diretórios específicos, somente leitura quando der.
- Se um servidor não precisa da rede, desative a saída. Se precisa, anote os destinos.
- Rode servidores locais de terceiros isolados (contêiner, sandbox ou máquina virtual), não como um processo solto com a sua conta de usuário inteira.

Nada disso vem do protocolo MCP em si. Você ou as suas ferramentas precisam configurar.

Lembre do limite que você já viu nos guias de inventário e auditoria: um sandbox que envolve comandos de shell não envolve automaticamente os servidores MCP. A documentação oficial do Claude Code descreve o sandbox como algo que envolve o shell, enquanto as ferramentas de arquivo internas, os servidores MCP e os hooks podem rodar fora dele ([sandbox](https://code.claude.com/docs/pt/sandboxing)). O arquivo de ignore do Cursor não bloqueia o terminal nem as ferramentas MCP ([arquivo de ignore](https://cursor.com/docs/reference/ignore-file)).

## 6. Aprove os servidores do projeto e as ferramentas MCP com critério

No Claude Code:

- Não ative uma configuração geral de "aprovar todos os servidores MCP do projeto" sem entender a troca. Prefira aprovar servidores específicos.
- As regras de permissão podem nomear ferramentas MCP. O padrão da documentação oficial de permissões é `mcp__<server>__<tool>`, com curingas quando você quiser ([permissões](https://code.claude.com/docs/pt/permissions)). Coloque as ferramentas de alto impacto (escritas, pagamentos, APIs de produção, envio de mensagens) em uma lista ask ou deny e teste.
- Mantenha desligados o modo bypass e os modos que pulam todos os avisos em qualquer máquina com chaves reais. Esses modos estão explicados na [auditoria de permissões](/pt/guias/auditoria-de-permissoes-agente-de-codigo/).

No Cursor, mantenha os avisos de aprovação ligados para o MCP e para o uso do terminal, e trate os modos de execução automática ou estilo "yolo" como proteções de melhor esforço, não como uma fronteira firme. As próprias páginas de [segurança do agente](https://cursor.com/docs/agent/security) e de [arquivo de ignore](https://cursor.com/docs/reference/ignore-file) do Cursor são a fonte desses limites.

No Codex, leia o `config.toml` do projeto e do usuário para saber quais servidores iniciam com a sessão, e mantenha as configurações de aprovação e de sandbox nos padrões seguros das [noções básicas de configuração](https://developers.openai.com/codex/config-basic).

## 7. Fique de olho nas descrições de ferramentas que mudam

A orientação oficial de servidores locais do MCP inclui este item na lista para a sua própria máquina: dê uma olhada nas descrições de ferramentas de cada servidor e use um cliente que pergunte de novo quando a definição de uma ferramenta mudar ([segurança de servidores locais](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)). Um servidor que era seguro na instalação pode ganhar uma ferramenta nova depois. Se o seu cliente não pergunta de novo, releia você mesmo a lista de ferramentas depois das atualizações.

## 8. Cuidado com tokens e proxies em servidores remotos

Se você se conecta a servidores MCP remotos por HTTP, as Security Best Practices oficiais tratam de outro modelo de ameaça: problemas de confused deputy em servidores proxy, token passthrough e escopos OAuth amplos demais ([boas práticas de segurança](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices)). A versão prática para uma máquina de desenvolvimento:

- Não entregue a um servidor um token que também alcance sistemas que esse servidor nunca deveria ver.
- Prefira tokens de escopo estreito e credenciais separadas para cada servidor.
- Leia a tela de consentimento. Um token que diz "tudo" tem um raio de impacto maior do que um que só lê um repositório ou uma caixa de e-mail.

Você não precisa implementar o protocolo para seguir esses hábitos.

## Um checklist compacto

Copie nas suas anotações, ou use a planilha do [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=pt-mcp-server-security-checklist) grátis (em inglês):

1. Sei nomear cada servidor MCP no Claude Code, no Codex e no Cursor, e removi os que não uso.
2. Conheço o publicador e a versão fixada de cada servidor que sobrou.
3. Cada servidor tem as próprias credenciais de escopo estreito. Nada é herdado do meu shell "porque já estava lá".
4. O acesso ao sistema de arquivos se limita aos diretórios de que o servidor realmente precisa.
5. Os servidores que não precisam da rede não alcançam a rede. Os outros têm uma lista conhecida de destinos.
6. Os servidores locais de terceiros rodam isolados, não como um processo solto com a minha conta de usuário inteira.
7. As configurações MCP dos projetos são aprovadas de propósito, não com uma liberação geral.
8. As ferramentas MCP de alto impacto estão em uma lista ask ou deny, e os modos que pulam todos os avisos estão desligados nas máquinas com chaves reais.
9. Dei uma olhada nas descrições das ferramentas e vou conferir de novo quando um servidor atualizar.
10. Sei que arquivos de ignore e alguns sandboxes não contêm automaticamente os servidores MCP.

## Páginas oficiais para consultar de novo

Os links do Claude Code levam à versão em português. Os outros estão em inglês.

- [Segurança de servidores locais do MCP](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)
- [Boas práticas de segurança do MCP](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices)
- [Conectar o Claude Code a ferramentas via MCP](https://code.claude.com/docs/pt/mcp)
- [Permissões do Claude Code](https://code.claude.com/docs/pt/permissions)
- [Sandbox do Claude Code](https://code.claude.com/docs/pt/sandboxing)
- [Arquivo de ignore do Cursor](https://cursor.com/docs/reference/ignore-file)
- [Segurança do agente do Cursor](https://cursor.com/docs/agent/security)
- [Noções básicas de configuração do Codex](https://developers.openai.com/codex/config-basic)
