"""Profilovka (IG + FB) a FB banner v layoutu A (Brand Kit: #B71C1C, #7F0000, Inter, monogram DD v kruhu).

Profilovka 1080 × 1080: sítě ořežou do kruhu, obsah drží uvnitř.
Banner 1640 × 720 (poměr 820 × 360): počítač zobrazí ~820 × 312 (ořízne nahoře a dole),
mobil ~640 × 360 (ořízne strany). Bezpečná zóna = střed 1280 × 624. Vlevo dole překrývá
profilovka (na počítači) – tam nic důležitého.

Použití: python3 render_profil.py out_dir [A B C]  (varianty textu banneru)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RED, DARK, WHITE = "#B71C1C", "#7F0000", "#FFFFFF"
F = "/usr/share/fonts/opentype/inter/"
XB, BD, SB, MD = F + "Inter-ExtraBold.otf", F + "Inter-Bold.otf", F + "Inter-SemiBold.otf", F + "Inter-Medium.otf"
NB = " "


def font(p, s):
    return ImageFont.truetype(p, s)


def profil(out):
    S = 1080 * 2  # supersampling kvůli hladkému kruhu
    im = Image.new("RGB", (S, S), RED)
    d = ImageDraw.Draw(im)
    c, r, w = S // 2, int(S * 0.44), int(S * 0.024)
    d.ellipse([c - r, c - r, c + r, c + r], outline=WHITE, width=w)
    d.text((c, c + int(S * 0.012)), "DD", font=font(XB, int(S * 0.36)), fill=WHITE, anchor="mm")
    im.resize((1080, 1080), Image.LANCZOS).save(out / "profil_DD_1080.png", optimize=True)


VARIANTY = {
    "A": ("Chrání vás vaše pojištění před tím, čeho se\u00a0bojíte?", "Dominik Dyntar · kontrola pojištění"),
    "B": ("Víte, co vaše pojištění opravdu kryje?", "Kontrola pojištění · Hradecko a\u00a0Pardubicko"),
    "C": ("Pojištění, kterému rozumíte.", "Dominik Dyntar · kontrola pojištění"),
}


def banner(out, key="A"):
    W, H = 1640, 720
    headline, sub = VARIANTY[key]
    im = Image.new("RGBA", (W, H), RED)
    od = ImageDraw.Draw(im)
    cx, cy, r = W - 40, H // 2 + 70, 300  # oblouk monogramu vpravo, mimo text
    od.ellipse([cx - r, cy - r, cx + r, cy + r], outline=DARK, width=22)
    d = ImageDraw.Draw(im)
    x, maxw = (W - 1280) // 2 + 230, 820
    size = 84
    while True:
        fnt = font(XB, size)
        lines, cur = [], ""
        for wd in headline.split(" "):
            t = (cur + " " + wd).strip()
            if d.textlength(t, font=fnt) <= maxw:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        lines.append(cur)
        if len(lines) <= 2 or size <= 56:
            break
        size -= 2
    lh = size * 1.18
    total = len(lines) * lh + 40 + 44
    y = H / 2 - total / 2 - 10
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=WHITE)
        y += lh
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([x, y + 24, x + 160, y + 32], fill=(255, 255, 255, 120))
    im = Image.alpha_composite(im, ov)
    d = ImageDraw.Draw(im)
    d.text((x, y + 60), sub, font=font(SB, 38), fill=WHITE)
    d.rectangle([0, 0, W, 14], fill=DARK)
    im.convert("RGB").save(out / f"fb_banner_{key}_1640x720.png", optimize=True)


if __name__ == "__main__":
    o = Path(sys.argv[1])
    o.mkdir(parents=True, exist_ok=True)
    profil(o)
    for k in (sys.argv[2:] or VARIANTY):
        banner(o, k)
