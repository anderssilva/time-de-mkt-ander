---
name: tendencias-setor
description: Faz a grande pesquisa de tendências antes do plano do mês (e, se a empresa quiser, uma passada rápida toda semana), cruzando a pauta da empresa × o setor × os assuntos quentes do momento (Google Trends Brasil, notícias do setor, redes, dúvidas reais do público, datas e concorrentes); dá prioridade, decide "surfar ou pular", sugere ganchos com nota e entrega para o responsável validar os temas antes de qualquer produção. Use quando o usuário pedir "pesquisa de tendências", "o que está em alta no setor", "assuntos quentes", "tendências do mês", "o que vamos falar mês que vem", "Google Trends", ou quando a rodar-semana-marketing chegar à última semana do mês ou à passada semanal.
---

# Tendências do setor (antes do plano do mês)

> **Idioma:** responda sempre em **português do Brasil**: perguntas, resumos, avisos de andamento, arquivos e comentários, mesmo que a conversa, uma ferramenta ou um erro apareçam em inglês. Evite termos em inglês; quando precisar usar um, coloque o significado prático entre parênteses.

> **Arquivos recebidos:** todo arquivo que o usuário enviar no chat é guardado na pasta da empresa antes de ser usado, com `scripts/guardar-arquivo.py` (veja `${CLAUDE_PLUGIN_ROOT}/referencias/arquivos-recebidos.md`).

> **Pasta organizada:** nada fica solto na raiz da pasta da empresa e só existe **uma versão viva** de cada arquivo (nada de `-v2` ou `-AAAA-MM-DD` ao lado do original). Na peça: `texto.md`, `final/` (só o que vai ao ar) e `trabalho/` (o resto). Veja `${CLAUDE_PLUGIN_ROOT}/referencias/organizacao-pasta.md`.

> **Economia:** siga `${CLAUDE_PLUGIN_ROOT}/referencias/economia.md` (modelo certo para cada tarefa, folha de revisão em vez de abrir cada imagem, uma peça por conversa).

> **Atualização (início de toda atividade):** antes de começar, rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verificar-atualizacao.py" --rapido --intervalo 1` (rápido, silencioso quando está tudo em dia). Se avisar versão nova: mostre o que mudou e pergunte uma vez se atualiza agora. Com o ok, rode o mesmo programa com `--aplicar`, peça ao usuário para digitar `/reload-plugins` e dizer "continua", rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/atualizar-pasta.py" . --aplicar` (ajusta a pasta da empresa sem apagar nada) e retome a atividade. Se ele preferir depois, rode com `--adiar 12` e siga. Se você é um cargo (agente separado), pule esta verificação: o gerente já fez.

> **Quem executa:** o gerente prepara e conversa; a varredura é do cargo `pesquisador` (Sonnet) e a leitura de páginas que só abrem no navegador (Google Trends, TikTok Creative Center) é do `assistente-navegador` (Haiku). Veja `${CLAUDE_PLUGIN_ROOT}/referencias/orquestracao.md`.

## Para que serve
Coerência e engajamento: o mês sai de um **cruzamento** e não de um palpite.
- **Pauta da empresa:** pilares, oferta, tema do mês do plano trimestral (o que a empresa precisa dizer).
- **Setor:** notícias, regras, sazonalidade, eventos (o que está mudando para o cliente).
- **Assunto quente:** o que as pessoas estão buscando, comentando e perguntando agora.
Só entra o que acerta os três. Assunto quente que não conversa com a empresa é **pulado**, por mais em alta que esteja.

## Quando rodar
| Modo | Quando | Tempo | Saída |
|---|---|---|---|
| **Mensal (varredura completa)** | última semana do mês, antes do plano do mês seguinte | 30 a 60 min de trabalho do time; 10 min do responsável para validar | `01-plano/tendencias-AAAA-MM.md` + `01-plano/mes-AAAA-MM.md` |
| **Semanal (rápida, opcional)** | Passo 0 da rodar-semana-marketing, se `01-plano/rotinas.md` disser "Tendências semanais: sim" | 10 min | `01-plano/tendencias-AAAA-MM-Sxx.md`, no máximo 3 temas |

Se for o primeiro mês, rode a mensal assim que a implantação terminar.

## Passo 1. Preparar (gerente)
1. Leia `00-contexto/contexto-ia.md`, `compliance.md`, `01-plano/estrategia.md` (pilares, público, oferta), o plano do trimestre (tema do mês), a última leitura de `04-metricas/` e `00-contexto/fontes-setor.md`.
2. Se `fontes-setor.md` estiver vazio, monte com o responsável (uma vez): 10 a 20 **termos de busca do setor** (como o cliente fala, não como a empresa fala), associações e órgãos do setor, portais de notícia, eventos e feiras, concorrentes e perfis de referência, datas que mexem com o setor.
3. Defina o mês (`AAAA-MM`) e o modo.

## Passo 2. Varredura
1. **Navegador primeiro (gerente → `assistente-navegador`):** passe a tarefa fechada de ler o Google Trends Brasil (Em alta agora na categoria do setor; Explorar com os termos de `fontes-setor.md`, 90 dias e 12 meses; Pesquisas e Assuntos relacionados em ascensão) e o TikTok Creative Center (Brasil: hashtags e músicas em alta no setor). Ele devolve listas e números em texto, com o endereço de cada página; grave em `01-plano/trabalho/navegador-AAAA-MM.md`.
2. **Varredura completa (gerente → `pesquisador`):** tarefa fechada com pasta da empresa, mês, modo e "siga a skill tendencias-setor, Passos 2 e 3". Ele usa o arquivo do navegador e cobre os seis tipos de fonte, guardando **o link de cada achado**:

| Tipo | Onde olhar | O que tirar |
|---|---|---|
| `busca` | **Google Trends Brasil** (https://trends.google.com.br): "Em alta agora" com filtro Brasil e categoria do setor; "Explorar" com os termos do setor, últimos 90 dias e 12 meses, região do público; quadros **Pesquisas relacionadas** e **Assuntos relacionados** na aba **Em ascensão** ("Aumento repentino" = nascendo). Também o autocompletar do Google e "As pessoas também perguntam". | termos subindo, comparação entre termos, sazonalidade, perguntas reais |
| `noticia` | Google Notícias (setor, últimos 30 dias), Valor, Exame, InfoMoney, PEGN, portais e associações do setor em `fontes-setor.md`, LinkedIn Notícias | mudanças, números públicos, prazos |
| `regra` | órgãos reguladores, Diário Oficial, Receita, conselhos de classe | regras novas e datas-limite que afetam o cliente |
| `rede` | **TikTok Creative Center** (https://ads.tiktok.com/business/creativecenter, país Brasil: hashtags, músicas e vídeos em alta), sugestões de busca do YouTube, posts mais comentados do nicho no LinkedIn e no Instagram, áudios em alta nos Reels (só pelo aplicativo: peça ao responsável um print, se valer) | formatos e assuntos que estão prendendo atenção |
| `duvida` | aba **contatos** e **ideias** (origem comentário), caixas de perguntas dos stories, comentários dos últimos posts, AnswerThePublic | perguntas reais, com as palavras do cliente |
| `data` | datas comemorativas, sazonalidade do setor, feriados, datas fiscais, eventos e feiras do mês | ganchos de calendário com janela certa |
| `concorrente` | skill **referencias-nicho** (múltiplo sobre a mediana de cada perfil) | o que está rendendo acima do normal no nicho |

**Google Trends e TikTok Creative Center** só abrem no navegador (item 1). O assistente só mexe em filtros e campos de busca; não clica em mais nada. Sem o Chrome disponível, use a busca na web e diga no arquivo que o Google Trends não foi consultado. Se houver um conector de Google Trends ligado na conta, pode usá-lo no lugar do navegador.

Regras da varredura:
- Toda tendência precisa de **fonte com link**. Sem link, não entra.
- Número só se a fonte disser. Nada de inventar volume de busca.
- Fora sempre: política partidária, tragédias, crimes, saúde de pessoas, assuntos que o `compliance.md` veta e "oportunismo" (pegar carona em desgraça).
- Marca, personagem ou música de terceiros: só como referência de formato, nunca no conteúdo.

## Passo 3. Cruzar e priorizar (pesquisador)
Para cada tema candidato (8 a 15 no mensal; até 5 no semanal), preencha um item do `pesquisa.json` (formato: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tendencias.py" --modelo`): tema, pilar, assunto quente, tipo, fontes, fase (nascendo, subindo, pico, saturada, perene), janela, **aderência** (0 a 5: quanto conversa com o que a empresa vende e sabe), **força** (0 a 5), **risco** (0 a 2), **ângulo próprio** da empresa e **3 ganchos**.
Grave o `pesquisa.json` em `01-plano/trabalho/` e rode:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tendencias.py" 01-plano/trabalho/pesquisa-AAAA-MM.json --gravar`
O programa decide **surfar ou pular**, calcula prioridade e urgência, dá nota aos ganchos (gancho.py), compara com o que a empresa já publicou e grava `01-plano/tendencias-AAAA-MM.md`. Reescreva os ganchos abaixo de 60 e rode de novo.
O pesquisador devolve ao gerente: os 5 a 8 temas para surfar (tema, por que está quente, urgência, melhor gancho) e os pulados em uma linha cada.

## Passo 4. Validar com o responsável (gerente)
Mostre uma tabela curta, do mais prioritário ao menos:
| # | Tema | Por que está quente (fonte) | Quando postar | Melhor gancho (nota) | Formato |
E, abaixo, "Pulei: ..." em uma linha. Pergunte quais entram, o que ajustar e se falta algum assunto que ele está vendo no dia a dia (vendedores, clientes, eventos). **Nada vai para produção sem essa validação.**

## Passo 5. Plano do mês (gerente)
Com os temas validados:
1. Marque no `tendencias-AAAA-MM.md` os aprovados ([x]) e preencha "Decisão do responsável".
2. Crie `01-plano/mes-AAAA-MM.md` a partir de `01-plano/_modelo-mes.md`: tema do mês (do plano trimestral), temas aprovados com janela, formato e semana sugerida, datas do mês e a meta do mês. Equilibre: pelo menos metade das peças nos pilares de sempre; tendências temperam, não substituem.
3. Registre cada tema aprovado na aba ideias: `registro.py adicionar . ideias '{"ideia": "<tema>", "gancho": "<melhor gancho>", "angulo": "<ângulo>", "pilar": "...", "formato": "...", "origem": "tendências AAAA-MM", "decisao": "aprovada"}'` e faça o passo **Enviar** da planilha.
4. O **radar-pautas** de cada semana começa pelos temas aprovados daquela semana.

## Passada semanal (rápida)
Só três olhares: "Em alta agora" do Google Trends Brasil (categoria do setor), notícias do setor dos últimos 7 dias e datas dos próximos 10 dias. No máximo 3 temas, mesmo programa (`"modo": "semanal"`, `"semana": "AAAA-Sxx"`). Se algo estiver em **pico** e com aderência ≥ 4, proponha ao responsável **trocar** uma pauta da semana (não somar): ele decide.

## Depois (fecha o ciclo)
Na leitura mensal de métricas, compare as peças de tendência (origem "tendências") com as de sempre pelo `desempenho.py`. Se as tendências não renderem acima da mediana em 2 meses seguidos, registre uma melhoria (menos peso para tendências, ou outras fontes).
