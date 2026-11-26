#!/usr/bin/env python3
"""Auditoria e arrumação da pasta da empresa (arquitetura 2.0: uma versão viva de cada coisa).

Uso (de dentro da pasta da empresa):
  python3 organizar-pasta.py .                      auditoria: lista o que está fora do lugar (não altera nada)
  python3 organizar-pasta.py . --aplicar            faz as arrumações SEGURAS da auditoria (só move; nada é apagado)
  python3 organizar-pasta.py . --mover "<item>" "<pasta destino>"   move um item (decisão do responsável)
  python3 organizar-pasta.py . --viva "<arquivo>"   define a versão que vale (ex.: 00-contexto/tom-de-voz-2026-10-30.md):
                                                    ela passa a se chamar tom-de-voz.md e as outras vão para _historico/
  python3 organizar-pasta.py . --json

O que a auditoria confere:
  1. RAIZ        só ficam LEIA-ME.md, status-implantacao.md, CLAUDE.md, a Planilha Google, pastas numeradas,
                 registro/ e _lixeira/
  2. SAÍDAS      pastas de saída e filas (Claude outputs, fila-metricool...): cópias de arquivos que já
                 existem nas peças vão para _lixeira/; o resto é listado para decidir
  3. VERSÕES     arquivo-AAAA-MM-DD.md ou arquivo-v2.md ao lado de arquivo.md: só uma versão fica viva
     CONTEXTO    na raiz de 00-contexto só ficam os .md vivos; PDFs, imagens e HTML vão para materiais/ ou referências
  4. PEÇAS       cada peça com final/ (o que vai ao ar) e trabalho/ (o resto); usa finalizar-peca.py
  5. VAZIAS      pastas vazias deixadas por arrumações

Seguro = só move, sem escolha de conteúdo (cópias repetidas, pacotes .zip, arquivos de trabalho das peças).
Decidir = precisa do responsável (qual versão vale, de qual peça é uma imagem solta).
Regras completas em referencias/organizacao-pasta.md do plugin.
"""
import json, os, re, shutil, subprocess, sys
from datetime import datetime, date

AQUI = os.path.dirname(os.path.abspath(__file__))
PERMITIDOS = {"LEIA-ME.md", "status-implantacao.md", "CLAUDE.md", "registro", "_lixeira"}
SAIDAS = {"claude outputs", "outputs", "fila-metricool", "fila", "saidas", "saídas", "exportar", "downloads"}
PASTAS_VERSOES = ("00-contexto", "01-plano", "04-metricas", "05-canais")
INDICE = os.path.join("00-contexto", "materiais", "indice.md")
IMAGENS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic", ".svg")
VIDEOS = (".mp4", ".mov", ".m4v", ".webm")
DOCS = (".pdf", ".doc", ".docx", ".ppt", ".pptx", ".key", ".xls", ".xlsx", ".csv", ".txt", ".md")
LINKS_GOOGLE = (".gsheet", ".gdoc", ".gslides")
SUFIXO_VERSAO = re.compile(r"^(?P<base>.+?)[-_](?P<v>(?:\d{4}-\d{2}-\d{2})|v\d+|final|novo|nova|copia|cópia)$", re.I)
HOJE = date.today().isoformat()


# ---------- utilidades ----------
def rel(pasta, c):
    return os.path.relpath(c, pasta)


def destino_livre(d):
    base, ext = os.path.splitext(d)
    n = 2
    while os.path.exists(d):
        d = f"{base}-{n}{ext}"
        n += 1
    return d


def mover_seguro(pasta, origem, destino_dir, novo_nome=None):
    os.makedirs(os.path.join(pasta, destino_dir), exist_ok=True)
    d = destino_livre(os.path.join(pasta, destino_dir, novo_nome or os.path.basename(origem.rstrip("/"))))
    shutil.move(os.path.join(pasta, origem), d)
    log(pasta, f"movido `{origem}` → `{rel(pasta, d)}`")
    return rel(pasta, d)


def log(pasta, linha):
    p = os.path.join(pasta, "registro", ".organizacao.log")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')} {linha}\n")


def eh_peca(nome):
    return bool(re.match(r"^S\d{1,2}_P\d{3,4}_", nome))


def pecas(pasta):
    prod = os.path.join(pasta, "03-producao")
    if not os.path.isdir(prod):
        return []
    out = []
    for mes in sorted(os.listdir(prod)):
        pm = os.path.join(prod, mes)
        if os.path.isdir(pm) and re.match(r"\d{4}-\d{2}$", mes):
            out += [os.path.join(pm, p) for p in sorted(os.listdir(pm)) if eh_peca(p) and os.path.isdir(os.path.join(pm, p))]
    return out


def nomes_nas_pecas(pasta):
    """Nomes de arquivo (minúsculos) e números de peça existentes em 03-producao."""
    nomes, nums = set(), set()
    for p in pecas(pasta):
        m = re.search(r"_P(\d{3,4})_", os.path.basename(p))
        if m:
            nums.add(f"p{m.group(1)}")
        for r, _, arqs in os.walk(p):
            nomes.update(a.lower() for a in arqs)
    return nomes, nums


# ---------- 1. raiz ----------
def sugestao(nome, pasta):
    base, ext = os.path.splitext(nome.lower())
    if ext in LINKS_GOOGLE:
        return "00-contexto/materiais/documentos"
    if ext in IMAGENS:
        if re.match(r"^(q|l|lamina|slide|carrossel)?[_-]?\d{1,2}$", base) or "carrossel" in base:
            return "<pasta da peça>/trabalho/carrossel (pergunte de qual peça é) ou _lixeira (se for prova antiga)"
        if "logo" in base or "marca" in base:
            return "00-contexto/materiais/marca"
        return "00-contexto/fotos ou a pasta da peça (pergunte)"
    if ext in VIDEOS:
        return "<pasta da peça>/video-bruto ou 00-contexto/referencias-video (pergunte)"
    if ext in DOCS:
        return "00-contexto/materiais/documentos"
    if os.path.isdir(os.path.join(pasta, nome)):
        return "pasta fora do padrão: pergunte se é de uma peça, de materiais ou se vai para _lixeira"
    return "00-contexto/materiais/outros"


def checar_raiz(pasta, acoes):
    for n in sorted(os.listdir(pasta)):
        if n.startswith(".") or n in PERMITIDOS or re.match(r"^\d\d-", n) or n.lower() in SAIDAS:
            continue
        if n.lower().startswith("registro de marketing"):
            continue  # a Planilha Google (ou o atalho dela) pode ficar na raiz
        b, ext = os.path.splitext(n.lower())
        m = re.match(r"^([a-z]{0,8})[_-]?\d{1,2}$", b)
        if ext in IMAGENS and m:
            g = next((x for x in acoes if x.get("serie") == (m.group(1), ext)), None)
            if g:
                g["itens"].append(n)
                g["item"] = f"{g['itens'][0]} … {n} ({len(g['itens'])} imagens numeradas)"
                continue
            acoes.append({"tipo": "decidir", "grupo": "RAIZ", "item": n, "itens": [n], "serie": (m.group(1), ext),
                          "sugestao": sugestao(n, pasta)})
            continue
        acoes.append({"tipo": "decidir", "grupo": "RAIZ", "item": n, "sugestao": sugestao(n, pasta)})


# ---------- 2. saídas e filas ----------
def checar_saidas(pasta, acoes):
    nomes, nums = nomes_nas_pecas(pasta)
    for n in sorted(os.listdir(pasta)):
        if n.lower() not in SAIDAS or not os.path.isdir(os.path.join(pasta, n)):
            continue
        lix = f"_lixeira/{HOJE}-{re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')}"
        for r, dirs, arqs in os.walk(os.path.join(pasta, n)):
            for a in sorted(arqs):
                if a.startswith("."):
                    continue
                item = rel(pasta, os.path.join(r, a))
                b, ext = os.path.splitext(a.lower())
                m = re.match(r"(p\d{3,4})[-_]", b)
                if ext == ".zip":
                    acoes.append({"tipo": "seguro", "grupo": "SAÍDAS", "item": item, "destino": lix,
                                  "motivo": "pacote gerado (o conteúdo já está nas peças)"})
                elif a.lower() in nomes or (m and m.group(1) in nums):
                    acoes.append({"tipo": "seguro", "grupo": "SAÍDAS", "item": item, "destino": lix,
                                  "motivo": "cópia de arquivo que já existe na pasta da peça"})
                else:
                    acoes.append({"tipo": "decidir", "grupo": "SAÍDAS", "item": item,
                                  "sugestao": "mova para a peça ou para 00-contexto/materiais; se for cópia, _lixeira"})


# ---------- 3. versões paralelas ----------
def grupos_de_versao(dirpath):
    arqs = [a for a in os.listdir(dirpath) if os.path.isfile(os.path.join(dirpath, a)) and not a.startswith(".")]
    grupos = {}
    for a in arqs:
        b, ext = os.path.splitext(a)
        m = SUFIXO_VERSAO.match(b)
        if m and (m.group("base") + ext) in arqs:
            grupos.setdefault(m.group("base") + ext, set()).update({a, m.group("base") + ext})
    return grupos


def checar_versoes(pasta, acoes):
    alvos = [os.path.join(pasta, d) for d in PASTAS_VERSOES if os.path.isdir(os.path.join(pasta, d))]
    alvos += pecas(pasta)
    for d in alvos:
        for viva, variantes in sorted(grupos_de_versao(d).items()):
            vs = sorted(variantes, key=lambda a: os.path.getmtime(os.path.join(d, a)))
            mais_nova = vs[-1]
            detalhe = "; ".join(f"{a} ({datetime.fromtimestamp(os.path.getmtime(os.path.join(d, a))):%d/%m %H:%M}, "
                                f"{os.path.getsize(os.path.join(d, a))} bytes)" for a in vs)
            acoes.append({"tipo": "decidir", "grupo": "VERSÕES", "item": rel(pasta, os.path.join(d, viva)),
                          "sugestao": f"{len(vs)} versões: {detalhe}. Confira o conteúdo e rode "
                                      f"--viva \"{rel(pasta, os.path.join(d, mais_nova))}\" (a mais recente) ou a que valer."})


def definir_viva(pasta, arquivo):
    c = os.path.join(pasta, arquivo)
    if not os.path.isfile(c):
        sys.exit(f"Não encontrei: {arquivo}")
    d, a = os.path.split(c)
    b, ext = os.path.splitext(a)
    m = SUFIXO_VERSAO.match(b)
    viva = (m.group("base") if m else b) + ext
    grupo = grupos_de_versao(d).get(viva, {viva, a})
    hist = os.path.join(rel(pasta, d), "trabalho/versoes" if eh_peca(os.path.basename(d)) else "_historico")
    for outro in sorted(grupo - {a}):
        o = os.path.join(d, outro)
        if not os.path.exists(o):
            continue
        ob, oext = os.path.splitext(outro)
        carimbo = datetime.fromtimestamp(os.path.getmtime(o)).strftime("%Y-%m-%d")
        novo = outro if SUFIXO_VERSAO.match(ob) else f"{ob}-{carimbo}{oext}"
        print(f"  - {outro} → {mover_seguro(pasta, rel(pasta, o), hist, novo)}")
    if a != viva:
        final = os.path.join(d, viva)
        shutil.move(c, final)
        log(pasta, f"versão viva: `{arquivo}` → `{rel(pasta, final)}`")
        print(f"  - {a} → {viva} (versão que vale)")
    print("Pronto: só uma versão viva; as anteriores ficaram no histórico.")


def checar_contexto(pasta, acoes):
    """00-contexto: na raiz dela só ficam os arquivos .md vivos; o resto vai para materiais/ ou referências."""
    d = os.path.join(pasta, "00-contexto")
    if not os.path.isdir(d):
        return
    for n in sorted(os.listdir(d)):
        c = os.path.join(d, n)
        if n.startswith(".") or os.path.isdir(c):
            continue
        b, ext = os.path.splitext(n.lower())
        if ext != ".md" and ext != ".json":
            if any(k in b for k in ("marca", "miv", "logo", "manual", "identidade", "guia")):
                dest = "00-contexto/materiais/marca"
            elif ext in (".html", ".htm"):
                dest = "00-contexto/referencias-design"
            elif ext in IMAGENS:
                dest = "00-contexto/fotos ou 00-contexto/materiais/marca"
            else:
                dest = "00-contexto/materiais/documentos"
            acoes.append({"tipo": "decidir", "grupo": "CONTEXTO", "item": rel(pasta, c), "sugestao": dest})
        elif ext == ".md":
            m = SUFIXO_VERSAO.match(os.path.splitext(n)[0])
            if m and not os.path.exists(os.path.join(d, m.group("base") + ext)):
                acoes.append({"tipo": "decidir", "grupo": "CONTEXTO", "item": rel(pasta, c),
                              "sugestao": f"versão única com data no nome: rode --viva \"{rel(pasta, c)}\" para virar {m.group('base')}{ext}"})


# ---------- 4. peças ----------
def checar_pecas(pasta, acoes):
    sys.path.insert(0, AQUI)
    import importlib.util
    spec = importlib.util.spec_from_file_location("finalizar", os.path.join(AQUI, "finalizar-peca.py"))
    fin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fin)
    for p in pecas(pasta):
        soltos = [n for n in os.listdir(p) if not n.startswith(".") and n not in fin.ENTREGAS_RAIZ
                  and not re.match(r"(texto|roteiro)[-_].*\.md$", n)]
        tem_final = os.path.isdir(os.path.join(p, "final")) and os.listdir(os.path.join(p, "final"))
        _, itens = fin.plano(p)
        bases = [p] + ([os.path.join(p, "trabalho")] if os.path.isdir(os.path.join(p, "trabalho")) else [])
        vds = [os.path.join(b, n) for b in bases for n in sorted(os.listdir(b))
               if re.match(r"v\d+([-_].*)?$", n) and os.path.isdir(os.path.join(b, n))]
        for vdir in vds:
            vd = os.path.basename(vdir)
            mds = [x for x in os.listdir(vdir) if x.endswith(".md") and not os.path.exists(os.path.join(vdir, ".conferido"))]
            if mds:
                acoes.append({"tipo": "decidir", "grupo": "VERSÕES", "item": rel(pasta, os.path.join(vdir, mds[0])),
                              "sugestao": f"texto de uma versão paralela ({vd}/). Se for o que vale, mova para a peça "
                                          f"como texto.md (o atual vai para trabalho/versoes/). Se não for, crie um arquivo .conferido nessa pasta."})
        if not tem_final and itens:
            versoes = [n for _, n, outros in itens if outros]
            acoes.append({"tipo": "seguro", "grupo": "PEÇAS", "item": rel(pasta, p), "acao": "finalizar",
                          "motivo": f"montar final/ ({len(itens)} arquivo(s))" + (f", usando a versão mais nova de {len(versoes)}" if versoes else "")
                          + (f" e mover {len(soltos)} item(ns) de trabalho para trabalho/" if soltos else "")})
        elif soltos and (tem_final or not itens):
            acoes.append({"tipo": "seguro", "grupo": "PEÇAS", "item": rel(pasta, p), "acao": "arrumar",
                          "motivo": f"mover {len(soltos)} item(ns) de trabalho para trabalho/ ({', '.join(sorted(soltos)[:4])}{'...' if len(soltos) > 4 else ''})"})


# ---------- 5. vazias ----------
def vazias(pasta):
    out = []
    for r, dirs, arqs in os.walk(pasta, topdown=False):
        if r == pasta or "/_lixeira" in r or "/." in r:
            continue
        pai = os.path.dirname(r)
        if not os.listdir(r) and (os.path.basename(r).lower() in SAIDAS or eh_peca(os.path.basename(pai))
                                  or (os.path.basename(pai) == "trabalho" and eh_peca(os.path.basename(os.path.dirname(pai))))):
            out.append(r)
    return out


# ---------- execução ----------
def auditar(pasta):
    acoes = []
    checar_raiz(pasta, acoes)
    checar_saidas(pasta, acoes)
    checar_versoes(pasta, acoes)
    checar_contexto(pasta, acoes)
    checar_pecas(pasta, acoes)
    return acoes


def aplicar(pasta, acoes):
    feitos = 0
    for a in acoes:
        if a["tipo"] != "seguro":
            continue
        if a["grupo"] == "SAÍDAS":
            if os.path.exists(os.path.join(pasta, a["item"])):
                print(f"  - {a['item']} → {mover_seguro(pasta, a['item'], a['destino'])}")
                feitos += 1
        elif a["grupo"] == "PEÇAS":
            args = [sys.executable, os.path.join(AQUI, "finalizar-peca.py"), os.path.join(pasta, a["item"]), "--aplicar", "--arrumar"]
            if a["acao"] == "arrumar":
                sys.path.insert(0, AQUI)
                import importlib.util
                spec = importlib.util.spec_from_file_location("finalizar", os.path.join(AQUI, "finalizar-peca.py"))
                fin = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(fin)
                movs = fin.arrumar(os.path.join(pasta, a["item"]))
                print(f"  - {a['item']}: {len(movs)} item(ns) para trabalho/")
            else:
                r = subprocess.run(args, capture_output=True, text=True)
                print(f"  - {a['item']}: final/ montada" if r.returncode == 0 else f"  - {a['item']}: ERRO {r.stderr.strip()[:200]}")
            log(pasta, f"peça arrumada `{a['item']}` ({a['acao']})")
            feitos += 1
    for v in vazias(pasta):
        os.rmdir(v)
        print(f"  - pasta vazia removida: {rel(pasta, v)}")
    st = os.path.join(pasta, "status-implantacao.md")
    if os.path.exists(st) and feitos:
        with open(st, encoding="utf-8") as f:
            s = f.read()
        if "## Organização da pasta" not in s:
            s = s.rstrip() + "\n\n## Organização da pasta\n"
        s = s.rstrip() + f"\n- {date.today():%d/%m/%Y}: {feitos} arrumação(ões) segura(s) (detalhes em registro/.organizacao.log)\n"
        with open(st, "w", encoding="utf-8") as f:
            f.write(s)
    return feitos


def mover(pasta, item, destino):
    if not os.path.exists(os.path.join(pasta, item)):
        sys.exit(f"Não encontrei: {item}")
    if os.path.isabs(destino) or ".." in destino.replace("\\", "/").split("/"):
        sys.exit("O destino precisa ser uma pasta dentro da pasta da empresa.")
    novo = mover_seguro(pasta, item, destino)
    if os.path.dirname(item) in ("", "."):
        ind = os.path.join(pasta, INDICE)
        os.makedirs(os.path.dirname(ind), exist_ok=True)
        cria = not os.path.exists(ind)
        with open(ind, "a", encoding="utf-8") as f:
            if cria:
                f.write("# Materiais recebidos\n\nTudo o que foi enviado no chat ou organizado na pasta da empresa.\n\n"
                        "| Data | Arquivo original | Onde ficou | Descrição |\n|---|---|---|---|\n")
            f.write(f"| {datetime.now():%d/%m/%Y %H:%M} | {os.path.basename(item)} | `{novo}` | organizado (estava solto na raiz) |\n")
    print(f"Movido para {novo}")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    pasta = a[0].rstrip("/") or "."
    if not os.path.isdir(pasta):
        sys.exit(f"Pasta não encontrada: {pasta}")
    if "--mover" in a:
        i = a.index("--mover")
        if len(a) < i + 3:
            sys.exit('Uso: organizar-pasta.py . --mover "<item>" "<pasta destino>"')
        return mover(pasta, a[i + 1], a[i + 2])
    if "--viva" in a:
        return definir_viva(pasta, a[a.index("--viva") + 1])
    acoes = auditar(pasta)
    if "--json" in a:
        print(json.dumps(acoes, ensure_ascii=False, indent=2))
        return
    if "--aplicar" in a:
        n = aplicar(pasta, acoes)
        dec = [x for x in acoes if x["tipo"] == "decidir"]
        print(f"{n} arrumação(ões) segura(s) feita(s). {len(dec)} item(ns) aguardam decisão do responsável"
              + (" (rode sem --aplicar para ver)." if dec else "."))
        return
    if not acoes:
        print("Pasta organizada: nada fora do lugar.")
        return
    seg = [x for x in acoes if x["tipo"] == "seguro"]
    dec = [x for x in acoes if x["tipo"] == "decidir"]
    print(f"AUDITORIA DA PASTA · {len(seg)} arrumação(ões) segura(s) · {len(dec)} decisão(ões) do responsável")
    for g in ("RAIZ", "SAÍDAS", "VERSÕES", "CONTEXTO", "PEÇAS"):
        s = [x for x in seg if x["grupo"] == g]
        d = [x for x in dec if x["grupo"] == g]
        if not s and not d:
            continue
        print(f"\n[{g}]")
        if len(s) > 8 and g == "SAÍDAS":
            por_motivo = {}
            for x in s:
                por_motivo.setdefault((x["motivo"], x["destino"]), []).append(x["item"])
            for (mot, dest), itens in por_motivo.items():
                print(f"  seguro  {len(itens)} arquivo(s) → {dest}  ({mot}; ex.: {itens[0]})")
        else:
            for x in s:
                print(f"  seguro  {x['item']} → {x.get('destino', x.get('motivo'))}" + (f"  ({x['motivo']})" if 'destino' in x else ""))
        for x in d:
            print(f"  decidir {x['item']}  →  {x['sugestao']}")
    print("\nPara fazer as seguras: organizar-pasta.py . --aplicar  (só move; nada é apagado)")


if __name__ == "__main__":
    main()
