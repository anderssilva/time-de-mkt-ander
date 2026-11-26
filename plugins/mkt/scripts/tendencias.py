#!/usr/bin/env python3
"""Organiza a pesquisa de tendências do mês: cruza pauta da empresa × setor × assunto quente,
dá prioridade, decide "surfar ou pular", avalia os ganchos e gera o arquivo para o responsável validar.

Uso (de dentro da pasta da empresa):
  python3 tendencias.py pesquisa.json                  mostra a tabela (não grava)
  python3 tendencias.py pesquisa.json --gravar         grava 01-plano/tendencias-AAAA-MM.md (ou -Sxx no modo rápido)
  python3 tendencias.py --modelo                       mostra o formato do pesquisa.json
  python3 tendencias.py pesquisa.json --json

Formato do pesquisa.json (o pesquisador preenche; uma entrada por tema candidato):
{
  "mes": "2026-12", "modo": "mensal" | "semanal", "semana": "2026-S50" (só no semanal),
  "temas": [{
     "tema": "Metas 2027 por representante",
     "pilar": "Gestão de representantes",           pilar da estratégia da empresa
     "tendencia": "Busca por 'meta de vendas 2027' subindo desde out.",
     "tipo": "busca" | "noticia" | "data" | "rede" | "duvida" | "regra" | "concorrente",
     "fontes": ["https://trends.google.com.br/...", "https://..."],    no mínimo 1 link
     "fase": "nascendo" | "subindo" | "pico" | "saturada" | "perene",
     "janela": "01/12 a 15/12" (quando faz sentido postar; vazio = qualquer data),
     "aderencia": 0-5,   quanto conversa com o que a empresa vende e sabe (5 = é o centro do negócio)
     "forca": 0-5,       evidência de interesse (volume de busca, notícias, comentários reais)
     "risco": 0-2,       0 = nenhum; 1 = pede cuidado; 2 = polêmica, política, tragédia, marca de terceiro
     "angulo": "o que a empresa diz de próprio sobre isso (experiência, dado, caso)",
     "ganchos": ["...", "...", "..."],
     "formato": "carrossel" | "reels" | "stories" | "post" | "linkedin"
  }]
}

Regras de decisão:
  PULAR  quando aderência <= 2 (forçado), risco = 2, fase "saturada" com aderência < 5, ou sem fonte.
  URGÊNCIA  pico = esta semana · subindo = este mês · nascendo = antecipar (ganha quem chega antes) ·
            perene = atemporal (entra quando faltar pauta) · saturada = só com ângulo muito próprio.
  PRIORIDADE (0 a 10) = aderência (peso 2) + força + bônus da fase − risco (peso 2).
"""
import importlib.util, json, os, re, sys
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
FASES = {"nascendo": (1, "antecipar"), "subindo": (2, "este mês"), "pico": (1, "esta semana"),
         "saturada": (-2, "só com ângulo próprio"), "perene": (0, "atemporal")}
TIPOS = {"busca", "noticia", "data", "rede", "duvida", "regra", "concorrente"}


def carregar(nome, arq):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, arq))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def avaliar(t, gancho, reg=None, emp="."):
    av = []
    fontes = [f for f in t.get("fontes", []) if re.match(r"https?://", str(f))]
    if not fontes:
        av.append("sem fonte com link: não entra sem comprovar")
    fase = t.get("fase", "perene")
    if fase not in FASES:
        av.append(f"fase desconhecida '{fase}'")
        fase = "perene"
    if t.get("tipo") and t["tipo"] not in TIPOS:
        av.append(f"tipo desconhecido '{t['tipo']}'")
    ad, fo, ri = (int(t.get(k, 0)) for k in ("aderencia", "forca", "risco"))
    bonus, urg = FASES[fase]
    bruto = ad * 2 + fo + bonus - ri * 2          # -6 a 17
    prioridade = round(max(0, min(10, (bruto + 2) / 19 * 10)), 1)
    motivo = ""
    if not fontes:
        motivo = "sem fonte"
    elif ri >= 2:
        motivo = "risco alto (polêmica ou assunto delicado)"
    elif ad <= 2:
        motivo = "não conversa com a empresa (seria forçado)"
    elif fase == "saturada" and ad < 5:
        motivo = "assunto saturado; só valeria com ângulo muito próprio"
    decisao = "PULAR" if motivo else "SURFAR"
    notas = []
    for g in t.get("ganchos", [])[:5]:
        n = gancho.nota(g)
        notas.append((n["nota"], g, n["mais_fraco"] if n["nota"] < 70 else ""))
    notas.sort(reverse=True)
    if notas and notas[0][0] < 60:
        av.append("ganchos fracos (melhor abaixo de 60): reescreva antes de validar")
    repet = []
    if reg and os.path.exists(os.path.join(emp, "registro", "conteudo.csv")):
        for tab in ("conteudo", "ideias"):
            try:
                for l in reg.ler(emp, tab, avisar=False):
                    nota = reg.parecido(t.get("tema", "") + " " + t.get("angulo", ""), l.get("tema", l.get("ideia", "")) + " " + l.get("ângulo", l.get("angulo", "")))
                    if nota >= 0.5:
                        repet.append((nota, l.get("id", ""), l.get("tema", l.get("ideia", ""))))
            except SystemExit:
                pass
    if repet:
        repet.sort(reverse=True)
        av.append(f"parecido com {repet[0][1]} ({repet[0][2]}): traga um ângulo novo ou pule")
    return {**t, "fase": fase, "urgencia": urg, "prioridade": prioridade, "decisao": decisao, "motivo": motivo,
            "fontes": fontes, "notas_ganchos": notas, "avisos": av}


def markdown(dados, res):
    mes = dados.get("mes", date.today().strftime("%Y-%m"))
    modo = dados.get("modo", "mensal")
    tit = f"Tendências {mes}" + (f" · {dados.get('semana')} (rápida)" if modo == "semanal" else " · varredura do mês")
    L = [f"# {tit}", "", f"Gerado em {date.today():%d/%m/%Y}. **Para validar:** marque [x] nos temas aprovados, "
         "ajuste o que quiser e devolva. Só os aprovados entram no plano do mês e no radar.", "",
         "| # | Validar | Tema | Pilar | Assunto quente | Fase | Urgência | Prioridade | Decisão | Melhor gancho (nota) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(res, 1):
        g = r["notas_ganchos"][0] if r["notas_ganchos"] else (0, "—", "")
        L.append(f"| {i} | {'[ ]' if r['decisao'] == 'SURFAR' else '—'} | {r.get('tema','')} | {r.get('pilar','')} | {r.get('tendencia','')} | "
                 f"{r['fase']} | {r['urgencia']} | {r['prioridade']} | {r['decisao']}{' (' + r['motivo'] + ')' if r['motivo'] else ''} | {g[1]} ({g[0]}) |")
    L += ["", "## Detalhe de cada tema", ""]
    for i, r in enumerate(res, 1):
        L += [f"### {i}. {r.get('tema','')} — {r['decisao']} · prioridade {r['prioridade']}",
              f"- **Por que está quente:** {r.get('tendencia','')} ({r.get('tipo','')}; janela: {r.get('janela') or 'qualquer data'})",
              f"- **O que a empresa diz de próprio:** {r.get('angulo','')}",
              f"- **Formato sugerido:** {r.get('formato','')}",
              "- **Ganchos:** " + "; ".join(f"\"{g}\" ({n}{', mais fraco: ' + f if f else ''})" for n, g, f in r["notas_ganchos"]),
              "- **Fontes:** " + " · ".join(r["fontes"])]
        if r["avisos"]:
            L.append("- **Atenção:** " + "; ".join(r["avisos"]))
        L.append("")
    L += ["## Decisão do responsável", "", "Aprovados: ", "Ajustes: ", "Validado em: "]
    return "\n".join(L) + "\n"


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--modelo":
        print(__doc__[__doc__.index("Formato"):__doc__.index("Regras de decisão")])
        return
    with open(a[0], encoding="utf-8") as f:
        dados = json.load(f)
    emp = a[a.index("--empresa") + 1] if "--empresa" in a else "."
    gancho = carregar("gancho", "gancho.py")
    try:
        reg = carregar("registro", "registro.py")
    except Exception:
        reg = None
    res = sorted((avaliar(t, gancho, reg, emp) for t in dados.get("temas", [])),
                 key=lambda r: (r["decisao"] == "SURFAR", r["prioridade"]), reverse=True)
    if "--json" in a:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    md = markdown(dados, res)
    if "--gravar" in a:
        mes = dados.get("mes", date.today().strftime("%Y-%m"))
        nome = f"tendencias-{mes}" + (f"-{dados['semana'].split('-')[-1]}" if dados.get("modo") == "semanal" and dados.get("semana") else "") + ".md"
        destino = os.path.join(emp, "01-plano", nome)
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        with open(destino, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"Gravado em {os.path.relpath(destino, emp)}")
    surf = [r for r in res if r["decisao"] == "SURFAR"]
    print(f"{len(res)} temas · {len(surf)} para surfar · {len(res) - len(surf)} para pular")
    for r in res:
        g = r["notas_ganchos"][0] if r["notas_ganchos"] else (0, "—", "")
        print(f"  {r['prioridade']:>4}  {r['decisao']:<6} {r.get('tema','')[:40]:<40} {r['fase']:<9} {r['urgencia']:<20} gancho {g[0]}"
              + (f"  [{'; '.join(r['avisos'])}]" if r["avisos"] else ""))


if __name__ == "__main__":
    main()
