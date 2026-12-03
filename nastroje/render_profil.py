"""Profilovka (IG + FB) a FB banner v layoutu A (Brand Kit: #B71C1C, #7F0000, Inter, monogram DD v kruhu).

Profilovka 1080 × 1080: sítě ořežou do kruhu, obsah drží uvnitř.
Banner 1640 × 720 (poměr 820 × 360): počítač zobrazí ~820 × 312 (ořízne nahoře a dole),
mobil ~640 × 360 (ořízne strany). Bezpečná zóna = střed 1280 × 624. Vlevo dole překrývá
profilovka (na počítači) – tam nic důležitého.

Použití: python3 render_profil.py out_dir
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
    c, r, w = S // 2, int(S * 0.36), int(S * 0.022)
    d.ellipse([c - r, c - r, c + r, c + r], outline=WHITE, width=w)
    d.text((c, c + int(S * 0.012)), "DD", font=font(XB, int(S * 0.30)), fill=WHITE, anchor="mm")
    im.resize((1080, 1080), Image.LANCZOS).save(out / "profil_DD_1080.png", optimize=True)


def banner(out):
    W, H = 1640, 720
    im = Image.new("RGB", (W, H), RED)
    d = ImageDraw.Draw(im)
    # bezpečná zóna
    zx0, zx1 = (W - 1280) // 2, (W + 1280) // 2
    zy0, zy1 = (H - 624) // 2, (H + 624) // 2

    # oblouk monogramu vpravo jako jemná textura (mimo text)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    cx, cy, r = W - 40, H // 2 + 70, 300  # jen oblouk kruhu z monogramu, mimo text
    od.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(127, 0, 0, 255), width=22)
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)

    x = zx0 + 230  # odsazeno od místa, kde na počítači leží profilovka
    maxw = 820
    claim = f"Pomůžu vám zjistit, jestli vás vaše pojištění chrání před tím, čeho se{NB}opravdu bojíte."
    # zalomení
    size = 60
    while True:
        fnt = font(XB, size)
        words, lines, cur = claim.split(" "), [], ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if d.textlength(t, font=fnt) <= maxw:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        lines.append(cur)
        if len(lines) <= 3 or size <= 44:
            break
        size -= 2
    lh = size * 1.2
    sub1 = f"Kontrola pojištění pro domácnosti a{NB}podnikatele"
    sub2 = f"Osobně Královéhradecký a{NB}Pardubický kraj · online celá ČR"
    total = len(lines) * lh + 36 + 46 + 12 + 40
    y = (zy0 + zy1) / 2 - total / 2 - 20
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=WHITE)
        y += lh
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([x, y + 10, x + 160, y + 18], fill=(255, 255, 255, 120))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    y += 44
    d.text((x, y), sub1, font=font(SB, 36), fill=WHITE)
    y += 54
    d.text((x, y), sub2, font=font(MD, 28), fill=(255, 220, 220))
    d.rectangle([0, 0, W, 14], fill=DARK)
    im.save(out / "fb_banner_1640x720.png", optimize=True)


if __name__ == "__main__":
    o = Path(sys.argv[1])
    o.mkdir(parents=True, exist_ok=True)
    profil(o)
    banner(o)
