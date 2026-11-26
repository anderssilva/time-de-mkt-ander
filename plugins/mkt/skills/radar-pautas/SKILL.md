---
name: radar-pautas
description: Pesquisa e propõe as pautas da semana para uma empresa, conferindo o plano trimestral, as métricas e o histórico para não repetir conteúdo. Use quando o usuário pedir "radar da semana", "pautas da semana", "o que vamos publicar", "ideias de conteúdo para a [empresa]", ou quando a skill rodar-semana-marketing chamar a etapa de pautas. Não escolhe as pautas finais: entrega para a skill estrategista-marketing (modo seleção).
---

# Radar de pautas

> **Idioma:** responda sempre em **português do Brasil**: perguntas, resumos, avisos de andamento, arquivos e comentários, mesmo que a conversa, uma ferramenta ou um erro apareçam em inglês. Evite termos em inglês; quando precisar usar um, coloque o significado prático entre parênteses.

> **Arquivos recebidos:** todo arquivo que o usuário enviar no chat é guardado na pasta da empresa antes de ser usado, com `scripts/guardar-arquivo.py` (veja `${CLAUDE_PLUGIN_ROOT}/referencias/arquivos-recebidos.md`).

> **Pasta organizada:** nada fica solto na raiz da pasta da empresa e só existe **uma versão viva** de cada arquivo (nada de `-v2` ou `-AAAA-MM-DD` ao lado do original). Na peça: `texto.md`, `final/` (só o que vai ao ar) e `trabalho/` (o resto). Veja `${CLAUDE_PLUGIN_ROOT}/referencias/organizacao-pasta.md`.

> **Economia:** siga `${CLAUDE_PLUGIN_ROOT}/referencias/economia.md` (modelo certo para cada tarefa, folha de revisão em vez de abrir cada imagem, uma peça por conversa).

> **Atualização (início de toda atividade):** antes de começar, rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verificar-atualizacao.py" --rapido --intervalo 1` (rápido, silencioso quando está tudo em dia). Se avisar versão nova: mostre o que mudou e pergunte uma vez se atualiza agora. Com o ok, rode o mesmo programa com `--aplicar`, peça ao usuário para digitar `/reload-plugins` e dizer "continua", rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/atualizar-pasta.py" . --aplicar` (ajusta a pasta da empresa sem apagar nada) e retome a atividade. Se ele preferir depois, rode com `--adiar 12` e siga. Se você é um cargo (agente separado), pule esta verificação: o gerente já fez.

## Antes de começar
1. Trabalhe dentro da **pasta da empresa** (a pasta onde o Claude Code foi aberto, que tem `00-contexto/` e `registro/`). Se a pasta atual não for de uma empresa, pergunte qual é. Trabalhe só nela.
2. Se não existirem `00-contexto/contexto-ia.md` e `01-plano/estrategia.md`, pare e sugira a skill estruturar-marketing-empresa.
3. Leia: `contexto-ia.md`, `tom-de-voz.md`, `compliance.md`, `01-plano/estrategia.md`, o plano do trimestre atual (`01-plano/plano-AAAA-Tn.md`), a última leitura em `04-metricas/` e as melhorias aprovadas ou incorporadas (`registro.py listar . melhorias`).
4. Defina a semana no formato `AAAA-Sxx` (semana do ano, padrão ISO). Padrão: a próxima semana.

## Passo 1. Entender a semana
- Tema do mês e pilar foco (do plano trimestral) e o **plano do mês** (`01-plano/mes-AAAA-MM.md`): os temas de tendência **validados** para esta semana entram primeiro entre as candidatas, com a fonte e o gancho da pesquisa. Se o mês não tem pesquisa de tendências, sugira a skill **tendencias-setor** (sem travar a semana).
- Se existir `01-plano/tendencias-AAAA-MM-Sxx.md` (passada semanal) com tema aprovado, inclua-o.
- Cadência: quantas peças por canal e formato (da estratégia).
- O que funcionou na própria conta: as 3 melhores peças dos últimos 60 dias pelo `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/desempenho.py" . --dias 60` (múltiplo sobre a mediana e envios por mil de alcance). Anote gancho, formato e pilar delas.
- O que funciona no nicho: se houver `02-pautas/arquivo-referencias.md` com menos de 30 dias, use as referências de maior múltiplo como inspiração de gancho e formato (skill **referencias-nicho**). Se não houver ou estiver velho, sugira atualizar.
- Conteúdo-mãe disponível (vídeo longo, palestra, gravação, artigo): sugira a skill **reaproveitar** para virar várias peças de uma vez.
- Dúvidas reais do público: comentários e mensagens registrados como ideias (origem "comentário") e respostas das caixas de perguntas dos stories.
- Datas e eventos relevantes do setor na semana.

## Passo 2. Pesquisar
Use a busca na web. Para cada achado útil, guarde a fonte (link).
- Notícias e mudanças do setor nas últimas 2 semanas (o que a pesquisa do mês ainda não cobriu).
- Perguntas e dores frequentes do público prioritário (fóruns, comentários, buscas).
- Concorrentes listados no briefing: o que publicaram recentemente (só para não repetir e achar lacunas; nunca copiar).
- Se o usuário trouxer um vídeo ou post de referência, use como ponto de partida e registre a origem.

## Passo 3. Propor candidatas
Proponha o dobro da cadência semanal (ex.: cadência de 4 peças → 8 candidatas). Para cada uma:
- **Gancho:** a frase de abertura, até 12 palavras, concreta.
- **Ângulo:** a ideia específica que diferencia esta peça (o que ela defende ou ensina).
- Pilar, formato sugerido (reels, carrossel, LinkedIn), estágio do funil, por que agora, fonte.
Equilibre pilares e formatos conforme a estratégia. Nada de número, case ou depoimento que não esteja em `provas.md`.

## Passo 4. Conferir repetição (obrigatório)
Para cada candidata:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/registro.py" repeticao . "<gancho>" "<ângulo>"`
- Nota ≥ 0,65 (REPETIÇÃO): troque o ângulo ou descarte. Nunca proponha repetição sem dizer.
- Nota entre 0,45 e 0,65 (atenção): mantenha só se o ângulo for realmente novo e diga qual peça é parecida (Pnnn ou Innn).

## Passo 5. Gravar
1. Crie `02-pautas/pautas-AAAA-Sxx.md` a partir de `02-pautas/_modelo-pautas-semana.md` com a tabela de candidatas (gancho, ângulo, pilar, formato, por que agora, peça parecida, fonte).
2. Registre cada candidata na aba ideias:
   `registro.py adicionar . ideias '{"ideia": "...", "gancho": "...", "angulo": "...", "pilar": "...", "formato": "...", "origem": "radar AAAA-Sxx", "decisao": "proposta"}'`
3. Entregue para a skill **estrategista-marketing, modo seleção**. Se estiver no Claude Code e existir o agente `estrategista-marketing`, use-o (ele avalia sem ter visto a pesquisa).

## Regras
- Português do Brasil; termos em inglês com o significado entre parênteses.
- Pauta boa é específica e prática: "4 ajustes para a reunião de diretoria decidir" é melhor que "3 sinais de que sua reunião é perda de tempo" (só dor) ou "dicas de reunião" (genérico). Todo ângulo precisa deixar claro o que a pessoa vai conseguir fazer depois.
- Não escolha as pautas finais: isso é do estrategista e do responsável.
