<img src="assets/cover.svg" width="300" alt="pocket-zine cover example">

# pocket-zine

**Turn any topic into a printable 8-page pocket zine — folded from one sheet of A4.**

An [Agent Skill](SKILL.md) + a small CLI. You (or your coding agent) write eight short HTML pages; `build.py` handles the hard part — the fold-correct imposition, 300 dpi rendering, and a print-ready PDF. Print one side of one sheet, fold, cut once, and you're holding a booklet the size of your palm.

Works with Claude Code, Codex, DeepSeek Harness, Cursor, OpenClaw — any agent that can read `SKILL.md` and run Python.

## How the sheet works

<img src="assets/page-map.svg" width="820" alt="One A4 sheet layout: top row 5 4 3 2 upside down, bottom row 6 7 8 1; cut the red line">

The top row is printed **upside down** on purpose. One red cut, one lengthwise fold, push the ends together — eight pages in reading order. Nobody gets this right by hand on the first try, and agents usually get it wrong too; that's what the builder is for.

## Quick start

```bash
pip install pillow reportlab playwright
playwright install chromium            # or point CHROMIUM_PATH at an existing Chromium

git clone https://github.com/xuci-LAY/pocket-zine
cd pocket-zine
python3 scripts/build.py examples/clouds-zh --guides
```

Outputs in `examples/clouds-zh/out/`:

| File | What it is |
|---|---|
| `sheet.pdf` | A4 landscape, 300 dpi — print this, one side, 100% scale |
| `sheet.png` | 3508×2480 px master (for archive / sharing) |
| `preview.png` | 1400 px preview to check fonts & overflow |
| `pages/1..8.png` | individual panels, handy for social posts |
| `sheet-guides.png` | with fold dashes + the red cut line (only with `--guides`) |

## Use it as an Agent Skill

Copy this folder into your agent's skills directory (e.g. `~/.claude/skills/pocket-zine`), or simply tell your agent:

> Read `SKILL.md` and make me an eight-page pocket zine about 《云》.

The skill contains the page map, per-layout word budgets, a fixed visual system, and a mandatory "look at the preview and fix overflow" loop.

## Make your own

```
my-zine/
  pages/
    1.html   ← cover
    2.html   ← inside front cover
    ...
    8.html   ← back cover
```

Each page is a plain HTML file whose `<body>` is one 74.25mm × 105mm panel. Start from `examples/clouds-zh/pages/` and reuse the built-in layouts in `assets/zine.css`:

`.cover` `.opener` `.nlist` `.rules` `.flow` `.steps` `.quote` `.back`

```bash
python3 scripts/build.py my-zine --guides          # A4 (default)
python3 scripts/build.py my-zine --size a3         # A3 → A6 pages
python3 scripts/build.py my-zine --size letter     # US Letter
```

## Design notes

- **One ink + one accent on warm paper** (`#16130c` + `#cf441f` on `#f4efe2`) — reads like a risograph zine, prints fine on any home printer.
- **8 pages is the constraint that makes it good.** You cannot dump a document in; you have to decide what matters. See the word budgets in `SKILL.md`.
- Panels are rasterised at 300 dpi from Chromium, so any CSS you can dream up (gradients, `border-radius` shapes, blend modes) prints faithfully.

## Example

`examples/clouds-zh/` — 《云：抬头就能读的书》, an eight-page Chinese field guide to clouds.

## Roadmap

- [ ] more fold formats: 16-page A3+staple, one-page fold poster
- [ ] themes: risograph, blueprint, night edition
- [ ] `--imposition` check mode: auto-detect overflow & minimum type size
- [ ] English sample

## License

MIT
