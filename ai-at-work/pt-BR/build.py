#!/usr/bin/env python3
"""Build da edição pt-BR do AI at Work.

Gera, a partir de src/:
  dist/AI at Work - Guia Gratuito (PT-BR).pdf            (+ variante de impressão)
  dist/AI at Work (PT-BR).pdf                            (+ variante de impressão)
  dist/AI_at_Work_Guia_Gratuito_Arquivos_PT-BR.zip
  dist/AI_at_Work_Pacote_PT-BR.zip

Os prompts são extraídos do próprio HTML (macro <tryit>) e gravados como .txt,
então o texto do livro e o dos arquivos é sempre o mesmo.

Uso:  python3 build.py            (tudo)
      python3 build.py --html     (só gera o HTML expandido em build/)
"""
import hashlib, html, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, DIST, BUILD, PACKS = ROOT / "src", ROOT / "dist", ROOT / "build", ROOT / "pacotes"

BOOKS = [
    dict(src="guia-gratuito.html", out="AI at Work - Guia Gratuito (PT-BR)", pack="guia-gratuito",
         zip="AI_at_Work_Guia_Gratuito_Arquivos_PT-BR.zip", zipdir="AI_at_Work_Guia_Gratuito_PT-BR"),
    dict(src="guia-completo.html", out="AI at Work (PT-BR)", pack="guia-completo",
         zip="AI_at_Work_Pacote_PT-BR.zip", zipdir="AI_at_Work_Pacote_PT-BR"),
]

# ---------- tokens ----------
def load_tokens():
    css = (SRC / "tokens.css").read_text(encoding="utf-8")
    return dict(re.findall(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})", css))

TOK = load_tokens()

def resolve_vars(s):
    return re.sub(r"var\(--([\w-]+)\)", lambda m: TOK[m.group(1)], s)

# ---------- ícones ----------
ICONS = {
    "chat": '<svg viewBox="0 0 16 16"><path d="M2.5 3h11a1 1 0 0 1 1 1v6.5a1 1 0 0 1-1 1H7l-3.2 2.3v-2.3H2.5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M4.5 6.2h7M4.5 8.6h4.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>',
    "answer": '<svg viewBox="0 0 16 16"><path d="M2.5 3h11a1 1 0 0 1 1 1v6.5a1 1 0 0 1-1 1H7l-3.2 2.3v-2.3H2.5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z" fill="currentColor"/></svg>',
    "check": '<svg viewBox="0 0 16 16"><circle cx="8" cy="8" r="6.3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M5 8.2l2 2 4-4.3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "warn": '<svg viewBox="0 0 16 16"><path d="M8 1.8l6.6 11.6H1.4z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M8 6.3v3.4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="8" cy="11.6" r="0.95" fill="currentColor"/></svg>',
    "info": '<svg viewBox="0 0 16 16"><circle cx="8" cy="8" r="6.3" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8 7.3v4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="8" cy="4.9" r="0.95" fill="currentColor"/></svg>',
}

def head(icon, label, extra=""):
    return f'<div class="box-head">{ICONS[icon]}{label}{extra}</div>'

def attrs(s):
    return dict(re.findall(r'(\w[\w-]*)="([^"]*)"', s))

PROMPTS = []  # (book_pack, filename, text)

def expand(src, pack):
    # capítulo
    def chapter(m):
        a = attrs(m.group(1))
        return (f'<section class="chapter" id="{a["id"]}"><div class="band"><div class="num" aria-hidden="true">{a["num"]}</div>'
                f'<div class="kicker">{a["kicker"]}</div><h1>{a["title"]}</h1><p class="lead">{a["lead"]}</p></div>'
                f'<div class="run-set" data-run="{a.get("run", a["title"])}"></div></section>')
    src = re.sub(r"<chapter\s([^>]*)/>", chapter, src)

    def task(m):
        a = attrs(m.group(1))
        return (f'<div class="task-label" id="{a["id"]}">{a["label"]}</div><h3 class="task-title">{a["title"]}</h3>')
    src = re.sub(r"<task\s([^>]*)/>", task, src)

    def tryit(m):
        a, body = attrs(m.group(1)), m.group(2)
        text = body.strip("\n")
        text = "\n".join(l.rstrip() for l in text.splitlines())
        if a.get("file"):
            PROMPTS.append((pack, a["file"], text))
        pid = f'<span class="pid">Prompt {a["id"]}</span>' if a.get("id") else ""
        att = ""
        if a.get("attach"):
            files = "".join(f'<span class="file">{html.escape(f.strip())}</span>' for f in a["attach"].split("|"))
            att = f'<div class="attach">Anexe: {files}</div>'
        label = a.get("label", "Experimente · Copie este prompt")
        return (f'<div class="tryit">{head("chat", label, pid)}{att}'
                f'<pre class="prompt">{html.escape(text, quote=False)}</pre></div>')
    src = re.sub(r"<tryit\s([^>]*)>(.*?)</tryit>", tryit, src, flags=re.S)

    def simple(m):
        a = attrs(m.group(1))
        return f'<div class="tryit simple">{head("chat", a["label"])}{m.group(2)}</div>'
    src = re.sub(r"<tryit-simple\s([^>]*)>(.*?)</tryit-simple>", simple, src, flags=re.S)

    src = re.sub(r"<answer>(.*?)</answer>",
                 lambda m: f'<div class="answer">{head("answer", "Exemplo de resposta · Trecho")}<div class="body">{m.group(1)}</div></div>',
                 src, flags=re.S)

    def check(m):
        a = attrs(m.group(1) or "")
        return f'<div class="check">{head("check", a.get("label", "Confira"))}<ul>{m.group(2)}</ul></div>'
    src = re.sub(r"<check(?:\s([^>]*))?>(.*?)</check>", check, src, flags=re.S)

    src = re.sub(r"<mistake>(.*?)</mistake>",
                 lambda m: f'<div class="mistake">{head("warn", "Erro comum")}{m.group(1)}</div>', src, flags=re.S)
    src = re.sub(r"<duo>(.*?)</duo>", lambda m: f'<div class="duo">{m.group(1)}</div>', src, flags=re.S)
    src = re.sub(r'<watch\s([^>]*)>(.*?)</watch>',
                 lambda m: f'<div class="watch">{head("warn", attrs(m.group(1))["label"])}{m.group(2)}</div>', src, flags=re.S)
    src = re.sub(r'<info\s([^>]*)>(.*?)</info>',
                 lambda m: f'<div class="info">{head("info", attrs(m.group(1))["label"])}{m.group(2)}</div>', src, flags=re.S)

    src = re.sub(r"\{\{ico:(\w+)\}\}", lambda m: ICONS[m.group(1)], src)

    # espaço inseparável em "R$ 1.250,00", "nº 48213" e "Prompt P01" (fora dos blocos de prompt copiáveis)
    parts = re.split(r"(<pre.*?</pre>)", src, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"(R\$|nº|Prompt|Tarefa) (?=[\dPF])", "\\1&#160;", parts[i])
    src = "".join(parts)

    src = protect_hyphens(src)

    # cores dos SVGs inline vêm dos tokens
    src = re.sub(r"<svg.*?</svg>", lambda m: resolve_vars(m.group(0)), src, flags=re.S)
    return src


WORD_HYPHEN = re.compile(r"(?<![\w\-/.@])([^\W_]+(?:-[^\W_]+)+)(?![\w\-/.@])")

def protect_hyphens(src):
    """Palavras com hífen (e-mail, usá-lo, dia-a-dia) não podem quebrar no hífen:
    na norma do português, a quebra no hífen exige repetir o hífen na linha seguinte."""
    out, skip = [], 0
    for tok in re.split(r"(<[^>]+>)", src):
        if tok.startswith("<"):
            m = re.match(r"<(/?)(pre|svg|head|title|style)\b", tok)
            if m:
                skip += -1 if m.group(1) else 1
            out.append(tok)
        elif skip > 0:
            out.append(tok)
        else:
            out.append(WORD_HYPHEN.sub(r'<span class="nobreak">\1</span>', tok))
    return "".join(out)


def render(book, variant):
    from weasyprint import HTML, CSS
    from weasyprint.text.fonts import FontConfiguration
    fc = FontConfiguration()   # sem isto o WeasyPrint ignora os @font-face e cai em fontes do sistema
    raw = (SRC / book["src"]).read_text(encoding="utf-8")
    page = expand(raw, book["pack"])
    BUILD.mkdir(exist_ok=True)
    out_html = SRC / f"_build_{book['pack']}.html"   # fica em src/ para os caminhos relativos funcionarem
    out_html.write_text(page, encoding="utf-8")
    shutil.copy(out_html, BUILD / out_html.name)
    sheets = [CSS(filename=str(SRC / "tokens.css"), font_config=fc), CSS(filename=str(SRC / "base.css"), font_config=fc)]
    suffix = ""
    if variant == "print":
        sheets.append(CSS(filename=str(SRC / "print.css"), font_config=fc))
        suffix = " - Impressão"
    DIST.mkdir(exist_ok=True)
    pdf = DIST / f"{book['out']}{suffix}.pdf"
    HTML(filename=str(out_html), base_url=str(SRC)).write_pdf(str(pdf), stylesheets=sheets, pdf_tags=True, font_config=fc,
                                                              uncompressed_pdf=False)
    out_html.unlink()
    print("PDF:", pdf.name)
    return pdf


def write_prompts():
    seen = {}
    for pack, name, text in PROMPTS:
        if (pack, name) in seen:
            continue
        seen[(pack, name)] = True
        d = PACKS / pack / "prompts"
        d.mkdir(parents=True, exist_ok=True)
        (d / name).write_bytes((text.replace("\n", "\r\n") + "\r\n").encode("utf-8"))


def make_zip(book):
    base = PACKS / book["pack"]
    if not base.exists():
        return
    # SHA256SUMS dos prompts (como na edição EN)
    pr = base / "prompts"
    if pr.exists():
        lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  prompts/{p.name}" for p in sorted(pr.glob("*.txt"))]
        (base / "SHA256SUMS.txt").write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    z = DIST / book["zip"]
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(base.rglob("*")):
            if p.is_file() and not p.name.startswith("_"):
                zf.write(p, f"{book['zipdir']}/{p.relative_to(base).as_posix()}")
    print("ZIP:", z.name)


def build_practice_pdfs():
    """Notas fiscais de prática (P14) são geradas a partir de HTML."""
    from weasyprint import HTML
    for f in sorted((PACKS / "guia-completo" / "arquivos_de_pratica").glob("_*.html")):
        out = f.with_name(f.stem[1:] + ".pdf")
        HTML(filename=str(f)).write_pdf(str(out))
        print("PDF prática:", out.name)


if __name__ == "__main__":
    only_html = "--html" in sys.argv
    if not only_html:
        build_practice_pdfs()
    for b in BOOKS:
        if only_html:
            expand((SRC / b["src"]).read_text(encoding="utf-8"), b["pack"])
            continue
        render(b, "screen")
        render(b, "print")
    write_prompts()
    if not only_html:
        for b in BOOKS:
            make_zip(b)
