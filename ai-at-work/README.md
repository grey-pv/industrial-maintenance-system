# AI at Work

Pasta do projeto AI at Work, separada do resto do repositório.

- `en/`: edição em inglês (PDFs originais, sem nenhuma alteração).
- `pt-BR/`: edição em português do Brasil.
  - `src/tokens.css`: paleta de cores (um só lugar; valores da edição em inglês nos comentários).
  - `src/base.css`, `src/print.css`: layout e variante para impressão.
  - `src/guia-gratuito.html`, `src/guia-completo.html`: texto dos dois guias.
  - `pacotes/`: arquivos de prática e prompts (.txt) que vão nos ZIPs.
  - `fonts/`: Inter, Source Serif 4 e JetBrains Mono, com licenças.
  - `dist/`: PDFs e ZIPs prontos.
  - `qa/`: conferências automáticas (texto e contraste).

## Gerar os arquivos

Requer Python 3 com WeasyPrint 70 e as ferramentas `pdffonts`/`pdftotext` (poppler) para o QA.

```
cd pt-BR
python3 build.py
python3 qa/qa_texto.py
python3 qa/qa_contraste.py
```

Os prompts dos .txt são extraídos do HTML no build, então o texto do livro e o dos arquivos sempre batem.

## Antes de publicar

Substituir os marcadores em destaque amarelo: `[LINK_KIWIFY_PAGO]`, `[LINK_GRATUITO_PT]`, `[PREÇO]` e `[AUTOR: nome do autor]`.
