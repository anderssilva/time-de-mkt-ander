---
name: agendar-publicacao
description: Leva as peças aprovadas ao ar: monta a pasta final/ da peça, preenche a aba "postar" da Planilha Google (a central de postagem da equipe, com arquivos, legenda, primeiro comentário, figurinhas e resposta no direct), agenda pelo Metricool com os arquivos do Drive ou, sem ele, publica pelo Chrome; marca os donos, prepara o recompartilhamento e mantém o registro. Use quando o usuário pedir "agenda as peças", "programa as publicações", "posta no Instagram", "sobe no Metricool", "marca como publicado", "prepara a planilha de postagem", "deixa pronto para a equipe postar", ou quando a skill rodar-semana-marketing chegar à etapa de agendamento. Nunca publica nem agenda nada sem confirmação explícita.
---

# Agendar e registrar publicações

> **Idioma:** responda sempre em **português do Brasil**: perguntas, resumos, avisos de andamento, arquivos e comentários, mesmo que a conversa, uma ferramenta ou um erro apareçam em inglês. Evite termos em inglês; quando precisar usar um, coloque o significado prático entre parênteses.

> **Arquivos recebidos:** todo arquivo que o usuário enviar no chat é guardado na pasta da empresa antes de ser usado, com `scripts/guardar-arquivo.py` (veja `${CLAUDE_PLUGIN_ROOT}/referencias/arquivos-recebidos.md`).

> **Pasta organizada:** nada fica solto na raiz da pasta da empresa e só existe **uma versão viva** de cada arquivo (nada de `-v2` ou `-AAAA-MM-DD` ao lado do original). Na peça: `texto.md`, `final/` (só o que vai ao ar) e `trabalho/` (o resto). Veja `${CLAUDE_PLUGIN_ROOT}/referencias/organizacao-pasta.md`.

> **Economia:** siga `${CLAUDE_PLUGIN_ROOT}/referencias/economia.md` (modelo certo para cada tarefa, folha de revisão em vez de abrir cada imagem, uma peça por conversa).

> **Atualização (início de toda atividade):** antes de começar, rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verificar-atualizacao.py" --rapido --intervalo 1` (rápido, silencioso quando está tudo em dia). Se avisar versão nova: mostre o que mudou e pergunte uma vez se atualiza agora. Com o ok, rode o mesmo programa com `--aplicar`, peça ao usuário para digitar `/reload-plugins` e dizer "continua", rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/atualizar-pasta.py" . --aplicar` (ajusta a pasta da empresa sem apagar nada) e retome a atividade. Se ele preferir depois, rode com `--adiar 12` e siga. Se você é um cargo (agente separado), pule esta verificação: o gerente já fez.

## Antes de começar
1. Trabalhe dentro da **pasta da empresa** (a pasta onde o Claude Code foi aberto, que tem `00-contexto/` e `registro/`). Se a pasta atual não for de uma empresa, pergunte qual é.
2. No modo Planilha Google, faça o passo **Baixar** (`${CLAUDE_PLUGIN_ROOT}/referencias/registro-planilhas.md`).
3. Liste as peças prontas: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/registro.py" listar . publicacoes status=pronto`.
   Só entram peças com `aprovado_por` e `data_aprovacao` preenchidos e com `revisao-qualidade.md` e `revisao-estrategica.md` aprovados na pasta. Se faltar algo, pare e diga o quê.
4. Leia `01-plano/rotinas.md` e `01-plano/estrategia.md` (canais e horários).

## Passo 1. Montar `final/` (uma vez por peça, depois do ok final)
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/finalizar-peca.py" <pasta da peça>` mostra o que vai para `final/`; confira e rode com `--aplicar --arrumar`. Só o que está em `final/` vai ao ar. **Nunca copie as entregas para outra pasta** (fila, saídas do chat, pacotes .zip): o que circula é o link.

## Passo 2. Link da pasta `final/` no Drive
Com a pasta da empresa no Google Drive, ache pelo conector do Drive a pasta da peça (pelo nome `Sxx_Pnnn_tema`) e, dentro dela, `final/`. Anote o link da pasta e o link de cada arquivo (`https://drive.google.com/file/d/<id>/view`). Arquivo recém-criado pode levar alguns minutos para aparecer no Drive; se ainda não estiver lá, espere e busque de novo.
Se a pasta da empresa estiver só no computador, avise: a equipe e o Metricool não enxergam os arquivos. Sugira passar a pasta para o Drive (Google Drive para computador) e, enquanto isso, use o envio de arquivo do Metricool ou a publicação pelo Chrome.

## Passo 3. Marcações (sempre)
- Leia `00-contexto/marcacoes.md`. Para cada peça, proponha quem marcar (donos das empresas e pessoas autorizadas, conforme o tema) com o @ de cada rede.
- Se a lista estiver vazia, peça uma vez: "Quem devo marcar nas publicações? Me passe os donos das empresas e outras pessoas autorizadas, com o @ do Instagram e o perfil do LinkedIn, que eu guardo em `00-contexto/marcacoes.md` para as próximas."

## Passo 4. Preencher a aba `postar` (central de postagem)
Para cada peça, rode:
```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/postar.py" <pasta da peça> --data DD/MM/AAAA --hora HH:MM --redes instagram,linkedin \
   --link-final "<link da pasta final/ no Drive>" [--link-material "<link do PDF da isca>"] [--marcacoes "@a @b"] [--como "manual (celular)"]
```
O programa lê `final/` e as seções fixas do `texto.md`/`roteiro.md` (Legenda (Instagram), Legenda (LinkedIn), Primeiro comentário, Palavra-chave, Resposta no direct, tabela de Stories) e mostra **uma linha por postagem** (`Pnnn-IG`, `Pnnn-LI`, `Pnnn-S1`...). Mostre ao responsável um resumo:
| id | Data e hora | Rede | Formato | Como publica | Arquivos | Legenda (início) | Marcações |
Com o ok, rode de novo com `--registrar` e faça o passo **Enviar** da planilha. Ajustes finos (horário diferente por rede, instruções extras) vão direto com `registro.py atualizar . postar <id> '{...}'`.
Atualize também a peça: `registro.py atualizar . publicacoes Pnnn '{"pasta": "<link da pasta da peça>"}'`.

## Passo 5. Qual caminho de publicação
1. **Conector do Metricool disponível:** seção Metricool (as linhas ficam `automático (Metricool)`).
2. **Sem Metricool:** seção **Publicar pelo Chrome**, ou deixe a linha `manual (celular)` para a equipe.
3. Stories são sempre `manual (celular)` (as figurinhas só funcionam no aplicativo).

## Metricool
- Liste as marcas e confirme qual é a da empresa. **Nunca agende na marca de outra empresa.**
- Plano gratuito: uma marca por conta, sem LinkedIn e com limite de publicações por mês (confira o limite atual na conta). Avise se a semana passar do limite.
- **Espere a confirmação do responsável** sobre o resumo do Passo 4. Só então agende.
- O Metricool só busca arquivos do Drive se a conta do Metricool tiver o **Google Drive conectado** (Metricool → configurações da marca → conexões). Se der erro de mídia, peça ao responsável para conectar uma vez.
- Agende com a legenda da linha e **os links dos arquivos de `final/` no Drive** como mídia, na ordem (lâminas `Pnnn-01`, `Pnnn-02`...; vídeo + capa). Primeiro comentário: use o campo de primeiro comentário do Metricool quando existir; se não, deixe na linha para a equipe.
- Se o conector não aceitar a mídia, crie o rascunho com a legenda e peça ao responsável para anexar a mídia no planejador do Metricool, pelo link retornado.
- Na aba postar: `status` = `agendado` e o link do agendamento em `observações`.

## Publicar pelo Chrome (quando não há Metricool)
Requer o Claude no Chrome (extensão) ligado e o Chrome aberto.
1. **Contas logadas:** peça ao responsável para entrar, no próprio Chrome, nas contas da empresa no **Instagram** (de preferência pelo **Meta Business Suite**, que permite agendar Instagram e Facebook) e no **LinkedIn**. O login é sempre dele: nunca digite senha nem códigos.
2. **Uma peça por vez, com o assistente de navegador (modelo leve, economiza o limite do plano):** passe ao agente `assistente-navegador` a tarefa fechada: rede e conta, arquivos de `final/` na ordem, legenda da linha da aba postar, marcações e se é para publicar agora ou agendar. Ele prepara tudo e **para antes do botão final**.
3. **Confirmação peça por peça.** Mostre ao responsável o resumo que o agente devolveu. Só depois do "pode publicar" chame o agente de novo com "o usuário autorizou publicar esta peça" para clicar em **Publicar** ou **Agendar**.
4. Se a página pedir algo inesperado (verificação, novo login, aceite de termos), pare e peça para o responsável resolver.
5. Ao terminar, grave o link na aba postar (`link do post`, `status` = `publicado`).

## Recompartilhamento
Depois de publicado, prepare uma mensagem curta e pronta para cada dono da lista de marcações, com o link do post e o pedido de recompartilhamento, na coluna `observações` da linha (ou mostre no chat). O envio é feito pelo responsável; não envie mensagens em nome dele.

## Registro
- Aba **postar** é a referência do dia a dia: `agendado` ao agendar; `publicado` + `link do post` ao confirmar; `cancelado` com o motivo em `observações` se cair.
- Aba **publicacoes** (uma linha por peça): `status` acompanha a principal postagem (Instagram) e `link` recebe o link do post.
- Os números entram toda semana pela skill **sincronizar-metricool** (tarefa agendada) ou pela equipe.
- Nunca apague linhas. Ao terminar, faça o passo **Enviar** da planilha.
