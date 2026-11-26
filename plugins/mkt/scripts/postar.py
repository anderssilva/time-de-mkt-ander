#!/usr/bin/env python3
"""Monta as linhas da aba "conteudo" (uma por postagem) a partir de uma peça pronta.

Uso (de dentro da pasta da empresa):
  python3 postar.py <pasta da peça> --data DD/MM/AAAA --hora HH:MM --redes instagram,linkedin
        [--link-final <link da pasta final/ no Drive>] [--link-material <link>] [--marcacoes "@a @b"]
        [--como "automático (Metricool)"] [--registrar]

Lê:
  - <peça>/final/       para saber o formato (lâminas, vídeo, stories) e os nomes dos arquivos;
  - <peça>/texto.md ou roteiro.md, nas seções (títulos ##):
        Legenda (Instagram)   (ou só "Legenda")
        Legenda (LinkedIn)
        Legenda (TikTok)
        Primeiro comentário
        Resposta no direct
        Palavra-chave         (ou a palavra em MAIÚSCULAS depois de "Comente" na legenda)
        Stories               (tabela | Story | Quando | ... | Figurinha |)

Sem --registrar: mostra as linhas (JSON) para conferir. Com --registrar: grava com o registro.py
(no modo Planilha Google, as linhas ficam pendentes para o passo "Enviar").
Se a peça ainda tem a linha de pauta (id curto Pnnn), ela vira a primeira postagem e as colunas de
planejamento (pilar, tema, gancho, ângulo, origem) são copiadas para as outras.
Uma linha por rede (id Pnnn-IG, Pnnn-LI, Pnnn-TT, Pnnn-FB) e uma por story (Pnnn-S1, Pnnn-S2...).
"""
import json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REDES = {"instagram": ("IG", "Instagram"), "linkedin": ("LI", "LinkedIn"), "tiktok": ("TT", "TikTok"),
         "facebook": ("FB", "Facebook"), "youtube": ("YT", "YouTube Shorts")}


def secoes(txt):
    out, atual = {}, None
    for l in txt.replace("\\#", "#").splitlines():
        m = re.match(r"^\s*#{2,3}\s*(.+?)\s*$", l)
        if m:
            atual = re.sub(r"[\\*_]", "", m.group(1)).strip().lower()
            out[atual] = []
        elif atual is not None:
            out[atual].append(l.rstrip().replace("\\", "") if l.strip() != "  " else "")
    return {k: "\n".join(v).strip() for k, v in out.items()}


def achar(sec, *chaves, evitar=()):
    for k, v in sec.items():
        if all(c in k for c in chaves) and not any(e in k for e in evitar):
            return v
    return ""


def ler_texto(peca):
    for n in ("texto.md", "roteiro.md"):
        p = os.path.join(peca, n)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return f.read()
    return ""


def stories_tabela(txt):
    linhas = {}
    cab = None
    for l in txt.splitlines():
        if not l.strip().startswith("|"):
            continue
        cel = [c.strip() for c in l.strip().strip("|").split("|")]
        if cab is None and any(c.lower().startswith("story") for c in cel):
            cab = [c.lower() for c in cel]
            continue
        if cab and not set("".join(cel)) <= set("-: ") and re.match(r"S\d", cel[0]):
            linhas[cel[0][:2].upper()] = dict(zip(cab, cel))
    return linhas


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("--"):
        sys.exit(__doc__)
    peca = a[0].rstrip("/")
    op = lambda k, d="": a[a.index(k) + 1] if k in a else d
    m = re.search(r"P(\d{3,4})", os.path.basename(peca))
    if not m:
        sys.exit("Não achei o número da peça (Pnnn) no nome da pasta.")
    P = f"P{m.group(1)}"
    final = os.path.join(peca, "final")
    arqs = sorted(os.listdir(final)) if os.path.isdir(final) else []
    if not arqs:
        sys.exit(f"{P}: a pasta final/ está vazia. Rode antes: finalizar-peca.py {peca} --aplicar --arrumar")
    txt = ler_texto(peca)
    sec = secoes(txt)
    link_final = op("--link-final", f"{os.path.relpath(final)}/ (troque pelo link da pasta no Drive)")
    laminas = [x for x in arqs if re.fullmatch(rf"{P}-\d\d\.\w+", x)]
    stories = [x for x in arqs if re.fullmatch(rf"{P}-S\d\.\w+", x)]
    video = [x for x in arqs if x.lower().endswith((".mp4", ".mov"))]
    unica = [x for x in arqs if re.fullmatch(rf"{P}\.(png|jpg|jpeg)", x)]
    marc = op("--marcacoes")
    material = op("--link-material")
    base = {"data": op("--data"), "hora": op("--hora"), "status": "pronto"}
    resp = achar(sec, "direct")
    primeiro = achar(sec, "primeiro coment")
    palavra = achar(sec, "palavra")
    leg_ig = achar(sec, "legenda", "instagram") or achar(sec, "legenda", evitar=("linkedin", "tiktok", "facebook"))
    if not palavra:
        mm = re.search(r"[Cc]omente\s+([A-ZÁÉÍÓÚÇ]{3,})", leg_ig)
        palavra = mm.group(1) if mm else ""
    linhas = []
    if laminas or video or unica:
        if laminas:
            formato, quais = f"carrossel {len(laminas)} lâminas", f"{laminas[0]} a {laminas[-1]}"
        elif video:
            capa = [x for x in arqs if "-capa" in x]
            formato, quais = "reels", video[0] + (f" + capa {capa[0]}" if capa else "")
        else:
            formato, quais = "post (imagem única)", unica[0]
        for r in [x.strip().lower() for x in op("--redes", "instagram").split(",") if x.strip()]:
            cod, nome = REDES.get(r, (r[:2].upper(), r.title()))
            leg = leg_ig if cod == "IG" else achar(sec, "legenda", r) or leg_ig
            f_rede = formato
            q = quais
            if cod == "LI" and laminas:
                pdf = [x for x in arqs if x.endswith("-linkedin.pdf")]
                f_rede, q = ("documento PDF", pdf[0]) if pdf else (formato, quais)
            linhas.append(dict(base, **{
                "id": f"{P}-{cod}", "rede": nome, "formato": f_rede,
                "como publica": op("--como", "automático (Metricool)"),
                "arquivos (link)": f"{link_final} (arquivos {q})",
                "legenda": leg,
                "primeiro comentário": primeiro if cod == "IG" else "",
                "palavra-chave": palavra, "resposta no direct": (resp + (f" Material: {material}" if material and material not in resp else "")).strip() if cod == "IG" and resp else "",
                "instruções": " ".join(x for x in [f"Marcar: {marc}." if marc else "",
                                                     "Conferir no ar e fixar o primeiro comentário." if primeiro and cod == "IG" else ""] if x)}))
    tab = stories_tabela(txt)
    for s in stories:
        n = re.search(r"-S(\d)", s).group(1)
        info = tab.get(f"S{n}", {})
        fig = next((v for k, v in info.items() if "figurinha" in k), "")
        quando = next((v for k, v in info.items() if "quando" in k), "")
        previa = [x for x in arqs if x.startswith(f"{P}-S{n}-previa")]
        instr = f"Postar {s}." + (f" Figurinha: {fig}." if fig else "") + (f" Posição da figurinha em {previa[0]} (não postar a prévia)." if previa else "")
        linhas.append(dict(base, **{
            "id": f"{P}-S{n}", "rede": "Instagram Stories", "formato": "story",
            "hora": base["hora"] if not quando else quando, "como publica": "manual (celular)",
            "arquivos (link)": f"{link_final} (arquivo {s})", "legenda": "—",
            "instruções": instr, "palavra-chave": palavra}))
    if not linhas:
        sys.exit(f"{P}: não reconheci nenhuma entrega em final/.")
    faltam = [l["id"] for l in linhas if l["rede"] != "Instagram Stories" and not l["legenda"]]
    if faltam:
        print(f"AVISO: sem legenda para {faltam}. Confira as seções '## Legenda (Instagram)' / '## Legenda (LinkedIn)' do texto.", file=sys.stderr)
    if "--registrar" not in a:
        for l in linhas:
            print(json.dumps(l, ensure_ascii=False))
        return
    emp = op("--empresa", ".")
    sys.path.insert(0, AQUI)
    import importlib.util
    spec = importlib.util.spec_from_file_location("registro", os.path.join(AQUI, "registro.py"))
    reg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reg)
    existentes = {l["id"]: l for l in reg.ler(emp, "conteudo")}
    plano = existentes.get(P) or next((l for i, l in existentes.items() if reg.peca(i) == P), {})
    herdar = {k: plano.get(k, "") for k in reg.COLS_PECA if plano.get(k)}
    curto_livre = P in existentes
    for l in linhas:
        l = {k: v for k, v in {**herdar, **l}.items() if v != ""}
        ident = l["id"]
        if ident in existentes:
            l.pop("id")
            reg.atualizar(emp, "conteudo", ident, l)
        elif curto_livre:          # a linha de pauta (id curto) vira a primeira postagem
            reg.atualizar(emp, "conteudo", P, l)
            curto_livre = False
        else:
            reg.adicionar(emp, "conteudo", l)


if __name__ == "__main__":
    main()
