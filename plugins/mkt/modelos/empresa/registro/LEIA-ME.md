# Registro

Tudo o que foi planejado, produzido, publicado e aprendido. A forma de guardar fica em `fonte.json`:

- **Planilha Google com link (recomendado):** as abas **conteudo** e **contatos** da planilha são a fonte oficial; a equipe abre pelo link. `conteudo.csv` e `contatos.csv` desta pasta são o espelho local. Link: (preenchido na implantação)
- **Só arquivos da pasta (CSV):** todos os CSV desta pasta são a fonte oficial. Para visualizar, abra no Google Planilhas. **Não edite com o Excel** (ele costuma estragar acentos e vírgulas).

| Arquivo | O que guarda | Na planilha? |
|---|---|---|
| `conteudo.csv` | **Uma linha por postagem** (Pnnn-IG, Pnnn-LI, Pnnn-S1...): data, rede, arquivos, textos, status, link, números e o planejamento (pilar, tema, gancho, ângulo, origem) | sim |
| `contatos.csv` | Pessoas que comentaram, mandaram mensagem ou viraram oportunidade (Cnnn), com o próximo passo | sim |
| `ideias.csv` | Pautas propostas pelo radar e pelas tendências (Innn), inclusive descartadas, com o motivo | não |
| `plano.csv` | Temas e metas por mês do trimestre | não |
| `melhorias.csv` | Aprendizados (Mnnn) até virarem regra | não |

Status da postagem: pauta → em produção → pronto (aprovado) → agendado → publicado (ou atrasado, cancelado).
Status da melhoria: proposta → aprovada → incorporada (ou recusada).
Status do contato: novo → respondido → em conversa → oportunidade → cliente (ou descartado).

As skills usam o programa `registro.py` do plugin (pasta `scripts/`) para ler e gravar aqui. Gancho e ângulo são obrigatórios: é por eles que se confere repetição. A pasta `_legado/` guarda o formato antigo (publicacoes e postar), se houver.
