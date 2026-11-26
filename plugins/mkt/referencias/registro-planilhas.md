# Registro em Planilha Google (central de postagem)

Use esta referência quando `registro/fonte.json` da pasta da empresa tiver `"tipo": "planilhas"` (o padrão recomendado). O programa `registro.py` avisa quando for preciso.

## Como funciona
- **Fonte oficial:** uma Planilha Google `Registro de marketing — <Empresa>`. A equipe abre pelo link, no navegador ou no celular, e é por ela que o dia a dia anda.
- **Espelho local:** os CSV em `registro/` são a cópia que o `registro.py` usa para calcular (próximo número, repetição de pautas, semana) e a cópia de segurança. Ninguém edita os CSV à mão.
- **Ciclo de toda rotina:** **Baixar** (planilha → espelho) no início · trabalhar com os programas · **Enviar** (espelho → planilha) no fim.

## As abas
| Aba | Para quem | O que tem |
|---|---|---|
| **semana** | equipe | O que postar de ontem até daqui a 7 dias (fórmula; não editar) |
| **postar** | equipe | **Uma linha por postagem** (peça × rede, ou cada story), com tudo para publicar e, depois, o link e os números |
| **como usar** | equipe | O passo a passo do dia a dia (texto fixo) |
| publicacoes | time de marketing | Uma linha por peça: pauta, gancho, aprovações, status e os números da peça no Instagram |
| ideias · plano · melhorias | time de marketing | Banco de ideias, plano do trimestre, aprendizados |
| contatos | equipe e time | Quem comentou a palavra-chave ou mandou mensagem, e o próximo passo |

Cabeçalhos de cada aba: `registro.py cabecalhos` (na ordem). A aba **postar** usa títulos em português simples, para a equipe:
`id · data · hora · rede · formato · como publica · arquivos (link) · legenda (copiar e colar) · primeiro comentário (fixar) · marcações · figurinhas e instruções · palavra-chave · resposta no direct (copiar e colar) · link do material · status · link do post · feito por · feito em · alcance · curtidas · comentários · salvamentos · compartilhamentos · métricas em · observações`

- `id`: `Pnnn-IG`, `Pnnn-LI`, `Pnnn-TT`, `Pnnn-FB` (rede) ou `Pnnn-S1`, `Pnnn-S2` (stories).
- `data`: data real (dd/mm/aaaa), para a aba semana funcionar. `hora`: livre ("10:00", "logo depois da P019").
- `como publica`: `automático (Metricool)` · `manual (celular)` · `manual (computador)`.
- `arquivos (link)`: **link da pasta `final/` da peça no Google Drive** e, entre parênteses, quais arquivos. Nunca crie cópias em outra pasta.
- `status`: `em produção` · `pronto` · `agendado` · `publicado` · `atrasado` · `cancelado`.
- Números (`alcance`... `métricas em`): preenchidos pela sincronização semanal com o Metricool (skill sincronizar-metricool) ou pela equipe.

## Requisito
O **conector do Google Planilhas** (Google Sheets) ligado na conta do Claude, com acesso à planilha. É por ele que o Claude lê e grava. Para os links de `final/`, o **conector do Google Drive** (a pasta da empresa precisa estar no Drive, por exemplo sincronizada pelo Google Drive para computador).
- Um link público serve só para **ler**. Sem o conector, use o modo CSV: `registro.py fonte . csv`.

## Implantação (Etapa 6) ou passagem para a 2.0
1. Pergunte: "Prefere o registro numa **Planilha Google com link** (mais fácil para a equipe ver e editar; recomendado) ou nos **arquivos da pasta**?"
2. Se for planilha:
   1. Crie (ou use a existente) `Registro de marketing — <Empresa>` e anote o link.
   2. Abas na ordem: **semana**, **postar**, **como usar**, publicacoes, ideias, plano, melhorias, contatos. Linha 1 com os cabeçalhos de `registro.py cabecalhos`, congelada. Se a aba já existir com outra ordem ou com nomes antigos (`onde postar`, `feito por / data`), reorganize preservando os dados.
   3. **Aba semana**, célula A1 (cabeçalho fixo) e A2 (fórmula):
      - A1:L1: `data · hora · id · rede · formato · como publica · arquivos (link) · legenda (copiar e colar) · primeiro comentário (fixar) · figurinhas e instruções · palavra-chave · status`
      - A2, planilha em **português** (separador `;`, o padrão no Brasil):
        `=IFERROR(SORT(CHOOSECOLS(FILTER(postar!A2:O500; postar!B2:B500>=TODAY()-1; postar!B2:B500<=TODAY()+7; postar!O2:O500<>"cancelado"); 2; 3; 1; 4; 5; 6; 7; 8; 9; 11; 12; 15); 1; TRUE); "Nada para postar nos próximos 7 dias.")`
      - Planilha em inglês: a mesma fórmula com `,` no lugar de `;`. Confira a localidade (Arquivo → Configurações) e leia a célula depois de gravar: "Formula parse error" quase sempre é o separador errado.
      - Formate a coluna A como data (`ddd dd/mm`) e a B como hora (`hh:mm`). A coluna `data` da aba postar precisa ser data de verdade (tipo Data, se a aba for uma tabela).
      - Se a aba postar for uma **tabela** do Google Planilhas, as listas de `status` e `como publica` se ajustam nas propriedades da coluna (tipo lista suspensa), não pela validação de dados.
   4. **Aba como usar**: cole o texto de `${CLAUDE_PLUGIN_ROOT}/modelos/como-usar-planilha.md` (uma linha por célula da coluna A), trocando `<Empresa>`.
   5. **Listas na aba postar** (validação de dados): `status` e `como publica` com as opções acima; formatação condicional da linha inteira: `publicado` verde claro, `atrasado` vermelho claro, `agendado` azul claro.
   6. Compartilhamento: siga a escolha do usuário. Se ele quiser **"Qualquer pessoa com o link: Editor"**, explique uma vez, sem insistir: quem tiver o link pode editar e apagar; o histórico de versões do Google e o espelho local permitem recuperar.
   7. Registre: `registro.py fonte . planilhas "<link>"`, rode `registro.py iniciar .` e faça o **Baixar**.
   8. Anote o link no `LEIA-ME.md` e no `status-implantacao.md` da empresa.

## Passo "Baixar" (início de cada rotina)
1. `registro.py pendentes .`: se houver pendências de uma sessão anterior, faça primeiro o **Enviar**.
2. Para cada aba de dados (`postar`, `publicacoes`, `ideias`, `plano`, `melhorias`, `contatos`): leia todos os valores pelo conector (do A1 até a última coluna e linha usadas), salve a lista de linhas num `.json` temporário (a primeira linha é o cabeçalho) e rode `registro.py espelhar . <aba> <arquivo.json>`.
3. Se o programa avisar colunas faltando na planilha, acrescente-as **pelo nome**, no lugar da ordem oficial, sem apagar dados, e baixe de novo.
4. Apague os `.json` temporários. O espelho vale por 30 minutos.

## Passo "Enviar" (depois de gravar com os programas)
1. `registro.py pendentes .` lista cada alteração com `tabela`, `acao`, `id` e `campos` (nome da coluna → valor).
2. Para cada pendência, na aba da `tabela`, **use os nomes das colunas da linha 1 da planilha** para posicionar cada valor (não confie na ordem):
   - `acao = "adicionar"`: nova linha no fim da aba.
   - `acao = "atualizar"`: ache a linha cujo `id` é igual e troque só as células dos `campos` que mudaram. Se não achar, acrescente no fim e avise.
   - Tabela `plano` (sem id): sempre acrescente.
   - Grave datas com entrada de usuário (USER_ENTERED), para virarem data de verdade.
3. Confira lendo a aba de novo e então rode `registro.py sincronizado .`.

## Regras
- Nunca apague linhas da planilha. Para descartar, mude o status (`cancelado` em postar, `descartado` em publicacoes).
- Se alguém editou a planilha e o mesmo item foi alterado localmente na mesma sessão, mostre as duas versões ao responsável e pergunte qual vale antes de enviar.
- Edições feitas pela equipe direto na planilha valem: entram no espelho no próximo **Baixar**.
- A equipe trabalha só nas abas **semana**, **postar** e **contatos**. As outras são do time de marketing.
