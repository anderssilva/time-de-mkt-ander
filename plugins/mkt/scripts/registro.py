#!/usr/bin/env python3
"""Registro de marketing por empresa.

Tabelas:
  conteudo   UMA LINHA POR POSTAGEM (peça × rede, ou cada story). É a central da equipe e do time:
             o que postar, quando, onde, com quais arquivos e textos; depois, o link e os números;
             no fim, as colunas de planejamento (pilar, tema, gancho, ângulo, origem).
             id: Pnnn-IG, Pnnn-LI, Pnnn-TT, Pnnn-FB, Pnnn-YT (rede) ou Pnnn-S1, Pnnn-S2 (stories).
             Enquanto a peça é só pauta, a linha pode ter o id curto Pnnn; o postar.py desdobra por rede.
  contatos   quem comentou a palavra-chave ou mandou mensagem (o Claude registra; a equipe consulta).
  ideias · plano · melhorias   memória interna do time: ficam só nos arquivos da pasta, nunca na planilha.

Duas formas de guardar (registro/fonte.json):
- "csv": os CSV em <pasta da empresa>/registro/ são a fonte oficial de tudo.
- "planilhas": a Planilha Google é a fonte oficial de conteudo e contatos (abas "conteudo" e "contatos");
  os CSV dessas duas viram espelho local. ideias, plano e melhorias continuam só nos CSV.
  Leia referencias/registro-planilhas.md do plugin.

Uso (de dentro da pasta da empresa, onde o caminho é "."):
  python3 registro.py iniciar   <pasta>                 cria/atualiza as tabelas (e migra o formato antigo)
  python3 registro.py proximo   <pasta> conteudo|ideias|melhorias|contatos
  python3 registro.py adicionar <pasta> <tabela> '{"campo": "valor", ...}'
  python3 registro.py atualizar <pasta> <tabela> <id> '{"campo": "valor", ...}'
        em conteudo, o id curto (P019) atualiza todas as linhas da peça (P019, P019-IG, P019-S1...)
  python3 registro.py listar    <pasta> <tabela> [campo=valor ...]
  python3 registro.py semana    <pasta> [AAAA-MM-DD]     o que postar nos 7 dias a partir da data e o que atrasou
  python3 registro.py repeticao <pasta> "<gancho>" "<ângulo>" [--limite 0.45]
  python3 registro.py melhoria-parecida <pasta> "<problema>"
  python3 registro.py fonte     <pasta> [csv | planilhas <link>]
  python3 registro.py cabecalhos
  python3 registro.py espelhar  <pasta> conteudo|contatos <arquivo.json>   (só no modo planilhas)
  python3 registro.py pendentes <pasta>                                    (só no modo planilhas)
  python3 registro.py sincronizado <pasta>                                 (só no modo planilhas)

Regras:
- Nunca apaga linhas. Para descartar, mude o status (conteudo: cancelado).
- "repeticao" compara gancho e ângulo com todo o conteúdo e as ideias (inclusive cancelados).
  Acima de 0,45 merece atenção; acima de 0,65 é repetição.
"""
import csv, json, os, re, shutil, sys, unicodedata
from difflib import SequenceMatcher
from datetime import date, datetime

REF_PLANILHAS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "referencias", "registro-planilhas.md")
ESPELHO_VALIDO_MIN = 30
_AVISADO = False

CONTEUDO = [
    # equipe
    "id", "data", "hora", "rede", "formato", "status", "como publica", "arquivos (link)", "legenda",
    "primeiro comentário", "instruções", "palavra-chave", "resposta no direct", "link do post", "feito por",
    # números (sincronização com o Metricool)
    "alcance", "curtidas", "comentários", "salvamentos", "compartilhamentos",
    # planejamento (time de marketing)
    "pilar", "tema", "gancho", "ângulo", "origem", "observações"]
COLS_PECA = ["pilar", "tema", "gancho", "ângulo", "origem"]          # iguais em todas as linhas da peça
NUMEROS = ["alcance", "curtidas", "comentários", "salvamentos", "compartilhamentos"]
ALIASES = {"legenda (copiar e colar)": "legenda", "primeiro comentário (fixar)": "primeiro comentário",
           "resposta no direct (copiar e colar)": "resposta no direct", "angulo": "ângulo", "observacoes": "observações",
           "figurinhas e instruções": "instruções", "onde postar": "rede", "feito por / data": "feito por",
           "comentarios": "comentários", "arquivos": "arquivos (link)"}

TABELAS = {
    "conteudo": ("P", CONTEUDO),
    "contatos": ("C", ["id", "data", "canal", "nome", "usuario", "origem_peca", "tipo", "mensagem", "status",
                       "proximo_passo", "data_proximo", "observacoes"]),
    "ideias": ("I", ["id", "data", "ideia", "gancho", "angulo", "pilar", "formato", "origem", "decisao", "motivo",
                     "virou_peca"]),
    "plano": (None, ["trimestre", "mes", "tema", "pilar_foco", "peca_mae", "meta_entrada", "meta_saida", "resultado"]),
    "melhorias": ("M", ["id", "data", "peca", "origem", "problema", "causa", "regra_proposta", "onde_aplicar",
                        "ocorrencias", "status", "data_incorporacao"]),
}
NA_PLANILHA = ("conteudo", "contatos")
STATUS = {
    "conteudo": {"pauta", "em produção", "pronto", "agendado", "publicado", "atrasado", "cancelado"},
    "melhorias": {"proposta", "aprovada", "incorporada", "recusada"},
    "contatos": {"novo", "respondido", "em conversa", "oportunidade", "cliente", "descartado"},
}
REDES = {"instagram": "IG", "linkedin": "LI", "tiktok": "TT", "facebook": "FB", "youtube": "YT"}


# ---------- fonte (csv ou planilha) ----------
def arq_fonte(emp):
    return os.path.join(emp, "registro", "fonte.json")


def fonte(emp):
    p = arq_fonte(emp)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {"tipo": "csv"}


def salvar_fonte(emp, dados):
    os.makedirs(os.path.join(emp, "registro"), exist_ok=True)
    with open(arq_fonte(emp), "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def id_planilha(link):
    m = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]+)", link)
    return m.group(1) if m else link.strip()


def modo_planilhas(emp):
    return fonte(emp).get("tipo") == "planilhas"


def avisar_espelho(emp, tab):
    global _AVISADO
    if _AVISADO or tab not in NA_PLANILHA or not modo_planilhas(emp):
        return
    _AVISADO = True
    ult = fonte(emp).get("ultimo_espelho")
    idade = None
    if ult:
        try:
            idade = (datetime.now() - datetime.fromisoformat(ult)).total_seconds() / 60
        except ValueError:
            idade = None
    if idade is None or idade > ESPELHO_VALIDO_MIN:
        quando = "nunca" if idade is None else f"há {int(idade)} min"
        print(f"ATENÇÃO: esta empresa usa Planilha Google e o espelho local foi atualizado {quando}. "
              f"Baixe as abas conteudo e contatos antes de confiar nestes dados (passo 'Baixar' em {REF_PLANILHAS}).", file=sys.stderr)


def registrar_pendente(emp, tab, acao, linha, id_anterior=None):
    if tab not in NA_PLANILHA or not modo_planilhas(emp):
        return
    cols = TABELAS[tab][1]
    reg = {"tabela": tab, "acao": acao, "id": linha.get("id", ""), "campos": {c: linha.get(c, "") for c in cols}}
    if id_anterior and id_anterior != linha.get("id"):
        reg["id_anterior"] = id_anterior
    with open(os.path.join(emp, "registro", ".pendentes.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")


def avisar_pendentes(emp, tab):
    if tab in NA_PLANILHA and modo_planilhas(emp):
        print(f"PLANILHA: alteração pendente na aba '{tab}'. Envie para a Planilha Google (passo 'Enviar' em {REF_PLANILHAS}).")


def pendentes(emp):
    p = os.path.join(emp, "registro", ".pendentes.jsonl")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def sincronizado(emp):
    p = os.path.join(emp, "registro", ".pendentes.jsonl")
    if os.path.exists(p):
        hist = os.path.join(emp, "registro", ".sincronizados.log")
        with open(p, encoding="utf-8") as f, open(hist, "a", encoding="utf-8") as h:
            for l in f:
                if l.strip():
                    h.write(datetime.now().isoformat(timespec="seconds") + " " + l)
        os.remove(p)
    print("Pendências marcadas como enviadas.")


def espelhar(emp, tab, arquivo):
    """Grava no CSV local o conteúdo de uma aba da planilha (lista de linhas; a primeira é o cabeçalho)."""
    if tab not in NA_PLANILHA:
        sys.exit(f"A tabela {tab} não fica na planilha (só conteudo e contatos).")
    if not modo_planilhas(emp):
        sys.exit("Esta empresa não está no modo planilhas. Use: registro.py fonte <pasta> planilhas <link>")
    if pendentes(emp):
        sys.exit("Há alterações locais ainda não enviadas para a planilha. Rode o passo 'Enviar' antes de baixar.")
    with open(arquivo, encoding="utf-8") as f:
        valores = json.load(f)
    if isinstance(valores, dict):
        valores = valores.get("values", [])
    if not valores:
        sys.exit(f"Aba {tab} vazia: a planilha precisa ter ao menos a linha de cabeçalho (registro.py cabecalhos).")
    al = ALIASES if tab == "conteudo" else {}
    cab = [al.get(str(c).strip().lower(), str(c).strip()) for c in valores[0]]
    cols = TABELAS[tab][1]
    faltam = [c for c in cols if c not in cab]
    sobram = [c for c in cab if c and c not in cols]
    linhas = []
    for v in valores[1:]:
        if not any(str(x).strip() for x in v):
            continue
        linhas.append({c: (str(v[i]) if i < len(v) else "") for i, c in enumerate(cab) if c in cols})
    gravar(emp, tab, linhas)
    f = fonte(emp)
    f["ultimo_espelho"] = datetime.now().isoformat(timespec="seconds")
    salvar_fonte(emp, f)
    print(f"{tab}: {len(linhas)} linhas espelhadas.")
    if faltam:
        print(f"Colunas que faltam na planilha (acrescente pelo nome, na ordem de 'registro.py cabecalhos'): {faltam}")
    if sobram:
        print(f"Colunas da planilha ignoradas (não fazem parte do registro): {sobram}")


# ---------- arquivos ----------
def caminho(emp, tab):
    return os.path.join(emp, "registro", f"{tab}.csv")


def ler(emp, tab, avisar=True):
    if avisar:
        avisar_espelho(emp, tab)
    p = caminho(emp, tab)
    if not os.path.exists(p):
        sys.exit(f"Arquivo não encontrado: {p}. Rode: registro.py iniciar {emp}")
    with open(p, encoding="utf-8", newline="") as f:
        al = ALIASES if tab == "conteudo" else {}
        return [{al.get(k, k): v for k, v in l.items()} for l in csv.DictReader(f)]


def gravar(emp, tab, linhas):
    cols = TABELAS[tab][1]
    p = caminho(emp, tab)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for l in linhas:
            w.writerow({c: l.get(c, "") for c in cols})
    os.replace(tmp, p)


# ---------- migração do formato antigo (postar + publicacoes) ----------
def _data_hora(t):
    t = (t or "").strip()
    ds = re.findall(r"\d{2}/\d{2}/\d{4}", t)
    hs = re.search(r"\b(\d{1,2}:\d{2})", t)
    data = ds[-1] if ds else ""
    extra = t if (len(ds) != 1 or re.search(r"\d{1,2}\s*(?:a|e)\s*\d", t)) and t else ""
    return data, (hs.group(1) if hs else ""), extra


def _status(st):
    s = (st or "").strip().lower()
    for chave, novo in (("cancel", "cancelado"), ("descart", "cancelado"), ("publicad", "publicado"),
                        ("agendad", "agendado"), ("atrasad", "atrasado"), ("pronto", "pronto"),
                        ("em produ", "em produção"), ("em revis", "em produção"), ("aprovad", "pauta"),
                        ("ideia", "pauta"), ("pauta", "pauta")):
        if s.startswith(chave):
            guarda = novo in ("cancelado", "pauta") and s not in (chave, novo)   # motivo só importa quando cancela ou volta a pauta
            return novo, (st if guarda else "")
    return ("pauta", st) if s else ("pauta", "")


def migrar_antigo(emp):
    reg = os.path.join(emp, "registro")
    pub_p, pos_p = os.path.join(reg, "publicacoes.csv"), os.path.join(reg, "postar.csv")
    if not (os.path.exists(pub_p) or os.path.exists(pos_p)):
        return None
    if os.path.exists(caminho(emp, "conteudo")):
        with open(caminho(emp, "conteudo"), encoding="utf-8") as f:
            if sum(1 for l in f if l.strip()) > 1:
                # já migrado (por exemplo, pela planilha): só guarda os arquivos antigos
                leg = os.path.join(reg, "_legado")
                os.makedirs(leg, exist_ok=True)
                for p in (pub_p, pos_p):
                    if os.path.exists(p):
                        base, ext = os.path.splitext(os.path.basename(p))
                        shutil.move(p, os.path.join(leg, f"{base}-antigo{ext}"))
                return None

    def lercsv(p):
        if not os.path.exists(p):
            return []
        with open(p, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    pubs, posts = lercsv(pub_p), lercsv(pos_p)
    por_peca = {}
    for l in posts:
        ident = re.sub(r"\s+", "-", (l.get("id") or "").strip())
        m = re.match(r"(P\d{3,4})(?:-(.+))?$", ident)
        if not m:
            continue
        suf = m.group(2) or REDES.get((l.get("rede") or l.get("onde postar") or "").strip().lower(), "IG")
        l["_id"] = f"{m.group(1)}-{suf}"
        por_peca.setdefault(m.group(1), []).append(l)
    novas = []
    vistos = set()
    for p in pubs:
        P = (p.get("id") or "").strip()
        st, motivo = _status(p.get("status"))
        data, hora, extra = _data_hora(p.get("data_publicacao"))
        obs = "; ".join(x for x in [p.get("observacoes", ""), f"status antigo: {motivo}" if motivo else "",
                                     f"datas: {extra}" if extra else ""] if x)
        plano = {"pilar": p.get("pilar", ""), "tema": p.get("tema", ""), "gancho": p.get("gancho", ""),
                 "ângulo": p.get("angulo", ""), "origem": p.get("origem", ""), "observações": obs}
        linhas_postar = por_peca.get(P, [])
        if linhas_postar:
            for l in linhas_postar:
                st2, mot2 = _status(l.get("status"))
                instr = " ".join(x for x in [f"Marcar: {l['marcações']}." if l.get("marcações") else "",
                                              l.get("figurinhas e instruções", "")] if x)
                resp = l.get("resposta no direct (copiar e colar)", "")
                mat = l.get("link do material", "")
                if mat and mat not in ("—", "-") and mat not in resp:
                    resp = (resp + f" Material: {mat}").strip()
                d2, h2, _ = _data_hora(l.get("data"))
                n = {"id": l["_id"], "data": d2 or l.get("data", ""), "hora": l.get("hora", "") or h2,
                     "rede": l.get("rede") or l.get("onde postar", ""), "formato": l.get("formato", ""),
                     "status": st2, "como publica": (l.get("como publica", "") or "").strip(),
                     "arquivos (link)": l.get("arquivos (link)", ""), "legenda": l.get("legenda (copiar e colar)", ""),
                     "primeiro comentário": l.get("primeiro comentário (fixar)", ""), "instruções": instr,
                     "palavra-chave": l.get("palavra-chave", ""), "resposta no direct": resp,
                     "link do post": l.get("link do post", ""), "feito por": l.get("feito por") or l.get("feito por / data", "")}
                n.update({k: l.get(k, "") for k in ("alcance", "curtidas", "comentários", "salvamentos", "compartilhamentos")})
                n.update(plano)
                if mot2 or l.get("observações"):
                    n["observações"] = "; ".join(x for x in [obs, l.get("observações", ""), f"status antigo: {mot2}" if mot2 else ""] if x)
                if n["id"].endswith("-IG") and not any(n.get(k) for k in NUMEROS):
                    n.update({"alcance": p.get("alcance", ""), "curtidas": p.get("curtidas", ""),
                              "comentários": p.get("comentarios", ""), "salvamentos": p.get("salvamentos", ""),
                              "compartilhamentos": p.get("compartilhamentos", "")})
                novas.append(n)
                vistos.add(l["_id"])
        else:
            formato = p.get("formato", "")
            rede = p.get("canal", "") or "Instagram"
            ident = P if formato.lower().startswith("stor") or st == "pauta" else f"{P}-{REDES.get(rede.lower(), 'IG')}"
            n = {"id": ident, "data": data, "hora": hora, "rede": rede + (" Stories" if formato.lower().startswith("stor") and "stor" not in rede.lower() else ""),
                 "formato": formato, "status": st, "link do post": p.get("link", ""),
                 "alcance": p.get("alcance", ""), "curtidas": p.get("curtidas", ""), "comentários": p.get("comentarios", ""),
                 "salvamentos": p.get("salvamentos", ""), "compartilhamentos": p.get("compartilhamentos", "")}
            n.update(plano)
            novas.append(n)
    for P, ls in por_peca.items():   # linhas de postar sem peça em publicacoes
        for l in ls:
            if l["_id"] not in vistos:
                novas.append({"id": l["_id"], "data": l.get("data", ""), "hora": l.get("hora", ""), "rede": l.get("rede", ""),
                              "formato": l.get("formato", ""), "status": _status(l.get("status"))[0],
                              "legenda": l.get("legenda (copiar e colar)", ""), "arquivos (link)": l.get("arquivos (link)", "")})
    gravar(emp, "conteudo", novas)
    leg = os.path.join(reg, "_legado")
    os.makedirs(leg, exist_ok=True)
    for p in (pub_p, pos_p):
        if os.path.exists(p):
            shutil.move(p, os.path.join(leg, os.path.basename(p)))
    return len(novas)


def iniciar(emp):
    os.makedirs(os.path.join(emp, "registro"), exist_ok=True)
    n = migrar_antigo(emp)
    if n is not None:
        print(f"conteudo: criado a partir de publicacoes + postar ({n} linhas); arquivos antigos guardados em registro/_legado/")
    for tab, (_, cols) in TABELAS.items():
        p = caminho(emp, tab)
        if os.path.exists(p):
            with open(p, encoding="utf-8", newline="") as f:
                atuais = [(ALIASES.get(c, c) if tab == "conteudo" else c) for c in next(csv.reader(f), [])]
            faltam = [c for c in cols if c not in atuais]
            if faltam:
                gravar(emp, tab, ler(emp, tab, avisar=False))
                print(f"{tab}: colunas adicionadas {faltam}")
            else:
                print(f"{tab}: ok")
        else:
            gravar(emp, tab, [])
            print(f"{tab}: criado")


# ---------- operações ----------
def peca(ident):
    m = re.match(r"(P\d{3,4})", ident or "")
    return m.group(1) if m else ""


def proximo(emp, tab):
    pref = TABELAS[tab][0]
    if not pref:
        sys.exit("Esta tabela não usa id.")
    nums = [int(m.group(1)) for l in ler(emp, tab) if (m := re.match(pref + r"(\d+)", l.get("id", "")))]
    if tab == "conteudo" and os.path.exists(caminho(emp, "ideias")):
        nums += [int(m.group(1)) for l in ler(emp, "ideias", avisar=False) if (m := re.match(r"P(\d+)", l.get("virou_peca", "")))]
    return f"{pref}{(max(nums) + 1 if nums else 1):03d}"


def validar(tab, dados):
    cols = TABELAS[tab][1]
    if tab == "conteudo":
        dados = {ALIASES.get(k, k): v for k, v in dados.items()}
    ruins = [k for k in dados if k not in cols]
    if ruins:
        sys.exit(f"Campos desconhecidos em {tab}: {ruins}. Válidos: {cols}")
    st = dados.get("status")
    if st and tab in STATUS and st not in STATUS[tab]:
        sys.exit(f"Status inválido '{st}'. Válidos: {sorted(STATUS[tab])}")
    return dados


def adicionar(emp, tab, dados):
    dados = validar(tab, dados)
    linhas = ler(emp, tab)
    if TABELAS[tab][0]:
        dados.setdefault("id", proximo(emp, tab))
        if any(l["id"] == dados["id"] for l in linhas):
            sys.exit(f"Id {dados['id']} já existe em {tab}. Use atualizar.")
    hoje = date.today().isoformat()
    if tab == "conteudo":
        dados.setdefault("status", "pauta")
    if tab in ("ideias", "contatos", "melhorias"):
        dados.setdefault("data", hoje)
    if tab == "contatos":
        dados.setdefault("status", "novo")
    if tab == "melhorias":
        dados.setdefault("status", "proposta")
        dados.setdefault("ocorrencias", "1")
    linhas.append(dados)
    gravar(emp, tab, linhas)
    print(dados.get("id", "linha adicionada"))
    registrar_pendente(emp, tab, "adicionar", dados)
    avisar_pendentes(emp, tab)


def atualizar(emp, tab, ident, dados):
    dados = validar(tab, dados)
    linhas = ler(emp, tab)
    if tab == "conteudo" and re.fullmatch(r"P\d{3,4}", ident):
        alvo = [l for l in linhas if peca(l.get("id")) == ident]
    else:
        alvo = [l for l in linhas if l.get("id") == ident]
    if not alvo:
        sys.exit(f"Id {ident} não encontrado em {tab}.")
    if "id" in dados and len(alvo) > 1:
        sys.exit("Para trocar o id, informe o id completo de uma linha só.")
    for l in alvo:
        antes = l.get("id")
        l.update(dados)
        registrar_pendente(emp, tab, "atualizar", l, id_anterior=antes)
    gravar(emp, tab, linhas)
    print(f"{ident} atualizado ({len(alvo)} linha(s))")
    avisar_pendentes(emp, tab)


def data_br(t):
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d/%m/%y"):
        try:
            return datetime.strptime(str(t).strip()[:10], fmt).date()
        except ValueError:
            pass
    return None


def semana(emp, inicio=None):
    ini = datetime.strptime(inicio, "%Y-%m-%d").date() if inicio else date.today()
    todas = ler(emp, "conteudo")
    linhas = [l for l in todas if (d := data_br(l.get("data"))) and 0 <= (d - ini).days < 7 and l.get("status") != "cancelado"]
    linhas.sort(key=lambda l: (data_br(l["data"]), l.get("hora", "")))
    if not linhas:
        print("Nada para postar nos próximos 7 dias.")
    for l in linhas:
        print(f"{l['data']} {l.get('hora',''):<16} {l['id']:<9} {l.get('rede',''):<18} {l.get('formato',''):<22} "
              f"{l.get('como publica',''):<24} {l.get('status','')}")
    atrasados = [l for l in todas if (d := data_br(l.get("data"))) and d < date.today() and l.get("status") in ("pronto", "agendado")]
    if atrasados:
        print(f"\nATENÇÃO: {len(atrasados)} postagem(ns) com data passada ainda sem 'publicado': " + ", ".join(l["id"] for l in atrasados))
    sem_pronto = [l for l in linhas if l.get("status") in ("pauta", "em produção")]
    if sem_pronto:
        print(f"Ainda não prontas para a semana: " + ", ".join(l["id"] for l in sem_pronto))


def norm(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t).split()


PARADAS = set("a o e de da do das dos em no na nos nas um uma para por com que se seu sua como mais nao ou ao".split())


def parecido(a, b):
    ta = [w for w in norm(a) if w not in PARADAS]
    tb = [w for w in norm(b) if w not in PARADAS]
    if not ta or not tb:
        return 0.0
    jac = len(set(ta) & set(tb)) / len(set(ta) | set(tb))
    seq = SequenceMatcher(None, " ".join(ta), " ".join(tb)).ratio()
    return round(0.5 * jac + 0.5 * seq, 2)


def repeticao(emp, gancho, angulo, limite):
    achados, vistos = [], set()
    for tab in ("conteudo", "ideias"):
        if not os.path.exists(caminho(emp, tab)):
            continue
        for l in ler(emp, tab):
            chave = peca(l.get("id")) if tab == "conteudo" else l.get("id", "")
            if chave in vistos:
                continue
            vistos.add(chave)
            nota = round(0.6 * parecido(gancho, l.get("gancho", "")) + 0.4 * parecido(angulo, l.get("ângulo", l.get("angulo", ""))), 2)
            if nota >= limite:
                achados.append((nota, tab, chave, l.get("status") or l.get("decisao", ""), l.get("gancho", ""), l.get("ângulo", l.get("angulo", ""))))
    achados.sort(reverse=True)
    if not achados:
        print(f"Nenhuma pauta parecida (limite {limite}).")
    for n, tab, i, st, g, a in achados[:10]:
        print(f"{n:.2f} [{'REPETIÇÃO' if n >= 0.65 else 'atenção'}] {tab} {i} ({st}) | gancho: {g} | ângulo: {a}")


def melhoria_parecida(emp, problema):
    achados = sorted(((parecido(problema, l.get("problema", "")), l) for l in ler(emp, "melhorias")), key=lambda x: -x[0])
    achados = [(n, l) for n, l in achados if n >= 0.4]
    if not achados:
        print("Nenhuma melhoria parecida já registrada.")
    for n, l in achados[:5]:
        print(f"{n:.2f} {l['id']} ({l['status']}, {l['ocorrencias']}x) {l['problema']} -> {l['regra_proposta']}")


def main():
    a = sys.argv[1:]
    if a[:1] == ["cabecalhos"]:
        print(json.dumps({t: c for t, (_, c) in TABELAS.items()}, ensure_ascii=False, indent=2))
        return
    if len(a) < 2:
        sys.exit(__doc__)
    cmd, emp = a[0], a[1].rstrip("/") or "."
    if len(a) > 2 and a[2] in ("publicacoes", "postar"):
        a[2] = "conteudo"   # nomes antigos
    if cmd == "iniciar":
        iniciar(emp)
    elif cmd == "proximo":
        print(proximo(emp, a[2]))
    elif cmd == "adicionar":
        adicionar(emp, a[2], json.loads(a[3]))
    elif cmd == "atualizar":
        atualizar(emp, a[2], a[3], json.loads(a[4]))
    elif cmd == "listar":
        filtros = dict(x.split("=", 1) for x in a[3:])
        for l in ler(emp, a[2]):
            if all(l.get(k, "") == v or (k == "id" and peca(l.get("id")) == v) for k, v in filtros.items()):
                print(json.dumps(l, ensure_ascii=False))
    elif cmd == "semana":
        semana(emp, a[2] if len(a) > 2 else None)
    elif cmd == "repeticao":
        lim = float(a[a.index("--limite") + 1]) if "--limite" in a else 0.45
        repeticao(emp, a[2], a[3], lim)
    elif cmd == "melhoria-parecida":
        melhoria_parecida(emp, a[2])
    elif cmd == "fonte":
        if len(a) == 2:
            print(json.dumps(fonte(emp), ensure_ascii=False, indent=2))
        elif a[2] == "csv":
            salvar_fonte(emp, {"tipo": "csv"})
            print("Fonte oficial: CSV na pasta registro/.")
        elif a[2] == "planilhas" and len(a) >= 4:
            salvar_fonte(emp, {"tipo": "planilhas", "link": a[3], "id_planilha": id_planilha(a[3])})
            print(f"Fonte oficial de conteudo e contatos: Planilha Google {id_planilha(a[3])}. Veja {REF_PLANILHAS}.")
        else:
            sys.exit("Uso: registro.py fonte <pasta> [csv | planilhas <link>]")
    elif cmd == "espelhar":
        espelhar(emp, a[2], a[3])
    elif cmd == "pendentes":
        print(json.dumps(pendentes(emp), ensure_ascii=False, indent=2))
    elif cmd == "sincronizado":
        sincronizado(emp)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
