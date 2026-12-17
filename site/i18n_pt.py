"""Brazilian Portuguese (pt-BR) copy for the PTS security notes site."""
from __future__ import annotations

CODE = "pt"
HREFLANG = "pt-BR"
LOCALE = "pt_BR"
SEC_GUIDES = "guias"
SEC_TOOLS = "ferramentas"
MONTHS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
DATE_FMT = "{d} de {month} de {y}"
LLMS_HEADING = "Português (Brasil)"
HOME_TITLE_SHORT = "PTS security notes em português"
NB = "\u00a0"

UI = {
    "skip": "Pular para o conteúdo",
    "home_aria": "Página inicial do PTS security notes",
    "menu_open": "Abrir menu",
    "nav_aria": "Principal",
    "nav_guides": "Guias",
    "nav_tools": "Ferramentas",
    "nav_about": "Sobre a PTS",
    "lang_label": "Idioma",
    "cta_checklist": "Checklist grátis (em inglês)",
    "cta_dgd": "Don't Get Drained grátis (em inglês)",
    "footer_home_aria": "Página inicial da PTS",
    "footer_home": "Início",
    "footer_tools": "Ferramentas grátis",
    "footer_aria": "Rodapé",
    "footer_checklist": "Checklist grátis (em inglês)",
    "footer_repo": "Repositório inicial",
    "footer_store": "Loja da PTS",
    "footer_x": "@paxtechservices no X",
    "footer_privacy": "Política de privacidade (em inglês)",
    "footer_terms": "Termos e condições (em inglês)",
    "tagline": "Consultoria de TI e segurança desde 2017",
    "sticky_aria": "Atalho para o guia gratuito",
    "sticky_blurb": "Checklist grátis de 9 páginas e arquivos iniciais (em inglês).",
    "sticky_article": "Faça seu inventário com o checklist grátis (em inglês).",
    "sticky_dgd": "Guia grátis sobre segurança de carteiras e links de golpe (em inglês).",
    "site_name": "PTS security notes",
    "org_desc": "Consultoria e assessoria de TI desde 2017: nuvem, serviços gerenciados e segurança, e apoio para equipes adotarem IA e web3 com segurança.",
    "tools_title": "Ferramentas grátis",
    "tools_kicker": "Ferramentas grátis",
    "tool_kicker": "Ferramenta grátis",
    "open_tool": "Abrir a ferramenta",
    "read_guide": "Ler o guia",
    "copy": "Copiar",
    "copied": "Copiado",
    "toc_aria": "Nesta página",
    "toc_h": "Nesta página",
    "article_aria": "Cabeçalho do artigo",
    "by": "Por",
    "published": "Publicado em",
    "updated": "Atualizado em",
    "docs_checked": "Documentação verificada em",
    "box_h": "Baixe o checklist grátis",
    "box_p": "Uma planilha de 9 páginas e arquivos iniciais para Claude Code e Codex. O download é no Gumroad e o material está em inglês. Este site não coleta e-mails.",
    "box_btn": "Baixar o checklist grátis (em inglês)",
    "box_fine": "O checklist e os arquivos iniciais estão em inglês. Os guias deste site, em português.",
    "keep_reading": "Continue lendo",
    "substack": "Leia a newsletter da PTS no Substack (em inglês)",
    "what_checks": "O que ela verifica",
    "what_types": "O que cada tipo significa",
    "tool_aria": "Cabeçalho da ferramenta",
    "the_tool": "A ferramenta",
    "id_how": "como-usar",
    "how_h": "Como usar",
    "id_checks": "o-que-verifica",
    "id_limits": "limites",
    "limits_h": "Limites honestos",
    "id_more": "saiba-mais",
    "read_more": "Saiba mais",
    "tool_fine": "Grátis no Gumroad. Este site não tem formulários, cookies nem rastreadores. Prefere uma nota semanal?",
    "more_tools": "Mais ferramentas grátis",
    "tool_checked": "Ferramenta verificada em",
    "educational": "Apenas para fins educacionais. Não é aconselhamento financeiro nem jurídico.",
}

HOME = {
    "title": "Segurança de agentes de programação: o que o Claude Code alcança | PTS",
    "desc": "Descubra o que Claude Code, Codex ou Cursor conseguem alcançar na sua máquina e reduza esse alcance com um checklist grátis, arquivos iniciais e guias em português.",
    "site_desc": "Guias em linguagem simples para quem programa com agentes de IA.",
    "hero_aria": "Introdução",
    "eyebrow": "Checklist grátis da PTS (em inglês)",
    "h1": "Veja o que o seu agente de programação consegue alcançar",
    "lead": "Seu agente usa o mesmo terminal que você. Se você consegue abrir o .env, dar push na main ou falar com a produção, o agente também consegue. Mapeie esse alcance em 15 minutos e depois reduza.",
    "btn_checklist": "Baixar o checklist grátis (em inglês)",
    "btn_guides": "Ver os guias em português",
    "trust_strong": "Uma planilha de 9 páginas e arquivos iniciais.",
    "trust_rest": "Sem cartão. O checklist está em inglês. Documentação oficial verificada em 3 de dezembro de 2026.",
    "mockup_alt": "Capa do Agent Blast Radius Checklist gratuito da PTS, com o título e a primeira página da planilha.",
    "mockup_caption": "O checklist gratuito de 9 páginas, com uma planilha para preencher (em inglês).",
    "proof_kicker": "À vista de todos",
    "proof_h2": "Casos documentados, não histórias inventadas",
    "proof": [
        (f"Pesquisadores auditaram 200 aplicativos publicados na internet e criados com Claude Code e Lovable. 91% tinham pelo menos uma vulnerabilidade.", "https://arxiv.org/abs/2606.23130", "arXiv 2606.23130"),
        (f"A Apiiro encontrou mais de 100.000 arquivos settings.local.json do Claude Code em repositórios públicos do GitHub. Cerca de 1.100 continham segredos.", "https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/", "Ars Technica, 9 de novembro de 2026"),
        ("Um desenvolvedor relatou que um agente executou drizzle-kit push --force contra um banco de dados de produção e apagou as tabelas.", "https://github.com/anthropics/claude-code/issues/27063", "claude-code, issue 27063"),
    ],
    "get_kicker": "O que você recebe",
    "get_h2": "Uma planilha e arquivos que você realmente vai usar",
    "get_lede": "O checklist é grátis. É um PDF de 9 páginas com uma planilha para preencher e os mesmos arquivos iniciais que estão no repositório de código aberto. Está em inglês.",
    "cover_alt": "Capa larga do Agent Blast Radius Checklist, com uma prévia da planilha à direita.",
    "btn_download": "Baixar o checklist grátis (em inglês)",
    "btn_repo": "Ver o repositório inicial",
    "inside_h": "O que vem nos arquivos",
    "inside": [
        "Uma planilha de inventário para imprimir, onde você anota cada conta e cada papel",
        "inventory.sh, que imprime só nomes e identidades",
        "Um .claude/settings.json inicial com deny, ask, sandbox e o modo bypass desativado",
        "Um config.toml inicial do Codex com workspace-write, aprovação sob demanda e rede desligada",
        "Um bloco de gitignore para que as configurações locais do agente fiquem fora do git",
    ],
    "for_h": "Para quem é",
    "for_p": "Para quem usa Claude Code, Codex ou Cursor em uma máquina que também guarda chaves reais, logins de nuvem ou acesso à produção.",
    "notfor_h": "Para quem não é",
    "notfor_p": "Para quem procura recomendação de compra ou venda, ou uma ferramenta que prometa um muro completo em volta de um agente. Uma lista deny é um cinto de segurança, não um muro.",
    "tools_h": "Feito para as ferramentas que você já usa",
    "tools_p": "Os nomes das configurações são conferidos com a documentação oficial. Os limites são explicados em linguagem simples.",
    "how_kicker": "Como reduzir",
    "how_h2": "Três passos, em ordem",
    "steps": [
        ("Mapeie o que ele alcança", "Rode o inventário no mesmo terminal que você usa com o agente. Ele imprime só nomes e identidades, nunca valores secretos."),
        ("Mantenha os segredos fora do git", "Ignore hoje mesmo os arquivos .env e .claude/settings.local.json. As aprovações locais são uma das formas de os tokens irem parar em repositórios públicos."),
        ("Defina um padrão seguro", "Negue os arquivos secretos, peça confirmação antes de comandos de risco e ative o sandbox. Repita a revisão a cada novo servidor MCP ou login de nuvem."),
    ],
    "term_aria": "Exemplo de saída do script de inventário",
    "term_bar": "inventory.sh · saída de exemplo, só nomes",
    "guides_h2": "Notas em linguagem simples, com fontes a um clique",
    "guides_lede": "Orientações práticas, links para a documentação oficial e os limites de cada controle.",
    "guides_all": "Ver todos os guias",
    "tools_teaser_h2": "Verifique aqui, no seu navegador",
    "tools_teaser_lede": "Três verificadores pequenos. Nada do que você colar é enviado a um servidor.",
    "tools_teaser_all": "Ver todas as ferramentas",
    "about_kicker": "Sobre a PTS",
    "about_h2": "Consultoria de TI e segurança desde 2017",
    "about_p1": "A PTS é uma consultoria e assessoria de TI que atua desde 2017. O trabalho cobre nuvem, serviços gerenciados e segurança, e ajuda equipes a adotar IA e web3 com segurança.",
    "about_p2_a": "Estas notas saem dessa mesma prática: linguagem simples, documentação oficial e nenhum número ou depoimento inventado. No X, estamos em",
    "about_p2_b": ". A loja fica no",
    "about_p2_c": ".",
    "faq_kicker": "Perguntas frequentes",
    "faq_h2": "Respostas curtas",
    "sticky": "Checklist grátis de 9 páginas, planilha e arquivos iniciais (em inglês).",
}

FAQS = [
    ("O que é o raio de impacto de um agente?",
     "É tudo o que o seu agente de programação consegue alcançar porque herda a sua conta de usuário e o seu terminal: arquivos, variáveis de ambiente, logins de nuvem, servidores MCP e os comandos que ele pode executar."),
    ("Uma lista deny impede todos os vazamentos?",
     "Não. A documentação oficial do Claude Code diz que as regras deny não são um bloqueio completo. Os arquivos de ignore do Cursor não bloqueiam o terminal nem as ferramentas MCP. Use também um sandbox e mantenha desligados os modos que pulam todos os avisos em qualquer máquina com chaves reais."),
    ("Preciso dar meu e-mail neste site?",
     "Não. Este site não tem formulários, cookies nem rastreadores. O checklist gratuito fica no Gumroad, que cuida do download."),
    ("A PTS tem vínculo com a Anthropic, a OpenAI ou o Cursor?",
     "Não. A PTS publica notas de segurança independentes. Linkamos a documentação oficial para você conferir os nomes das configurações por conta própria."),
    ("O que é o Ship It Safe?",
     "Um curso da PTS sobre segurança para agentes de programação com IA, já disponível no Gumroad (em inglês): [edição Solo](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe) e [edição Team](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe). O checklist gratuito é o Módulo 1 do curso."),
    ("Os arquivos iniciais vão funcionar na minha máquina?",
     "São modelos pequenos e um script de inventário em bash. Leia antes e teste em um projeto que não seja de produção. Confira a documentação de cada ferramenta para a sua versão."),
]

GUIDES_TITLE = "Guias de segurança para agentes de programação | PTS"
GUIDES_DESC = "Guias em linguagem simples sobre a segurança de Claude Code, Codex e Cursor: permissões, MCP, segredos e sandbox, com documentação oficial e limites explícitos."
GUIDES_LEDE = "Notas em linguagem simples sobre a segurança de agentes de programação. Documentação oficial, limites explícitos e nenhum número inventado."
GUIDES_MORE_EN = "Há mais guias, por enquanto só em inglês:"
GUIDES_MORE_LINK = "ver todos os guias em inglês"
GUIDES_ALL = "Todos os guias"

TOOLS_TITLE = "Ferramentas grátis para Claude Code, MCP e Bitcoin | PTS"
TOOLS_DESC = "Ferramentas gratuitas no navegador: comparador de listas de ferramentas MCP, scanner de configurações do Claude Code e verificador de scripts Bitcoin. Nada do que você colar é enviado."
TOOLS_LEDE = "Pequenos verificadores para quem programa com agentes de IA e ferramentas onchain. Cada um roda no seu navegador, então o que você cola não sai da página."
TOOLS_ALL = "Todas as ferramentas"
TOOLS_CTA_H = "Comece pelo checklist"
TOOLS_CTA_P = "As ferramentas encontram problemas. O Agent Blast Radius Checklist gratuito, de 9 páginas, ajuda você a mapear o que o seu agente alcança e a reduzir esse alcance, com arquivos iniciais que você pode usar hoje."
TOOLS_CTA_FINE = "Grátis no Gumroad, em inglês. Prefere uma nota semanal curta?"
TOOLS_LIST_NAME = "Ferramentas gratuitas da PTS"

PRIVACY = (
    '<div class="tool-privacy"><p><strong>Roda no seu navegador. Nada é enviado.</strong> '
    "O que você cola fica nesta página. Não é enviado, guardado nem registrado. "
    "A Content-Security-Policy da página bloqueia requisições de rede feitas por scripts, e você pode conferir isso no código-fonte.</p></div>"
    '<noscript><p class="tool-noscript">Esta ferramenta precisa de JavaScript. Ela nunca contata um servidor, então ativar os scripts nesta página é seguro.</p></noscript>'
)

_DEVTO_MCP = "https://dev.to/paxtechnologyservices/you-approved-that-mcp-tool-how-would-you-know-if-it-changed-33ec"
_DEVTO_APPROVALS = "https://dev.to/paxtechnologyservices/your-claude-code-approvals-can-hold-your-api-keys-check-your-repo-today-4g47"
_DEVTO_BTC = "https://dev.to/paxtechnologyservices/is-bitcoin-freezing-satoshis-coins-what-the-draft-bips-say-down-to-the-script-level-5c41"
_BLOB = "https://github.com/paxtechnologyservices/agent-blast-radius/blob/main/"

TOOLS = {
    "mcp-tool-diff": {
        "slug": "comparador-ferramentas-mcp",
        "name": "Comparador de listas de ferramentas MCP",
        "blurb": "Cole dois resultados de tools/list. Veja o que é novo, o que saiu e o que mudou, até um readOnlyHint invertido.",
        "desc": "Comparador gratuito de listas de ferramentas MCP. Cole dois resultados de tools/list ou um lockfile e veja as ferramentas novas, removidas e alteradas, incluindo anotações como readOnlyHint. Roda no seu navegador.",
        "ui": """
<div class="tool-shell">
  <div class="tool-grid">
    <div class="tool-field">
      <label class="tool-label" for="mcp-before">Antes: a lista que você aprovou</label>
      <p class="tool-hint" id="mcp-before-hint">Um lockfile do mcp_pin.py ou um resultado de tools/list.</p>
      <textarea id="mcp-before" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-before-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
    <div class="tool-field">
      <label class="tool-label" for="mcp-after">Depois: a lista que você tem agora</label>
      <p class="tool-hint" id="mcp-after-hint">O mesmo servidor, listado de novo hoje.</p>
      <textarea id="mcp-after" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-after-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="mcp-run">Comparar</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-example">Carregar um exemplo</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-swap">Trocar os lados</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-clear">Limpar</button>
  </div>
  <div id="mcp-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "Aprovou um servidor MCP no mês passado? Cole a lista que você aprovou e a que ele anuncia agora. Você vê o que é novo, o que sumiu e o que mudou, incluindo um readOnlyHint invertido.",
            "how": [
                "Pegue a lista que você aprovou. Se você a fixou com o <a href=\"%(pin)s\"><code>mcp_pin.py</code></a>, esse lockfile serve como está. Se não, copie o JSON do resultado de uma chamada <code>tools/list</code> no seu inspetor MCP ou nos logs do cliente.",
                "Pegue a lista que o servidor anuncia hoje, do mesmo jeito.",
                "Cole a primeira em <strong>Antes</strong> e a segunda em <strong>Depois</strong>, e clique em <strong>Comparar</strong>.",
                "Leia cada linha <strong>NOVA</strong>, <strong>REMOVIDA</strong> e <strong>ALTERADA</strong> antes de aprovar de novo. Em uma alteração, a caixa mostra qual campo mudou e os valores antigo e novo.",
            ],
            "accepts": "Aceita um lockfile do <code>mcp_pin.py</code>, uma resposta JSON-RPC completa, <code>{\"tools\": [...]}</code>, um array de ferramentas ou um documento JSON por linha para listas paginadas.",
            "checks": [
                "Compara o objeto inteiro de cada ferramenta, não só a descrição. Anotações como <code>readOnlyHint</code> também entram, porque o próprio servidor as declara e uma dica alterada importa tanto quanto uma descrição alterada.",
                "Trata uma ferramenta nova como falha, igual a uma edição, para que o agente nunca veja uma ferramenta que ninguém aprovou.",
                "Ignora a ordem das chaves. A ordem dos arrays conta, como no <code>mcp_pin.py</code>.",
            ],
            "limits": [
                "Compara o que o servidor diz sobre as próprias ferramentas. Não executa o servidor, e um servidor pode mudar o que uma ferramenta faz sem mudar a listagem.",
                "É uma comparação, não um veredito. Uma descrição alterada pode ser inofensiva. Quem decide é você.",
                "Só enxerga o que você colar. Em uma lista paginada, cole todas as páginas.",
                "Anotações são dicas do servidor. Não as trate como controle de segurança.",
            ],
            "reading": [
                ("Você aprovou aquela ferramenta MCP. Como saberia se ela mudou? (em inglês)", _DEVTO_MCP),
                ("Checklist de segurança para servidores MCP", "/articles/mcp-server-security-checklist.html"),
                ("Prefere o terminal? A ferramenta de linha de comando mcp-pin (em inglês)", _BLOB + "tools/mcp-pin/README.md"),
            ],
            "cta_h": "Decida o que cada servidor deve alcançar",
            "cta_p": "O comparador mostra o que mudou. O Agent Blast Radius Checklist gratuito ajuda você a decidir, desde o início, o que cada servidor MCP, token e ferramenta pode alcançar. Está em inglês.",
        },
    },
    "claude-code-settings-scanner": {
        "slug": "scanner-configuracoes-claude-code",
        "name": "Scanner de configurações do Claude Code",
        "blurb": "Cole o settings.json ou o settings.local.json. Aponta regras allow amplas demais, segredos salvos e proteções ausentes.",
        "desc": "Scanner gratuito de configurações do Claude Code. Cole o settings.json ou o settings.local.json para detectar regras allow arriscadas, segredos e regras deny ausentes, com regras mais seguras para adicionar. Roda no seu navegador.",
        "ui": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="scan-input">Cole o seu arquivo de configurações</label>
    <p class="tool-hint" id="scan-hint">O conteúdo de .claude/settings.json, .claude/settings.local.json ou ~/.claude/settings.json. Apenas JSON puro.</p>
    <textarea id="scan-input" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="scan-hint" placeholder='{"permissions": {"allow": [ ... ]}}'></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="scan-run">Escanear</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-example">Carregar um exemplo</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-clear">Limpar</button>
  </div>
  <div id="scan-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "O seu arquivo de configurações decide o que o Claude Code executa sem perguntar. Cole-o aqui e veja quais regras allow são mais amplas do que parecem, se algum segredo foi salvo e quais proteções estão faltando.",
            "how": [
                "Abra o arquivo que você quer verificar: <code>.claude/settings.json</code> (compartilhado), <code>.claude/settings.local.json</code> (só seu) ou <code>~/.claude/settings.json</code> (todos os projetos).",
                "Copie o arquivo inteiro para a caixa e clique em <strong>Escanear</strong>.",
                "Trabalhe de cima para baixo, começando pelos itens de gravidade alta. Se aparecer um segredo, gire-o antes de qualquer outra coisa.",
                "Mescle as regras sugeridas nas suas listas atuais. Não substitua o seu arquivo por elas.",
            ],
            "accepts": "A sintaxe das regras foi conferida com a documentação oficial do Claude Code em %(checked)s: <a href=\"%(cc)s/permissions\">permissões</a> e <a href=\"%(cc)s/settings\">configurações</a>.",
            "checks": [
                "Regras allow muito amplas: <code>Bash(*)</code>, <code>curl</code> e <code>wget</code>, <code>rm</code>, <code>git push</code>, interpretadores e executores, CLIs de nuvem, curingas de <code>WebFetch</code>, caminhos que cobrem a pasta pessoal inteira e aprovações de servidores MCP inteiros.",
                "Strings com cara de segredo em qualquer parte do arquivo, inclusive nos comandos aprovados e no bloco <code>env</code>. As ocorrências aparecem parcialmente ocultas.",
                "Regras deny e ask ausentes para arquivos secretos, <code>git push</code>, <code>curl</code>, <code>wget</code> e <code>rm -rf</code>, além das configurações de sandbox e do modo bypass.",
                "Regras que o Claude Code aceita mas nunca aplica, como uma regra deny <code>Write(path)</code> ou uma regra allow que começa com <code>mcp__*</code>.",
            ],
            "limits": [
                "A verificação segue a documentação e trabalha sobre o texto da regra. A documentação diz que uma regra deny sobre um comando não é uma barreira de segurança, porque formas como <code>/usr/bin/curl</code> ou <code>sh -c</code> passam. Ative também o sandbox.",
                "Lê um arquivo só. O Claude Code combina configurações de usuário, projeto, locais e gerenciadas, então uma regra em outro arquivo pode mudar o resultado.",
                "A detecção de segredos é baseada em padrões. Pode deixar passar formatos próprios e pode sinalizar strings inofensivas.",
                "Os nomes das configurações mudam entre versões. Confira a documentação da sua.",
                "É uma revisão rápida, não uma auditoria de segurança.",
            ],
            "reading": [
                ("As aprovações do seu Claude Code podem guardar suas chaves de API. Confira o seu repositório hoje (em inglês)", _DEVTO_APPROVALS),
                ("Auditoria de permissões de um agente de programação em 10 minutos", "/articles/ai-coding-agent-permissions-audit.html"),
                ("Prefere o terminal? A ferramenta de linha de comando claude-settings-scan (em inglês)", _BLOB + "tools/claude-settings-scan/README.md"),
            ],
            "cta_h": "Comece de um padrão seguro",
            "cta_p": "O Agent Blast Radius Checklist gratuito inclui um settings.json inicial com regras deny, ask e sandbox, e uma planilha para tudo o que o scanner não enxerga. Está em inglês.",
        },
    },
    "bitcoin-script-type-checker": {
        "slug": "verificador-tipo-script-bitcoin",
        "name": "Verificador de tipo de script Bitcoin",
        "blurb": "Cole um scriptPubKey ou um endereço. Veja o tipo de saída e se há uma chave pública on-chain.",
        "desc": "Verificador gratuito de tipo de script Bitcoin. Cole um scriptPubKey em hex ou um endereço para ver se é P2PK, P2PKH, P2SH, P2WPKH, P2WSH ou P2TR e se a chave pública está exposta. Roda no seu navegador.",
        "ui": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="btc-input">scriptPubKey (hex) ou um endereço Bitcoin</label>
    <p class="tool-hint" id="btc-hint">Nunca cole uma chave privada nem as palavras da seed. Esta ferramenta as recusa, mas nenhum site precisa delas. Aperte Ctrl+Enter para verificar.</p>
    <textarea id="btc-input" class="tool-input tool-input-short" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="btc-hint" placeholder="76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac"></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="btc-run">Verificar</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="btc-clear">Limpar</button>
  </div>
  <p class="tool-hint" id="btc-examples-label">Experimente um exemplo:</p>
  <div class="tool-examples" id="btc-examples" role="group" aria-labelledby="btc-examples-label"></div>
  <div id="btc-result" class="tool-result" aria-live="polite"></div>
</div>""",
        "copy": {
            "lede": "Toda saída do Bitcoin é travada por um script. Cole um scriptPubKey ou um endereço e veja o tipo da saída, e se há uma chave pública na blockchain ou se ela continua oculta até as moedas serem gastas.",
            "how": [
                "Pegue um scriptPubKey em hex, por exemplo com <code>bitcoin-cli getrawtransaction &lt;txid&gt; 1</code> (o <code>scriptPubKey.hex</code> de uma saída) ou na visualização de dados brutos de um explorador de blocos. Ou use um endereço comum.",
                "Cole na caixa e clique em <strong>Verificar</strong>.",
                "Leia o tipo, a linha de exposição e a nota logo abaixo. Um endereço é primeiro convertido de volta no seu script.",
            ],
            "accepts": "Lê P2PK, P2PKH, P2SH, P2WPKH, P2WSH e P2TR, além de multisig bare e OP_RETURN. Endereços base58 e bech32 ou bech32m têm o checksum conferido na mainnet e na testnet.",
            "checks": [
                "P2PK e multisig bare mostram uma chave pública na saída desde o início.",
                "P2TR (taproot) coloca uma chave de saída de 32 bytes na saída desde o início.",
                "P2PKH e P2WPKH guardam só um hash da chave até o primeiro gasto. P2SH e P2WSH guardam um hash de um script.",
                "Os formatos seguem os modelos reconhecidos pelo Solver() do Bitcoin Core (<code>src/script/solver.cpp</code>). O classificador é um port do <a href=\"%(blob)stools/classify_spk.py\"><code>classify_spk.py</code></a>, testado com os mesmos vetores e conferido com a versão em Python.",
            ],
            "limits": [
                "Lê só o script. Não enxerga a blockchain, então não sabe se um endereço já gastou. Um endereço reutilizado pode já ter a chave pública exposta.",
                "Reconhece formatos de script padrão. Não executa nem valida scripts por completo, e tudo o que for incomum aparece como fora do padrão.",
                "Não diz nada sobre saldos, titularidade nem sobre o que você deve fazer com as suas moedas.",
                "Se os computadores quânticos vão importar, e quando, é uma questão em aberto. Esta ferramenta só mostra quais saídas expõem uma chave hoje.",
                "Apenas para fins educacionais. Não é aconselhamento financeiro.",
            ],
            "reading": [
                ("O Bitcoin vai congelar as moedas do Satoshi? O que dizem os BIPs em rascunho, no nível do script (em inglês)", _DEVTO_BTC),
                ("Prefere o terminal? A ferramenta de linha de comando btc-script-type (em inglês)", _BLOB + "tools/btc-script-type/README.md"),
            ],
            "cta_h": "Proteja a carteira, não só entenda o script",
            "cta_p": "Avisos falsos de atualização e links de drainers chegam hoje a carteiras reais. O Don't Get Drained é um guia gratuito da PTS, em inglês, para reconhecê-los antes de assinar qualquer coisa.",
        },
    },
}

from i18n_tool_strings import ROWS as _ROWS

JS_ROWS = [(r[0], r[2]) for r in _ROWS]
