# Pasta da empresa sempre organizada (arquitetura 2.0)

> **Idioma:** conduza tudo em português do Brasil.

**Três regras:**
1. **Nada solto na raiz.** Cada arquivo tem um lugar.
2. **Uma versão viva de cada coisa.** Nunca salve `arquivo-2026-10-30.md`, `arquivo-v2.md` ou uma pasta `v2-.../` ao lado do original. Atualize o arquivo vivo; a versão anterior vai para o histórico (`_historico/` no contexto, `trabalho/versoes/` na peça).
3. **O que vai ao ar fica só em `final/` da peça.** Nada de cópias em filas, saídas do chat ou pastas de envio. A planilha e o Metricool apontam para `final/`.

## O mapa

```
<Empresa>/                          (a pasta do projeto, no Drive ou no computador)
├── LEIA-ME.md                      guia do responsável
├── status-implantacao.md           andamento e histórico de atualizações
├── Registro de marketing — <Empresa>   a Planilha Google (abas conteudo, contatos, como usar)
├── 00-contexto/                    quem é a empresa (só os .md vivos na raiz)
│   ├── briefing, design, estilo-video, tom-de-voz, provas, compliance, marcacoes...
│   ├── materiais/                  marca (logos, fontes, manual), documentos, telas do produto, indice.md
│   ├── fotos/                      fotos reais
│   ├── referencias-design/  referencias-video/
│   └── _historico/                 versões anteriores dos arquivos de contexto
├── 01-plano/                       estrategia.md, plano-AAAA-Tn.md, rotinas.md,
│                                   tendencias-AAAA-MM.md (pesquisa do mês), mes-AAAA-MM.md (plano do mês)
├── 02-pautas/                      pautas-AAAA-Sxx.md (radar da semana)
├── 03-producao/AAAA-MM/Sxx_Pnnn_tema/   uma pasta por peça
│   ├── texto.md                    roteiro ou texto + legendas (versão viva)
│   ├── revisao-qualidade.md  revisao-estrategica.md
│   ├── final/                      SÓ o que vai ao ar, com nomes padronizados (Pnnn-01.png, Pnnn.mp4...)
│   ├── video-bruto/                gravações enviadas pelo responsável (só vídeo)
│   └── trabalho/                   todo o resto: carrossel/ (laminas.json, html, png), edicao/, telas/,
│                                   projeto de vídeo, folhas de revisão, prévias de trabalho, versoes/
├── 04-metricas/                    leitura-AAAA-MM.md
├── 05-canais/                      perfil-redes.md, relacionamento.md, artes do perfil
├── registro/                       espelho da planilha (conteudo, contatos) e memória interna (ideias, plano, melhorias)
└── _lixeira/AAAA-MM-DD-motivo/     o que foi descartado (nunca apague de vez)
```

## Nomes em `final/`
| Entrega | Nome |
|---|---|
| Lâminas do carrossel | `Pnnn-01.png`, `Pnnn-02.png`... |
| Carrossel em PDF (LinkedIn) | `Pnnn-linkedin.pdf` |
| Vídeo e capa | `Pnnn.mp4` e `Pnnn-capa.png` |
| Stories | `Pnnn-S1.png`, `Pnnn-S2.png`... |
| Onde vai a figurinha (só consulta, **não postar**) | `Pnnn-S1-previa.png`... |
| Material enviado a quem pede (isca) | `Pnnn-material.pdf` |
| Post de imagem única | `Pnnn.png` |

`final/` é montada pelo `scripts/finalizar-peca.py <pasta da peça> --aplicar --arrumar` **depois do ok final do responsável**. Se a peça mudar, gere de novo: a versão anterior de `final/` vai para `trabalho/versoes/<data>/` sozinha.

## Na prática
- **Ao gerar qualquer arquivo**, salve direto no lugar certo: arquivos de trabalho em `<peça>/trabalho/`, lâminas em `<peça>/trabalho/carrossel/`, edição em `<peça>/trabalho/edicao/`.
- **Nunca crie filas nem pacotes.** Para agendar ou mandar para a equipe, use o link da pasta `final/` da peça (no Drive) na aba `conteudo` da planilha. Se precisar mandar um .zip pelo chat, gere-o fora da pasta da empresa.
- **Ao corrigir um arquivo de contexto ou um texto**, edite o arquivo vivo. Antes de uma mudança grande, guarde a versão atual em `_historico/` (contexto) ou `trabalho/versoes/` (peça) com a data no nome.
- **No início de cada semana** (Passo 0 da rodar-semana-marketing) e no fim de cada sessão, rode a auditoria:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/organizar-pasta.py" .`
  - **Seguras** (cópias repetidas, pacotes .zip, arquivos de trabalho das peças, montar `final/` de peças já prontas): mostre o resumo e, com o ok, rode `--aplicar`. Só move; nada é apagado.
  - **Decidir** (qual versão vale, de qual peça é uma imagem solta): mostre ao responsável e, com a resposta, use `--viva "<arquivo que vale>"` ou `--mover "<item>" "<destino>"`.
- Imagens soltas numeradas na raiz (por exemplo, `q_01.png`… `q_12.png`): pergunte de qual peça são; se forem provas antigas, vão para `_lixeira/`.
- Mover arquivos dentro do Google Drive **não quebra** links já enviados nem agendamentos: o link do Drive segue o arquivo.
