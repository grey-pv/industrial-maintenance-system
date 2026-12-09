#!/usr/bin/env python3
"""QA de texto da edição pt-BR.

1. Termos proibidos (marcas de texto de IA) e travessão.
2. Aspas retas no texto corrido (fora dos blocos de prompt).
3. Trechos que parecem ter ficado em inglês.
4. Prompts: o texto do PDF bate com o .txt do pacote? Tem as 5 partes?
5. Fontes substitutas e glifos de acento.
6. Placeholders comerciais e dados proibidos (US$, Payhip, EUA).

Uso: python3 qa/qa_texto.py   (depois de python3 build.py)
"""
import html, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD, DIST, PACKS = ROOT / "build", ROOT / "dist", ROOT / "pacotes"
problems = 0

def report(title, items):
    global problems
    print(f"\n## {title}: {'OK' if not items else str(len(items)) + ' ocorrência(s)'}")
    for i in items[:60]:
        print("  -", i)
    problems += len(items)

def visible_text(page, keep_pre=True):
    page = re.sub(r"<(svg|head|style)\b.*?</\1>", " ", page, flags=re.S)
    if not keep_pre:
        page = re.sub(r"<pre\b.*?</pre>", " ", page, flags=re.S)
        page = re.sub(r"<code\b.*?</code>", " ", page, flags=re.S)
        page = re.sub(r'<p class="mono".*?</p>', " ", page, flags=re.S)
    page = re.sub(r"<[^>]+>", " ", page)
    return html.unescape(page)

books = sorted(BUILD.glob("_build_*.html"))
pdfs = sorted(DIST.glob("*.pdf"))
texts = {b.name: b.read_text(encoding="utf-8") for b in books}
txt_files = sorted(PACKS.rglob("*.txt")) + sorted(PACKS.rglob("*.csv"))
pack_texts = {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8-sig") for p in txt_files}

# 1. termos proibidos
FORBIDDEN = [r"mergulh\w*", r"jornada", r"desbloque\w*", r"potencializ\w*", r"no mundo de hoje", r"em um mundo cada vez mais",
             r"num mundo cada vez mais", r"vale ressaltar", r"é importante destacar", r"revolucion\w*", r"transformador\w*",
             r"game.?changer", r"o segredo é", r"não (é|são) apenas", r"não só .{1,40}, mas", r"mais do que (um|uma) ",
             r"deadline", r"insight\w*", r"feedback", r"—"]
hits = []
for name, page in list(texts.items()) + list(pack_texts.items()):
    t = visible_text(page) if name.endswith(".html") else page
    for pat in FORBIDDEN:
        for m in re.finditer(pat, t, flags=re.I):
            hits.append(f"{name}: '{m.group(0)}' … {t[max(0, m.start()-40):m.end()+40].strip()!r}")
report("Termos proibidos e travessão", hits)

# 2. aspas retas no texto corrido
hits = []
for name, page in texts.items():
    t = visible_text(page, keep_pre=False)
    t = re.sub(r"=SE\(.*?\)\)", "", t)  # fórmula mostrada como código
    for m in re.finditer(r"[\"']", t):
        hits.append(f"{name}: {t[max(0, m.start()-40):m.end()+40].strip()!r}")
report("Aspas retas no texto corrido", hits)

# 3. inglês remanescente
EN = r"\b(the|and|with|your|you|what|this|that|from|check it|try it|prompt library|common mistake|example answer|chapter|task|email|invoice|spreadsheet|meeting|reply|please|which|when|should|would|could|answer|page|contents|appendix|glossary|license|disclaimer|price)\b"
ALLOW = {"AI at Work", "claude.ai", "example.com", "Prompt", "Shift", "Enter", "Ctrl", "usted", "CSV", "PDF"}
hits = []
for name, page in texts.items():
    t = visible_text(page)
    for m in re.finditer(EN, t, flags=re.I):
        ctx = t[max(0, m.start()-30):m.end()+30].replace("\n", " ")
        if "AI at Work" in ctx and m.group(0).lower() in ("at", "work"):
            continue
        hits.append(f"{name}: '{m.group(0)}' … {ctx.strip()!r}")
report("Possível inglês sem tradução (revisar cada um)", hits)

# 4. prompts
hits = []
for name, page in texts.items():
    for m in re.finditer(r'<span class="pid">Prompt&#160;(\w+)</span>.*?<pre class="prompt">(.*?)</pre>', page, flags=re.S):
        pid, body = m.group(1), html.unescape(m.group(2))
        files = [p for p in PACKS.rglob(f"prompts/{pid}_*.txt")]
        if len(files) != 1:
            hits.append(f"{pid}: arquivo .txt não encontrado ({files})"); continue
        ftxt = files[0].read_text(encoding="utf-8").replace("\r\n", "\n").strip()
        if ftxt != body.strip():
            hits.append(f"{pid}: texto do PDF diferente do {files[0].name}")
        if pid not in ("P19", "P20", "P21"):
            for part in ("Objetivo:", "Contexto:", "Requisitos:", "Restrições:", "Resultado esperado:"):
                if part not in body:
                    hits.append(f"{pid}: falta a parte {part}")
        else:
            if len(body.strip().splitlines()) < 5:
                hits.append(f"{pid}: prompt curto demais?")
        if "“" in body or "”" in body or "—" in body:
            hits.append(f"{pid}: caractere tipográfico dentro do prompt copiável")
report("Prompts completos e iguais ao .txt", hits)

n_prompts = len(list(PACKS.rglob("prompts/P[0-9][0-9]_*.txt")))
n_free = len(list(PACKS.rglob("prompts/F0*_*.txt")))
print(f"   prompts no pacote completo: {n_prompts} (P00 + P01–P21 = 22 esperado); guia gratuito: {n_free} (3 esperado)")
if n_prompts != 22 or n_free != 3:
    report("Contagem de prompts", [f"P: {n_prompts}, F: {n_free}"])

# 5. fontes
hits = []
for pdf in pdfs:
    out = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout
    fonts = {l.split()[0].split("+")[-1] for l in out.splitlines()[2:] if l.strip()}
    bad = [f for f in fonts if not re.match(r"(Inter|Source-Serif|JetBrains-Mono)", f)]
    if bad:
        hits.append(f"{pdf.name}: fontes substitutas {bad}")
report("Fontes (só Inter, Source Serif, JetBrains Mono)", hits)

# 6. comercial
hits = []
for pdf in pdfs:
    t = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
    for pat in [r"US\$", r"(?<!R)\$\s?\d", r"\bEUA\b", r"Estados Unidos", r"\bUSD\b", r"\[AUTHOR", r"\[AUTOR", r"\[LINK_", r"\[PREÇO"]:
        for m in re.finditer(pat, t):
            hits.append(f"{pdf.name}: {t[max(0, m.start()-30):m.end()+30]!r}")
    need = ["payhip.com/b/X6Ilb", "payhip.com/b/5wAPr", "greyworks.support@gmail.com", "Paulo Gonçalves"]
    if "Gratuito" in pdf.name: need.append("R$ 15")
    if "Gratuito" in pdf.name:
        need.append("7 dias")
    else:
        need += ["7 dias", "art. 49"]
    for n in need:
        if n not in t.replace("\n", " "):
            hits.append(f"{pdf.name}: falta {n}")
report("Informações comerciais (sem dólar; links, autor, suporte, reembolso)", hits)

print(f"\nTOTAL de ocorrências: {problems}")
