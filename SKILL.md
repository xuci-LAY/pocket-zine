---
name: pocket-zine
description: Turn any topic into a printable eight-page pocket zine folded from ONE sheet of A4. Use when the user asks for a mini booklet, zine, foldable handout, pocket guide, cheat sheet, field guide, event program, mini-comic, or any content that should become a physical, shareable print piece rather than a long document.
---

# pocket-zine

Make a real object: **one sheet of A4 → fold → an 8-page booklet** the size of a palm.
You write the eight pages as HTML, the builder imposes them correctly (top row upside down), renders a print-ready PDF at 300 dpi, and a preview you must look at.

## When to use
- "给我做个八页小册子 / zine / 口袋书 / 折页 / 小志 / 手册 / 迷你指南"
- A concept, field guide, cheat sheet, recipe, classroom mini-textbook, event program, manifesto, mini-comic, or gift booklet.
- Anything that lands better as a **thing you can print and hand to someone** than as a wall of text.

## Workflow

1. **One sentence spec** — topic, audience, tone (3 lines max). If the user gave only a topic, choose sensible defaults and go; do not stall on questions.
2. **Plan the 8 pages** using the page map below. Every page = one idea. Write titles first, then fill.
3. **Create the pages** — copy the structure of `examples/clouds-zh/pages/*.html`; link `../../../assets/zine.css` (or your own CSS) and keep `body` at 74.25mm × 105mm. Use the ready layouts: cover, opener, numbered list, rules, flow diagram, steps, pull quote, back cover. No external assets or CDNs — system fonts and CSS only.
4. **Build** — `python3 scripts/build.py <your-zine-dir> --guides`
   - outputs `out/sheet.png` (3508×2480 @300dpi), `out/sheet.pdf` (A4 landscape), `out/preview.png`, `out/pages/1..8.png`, and with `--guides` a marked fold/cut copy.
5. **Look at the result.** Open `out/preview.png` with your vision tool. Check: nothing clipped or overflowing, text readable at arm's length, covers flat, hierarchy clear. The builder prints a warning if any page overflows — trim copy and rebuild until clean.
6. **Deliver** `out/sheet.pdf` (print this, one side, landscape, 100% scale). Mention `out/preview.png` for quick viewing and the fold instructions.

## Word budgets (Chinese / English) — stay inside the panel

| Layout | Budget |
|---|---|
| Cover | title ≤ 6 CJK chars (or 1–2 English words), subtitle ≤ 10 chars |
| Opener (p2) | headline ≤ 18 chars, body ≤ 110 chars |
| Numbered list (p3) | 3–4 items, each ≤ 34 chars |
| Rules (p4) | 3 items, each ≤ 36 chars |
| Flow (p5) | 3 steps, each ≤ 26 chars + one sketch |
| Steps (p6) | 3 steps, each ≤ 30 chars |
| Quote (p7) | ≤ 24 chars |
| Back cover (p8) | 1 sign-off + 3 short colophon lines |

Less is the point. If it doesn't fit, the page is doing too much.

## Page map (fixed by the fold)

| Page | Role |
|---|---|
| 1 | Cover — title + subtitle, the only page people see first |
| 2 | Inside front cover — the hook / opener |
| 3 | First spread (right) — the core content starts |
| 4 | — content continues |
| 5 | Centre spread (left) — diagram, map, or centrepiece |
| 6 | — content continues |
| 7 | Inside back cover — quote / takeaway |
| 8 | Back cover — colophon, sign-off, barcode bar |

## Content rules
- Original writing only. No copied passages, no fake quotes, no invented statistics or citations. If you cite a real fact, keep it verifiable.
- Concrete beats clever: one memorable fact or image per page.
- Write in the user's language. The default theme supports CJK and Latin out of the box.
- The tone is a handmade field guide, not a corporate brochure: warm paper, one ink, one accent, generous rules.

## Built-in layouts (`assets/zine.css`)
`.cover` · `.opener` (`.q`, `.lede`, `.foot`) · `.nlist` · `.rules` · `.flow` + `.sketch` · `.steps` · `.quote` · `.back` + `.colophon` · `.kicker` · `.folio` · `.rule`

## Common pitfalls
- **Overflow**: content spills silently past 105mm. Always read `out/preview.png`; the builder's `! page N overflows` warning is a hard stop.
- **Tiny text**: never go below 7pt for body, 5.2pt for folios/kickers.
- **Too much text**: 8 pages × 40 Chinese chars is already a 320-char essay — that is plenty.
- **Wrong panel**: put the title on page 1 only; page 8 is the back cover, not the end of the article.
- **Dependencies**: needs Python 3, Pillow, reportlab, Playwright with Chromium (`/usr/local/bin/chromium` on the reference machine; pass `CHROMIUM_PATH` to override).
