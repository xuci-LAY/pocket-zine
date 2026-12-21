#!/usr/bin/env python3
"""pocket-zine builder: 8 HTML pages -> one A4 sheet (folded into an 8-page zine).

Layout (landscape sheet, 4 columns x 2 rows):
    top row    (rotated 180°):  5 | 4 | 3 | 2
    bottom row (upright):       6 | 7 | 8 | 1   <- page 1 is the front cover

Cut along the horizontal midline across the two MIDDLE columns, fold the sheet
lengthwise with the print outside, push the ends together, flatten. Done.

Usage:
    python3 scripts/build.py examples/clouds-zh --out out/clouds-zh --guides
"""
import argparse
import math
import os
import pathlib
import sys
from PIL import Image, ImageDraw


PANEL_ORDER_TOP_ROT = [5, 4, 3, 2]     # left -> right, printed upside down
PANEL_ORDER_BOTTOM = [6, 7, 8, 1]      # left -> right, upright

PAPER_SIZES_MM = {
    "a4": (297.0, 210.0),
    "a3": (420.0, 297.0),
    "letter": (279.4, 215.9),
}


def find_chromium():
    env = os.environ.get("CHROMIUM_PATH")
    if env:
        return env
    for c in ("/usr/local/bin/chromium", "/usr/bin/chromium",
              "/usr/bin/chromium-browser", "/usr/bin/google-chrome"):
        if pathlib.Path(c).exists():
            return c
    return None  # let Playwright use its own bundle


def render_pages(pages_dir: pathlib.Path, out_pages: pathlib.Path, panel_mm, dpi: int):
    from playwright.sync_api import sync_playwright

    panel_w_mm, panel_h_mm = panel_mm
    # CSS px at 96 dpi; round so the viewport is a whole number of px
    vw = round(panel_w_mm * 96 / 25.4)
    vh = round(panel_h_mm * 96 / 25.4)
    dsf = dpi / 96.0

    files = []
    for i in range(1, 9):
        f = pages_dir / f"{i}.html"
        if not f.exists():
            sys.exit(f"missing page: {f}")
        files.append(f)

    out_pages.mkdir(parents=True, exist_ok=True)
    paths = []
    with sync_playwright() as p:
        launch_kwargs = {"args": ["--no-sandbox"]}
        exe = find_chromium()
        if exe:
            launch_kwargs["executable_path"] = exe
        browser = p.chromium.launch(**launch_kwargs)
        ctx = browser.new_context(
            viewport={"width": vw, "height": vh}, device_scale_factor=dsf
        )
        for i, f in enumerate(files, start=1):
            page = ctx.new_page()
            page.goto(f.resolve().as_uri())
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(120)
            # warn on overflow (content taller than the panel)
            overflow = page.evaluate(
                "document.documentElement.scrollHeight - document.documentElement.clientHeight"
            )
            if overflow and overflow > 2:
                print(f"  ! page {i}: content overflows by {overflow}px — trim it", file=sys.stderr)
            png = out_pages / f"{i}.png"
            page.screenshot(path=str(png))
            page.close()
            paths.append(png)
        browser.close()
    return paths


def compose_sheet(page_pngs, sheet_mm, dpi: int, paper=(244, 239, 226)) -> Image.Image:
    sheet_w_mm, sheet_h_mm = sheet_mm
    W = round(sheet_w_mm / 25.4 * dpi)
    H = round(sheet_h_mm / 25.4 * dpi)
    pw = W // 4
    ph = H // 2
    sheet = Image.new("RGB", (W, H), paper)

    def place(idx, col, row, rot180):
        im = Image.open(page_pngs[idx - 1]).convert("RGB").resize((pw, ph), Image.LANCZOS)
        if rot180:
            im = im.rotate(180)
        sheet.paste(im, (col * pw, row * ph))

    for col, idx in enumerate(PANEL_ORDER_TOP_ROT):
        place(idx, col, 0, True)
    for col, idx in enumerate(PANEL_ORDER_BOTTOM):
        place(idx, col, 1, False)
    return sheet


def draw_guides(sheet: Image.Image) -> Image.Image:
    """Fold lines dashed + the one cut line in accent red."""
    g = sheet.copy()
    d = ImageDraw.Draw(g)
    W, H = g.size
    pw, ph = W // 4, H // 2
    ink = (22, 19, 12)
    for i in (1, 2, 3):
        x = i * pw
        y = 0
        while y < H:
            d.line([(x, y), (x, y + ph // 28)], fill=ink, width=max(1, W // 1400))
            y += ph // 14
    y = ph
    x = 0
    while x < W:
        if not (pw <= x < 3 * pw):
            d.line([(x, y), (x + pw // 40, y)], fill=ink, width=max(1, W // 1400))
        x += pw // 20
    red = (207, 68, 31)
    d.line([(pw, y), (3 * pw, y)], fill=red, width=max(2, W // 500))
    return g


def save_pdf(sheet: Image.Image, out_pdf: pathlib.Path, sheet_mm):
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    from reportlab.lib.units import mm

    w, h = sheet_mm
    c = canvas.Canvas(str(out_pdf), pagesize=(w * mm, h * mm))
    c.drawImage(ImageReader(sheet), 0, 0, width=w * mm, height=h * mm)
    c.showPage()
    c.save()


def main():
    ap = argparse.ArgumentParser(description="Build a one-sheet 8-page pocket zine.")
    ap.add_argument("zine_dir", type=pathlib.Path, help="folder containing pages/1.html … 8.html")
    ap.add_argument("--out", type=pathlib.Path, default=None, help="output folder (default: <zine_dir>/out)")
    ap.add_argument("--size", choices=sorted(PAPER_SIZES_MM), default="a4")
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--guides", action="store_true", help="also write sheet-guides.png with fold/cut marks")
    args = ap.parse_args()

    zdir = args.zine_dir.resolve()
    pages_dir = zdir / "pages" if (zdir / "pages").is_dir() else zdir
    out = (args.out or zdir / "out").resolve()
    out.mkdir(parents=True, exist_ok=True)

    sheet_mm = PAPER_SIZES_MM[args.size]
    panel_mm = (sheet_mm[0] / 4, sheet_mm[1] / 2)

    print(f"• rendering 8 pages at {args.dpi} dpi …")
    page_pngs = render_pages(pages_dir, out / "pages", panel_mm, args.dpi)

    print("• composing sheet …")
    sheet = compose_sheet(page_pngs, sheet_mm, args.dpi)
    sheet.save(out / "sheet.png", optimize=True)

    # a web-sized preview for chat / README
    prev = sheet.copy()
    prev.thumbnail((1400, 990), Image.LANCZOS)
    prev.save(out / "preview.png", optimize=True)

    save_pdf(sheet, out / "sheet.pdf", sheet_mm)

    if args.guides:
        draw_guides(sheet).save(out / "sheet-guides.png")

    print(f"✓ {out/'sheet.png'}  ({sheet.size[0]}×{sheet.size[1]})")
    print(f"✓ {out/'sheet.pdf'}  (print on one side of one sheet)")
    print("  fold: landscape, print side out → fold lengthwise → fold into 8 panels →")
    print("        cut the middle crease across the 2 middle panels → push ends → flatten.")


if __name__ == "__main__":
    main()
