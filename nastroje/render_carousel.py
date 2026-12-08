"""Layout A (Brand Kit, 16. 11. 2026): plná červená #B71C1C, horní proužek #7F0000,
štítek tématu nahoře, text svisle na střed, dole malý vodoznak DD + jméno a „Přejeďte →“ / číslo slidu.

Fotková varianta (1. 12. 2026, rozhodnutí obchodníka – jedna barva je moc jednoduchá):
když slidy.json obsahuje "foto", pod textem je tematická fotka.
  - slide 1 (háček): fotka nahoře vidět, odspodu tmavě červený přechod, text dole
  - prostřední slidy: fotka ztmavená, červená svislá linka u nadpisu
  - poslední slide (výzva): fotka pod červenou vrstvou 88 %
"foto" = cesta k souboru (relativně k slidy.json) nebo seznam cest (střídají se po slidech).
Volitelně u slidu "foto": konkrétní soubor jen pro ten slide.
Zdroj a licence fotek zapisovat do "fotky_zdroj" (renderer je nepoužívá).

Použití: python3 render_carousel.py slidy.json out_dir
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1350
RED, DARK = "#B71C1C", "#7F0000"
WHITE = "#FFFFFF"
F = "/usr/share/fonts/opentype/inter/"
XB = F + "Inter-ExtraBold.otf"
BD = F + "Inter-Bold.otf"
MD = F + "Inter-Medium.otf"
SB = F + "Inter-SemiBold.otf"
M = 96  # okraj


def font(path, size):
    return ImageFont.truetype(path, size)


def nbsp(text):
    """Česká typografie: jednopísmenné předložky a spojky a číslo + slovo nezůstanou na konci řádku."""
    text = re.sub(r"(?<![\w])([aikosuvzAIKOSUVZ]) ", "\\1\u00a0", text)
    return re.sub(r"(\d) ", "\\1\u00a0", text)


def wrap(draw, text, fnt, width):
    lines = []
    for para in nbsp(text).split("\n"):
        words, cur = [w for w in para.split(" ") if w], ""
        for w in words:
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=fnt) <= width:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def fit(draw, text, path, start, minsize, width, maxh, spacing=1.22):
    size = start
    while size >= minsize:
        fnt = font(path, size)
        lines = wrap(draw, text, fnt, width)
        h = len(lines) * size * spacing
        if h <= maxh:
            return fnt, lines, size * spacing
        size -= 2
    fnt = font(path, minsize)
    return fnt, wrap(draw, text, fnt, width), minsize * spacing


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def gradient(top_rgba, bottom_rgba, y0=0, y1=H):
    """Svislý přechod mezi dvěma RGBA barvami v pásu y0–y1 (nad/pod pásem plné krajní barvy)."""
    g = Image.new("RGBA", (1, H))
    for y in range(H):
        t = min(1, max(0, (y - y0) / max(1, y1 - y0)))
        t = t * t * (3 - 2 * t)  # smoothstep
        g.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top_rgba, bottom_rgba)))
    return g.resize((W, H))


def photo_bg(path, focus, kind, zoom=1.0, prechod=(0.30, 0.72)):
    im = Image.open(path).convert("RGB")
    if zoom > 1:
        im = ImageOps.fit(im, (int(W * zoom), int(H * zoom)), Image.LANCZOS, centering=focus)
        x, y = int((im.width - W) * focus[0]), int((im.height - H) * focus[1])
        im = im.crop((x, y, x + W, y + H))
    else:
        im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=focus)
    if kind == "inner":
        im = im.filter(ImageFilter.GaussianBlur(3))
    im = im.convert("RGBA")
    dr = hex_rgb(DARK)
    if kind == "hook":
        im = Image.alpha_composite(im, gradient((0, 0, 0, 110), (0, 0, 0, 0), 0, 260))
        im = Image.alpha_composite(im, gradient(dr + (0,), dr + (235,), int(H * prechod[0]), int(H * prechod[1])))
    elif kind == "inner":
        im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (18, 6, 6, 185)))
        im = Image.alpha_composite(im, gradient((0, 0, 0, 0), dr + (150,), int(H * 0.55), H))
    else:  # cta
        im = Image.alpha_composite(im, Image.new("RGBA", (W, H), hex_rgb(RED) + (225,)))
    return im.convert("RGB")


def slide_photo(spec, base, i, s):
    if s.get("foto"):
        p = s["foto"]
    else:
        f = spec["foto"]
        p = f[(i - 1) % len(f)] if isinstance(f, list) else f
    return (base / p).resolve()


def render(spec, out, base=Path(".")):
    out.mkdir(parents=True, exist_ok=True)
    n = len(spec["slidy"])
    photo = bool(spec.get("foto"))
    focus = tuple(spec.get("foto_stred", [0.5, 0.5]))
    paths = []
    for i, s in enumerate(spec["slidy"], 1):
        kind = "hook" if i == 1 else ("cta" if i == n else "inner")
        if photo:
            im = photo_bg(slide_photo(spec, base, i, s), tuple(s.get("foto_stred", focus)), kind,
                          s.get("foto_zoom", 1.0), tuple(s.get("prechod", (0.30, 0.72))))
        else:
            im = Image.new("RGB", (W, H), RED)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 18], fill=DARK)

        # štítek tématu
        tf = font(SB, 30)
        label = spec["tema"].upper()
        tw = d.textlength(label, font=tf)
        if photo and kind != "cta":
            d.rounded_rectangle([M, 80, M + tw + 44, 80 + 58], radius=29, fill=RED)
        else:
            d.rounded_rectangle([M, 80, M + tw + 44, 80 + 58], radius=29, outline=WHITE, width=3)
        d.text((M + 22, 80 + 29), label, font=tf, fill=WHITE, anchor="lm")

        # obsah: u fotky na háčku dole, jinak svisle na střed
        top, bottom = 200, H - 230
        if photo and kind == "hook":
            top = int(H * 0.46)
        area = bottom - top
        blocks = []
        if s.get("nadpis"):
            start = 84 if i == 1 else 66
            if photo and kind == "hook":
                start = 76
            hf, hl, hlh = fit(d, s["nadpis"], XB, start, 44, W - 2 * M, area * (0.9 if not s.get("text") else 0.6))
            blocks.append((hf, hl, hlh))
        if s.get("text"):
            used = sum(len(b[1]) * b[2] for b in blocks)
            bf, bl, blh = fit(d, s["text"], MD, 46, 32, W - 2 * M, area - used - 40)
            blocks.append((bf, bl, blh))
        gap = 40
        # oddělovací čára pod nadpisem potřebuje vzduch nad i pod sebou (8. 12. 2026, přání obchodníka)
        divider = len(blocks) > 1 and not (photo and kind == "inner")
        gap0 = 84 if divider else gap
        total = sum(len(b[1]) * b[2] for b in blocks) + (gap0 if len(blocks) > 1 else 0)
        y = (bottom - total) if (photo and kind == "hook") else top + (area - total) / 2
        y0 = y
        for bi, (f_, lines, lh) in enumerate(blocks):
            for ln in lines:
                d.text((M, y), ln, font=f_, fill=WHITE)
                y += lh
            if bi == 0 and len(blocks) > 1:
                if photo and kind == "inner":
                    d.rectangle([M - 36, y0 + 6, M - 26, y - 10], fill="#D50000")
                else:
                    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    ImageDraw.Draw(ov).rectangle([M, y + 34, M + 160, y + 42], fill=(255, 255, 255, 120))
                    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
                    d = ImageDraw.Draw(im)
            y += gap0 if bi == 0 else gap

        # patička
        if spec.get("poznamka") and i == n:
            pf = font(MD, 26)
            d.text((M, H - 200), spec["poznamka"], font=pf, fill=(255, 220, 220))
        # podpis jen jako malý vodoznak (8. 12. 2026, přání obchodníka)
        cy, r = H - 90, 17
        wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wm)
        wc = (255, 255, 255, 170)
        wd.ellipse([M, cy - r, M + 2 * r, cy + r], outline=wc, width=2)
        wd.text((M + r, cy), "DD", font=font(BD, 14), fill=wc, anchor="mm")
        wd.text((M + 2 * r + 12, cy), "Dominik Dyntar", font=font(SB, 20), fill=wc, anchor="lm")
        im = Image.alpha_composite(im.convert("RGBA"), wm).convert("RGB")
        d = ImageDraw.Draw(im)
        right = f"{i}/{n}  ·  Přejeďte →" if i < n else f"{i}/{n}"
        d.text((W - M, cy), right, font=font(MD, 26), fill=WHITE, anchor="rm")

        p = out / f"{i:02d}.png"
        im.save(p, optimize=True)
        paths.append(p)
    return paths


if __name__ == "__main__":
    src = Path(sys.argv[1])
    spec = json.loads(src.read_text(encoding="utf-8"))
    for p in render(spec, Path(sys.argv[2]), src.parent):
        print(p)
