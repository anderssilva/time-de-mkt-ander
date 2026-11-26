---
name: atualizar-time
description: Confere e aplica a atualização do Time de Marketing (o plugin mkt), faz as configurações iniciais do computador (respostas em português, atualização automática) e alinha as pastas das empresas com o modelo novo. Use quando o usuário disser "atualiza o time de marketing", "configura o time de marketing", "tem versão nova?", "qual versão está instalada", "atualizar as skills", "o Claude está respondendo em inglês", ou quando outra skill avisar que há versão nova.
model: haiku
---

# Atualizar e configurar o Time de Marketing

> **Idioma:** responda sempre em **português do Brasil**: perguntas, resumos, avisos de andamento, arquivos e comentários, mesmo que a conversa, uma ferramenta ou um erro apareçam em inglês. Evite termos em inglês; quando precisar usar um, coloque o significado prático entre parênteses.

> **Arquivos recebidos:** todo arquivo que o usuário enviar no chat é guardado na pasta da empresa antes de ser usado, com `scripts/guardar-arquivo.py` (veja `${CLAUDE_PLUGIN_ROOT}/referencias/arquivos-recebidos.md`).

> **Pasta organizada:** nada fica solto na raiz da pasta da empresa e só existe **uma versão viva** de cada arquivo (nada de `-v2` ou `-AAAA-MM-DD` ao lado do original). Na peça: `texto.md`, `final/` (só o que vai ao ar) e `trabalho/` (o resto). Veja `${CLAUDE_PLUGIN_ROOT}/referencias/organizacao-pasta.md`.

> **Economia:** siga `${CLAUDE_PLUGIN_ROOT}/referencias/economia.md` (modelo certo para cada tarefa, folha de revisão em vez de abrir cada imagem, uma peça por conversa).

## Configurações iniciais (conferir sempre)
1. **Idioma:** rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/inicio-sessao.py" --ver-idioma`.
   Se não estiver em português, explique: "Vou configurar o Claude Code para responder sempre em português, em todas as sessões deste computador." Com o ok, rode o mesmo programa com `--configurar-idioma`. Vale a partir da próxima sessão.
2. **Atualização automática:** pergunte se já está ligada. Se não, oriente: digitar `/plugin` → **Marketplaces** → **time-de-mkt** → **Enable auto-update** (ativar atualização automática). Só o usuário consegue fazer esse passo.

## Versão
1. Rode: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verificar-atualizacao.py"`.
2. **Se já estiver na última versão:** diga a versão e pare.
3. **Se houver versão nova:** mostre o que mudou (o programa traz o trecho do histórico) em linguagem simples, pergunte se atualiza agora e, com o ok:
   - rode o mesmo comando com `--aplicar`;
   - peça ao usuário para digitar `/reload-plugins` (ou abrir uma sessão nova). Esse comando só pode ser digitado por ele.

## Pastas das empresas
4. Pasta da empresa: normalmente é a pasta atual (a que tem `status-implantacao.md`). Se o usuário cuidar de outras empresas, pergunte os caminhos das pastas delas. Para cada uma:
   - rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/atualizar-pasta.py" <caminho da pasta>` para ver o que mudaria;
   - se houver mudanças, aplique com `--aplicar` (cria pastas, copia arquivos novos, move o que mudou de lugar, acrescenta colunas no registro; nunca apaga nem sobrescreve) e mostre a lista do que foi feito;
   - no modo Planilha Google, acrescente também as colunas novas no fim de cada aba da planilha.
   Se o plugin acabou de ser atualizado, faça isto **depois** do `/reload-plugins`, para usar o modelo novo.
5. Sem internet ou sem acesso ao GitHub: avise e siga; nada é bloqueado.

Ao terminar, mostre um resumo: idioma, atualização automática, versão instalada e situação de cada pasta de empresa.
