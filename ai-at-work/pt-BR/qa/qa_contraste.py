#!/usr/bin/env python3
"""Contraste WCAG dos pares texto/fundo usados na edição pt-BR (tokens.css)."""
import re
from pathlib import Path
T = dict(re.findall(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})", (Path(__file__).parents[1] / "src/tokens.css").read_text()))
T["ph-fg"], T["ph-bg"] = "#7A1020", "#FFE36B"
def L(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def cr(a, b):
    x, y = sorted([L(a), L(b)], reverse=True); return (x + 0.05) / (y + 0.05)
PAIRS = [  # (texto, fundo, uso, mínimo)
 ("ink", "white", "texto corrido", 4.5), ("ink", "paper", "texto sobre faixa/nota", 4.5), ("muted", "paper", "nota cinza", 4.5),
 ("muted", "white", "legendas, rodapé", 4.5), ("muted-2", "white", "texto pequeno das ilustrações", 4.5),
 ("primary", "white", "títulos", 4.5), ("primary", "info-tint", "rótulo Experimente", 4.5), ("ink-2", "info-tint", "texto na caixa Experimente", 4.5),
 ("ok", "ok-tint", "rótulo Confira", 4.5), ("ink", "ok-tint", "itens Confira", 4.5),
 ("accent-text", "accent-tint", "rótulo Erro comum", 4.5), ("ink", "accent-tint", "texto Erro comum", 4.5), ("accent-text", "white", "rótulo Tarefa / legenda", 4.5),
 ("accent-text", "paper", "kicker do capítulo (guia gratuito)", 4.5), ("primary-deep", "paper", "título do capítulo (guia gratuito)", 4.5),
 ("white", "primary", "cabeçalho de tabela / selo", 4.5), ("white", "ink-3", "cabeçalho tabela de resposta", 4.5),
 ("white", "primary-deep", "título do capítulo (guia completo)", 4.5), ("on-dark", "primary-deep", "subtítulo do capítulo (guia completo)", 4.5),
 ("accent", "primary-deep", "kicker do capítulo (guia completo)", 4.5), ("accent", "primary-darkest", "marca na capa escura", 4.5),
 ("on-dark", "primary-darkest", "subtítulo da capa escura", 4.5), ("primary-deep", "accent", "selo Edição completa / caixa 3 Conferir", 4.5),
 ("primary", "paper", "marca na capa clara", 4.5), ("ink-3", "paper", "subtítulo da capa clara", 4.5), ("white", "primary", "selo Guia gratuito", 4.5),
 ("ph-fg", "ph-bg", "placeholder comercial", 4.5),
]
fail = 0
print(f"{'texto':14} {'fundo':16} {'razão':>6}  uso")
for a, b, use, mn in PAIRS:
    r = cr(T[a], T[b]); ok = r >= mn; fail += not ok
    print(f"{a:14} {b:16} {r:6.2f}  {'OK ' if ok else 'FALHA'} {use}")
print("\nTodas as combinações passam no AA." if not fail else f"\n{fail} combinação(ões) abaixo do AA.")
