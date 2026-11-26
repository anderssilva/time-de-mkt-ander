# Registro em Planilha Google (central de conteúdo)

Use esta referência quando `registro/fonte.json` da pasta da empresa tiver `"tipo": "planilhas"` (o padrão recomendado). O programa `registro.py` avisa quando for preciso.

## O desenho: 3 abas, nada a mais
| Aba | Quem usa | O que tem |
|---|---|---|
| **conteudo** | equipe e time | **Uma linha por postagem** (peça × rede, ou cada story): o que postar, quando, onde, com quais arquivos e textos; depois, o link e os números; no fim, o planejamento |
| **contatos** | o Claude registra; a equipe consulta | Quem comentou a palavra-chave ou mandou mensagem, e o próximo passo |
| **como usar** | equipe | O passo a passo do dia a dia (texto fixo) |

**Fora da planilha:** ideias, plano e melhorias são memória interna do time. Ficam só nos arquivos `registro/ideias.csv`, `plano.csv` e `melhorias.csv` da pasta da empresa (o plano do trimestre também está em `01-plano/`). A equipe não precisa deles.

## Colunas da aba conteudo (nesta ordem; `registro.py cabecalhos`)
**Equipe (15):** `id · data · hora · rede · formato · status · como publica · arquivos (link) · legenda · primeiro comentário · instruções · palavra-chave · resposta no direct · link do post · feito por`
**Números (5, a sincronização com o Metricool preenche):** `alcance · curtidas · comentários · salvamentos · compartilhamentos`
**Planejamento (6, agrupadas e recolhidas):** `pilar · tema · gancho · ângulo · origem · observações`

- `id`: `Pnnn-IG`, `Pnnn-LI`, `Pnnn-TT`, `Pnnn-FB`, `Pnnn-YT` (rede) ou `Pnnn-S1`, `Pnnn-S2` (stories). Enquanto a peça é só pauta, a linha usa o id curto `Pnnn`; o `postar.py` a desdobra por rede e copia o planejamento.
- Cada rede tem a sua linha (Instagram e LinkedIn da mesma peça = duas linhas, com legenda e arquivos próprios).
- `data`: data de verdade (dd/mm/aaaa), uma por linha. `hora`: livre ("10:00", "logo depois da P019").
- `status` (lista fechada): `pauta` · `em produção` · `pronto` · `agendado` · `publicado` · `atrasado` · `cancelado`. `pronto` só depois do ok final do responsável. Motivos e detalhes vão em `observações`, nunca no status.
- `como publica`: `automático (Metricool)` · `manual (celular)` · `manual (computador)`.
- `arquivos (link)`: link da pasta `final/` da peça no Google Drive e, entre parênteses, quais arquivos.
- `instruções`: figurinha dos stories, marcações e colaboração, o que conferir.
- `resposta no direct`: a mensagem pronta para quem mandar a palavra-chave, já com o link do material.
- Revisões, notas e aprovações ficam nos arquivos da peça (`revisao-qualidade.md`, `revisao-estrategica.md`), não na planilha.

## Requisito
Conectores do **Google Planilhas** e do **Google Drive** ligados na conta do Claude (a pasta da empresa no Drive, por exemplo pelo Google Drive para computador). Sem conector, use o modo CSV: `registro.py fonte . csv`.

## Implantação (Etapa 6) ou migração de uma planilha antiga
1. Pergunte: "Prefere o registro numa **Planilha Google com link** (a equipe usa pelo celular; recomendado) ou só nos **arquivos da pasta**?"
2. Se for planilha:
   1. Crie (ou use a existente) `Registro de marketing — <Empresa>`.
   2. Abas: **conteudo**, **contatos**, **como usar**. Linha 1 com os cabeçalhos de `registro.py cabecalhos`.
   3. Transforme a aba **conteudo** em **tabela** do Google Planilhas: `data` com tipo data; `status` e `como publica` com tipo lista suspensa (opções acima). Agrupe e recolha as colunas de planejamento (pilar a observações). Cores da linha pelo status: `publicado` verde claro, `agendado` azul claro, `atrasado` vermelho claro.
   4. **Visão filtrada "Próximos 7 dias"** na aba conteudo (no lugar de uma aba separada): condição personalizada na coluna `data`. Em planilha em português (separador `;`): `=E(B2>=HOJE()-1;B2<=HOJE()+7)`; em inglês: `=AND(B2>=TODAY()-1,B2<=TODAY()+7)`; e `status` diferente de `cancelado`; ordenada por data e hora. Pelo conector, grave a fórmula com nomes de função em inglês e o separador da localidade da planilha (`;` no Brasil), e confira lendo de volta: "Formula parse error" quase sempre é o separador.
   5. **Aba como usar**: cole o texto de `${CLAUDE_PLUGIN_ROOT}/modelos/como-usar-planilha.md`, uma linha por célula da coluna A, trocando `<Empresa>`.
   6. **Planilha antiga** (abas postar, publicacoes, semana, ideias, plano, melhorias): baixe todas as abas para os CSV de `registro/` com os nomes antigos (`postar.csv`, `publicacoes.csv`...), rode `registro.py iniciar .` (ele junta tudo em `conteudo.csv` e guarda os antigos em `registro/_legado/`), confira o resultado com o responsável, grave a aba **conteudo** e só então apague as abas antigas. Ideias, plano e melhorias ficam nos CSV da pasta.
   7. Compartilhamento: siga a escolha do usuário. Se ele quiser **"Qualquer pessoa com o link: Editor"**, explique uma vez: quem tiver o link pode editar e apagar; o histórico de versões do Google e o espelho local permitem recuperar.
   8. Registre: `registro.py fonte . planilhas "<link>"`, rode `registro.py iniciar .` e anote o link no `LEIA-ME.md` e no `status-implantacao.md`.

## Passo "Baixar" (início de cada rotina)
1. `registro.py pendentes .`: se houver pendências de uma sessão anterior, faça primeiro o **Enviar**.
2. Para as abas **conteudo** e **contatos**: leia todos os valores pelo conector, salve num `.json` temporário (a primeira linha é o cabeçalho) e rode `registro.py espelhar . <aba> <arquivo.json>`.
3. Se o programa avisar colunas faltando, acrescente-as pelo nome, no lugar da ordem oficial, e baixe de novo. Apague os `.json`. O espelho vale por 30 minutos.

## Passo "Enviar" (depois de gravar com os programas)
1. `registro.py pendentes .` lista cada alteração com `tabela`, `acao`, `id`, `campos` (coluna → valor) e, quando o id mudou, `id_anterior`.
2. Para cada pendência, na aba da `tabela`, **posicione cada valor pelo nome da coluna** da linha 1 (não pela ordem):
   - `adicionar`: nova linha no fim da tabela.
   - `atualizar`: ache a linha pelo `id` (ou pelo `id_anterior`, se houver) e troque só as células que mudaram. Se não achar, acrescente no fim e avise.
   - Grave com entrada de usuário (USER_ENTERED), para as datas virarem data.
3. Confira lendo de novo e rode `registro.py sincronizado .`.

## Regras
- Nunca apague linhas. Para descartar, `status` = `cancelado` e o motivo em `observações`.
- Se alguém editou a planilha e o mesmo item foi alterado localmente na mesma sessão, mostre as duas versões ao responsável antes de enviar.
- Edições da equipe direto na planilha valem: entram no espelho no próximo **Baixar**.
