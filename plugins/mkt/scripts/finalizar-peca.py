#!/usr/bin/env python3
"""Monta a pasta final/ de uma peça: só o que vai ao ar, com nomes padronizados.

Uso (de dentro da pasta da empresa):
  python3 finalizar-peca.py <pasta da peça>              mostra o que iria para final/ (não altera nada)
  python3 finalizar-peca.py <pasta da peça> --aplicar    copia para final/ e guarda a versão anterior
  python3 finalizar-peca.py <pasta da peça> --aplicar --arrumar
        além disso, move para trabalho/ tudo o que não é entrega (html, prévias de trabalho, telas,
        projetos de vídeo, folhas de revisão, versões antigas)

Por que existe: a equipe e o Metricool pegam os arquivos SEMPRE em <peça>/final/. A planilha
(aba conteudo, coluna "arquivos (link)") aponta para essa pasta. Assim não há cópias em outras
pastas (fila, saídas do chat) nem dúvida sobre qual versão postar.

Nomes em final/ (Pnnn = número da peça):
  Pnnn-01.png, Pnnn-02.png...   lâminas do carrossel, na ordem
  Pnnn-linkedin.pdf             carrossel em PDF para o LinkedIn
  Pnnn.mp4 e Pnnn-capa.png      vídeo e capa
  Pnnn-S1.png, Pnnn-S2.png...   stories, na ordem
  Pnnn-S1-previa.png...         onde colocar a figurinha (só consulta, NÃO postar)
  Pnnn-material.pdf             material enviado a quem pede (isca)
  Pnnn.png                      post de imagem única

Escolha da versão: quando há mais de uma (09.png e 09-v2.png, pasta v2-AAAA-MM-DD/, vídeo -v1 e -v2),
vale a de versão mais alta; empate, a mais recente. A versão que estava em final/ antes vai para
trabalho/versoes/<data>/. Nada é apagado.
"""
import os, re, shutil, sys
from datetime import datetime

IMG = (".png", ".jpg", ".jpeg", ".webp")
VID = (".mp4", ".mov", ".m4v")
ENTREGAS_RAIZ = {"texto.md", "roteiro.md", "revisao-qualidade.md", "revisao-estrategica.md", "final", "trabalho",
                 "video-bruto"}
PULAR_DIRS = {"html", "node_modules", ".hyperframes", "compositions", "assets", "final", "versoes", "telas"}


def num_peca(pasta):
    m = re.search(r"P(\d{3,4})", os.path.basename(os.path.normpath(pasta)))
    return f"P{m.group(1)}" if m else None


def versao(caminho):
    """Número de versão de um arquivo: -v2 no nome ou pasta v2-..., senão 1."""
    vs = [int(x) for x in re.findall(r"(?:^|[-_/])v(\d+)(?=[-_./]|$)", caminho.lower())]
    return max(vs) if vs else 1


def candidatos(pasta):
    """Percorre a peça (menos html, projetos e final/trabalho) e classifica o que é entrega."""
    achados = {}  # chave lógica -> lista de caminhos

    def add(chave, cam):
        achados.setdefault(chave, []).append(cam)

    for raiz, dirs, arqs in os.walk(pasta):
        rel_raiz = os.path.relpath(raiz, pasta)
        dirs[:] = [d for d in dirs if d not in PULAR_DIRS and not d.startswith(".") and not d.startswith("projeto")
                   and d not in ("edicao", "video-bruto")]
        for a in arqs:
            if a.startswith("."):
                continue
            cam = os.path.join(raiz, a)
            rel = os.path.normpath(os.path.join(rel_raiz, a))
            b, ext = os.path.splitext(a.lower())
            b0 = re.sub(r"[-_]v\d+$", "", b)
            if ext in IMG and "folha" in b:
                continue
            if ext in IMG and re.fullmatch(r"(?:lamina|slide)?[-_]?(\d{1,2})", b0) and ("carrossel" in rel_raiz or rel_raiz == "."):
                add(("lamina", int(re.search(r"\d+", b0).group())), cam)
            elif ext in IMG and (m := re.fullmatch(r"s(\d)(-previa)?", b0)):
                add(("story", int(m.group(1)), bool(m.group(2))), cam)
            elif ext in IMG and "capa" in b0:
                add(("capa",), cam)
            elif ext == ".pdf" and "linkedin" in b0:
                add(("linkedin",), cam)
            elif ext == ".pdf" and ("isca" in rel_raiz or "material" in rel_raiz):
                add(("material",), cam)
            elif ext in VID:
                add(("video",), cam)
            elif ext in IMG and rel_raiz == "." and re.fullmatch(r"p\d{3,4}", b0):
                add(("imagem",), cam)
    return achados


def escolher(lista):
    return sorted(lista, key=lambda c: (versao(c), os.path.getmtime(c)))[-1]


def nome_final(p, chave, ext):
    t = chave[0]
    return {"lamina": lambda: f"{p}-{chave[1]:02d}{ext}", "story": lambda: f"{p}-S{chave[1]}{'-previa' if chave[2] else ''}{ext}",
            "capa": lambda: f"{p}-capa{ext}", "linkedin": lambda: f"{p}-linkedin.pdf", "material": lambda: f"{p}-material.pdf",
            "video": lambda: f"{p}{ext}", "imagem": lambda: f"{p}{ext}"}[t]()


def plano(pasta):
    p = num_peca(pasta)
    if not p:
        sys.exit(f"Não achei o número da peça (Pnnn) no nome da pasta: {pasta}")
    itens = []
    for chave, lista in sorted(candidatos(pasta).items(), key=lambda kv: [str(x) for x in kv[0]]):
        esc = escolher(lista)
        itens.append((esc, nome_final(p, chave, os.path.splitext(esc)[1].lower()), [c for c in lista if c != esc]))
    return p, itens


def arrumar(pasta):
    """Move para trabalho/ o que não é entrega nem texto."""
    movidos = []
    trab = os.path.join(pasta, "trabalho")
    for n in sorted(os.listdir(pasta)):
        if n.startswith(".") or n in ENTREGAS_RAIZ or re.match(r"(texto|roteiro)[-_].*\.md$", n):
            continue  # versões datadas do texto: quem decide qual vale é o responsável (organizar-pasta.py avisa)
        o = os.path.join(pasta, n)
        d = os.path.join(trab, n)
        os.makedirs(trab, exist_ok=True)
        if os.path.exists(d):
            d = os.path.join(trab, f"{os.path.splitext(n)[0]}-{datetime.now():%Y%m%d%H%M}{os.path.splitext(n)[1]}")
        shutil.move(o, d)
        movidos.append(f"{n} → trabalho/")
    return movidos


def aplicar(pasta, p, itens):
    final = os.path.join(pasta, "final")
    feitos = []
    if os.path.isdir(final) and os.listdir(final):
        guarda = os.path.join(pasta, "trabalho", "versoes", datetime.now().strftime("%Y-%m-%d_%H%M"))
        novos = {n for _, n, _ in itens}
        for a in os.listdir(final):
            if a in novos or not a.startswith(p):
                os.makedirs(guarda, exist_ok=True)
                shutil.move(os.path.join(final, a), os.path.join(guarda, a))
        if os.path.isdir(guarda):
            feitos.append(f"versão anterior de final/ guardada em {os.path.relpath(guarda, pasta)}/")
    os.makedirs(final, exist_ok=True)
    for orig, nome, _ in itens:
        shutil.copy2(orig, os.path.join(final, nome))
        feitos.append(f"{os.path.relpath(orig, pasta)} → final/{nome}")
    return feitos


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    pasta = a[0].rstrip("/")
    if not os.path.isdir(pasta):
        sys.exit(f"Pasta não encontrada: {pasta}")
    p, itens = plano(pasta)
    if not itens:
        print(f"{p}: nenhuma entrega encontrada (lâminas, vídeo, stories, PDF). Nada a fazer.")
        return
    if "--aplicar" not in a:
        print(f"{p}: iria para final/ ({len(itens)} arquivo(s)):")
        for orig, nome, outros in itens:
            extra = f"  (versões ignoradas: {', '.join(os.path.relpath(o, pasta) for o in outros)})" if outros else ""
            print(f"  - {os.path.relpath(orig, pasta)} → final/{nome}{extra}")
        print("Rode com --aplicar para montar (e --arrumar para mover o resto para trabalho/).")
        return
    for f in aplicar(pasta, p, itens):
        print(f"  - {f}")
    if "--arrumar" in a:
        for f in arrumar(pasta):
            print(f"  - {f}")
    print(f"{p}: final/ pronta. Use o link desta pasta na aba conteudo da planilha.")


if __name__ == "__main__":
    main()
